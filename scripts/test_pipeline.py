"""ทดสอบ pipeline แบบ end-to-end — ใช้ตรวจสอบว่าระบบทำงานได้ครบ"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.logger import get_logger

logger = get_logger("test_pipeline")


def test_db_connection():
    """ทดสอบ database connection"""
    from src.utils.db import init_db, get_connection
    init_db()
    with get_connection() as conn:
        result = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
    logger.info(f"✓ Database ทำงานได้ — มี {result} เรื่อง")
    return True


def test_claude_api():
    """ทดสอบ Claude API — ส่ง 1 ประโยคและรับ response"""
    import os
    import anthropic

    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key or api_key == "sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx":
        logger.warning("⚠️  ยังไม่ได้ตั้งค่า ANTHROPIC_API_KEY ใน .env")
        return False

    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=50,
        messages=[{"role": "user", "content": "ตอบว่า 'ทดสอบสำเร็จ' เท่านั้น"}],
    )
    response = message.content[0].text
    logger.info(f"✓ Claude API ทำงานได้ — response: {response}")
    return True


def test_elevenlabs_api():
    """ทดสอบ ElevenLabs API — สร้างเสียงสั้น 1 ประโยค"""
    import os
    from elevenlabs.client import ElevenLabs

    api_key = os.getenv("ELEVENLABS_API_KEY", "")
    if not api_key or len(api_key) < 10:
        logger.warning("⚠️  ยังไม่ได้ตั้งค่า ELEVENLABS_API_KEY ใน .env")
        return False

    client = ElevenLabs(api_key=api_key)
    # Rachel voice ID (มีทุก account ฟรี)
    audio_generator = client.text_to_speech.convert(
        voice_id="21m00Tcm4TlvDq8ikWAM",
        text="test ghost radio",  # ใช้ English เพื่อหลีก Windows encoding bug
        model_id="eleven_multilingual_v2",
    )
    # บันทึกไฟล์ทดสอบ
    output_path = Path("output/audio/test_voice.mp3")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        for chunk in audio_generator:
            f.write(chunk)

    file_size = output_path.stat().st_size
    logger.info(f"ElevenLabs OK — saved {file_size} bytes to {output_path}")
    return True


def run_all_tests():
    """รันทดสอบทั้งหมดและแสดงผลสรุป"""
    print("\n=== Ghost Radio Bot — Pipeline Test ===\n")

    tests = [
        ("Database", test_db_connection),
        ("Claude API", test_claude_api),
        ("ElevenLabs API", test_elevenlabs_api),
    ]

    results = {}
    for name, test_fn in tests:
        print(f"ทดสอบ {name}...")
        try:
            results[name] = test_fn()
        except Exception as e:
            logger.error(f"✗ {name} ล้มเหลว: {e}")
            results[name] = False

    print("\n=== ผลทดสอบ ===")
    for name, passed in results.items():
        status = "✓ ผ่าน" if passed else "✗ ไม่ผ่าน / ยังไม่ได้ตั้งค่า"
        print(f"  {name}: {status}")
    print()


if __name__ == "__main__":
    run_all_tests()
