"""รัน pipeline สร้าง EP1 จริง — ใช้เวลา ~30-40 นาที"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.db import init_db, get_unused_stories
from src.utils.logger import get_logger

logger = get_logger("run_ep1")


def main():
    print("=== Ghost Hotline — สร้าง EP1 ===\n")
    init_db()

    from src.orchestrator import Orchestrator
    orch = Orchestrator()

    # ดึงเรื่องที่มีอยู่
    stories = get_unused_stories(limit=50)
    if not stories:
        print("ไม่มีเรื่องใน DB — กำลังดึงใหม่...")
        orch.run_collection()
        stories = get_unused_stories(limit=50)

    print(f"เรื่องในระบบ: {len(stories)} เรื่อง")
    print("\nเลือกเรื่องที่จะใช้:")
    for i, s in enumerate(stories, 1):
        score = s.get("total_score") or "?"
        print(f"  {i:2}. [{score}pts] {s['original_title'][:60]}")

    choice = input(f"\nเลือกเลขที่ (1-{len(stories)}) หรือกด Enter ให้ระบบเลือกเอง: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(stories):
        story = stories[int(choice) - 1]
    else:
        # ให้ Claude เลือกเอง
        print("กำลังให้ Claude คัดเรื่อง...")
        top5 = orch.run_curation()
        story = top5[0] if top5 else stories[0]

    print(f"\nเลือกเรื่อง: {story['original_title']}")
    print("กำลังสร้างคลิป (ใช้เวลา ~30-40 นาที)...")
    print("Stage 3: เขียนสคริปต์...")

    production = orch.run_production(story["id"])

    print(f"\nสร้างคลิปเสร็จ!")
    print(f"Audio: {production['audio_path']}")
    print(f"Video: {production['video_path']}")

    approve = input("\nส่ง Telegram ให้ approve แล้ว upload YouTube ไหม? (y/n): ").strip()
    if approve.lower() == "y":
        url = orch.run_approval_and_publish(production, episode_number=1)
        if url:
            print(f"\n🎉 EP1 ขึ้น YouTube แล้ว: {url}")
        else:
            print("\nยกเลิกแล้ว")
    else:
        print(f"\nไฟล์พร้อมอยู่ที่ {production['video_path']}")
        print("ฟังแล้ว upload เองได้ที่ YouTube Studio ครับ")


if __name__ == "__main__":
    main()
