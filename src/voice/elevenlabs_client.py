"""ElevenLabs TTS client สำหรับสร้างเสียงพูดภาษาไทย"""
import os

from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings

from src.utils.helpers import retry
from src.utils.logger import get_logger
from src.voice.voice_config import HOST_VOICE_CONFIG, CALLER_VOICES

logger = get_logger(__name__)

OUTPUT_FORMAT = "mp3_44100_128"

# ปรับ VoiceSettings ตาม emotion
# style=0 เสมอ — Voice Design voices ไม่ควรใช้ style สูง มิฉะนั้นเสียงจะเพี้ยน
# ปรับแค่ stability เพื่อให้ได้ความ dynamic ตามอารมณ์
EMOTION_SETTINGS = {
    "ตื่นเต้น":           VoiceSettings(stability=0.30, similarity_boost=0.80, style=0.0),
    "ตกใจ":              VoiceSettings(stability=0.25, similarity_boost=0.80, style=0.0),
    "gasp":              VoiceSettings(stability=0.25, similarity_boost=0.80, style=0.0),
    "กลัว":              VoiceSettings(stability=0.35, similarity_boost=0.80, style=0.0),
    "สงสัย":             VoiceSettings(stability=0.40, similarity_boost=0.80, style=0.0),
    "กระซิบ":            VoiceSettings(stability=0.65, similarity_boost=0.80, style=0.0),
    "whisper":           VoiceSettings(stability=0.65, similarity_boost=0.80, style=0.0),
    "ดราม่า":            VoiceSettings(stability=0.30, similarity_boost=0.80, style=0.0),
    "เน้น":              VoiceSettings(stability=0.35, similarity_boost=0.80, style=0.0),
    "หัวเราะกลบเกลื่อน":  VoiceSettings(stability=0.40, similarity_boost=0.80, style=0.0),
    "เสียงสั่น":          VoiceSettings(stability=0.30, similarity_boost=0.80, style=0.0),
}
# ค่า default — ใกล้เคียงกับ web interface มากที่สุด
DEFAULT_SETTINGS = VoiceSettings(
    stability=0.50,
    similarity_boost=0.80,
    style=0.0,
    use_speaker_boost=True,
)


class ElevenLabsClient:
    """สร้างเสียงพูดภาษาไทยด้วย ElevenLabs TTS"""

    def __init__(self):
        api_key = os.getenv("ELEVENLABS_API_KEY")
        self.client = ElevenLabs(api_key=api_key)
        self._chars_used = 0

    @retry(max_tries=3, delay_seconds=5.0)
    def generate_audio(self, text: str, voice_id: str, emotion: str = "ปกติ") -> bytes:
        """สร้างเสียงพูดจาก text — คืนค่าเป็น MP3 bytes"""
        preview = text[:40] + "..." if len(text) > 40 else text
        logger.info(f"TTS [{emotion}]: {preview}")

        audio_generator = self.client.text_to_speech.convert(
            voice_id=voice_id,
            text=text,
            model_id=HOST_VOICE_CONFIG["model_id"],
            output_format=OUTPUT_FORMAT,
        )

        # รวม generator chunks เป็น bytes
        audio_bytes = b"".join(audio_generator)
        self._chars_used += len(text)
        logger.debug(f"สร้างเสียงได้ {len(audio_bytes):,} bytes (ใช้ไป {self._chars_used:,} chars)")
        return audio_bytes

    def generate_host_audio(self, text: str, emotion: str = "ตื่นเต้น") -> bytes:
        """สร้างเสียง HOST พิธีกร"""
        return self.generate_audio(text, HOST_VOICE_CONFIG["voice_id"], emotion)

    def generate_caller_audio(self, text: str, gender: str = "female", emotion: str = "เสียงสั่น") -> bytes:
        """สร้างเสียง CALLER เลือก voice ตาม gender"""
        voice = next(
            (v for v in CALLER_VOICES if v["gender"] == gender),
            CALLER_VOICES[0]  # fallback: เสียงแรก
        )
        return self.generate_audio(text, voice["voice_id"], emotion)

    def get_chars_used(self) -> int:
        return self._chars_used
