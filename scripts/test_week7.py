"""ทดสอบ Week 7 — Metadata Generator + YouTube Upload"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.logger import get_logger
logger = get_logger("test_week7")

SAMPLE_SCRIPT = [
    {"speaker": "HOST", "emotion": "ตื่นเต้น", "text": "สวัสดีครับทุกคน ยินดีต้อนรับสู่รายการเรื่องเล่าจากเงามืด คืนนี้มีเรื่องน่ากลัวมากๆ มาฝากครับ"},
    {"speaker": "CALLER", "emotion": "เสียงสั่น", "text": "สวัสดีค่ะพี่กานต์ หนูชื่อแนนค่ะ อยากเล่าเรื่องที่เจอในบ้านเก่าแถวพระโขนง"},
    {"speaker": "HOST", "emotion": "สงสัย", "text": "โอ้โห พระโขนง! บอกเลยครับว่าเกิดอะไรขึ้น"},
    {"speaker": "CALLER", "emotion": "กลัว", "text": "คืนนั้นหนูได้ยินเสียงเดินบนเพดาน แต่ชั้นบนไม่มีใครอยู่เลยค่ะ"},
]


def test_metadata():
    print("=== ทดสอบ MetadataGen ===")
    from src.publisher.metadata_gen import MetadataGen

    gen = MetadataGen()
    metadata = gen.generate(SAMPLE_SCRIPT, episode_number=1)

    print(f"Title     : {metadata.get('title')}")
    print(f"Tags      : {metadata.get('tags', [])[:5]}")
    print(f"Shorts    : {metadata.get('shorts_title')}")
    print(f"Thumbnail : {metadata.get('thumbnail_concept', '')[:80]}...")
    print("MetadataGen: PASS\n")
    return metadata


def test_youtube_upload(metadata: dict):
    print("=== ทดสอบ YouTube Upload ===")
    video_path = Path("output/videos/long/test_video.mp4")

    if not video_path.exists():
        print(f"ไม่พบ {video_path} — รัน test_week6.py ก่อนครับ")
        return

    from src.publisher.youtube_uploader import YouTubeUploader

    uploader = YouTubeUploader()
    print("กำลัง login YouTube (จะเปิด browser)...")

    url = uploader.upload(
        video_path=video_path,
        title=metadata.get("title", "Test EP.1"),
        description=metadata.get("description", "ทดสอบระบบ"),
        tags=metadata.get("tags", []),
        privacy="private",  # private ก่อน ไม่ public อัตโนมัติ
    )

    print(f"อัปโหลดเสร็จ: {url}")
    print("YouTube Upload: PASS\n")


if __name__ == "__main__":
    print("=== Test Week 7: Publishing ===\n")
    metadata = test_metadata()

    ans = input("ต้องการทดสอบ YouTube upload ไหม? (y/n): ")
    if ans.lower() == "y":
        test_youtube_upload(metadata)
    else:
        print("ข้าม YouTube upload")

    print("=== เสร็จ ===")
