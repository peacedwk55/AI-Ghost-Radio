"""ทดสอบ Week 6 — Image Fetcher + Video Compositor"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.logger import get_logger
logger = get_logger("test_week6")

SAMPLE_SCRIPT = [
    {"speaker": "HOST", "emotion": "ตื่นเต้น", "text": "สวัสดีครับทุกคน ยินดีต้อนรับสู่รายการเรื่องเล่าจากเงามืด"},
    {"speaker": "CALLER", "emotion": "เสียงสั่น", "text": "สวัสดีค่ะพี่กานต์ หนูอยากเล่าเรื่องที่เจอในบ้านเก่า"},
    {"speaker": "HOST", "emotion": "สงสัย", "text": "โอ้โห บ้านเก่าแบบไหนครับ ใกล้ป่าหรือเปล่า"},
    {"speaker": "CALLER", "emotion": "กลัว", "text": "ใช่ค่ะ อยู่ริมป่า แล้วกลางดึกได้ยินเสียงเดินบนเพดาน"},
]


def test_image_fetcher():
    print("=== ทดสอบ ImageFetcher ===")
    from src.video.image_fetcher import ImageFetcher

    fetcher = ImageFetcher()
    images = fetcher.fetch_for_script(SAMPLE_SCRIPT, count=1)
    print(f"ดึงภาพได้: {len(images)} รูป")
    for img in images:
        print(f"  {img}")

    if len(images) > 0:
        print("ImageFetcher: PASS\n")
    else:
        print("ImageFetcher: ไม่มีภาพ (ตรวจสอบ PEXELS_API_KEY)\n")
    return images


def test_compositor(audio_path: Path, images: list):
    print("=== ทดสอบ FFmpegCompositor ===")
    from src.video.ffmpeg_compositor import FFmpegCompositor

    if not audio_path.exists():
        print(f"ไม่พบ audio: {audio_path} — ข้ามไป\n")
        return

    compositor = FFmpegCompositor()
    output = Path("output/videos/long/test_video.mp4")

    video = compositor.compose(
        audio_path=audio_path,
        image_paths=images,
        subtitle_path=None,
        output_path=output,
        aspect="16:9",
    )
    print(f"วิดีโอ: {video} ({video.stat().st_size:,} bytes)")
    print("FFmpegCompositor: PASS\n")
    return video


def test_shorts_cutter(audio_path: Path, images: list):
    print("=== ทดสอบ ShortsCutter ===")
    from src.video.shorts_cutter import ShortsCutter

    if not audio_path.exists():
        print(f"ไม่พบ audio: {audio_path} — ข้ามไป\n")
        return

    cutter = ShortsCutter()
    output = Path("output/videos/shorts/test_shorts.mp4")

    shorts = cutter.cut_from_audio(
        audio_path=audio_path,
        script=SAMPLE_SCRIPT,
        image_paths=images,
        output_path=output,
    )
    print(f"Shorts: {shorts} ({shorts.stat().st_size:,} bytes)")
    print("ShortsCutter: PASS\n")


if __name__ == "__main__":
    print("=== Test Week 6: Video Production ===\n")

    # ใช้ audio จาก Week 5 test
    audio_path = Path("output/audio/test_combined.mp3")

    images = test_image_fetcher()
    test_compositor(audio_path, images)
    test_shorts_cutter(audio_path, images)

    print("=== เสร็จ — ดูวิดีโอที่ output/videos/ ===")
