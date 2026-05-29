"""สร้างเสียง narration แก่งกระจาน ฉบับเต็ม"""
import sys, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv; load_dotenv()

from src.voice.elevenlabs_client import ElevenLabsClient
from pydub import AudioSegment

# โหลดบทจากไฟล์
script_path = Path("output/scripts/kaengkrachan_full.txt")
SCRIPT = script_path.read_text(encoding="utf-8")

# ลบ markdown formatting ออก (**, ---, #)
import re
SCRIPT = re.sub(r'\*\*.*?\*\*', lambda m: m.group().replace('**', ''), SCRIPT)
SCRIPT = re.sub(r'^---$', '', SCRIPT, flags=re.MULTILINE)
SCRIPT = re.sub(r'^#+\s', '', SCRIPT, flags=re.MULTILINE)
SCRIPT = re.sub(r'\n{3,}', '\n\n', SCRIPT)

if __name__ == "__main__":
    client = ElevenLabsClient()

    # แบ่งเป็น paragraphs
    chunks = [p.strip() for p in SCRIPT.split("\n\n") if p.strip() and len(p.strip()) > 5]
    print(f"สร้างเสียง: {len(chunks)} chunks...")

    combined = AudioSegment.empty()
    for i, chunk in enumerate(chunks, 1):
        print(f"  [{i}/{len(chunks)}] {chunk[:40]}...")
        try:
            audio_bytes = client.generate_host_audio(chunk, emotion="ดราม่า")
            seg = AudioSegment.from_mp3(io.BytesIO(audio_bytes))
            # pause สั้นๆ ระหว่าง paragraph
            combined += seg + AudioSegment.silent(500)
        except Exception as e:
            print(f"    ข้าม: {e}")

    out = Path("output/audio/kaengkrachan_full.mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    combined.export(str(out), format="mp3", bitrate="128k")

    duration_min = len(combined) / 1000 / 60
    size_mb = out.stat().st_size / 1_000_000
    chars_used = client.get_chars_used()

    print(f"\nเสร็จ! {out}")
    print(f"ความยาว : {duration_min:.1f} นาที")
    print(f"ขนาด    : {size_mb:.1f} MB")
    print(f"ใช้ chars: {chars_used:,} (~${chars_used/1000*0.15:.2f})")
