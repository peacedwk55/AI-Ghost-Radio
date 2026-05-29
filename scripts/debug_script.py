"""debug ดู raw response จาก Claude"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

import anthropic
from src.writer.prompts import SCRIPT_WRITER_PROMPT

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

story = "ชื่อเรื่อง: แม่นาคพระโขนง\n\nเนื้อหา: หญิงสาวตายขณะคลอดลูก แต่วิญญาณยังรอสามีอยู่ที่บ้าน"
prompt = SCRIPT_WRITER_PROMPT.format(story=story + "\n\nความยาวเป้าหมาย: 2 นาที")

print("กำลังเรียก Claude...")
msg = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=2000,
    system="คุณตอบเป็น JSON array เท่านั้น ห้ามมีข้อความนำหน้าหรือตามหลัง ห้ามใช้ markdown code block",
    messages=[{"role": "user", "content": prompt}],
)

raw = msg.content[0].text
print(f"\n=== RAW RESPONSE (first 500 chars) ===")
print(raw[:500])
print(f"\n=== Last 200 chars ===")
print(raw[-200:])
print(f"\n=== Total length: {len(raw)} chars ===")
print(f"Starts with '[': {raw.strip().startswith('[')}")
