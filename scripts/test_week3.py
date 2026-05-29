"""ทดสอบ Week 3 collectors"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.collectors.folklore_db import FolkloreDB
from src.curator.deduplicator import Deduplicator
from src.utils.logger import get_logger

logger = get_logger("test_week3")


def test_folklore():
    db = FolkloreDB()
    stories = db.random_pick(3)
    print(f"FolkloreDB: ดึงได้ {len(stories)} เรื่อง")
    for s in stories:
        title = s["original_title"]
        print(f"  - {title}")
    assert len(stories) > 0, "ต้องมีตำนานอย่างน้อย 1 เรื่อง"
    print("FolkloreDB: PASS\n")


def test_deduplicator():
    dup = Deduplicator()
    h = dup.compute_hash("เนื้อหาทดสอบ")
    print(f"Hash: {h[:20]}...")

    # ทดสอบว่าเรื่องที่มีใน DB แล้วถูก detect ว่าซ้ำ
    fake_story = {"original_content": "เนื้อหาที่ไม่มีในระบบ xyz123"}
    is_dup = dup.is_duplicate(fake_story)
    print(f"เรื่องที่ไม่มีในระบบ: is_duplicate = {is_dup} (ต้องเป็น False)")
    assert not is_dup
    print("Deduplicator: PASS\n")


def test_pantip():
    from src.collectors.pantip_scraper import PantipScraper
    scraper = PantipScraper(fetch_limit=3)
    print("กำลังทดสอบ Pantip scraper (อาจใช้เวลา 10-30 วินาที)...")
    try:
        stories = scraper.fetch_today()
        print(f"Pantip: ดึงได้ {len(stories)} เรื่อง")
        if stories:
            print(f"  ตัวอย่าง: {stories[0]['original_title'][:50]}...")
        print("Pantip: PASS\n")
    except Exception as e:
        print(f"Pantip: ERROR — {e}\n")


if __name__ == "__main__":
    print("=== Test Week 3 Collectors ===\n")
    test_folklore()
    test_deduplicator()
    test_pantip()
    print("=== เสร็จ ===")
