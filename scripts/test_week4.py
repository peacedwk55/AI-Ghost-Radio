"""ทดสอบ Week 4 — Story Scorer + Script Writer"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.logger import get_logger
logger = get_logger("test_week4")

# ใช้เรื่องแม่นาคทดสอบ
SAMPLE_STORY = {
    "id": 1,
    "original_title": "แม่นาคพระโขนง",
    "original_content": (
        "ตำนานแม่นาคเป็นเรื่องเล่าที่รู้จักกันดีในไทย "
        "ว่าด้วยหญิงสาวที่เสียชีวิตขณะคลอดบุตร แต่วิญญาณของเธอยังคงอยู่รอคอยสามี "
        "คนในหมู่บ้านต่างรู้ว่าเธอตายแล้ว แต่ไม่มีใครกล้าบอกสามีที่เพิ่งกลับจากรบ "
        "จนวันหนึ่งสามีได้เห็นภาพที่ทำให้รู้ว่าภรรยาคือผีแล้ว เขาหนีออกจากบ้าน "
        "แม่นาคจึงไล่ตามด้วยความรัก ท้ายที่สุดได้รับการปลดปล่อยโดยพระอาจารย์ดัง"
    ),
}


def test_story_scorer():
    print("=== ทดสอบ StoryScorer ===")
    from src.curator.story_scorer import StoryScorer
    scorer = StoryScorer()
    scores = scorer.score_story(SAMPLE_STORY)
    print(f"คะแนนรวม: {scores.get('total', 0)}/50")
    print(f"Hook: {scores.get('hook')}  Drama: {scores.get('drama')}  Twist: {scores.get('twist')}")
    print(f"Visual: {scores.get('visual')}  Length: {scores.get('length')}")
    print(f"เหตุผล: {str(scores.get('reasoning', ''))[:100]}...")
    print("StoryScorer: PASS\n")
    return scores


def test_script_writer():
    print("=== ทดสอบ ScriptWriter (อาจใช้เวลา 30-60 วินาที) ===")
    from src.writer.script_writer import ScriptWriter
    from src.writer.script_parser import ScriptParser

    writer = ScriptWriter()
    parser = ScriptParser()

    script_raw = writer.write_script(SAMPLE_STORY, duration_minutes=5)
    print(f"Claude สร้าง {len(script_raw)} turns")

    if not script_raw:
        print("ScriptWriter: FAIL — ไม่มี output")
        return

    script = parser.parse(script_raw)
    duration = parser.estimate_duration(script)
    host_lines = parser.get_host_lines(script)
    caller_lines = parser.get_caller_lines(script)
    warnings = parser.check_pacing(script)

    print(f"ความยาวประมาณ: {duration:.1f} นาที")
    print(f"HOST: {len(host_lines)} turns  CALLER: {len(caller_lines)} turns")
    if warnings:
        print(f"Pacing warnings: {len(warnings)}")
        for w in warnings[:3]:
            print(f"  - {w}")

    print("\nตัวอย่างสคริปต์ 3 turns แรก:")
    for turn in script[:3]:
        speaker = turn['speaker']
        emotion = turn['emotion']
        text = turn['text'][:80]
        print(f"  [{speaker}][{emotion}] {text}...")

    print("\nScriptWriter: PASS\n")
    return script


if __name__ == "__main__":
    print("=== Test Week 4: Script Generation ===\n")
    test_story_scorer()
    test_script_writer()
    print("=== เสร็จ ===")
