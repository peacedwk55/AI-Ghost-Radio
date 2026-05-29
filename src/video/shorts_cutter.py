"""ตัด 60 วินาทีสำหรับ YouTube Shorts / TikTok / Reels"""
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)

SHORTS_DURATION_SEC = 60
RESOLUTION_9_16 = (1080, 1920)


class ShortsCutter:
    """ตัด climax ของคลิปยาวมาเป็น Shorts 60 วินาที"""

    def cut(
        self,
        video_path: str | Path,
        script: list,
        output_path: str | Path,
    ) -> Path:
        """ตัด climax 60 วินาทีจากคลิปยาว แล้ว resize เป็น 9:16"""
        from moviepy import VideoFileClip

        video_path = Path(video_path)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # หาตำแหน่ง climax จาก script
        start_sec = self._find_climax_start(script)
        end_sec = min(start_sec + SHORTS_DURATION_SEC, self._get_video_duration(video_path))

        logger.info(f"ตัด Shorts: {start_sec:.0f}s - {end_sec:.0f}s")

        video = VideoFileClip(str(video_path))
        clip = video.subclipped(start_sec, end_sec)

        # resize เป็น 9:16 (crop กลาง)
        clip_9_16 = self._crop_to_9_16(clip)

        clip_9_16.write_videofile(
            str(output_path),
            fps=30,
            codec="libx264",
            audio_codec="aac",
            logger=None,
        )

        video.close()
        clip.close()
        logger.info(f"Shorts เสร็จ: {output_path}")
        return output_path

    def cut_from_audio(
        self,
        audio_path: str | Path,
        script: list,
        image_paths: list[Path],
        output_path: str | Path,
    ) -> Path:
        """สร้าง Shorts โดยตรงจาก audio (ไม่ต้องมี video ยาวก่อน)"""
        from moviepy import AudioFileClip, ImageClip, concatenate_videoclips

        audio_path = Path(audio_path)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio = AudioFileClip(str(audio_path))
        start_sec = self._find_climax_start(script)
        end_sec = min(start_sec + SHORTS_DURATION_SEC, audio.duration)

        # ถ้า start เกินความยาว audio ให้เริ่มจากต้น
        if start_sec >= audio.duration:
            start_sec = max(0.0, audio.duration - SHORTS_DURATION_SEC)
        end_sec = min(start_sec + SHORTS_DURATION_SEC, audio.duration)

        audio_clip = audio.subclipped(start_sec, end_sec)
        duration = audio_clip.duration

        # สร้าง background จากภาพ crop เป็น 9:16
        if image_paths:
            img_clip = (
                ImageClip(str(image_paths[0]), duration=duration)
                .resized(RESOLUTION_9_16)
            )
        else:
            from moviepy import ColorClip
            img_clip = ColorClip(RESOLUTION_9_16, color=(0, 0, 0), duration=duration)

        video = img_clip.with_audio(audio_clip)
        video.write_videofile(
            str(output_path),
            fps=30,
            codec="libx264",
            audio_codec="aac",
            logger=None,
        )

        audio.close()
        video.close()
        return output_path

    def _find_climax_start(self, script: list) -> float:
        """หาตำแหน่ง climax — ประมาณ 60% ของเรื่อง"""
        if not script:
            return 0.0

        # รวมความยาวโดยประมาณ
        total_chars = sum(len(t.get("text", "")) for t in script)
        target_chars = total_chars * 0.60  # 60% ของเรื่อง

        elapsed_chars = 0
        elapsed_sec = 0.0
        # ประมาณ 3 ตัวอักษร = 1 วินาที สำหรับภาษาไทย
        for turn in script:
            text = turn.get("text", "")
            elapsed_chars += len(text)
            elapsed_sec += len(text) / 3.0 + 0.8  # 0.8 = pause
            if elapsed_chars >= target_chars:
                return max(0.0, elapsed_sec - 5.0)  # เริ่มก่อน climax 5 วินาที

        return max(0.0, elapsed_sec - SHORTS_DURATION_SEC)

    def _get_video_duration(self, video_path: Path) -> float:
        """ดึงความยาววิดีโอ"""
        from moviepy import VideoFileClip
        with VideoFileClip(str(video_path)) as v:
            return v.duration

    def _crop_to_9_16(self, clip):
        """Crop วิดีโอ 16:9 → 9:16 (ตัดขอบซ้ายขวาออก)"""
        w, h = clip.size
        target_w = int(h * 9 / 16)
        x_center = w // 2
        x1 = x_center - target_w // 2
        return clip.cropped(x1=x1, y1=0, x2=x1 + target_w, y2=h).resized(RESOLUTION_9_16)
