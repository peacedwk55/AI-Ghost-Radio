"""ดู models ทั้งหมดและภาษาที่รองรับ"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

from elevenlabs.client import ElevenLabs
client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
models = client.models.get_all()

for m in models:
    langs = [l.language_id for l in (m.languages or [])]
    has_thai = "th" in langs
    tag = "THAI" if has_thai else "    "
    print(f"[{tag}] {m.model_id}")
    print(f"       {m.name}")
    if has_thai:
        print(f"       ** รองรับภาษาไทย **")
    print()
