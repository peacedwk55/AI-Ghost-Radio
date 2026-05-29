"""ทดสอบ single voice narration — 2 แบบ: ลี้ลับ + True Crime"""
import sys, os, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

import anthropic
from src.voice.elevenlabs_client import ElevenLabsClient
from src.utils.logger import get_logger
logger = get_logger("test_narration")

client_ai = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
voice_client = ElevenLabsClient()

# ============================================================
# PROMPT สำหรับ narration เสียงเดียว
# ============================================================
NARRATION_PROMPT = """คุณเป็นนักเขียนบทสารคดีลึกลับช่อง Ghost Hotline

เขียนบทพูดคนเดียว (monologue) สไตล์ narrator documentary สำหรับพี่เป้ง

Topic: {topic}

สไตล์:
- พูดกับผู้ฟังโดยตรง ("ทุกคนรู้ไหมว่า...", "ลองคิดดูนะครับ...")
- ภาษาพูดธรรมชาติ ไม่เป็นทางการ แต่มีน้ำหนัก
- build tension ช้าๆ → reveal → จบแบบทิ้งคำถาม
- ความยาว ~3 นาที (~450 คำ)
- ห้ามใช้ "เพื่อนๆ" ใช้ "ทุกคน" แทน

ตอบเป็น plain text บทพูดเลย ไม่ต้องมี JSON"""


def generate_script(topic: str) -> str:
    """ให้ Claude เขียนบท narration"""
    msg = client_ai.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": NARRATION_PROMPT.format(topic=topic)}],
    )
    return msg.content[0].text


def generate_audio(script: str, filename: str) -> Path:
    """สร้างเสียงพี่เป้งจากบท"""
    audio = voice_client.generate_host_audio(script[:4000], emotion="ดราม่า")
    out = Path(f"output/audio/{filename}.mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(audio)
    return out


# ============================================================
# ตัวอย่างที่ 1: ลี้ลับ/ทฤษฎี
# ============================================================
TOPIC_MYSTERY = """ทฤษฎีลี้ลับ: สะพานข้ามแม่น้ำโขงมีจุดที่รถวิ่งผ่านแล้ว GPS ขัดข้องทุกครั้ง
มีคนสังเกตมาหลายปีแต่ไม่มีคำอธิบายจากทางการ
บางคนบอกว่าเชื่อมกับตำนานพญานาค บางคนบอกว่าเป็นเรื่องคลื่นแม่เหล็ก
ลองเล่าแบบ documentary สั้นๆ ตั้งคำถาม ไม่สรุปชัด"""

# ============================================================
# ตัวอย่างที่ 2: True Crime
# ============================================================
TOPIC_TRUECRIME = """คดีลึกลับ: นักท่องเที่ยวชาวต่างชาติหายตัวในเชียงใหม่
พบรถเช่าจอดทิ้งไว้ริมถนน กล้องวงจรปิดครั้งสุดท้ายเห็นเขาเดินเข้าตลาดกลางคืน
ผ่านไป 6 เดือน ยังหาตัวไม่เจอ ตำรวจปิดคดี
เล่าแบบ unsolved mystery ตั้งคำถามกับผู้ฟัง"""


if __name__ == "__main__":
    print("=== ทดสอบ Single Voice Narration ===\n")

    print("1. กำลังเขียนบท: ลี้ลับ/ทฤษฎี...")
    script_mystery = generate_script(TOPIC_MYSTERY)
    print(f"บท ({len(script_mystery)} ตัวอักษร):")
    print(script_mystery[:300] + "...\n")

    print("2. กำลังสร้างเสียง: ลี้ลับ...")
    audio_mystery = generate_audio(script_mystery, "sample_mystery")
    print(f"บันทึก: {audio_mystery}\n")

    print("3. กำลังเขียนบท: True Crime...")
    script_crime = generate_script(TOPIC_TRUECRIME)
    print(f"บท ({len(script_crime)} ตัวอักษร):")
    print(script_crime[:300] + "...\n")

    print("4. กำลังสร้างเสียง: True Crime...")
    audio_crime = generate_audio(script_crime, "sample_truecrime")
    print(f"บันทึก: {audio_crime}\n")

    print("=== เสร็จ ===")
    print(f"ฟังได้ที่:")
    print(f"  output/audio/sample_mystery.mp3")
    print(f"  output/audio/sample_truecrime.mp3")
