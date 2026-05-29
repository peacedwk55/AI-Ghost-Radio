"""Gen text narration ให้อ่านก่อน"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv; load_dotenv()

import anthropic
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

TOPIC = """หมู่บ้านแห่งหนึ่งในเชียงรายที่ไม่ปรากฏบน Google Maps เลย
ชาวบ้านที่นั่นบอกว่าพวกเขาอยู่มา 3 ชั่วอายุคน
แต่ไม่มีใครภายนอกเคยหาเจอได้ด้วย GPS
และคนที่เข้าไปเยี่ยมแล้วออกมาไม่เคยพูดถึงเรื่องนี้อีก"""

PROMPT = f"""เขียนบท narration ภาษาไทยสำหรับช่อง Ghost Hotline

Topic: {TOPIC}

สไตล์: documentary narrator เล่าคนเดียว พูดกับผู้ฟังโดยตรง
- ขึ้นต้น hook แรงๆ ทำให้อยากฟังต่อ
- ใช้ "ทุกคน" ไม่ใช่ "เพื่อนๆ"
- ภาษาพูดธรรมชาติ ไม่เป็นทางการ
- build tension → reveal → จบแบบทิ้งคำถาม
- ความยาว ~5 นาที (~750 คำ)

เขียนเป็น plain text บทพูดเลย"""

print("กำลัง generate...\n")
print("="*60)

msg = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=3000,
    messages=[{"role": "user", "content": PROMPT}],
    stream=True,
)

for event in msg:
    if hasattr(event, 'delta') and hasattr(event.delta, 'text'):
        print(event.delta.text, end='', flush=True)

print("\n" + "="*60)
print("\nอ่านแล้วพอใจไหมครับ? ถ้าโอเคบอกแล้วจะสร้างเสียงและวิดีโอต่อ")
