"""แสดงรายการ voices ทั้งหมดที่มีใน ElevenLabs account"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

from elevenlabs.client import ElevenLabs

client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
voices = client.voices.get_all()

print("=== Voices ที่ใช้ได้ใน account ===\n")
for v in voices.voices:
    labels = v.labels or {}
    gender = labels.get("gender", "?")
    accent = labels.get("accent", "")
    age = labels.get("age", "")
    print(f"[{gender}] {v.name}")
    print(f"  ID     : {v.voice_id}")
    print(f"  Age    : {age}  Accent: {accent}")
    print(f"  Category: {v.category}")
    print()
