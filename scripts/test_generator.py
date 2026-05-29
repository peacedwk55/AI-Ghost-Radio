"""ทดสอบ Story Generator"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

from src.collectors.story_generator import StoryGenerator
from src.utils.db import init_db, save_story

init_db()
gen = StoryGenerator()

print("=== Generate เรื่องใหม่ 3 เรื่อง ===\n")
stories = gen.generate_batch(count=3)

for s in stories:
    print(f"ชื่อ: {s['original_title']}")
    print(f"เนื้อหา: {s['original_content'][:200]}...")
    print()

    # บันทึกลง DB
    sid = save_story(
        source=s["source"],
        title=s["original_title"],
        content=s["original_content"],
        tags=s.get("tags", []),
    )
    if sid:
        print(f"บันทึก DB: ID {sid}\n")

print("=== เสร็จ ===")
