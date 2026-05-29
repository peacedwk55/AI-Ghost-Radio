"""Orchestrator — ควบคุม pipeline ทั้งหมดของ Ghost Hotline"""
import uuid
from pathlib import Path

from src.utils.db import get_connection, get_unused_stories, init_db, mark_story_used, save_story
from src.utils.logger import get_logger

logger = get_logger(__name__)

OUTPUT_SCRIPTS = Path("output/scripts")
OUTPUT_AUDIO = Path("output/audio")
OUTPUT_VIDEO_LONG = Path("output/videos/long")
OUTPUT_VIDEO_SHORTS = Path("output/videos/shorts")


class Orchestrator:
    """ควบคุมการทำงานทั้ง 7 stage"""

    def run_collection(self) -> int:
        """Stage 1: ดึงเรื่องจากทุกแหล่ง"""
        logger.info("Stage 1: ดึงเรื่องใหม่...")
        count = 0

        # Pantip
        try:
            from src.collectors.pantip_scraper import PantipScraper
            stories = PantipScraper(fetch_limit=20).fetch_today()
            for s in stories:
                if save_story(s["source"], s["original_title"], s["original_content"],
                              s.get("source_url", ""), s.get("tags", [])):
                    count += 1
        except Exception as e:
            logger.warning(f"Pantip ล้มเหลว: {e}")

        # Folklore
        try:
            from src.collectors.folklore_db import FolkloreDB
            stories = FolkloreDB().random_pick(10)
            for s in stories:
                if save_story(s["source"], s["original_title"], s["original_content"],
                              "", s.get("tags", [])):
                    count += 1
        except Exception as e:
            logger.warning(f"Folklore ล้มเหลว: {e}")

        logger.info(f"ดึงเรื่องใหม่ {count} เรื่อง")
        return count

    def run_curation(self) -> list:
        """Stage 2: ให้ Claude คัดเรื่อง top 5"""
        from src.curator.story_scorer import StoryScorer
        from src.utils.db import update_story_scores

        logger.info("Stage 2: คัดเรื่อง...")
        stories = get_unused_stories(limit=30)
        if not stories:
            logger.warning("ไม่มีเรื่องในระบบ รัน collect ก่อน")
            return []

        scorer = StoryScorer()
        scored = []
        for story in stories[:10]:  # score แค่ 10 เรื่อง ประหยัด API
            try:
                scores = scorer.score_story(story)
                update_story_scores(story["id"], scores)
                story["total_score"] = scores.get("total", 0)
                scored.append(story)
            except Exception as e:
                logger.warning(f"Score เรื่อง {story['id']} ล้มเหลว: {e}")

        top5 = sorted(scored, key=lambda x: x.get("total_score", 0), reverse=True)[:5]
        logger.info(f"Top 5 เรื่อง:")
        for i, s in enumerate(top5, 1):
            logger.info(f"  {i}. [{s.get('total_score', 0)}pts] {s['original_title'][:50]}")

        return top5

    def run_production(self, story_id: int) -> dict:
        """Stage 3-5: เขียนสคริปต์ → สร้างเสียง → สร้างวิดีโอ"""
        # ดึงเรื่องจาก DB
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM stories WHERE id = ?", (story_id,)).fetchone()
        if not row:
            raise ValueError(f"ไม่พบ story ID: {story_id}")
        story = dict(row)

        video_id = str(uuid.uuid4())[:8]
        logger.info(f"เริ่มสร้างคลิป [{video_id}]: {story['original_title']}")

        # Stage 3: เขียนสคริปต์
        logger.info("Stage 3: เขียนสคริปต์...")
        from src.writer.script_writer import ScriptWriter
        from src.writer.script_parser import ScriptParser

        writer = ScriptWriter()
        parser = ScriptParser()
        script_raw = writer.write_script(story, duration_minutes=12)
        script = parser.parse(script_raw)

        duration = parser.estimate_duration(script)
        logger.info(f"สคริปต์: {len(script)} turns, ~{duration:.1f} นาที")

        # บันทึกสคริปต์
        import json
        OUTPUT_SCRIPTS.mkdir(parents=True, exist_ok=True)
        script_path = OUTPUT_SCRIPTS / f"script_{video_id}.json"
        script_path.write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")

        # Stage 4: สร้างเสียง
        logger.info("Stage 4: สร้างเสียง...")
        from src.voice.elevenlabs_client import ElevenLabsClient
        from src.voice.audio_mixer import AudioMixer
        from src.voice.voice_config import CALLER_VOICES

        client = ElevenLabsClient()
        mixer = AudioMixer()

        host_audios = []
        caller_audios = []

        # ตรวจสอบว่า caller ในสคริปต์เป็นชายหรือหญิง
        caller_gender = self._detect_caller_gender(script)

        for turn in script:
            try:
                if turn["speaker"] == "HOST":
                    audio = client.generate_host_audio(turn["text"], turn.get("emotion", "ปกติ"))
                    host_audios.append(audio)
                else:
                    audio = client.generate_caller_audio(turn["text"], caller_gender, turn.get("emotion", "ปกติ"))
                    caller_audios.append(audio)
            except Exception as e:
                logger.warning(f"Turn {turn.get('index')} ล้มเหลว: {e}")

        # Stitch เสียง
        OUTPUT_AUDIO.mkdir(parents=True, exist_ok=True)
        audio_bytes = mixer.stitch(host_audios, caller_audios, script)
        audio_path = OUTPUT_AUDIO / f"audio_{video_id}.mp3"
        audio_path.write_bytes(audio_bytes)
        logger.info(f"เสียง: {audio_path} ({len(audio_bytes):,} bytes)")

        # Stage 5: สร้างวิดีโอ
        logger.info("Stage 5: สร้างวิดีโอ...")
        from src.video.image_fetcher import ImageFetcher
        from src.video.ffmpeg_compositor import FFmpegCompositor
        from src.video.shorts_cutter import ShortsCutter

        images = ImageFetcher().fetch_for_script(script, count=1)

        compositor = FFmpegCompositor()
        OUTPUT_VIDEO_LONG.mkdir(parents=True, exist_ok=True)
        video_path = OUTPUT_VIDEO_LONG / f"video_{video_id}.mp4"
        compositor.compose(audio_path, images, None, video_path)

        OUTPUT_VIDEO_SHORTS.mkdir(parents=True, exist_ok=True)
        shorts_path = OUTPUT_VIDEO_SHORTS / f"shorts_{video_id}.mp4"
        ShortsCutter().cut_from_audio(audio_path, script, images, shorts_path)

        # บันทึกลง DB
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO videos (id, story_id, script_json, audio_path, video_path, shorts_path) VALUES (?,?,?,?,?,?)",
                (video_id, story_id, json.dumps(script, ensure_ascii=False),
                 str(audio_path), str(video_path), str(shorts_path))
            )

        mark_story_used(story_id, video_id)
        logger.info(f"สร้างคลิปเสร็จ: {video_id}")

        return {
            "video_id": video_id,
            "story": story,
            "script": script,
            "audio_path": audio_path,
            "video_path": video_path,
            "shorts_path": shorts_path,
        }

    def run_approval_and_publish(self, production: dict, episode_number: int = 1) -> str | None:
        """Stage 6: ส่ง Telegram ให้ approve → upload YouTube"""
        from src.publisher.metadata_gen import MetadataGen
        from src.publisher.youtube_uploader import YouTubeUploader
        from src.monitor.telegram_bot import TelegramBot

        script = production["script"]
        video_id = production["video_id"]
        audio_path = production["audio_path"]
        video_path = production["video_path"]

        # สร้าง metadata
        metadata = MetadataGen().generate(script, episode_number)

        # Upload เป็น private ก่อน
        logger.info("Stage 6: Upload YouTube (private)...")
        uploader = YouTubeUploader()
        youtube_url = uploader.upload(
            video_path=video_path,
            title=metadata["title"],
            description=metadata.get("description", ""),
            tags=metadata.get("tags", []),
            privacy="private",
        )

        # ส่ง Telegram ให้ approve
        bot = TelegramBot()
        bot.send_audio_for_approval(Path(audio_path), metadata["title"], video_id, youtube_url)

        logger.info("รอ approval จาก Telegram...")
        approved = bot.wait_for_approval(video_id, timeout_minutes=120)

        if approved:
            # เปลี่ยนเป็น public
            uploader.make_public(youtube_url)
            bot.notify_published(metadata["title"], youtube_url)
            logger.info(f"Published: {youtube_url}")
            return youtube_url
        else:
            logger.info("Rejected — ยกเลิกคลิปนี้")
            return None

    def run_full_pipeline(self, episode_number: int = 1) -> None:
        """รัน pipeline ทั้งหมด — collect → curate → produce → approve → publish"""
        init_db()
        logger.info(f"=== Ghost Hotline Pipeline EP.{episode_number} ===")

        # Stage 1: Collect
        self.run_collection()

        # Stage 2: Curate
        top5 = self.run_curation()
        if not top5:
            logger.error("ไม่มีเรื่องให้เลือก")
            return

        # เลือกเรื่องที่ดีที่สุด
        best = top5[0]
        logger.info(f"เลือกเรื่อง: {best['original_title']}")

        # Stage 3-5: Produce
        production = self.run_production(best["id"])

        # Stage 6: Approve & Publish
        self.run_approval_and_publish(production, episode_number)

    def _detect_caller_gender(self, script: list) -> str:
        """ตรวจสอบว่า caller ในสคริปต์เป็นชายหรือหญิงจากบริบท"""
        caller_lines = " ".join(
            t.get("text", "") for t in script if t.get("speaker") == "CALLER"
        )
        # ตรวจหาคำบ่งบอกเพศ
        female_words = ["ค่ะ", "นะคะ", "ครับค่ะ", "ดิฉัน", "หนู"]
        male_words = ["ครับ", "ผม", "นะครับ"]

        female_count = sum(caller_lines.count(w) for w in female_words)
        male_count = sum(caller_lines.count(w) for w in male_words)

        return "female" if female_count >= male_count else "male"
