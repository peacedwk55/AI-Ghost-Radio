"""ทดสอบ Week 5 — ElevenLabs TTS + AudioMixer"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.logger import get_logger
logger = get_logger("test_week5")


def test_host_voice():
    """ทดสอบสร้างเสียง HOST 1 ประโยค"""
    print("=== ทดสอบ HOST voice ===")
    from src.voice.elevenlabs_client import ElevenLabsClient

    client = ElevenLabsClient()
    audio = client.generate_host_audio(
        text="สวัสดีครับทุกคน ยินดีต้อนรับสู่รายการเรื่องเล่าจากเงามืด คืนนี้เรามีเรื่องน่ากลัวมาฝากกันครับ",
        emotion="ตื่นเต้น",
    )

    out = Path("output/audio/test_host.mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(audio)
    print(f"HOST: {len(audio):,} bytes → {out}")
    print("HOST voice: PASS\n")
    return audio


def test_caller_voice():
    """ทดสอบสร้างเสียง CALLER 1 ประโยค"""
    print("=== ทดสอบ CALLER voice ===")
    from src.voice.elevenlabs_client import ElevenLabsClient

    client = ElevenLabsClient()
    audio = client.generate_caller_audio(
        text="สวัสดีค่ะพี่กานต์ หนูชื่อแนนนะคะ อยากเล่าเรื่องที่เจอมาค่ะ มันน่ากลัวมากเลย",
        gender="female",
        emotion="เสียงสั่น",
    )

    out = Path("output/audio/test_caller.mp3")
    out.write_bytes(audio)
    print(f"CALLER: {len(audio):,} bytes → {out}")
    print("CALLER voice: PASS\n")
    return audio


def test_phone_filter(caller_audio: bytes):
    """ทดสอบ phone filter ให้เสียง CALLER"""
    print("=== ทดสอบ Phone Filter ===")
    from src.voice.audio_mixer import AudioMixer

    mixer = AudioMixer()
    filtered = mixer.add_phone_filter(caller_audio)

    out = Path("output/audio/test_caller_filtered.mp3")
    out.write_bytes(filtered)
    print(f"Filtered: {len(filtered):,} bytes → {out}")
    print("Phone filter: PASS\n")


def test_stitch(host_audio: bytes, caller_audio: bytes):
    """ทดสอบต่อเสียง HOST + CALLER"""
    print("=== ทดสอบ Stitch ===")
    from src.voice.audio_mixer import AudioMixer

    # script จำลอง 4 turns
    script = [
        {"index": 0, "speaker": "HOST", "emotion": "ตื่นเต้น", "text": "..."},
        {"index": 1, "speaker": "CALLER", "emotion": "เสียงสั่น", "text": "..."},
        {"index": 2, "speaker": "HOST", "emotion": "สงสัย", "text": "..."},
        {"index": 3, "speaker": "CALLER", "emotion": "เสียงสั่น", "text": "..."},
    ]

    mixer = AudioMixer()
    combined = mixer.stitch(
        host_audios=[host_audio, host_audio],
        caller_audios=[caller_audio, caller_audio],
        script=script,
    )

    out = Path("output/audio/test_combined.mp3")
    out.write_bytes(combined)
    print(f"Combined: {len(combined):,} bytes → {out}")
    print("Stitch: PASS\n")


if __name__ == "__main__":
    print("=== Test Week 5: Voice Production ===\n")
    host_audio = test_host_voice()
    caller_audio = test_caller_voice()
    test_phone_filter(caller_audio)
    test_stitch(host_audio, caller_audio)
    print("=== เสร็จ — ฟังไฟล์ที่ output/audio/ ได้เลยครับ ===")
