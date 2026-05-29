"""ต่อและ mix เสียง HOST + CALLER เป็น audio ไฟล์สมบูรณ์"""
import io
from pathlib import Path

from pydub import AudioSegment
from pydub.effects import compress_dynamic_range

from src.utils.logger import get_logger
from src.voice.voice_config import PHONE_FILTER

logger = get_logger(__name__)

DEFAULT_PAUSE_MS = 800   # pause ระหว่าง turns (ms)
BGM_VOLUME_DB = -20      # BGM เบากว่า main audio 20dB


class AudioMixer:
    """ประกอบเสียง HOST + CALLER พร้อม phone filter และ BGM"""

    def __init__(self, pause_ms: int = DEFAULT_PAUSE_MS):
        self.pause_ms = pause_ms

    def stitch(self, host_audios: list[bytes], caller_audios: list[bytes], script: list[dict]) -> bytes:
        """ต่อเสียงตามลำดับ script — CALLER ผ่าน phone filter อัตโนมัติ"""
        logger.info(f"กำลัง stitch {len(script)} turns...")

        combined = AudioSegment.empty()
        pause = AudioSegment.silent(duration=self.pause_ms)

        host_idx = 0
        caller_idx = 0

        for turn in script:
            speaker = turn.get("speaker", "HOST")
            try:
                if speaker == "HOST":
                    if host_idx >= len(host_audios):
                        continue
                    segment = self._bytes_to_segment(host_audios[host_idx])
                    host_idx += 1
                else:
                    if caller_idx >= len(caller_audios):
                        continue
                    segment = self._bytes_to_segment(caller_audios[caller_idx])
                    segment = self._apply_phone_filter(segment)  # ใส่ phone filter ให้ CALLER
                    caller_idx += 1

                combined += segment + pause

            except Exception as e:
                logger.warning(f"Turn {turn.get('index', '?')} ข้ามเพราะ error: {e}")

        logger.info(f"stitch เสร็จ: {len(combined) / 1000:.1f} วินาที")
        return self._segment_to_bytes(combined)

    def add_phone_filter(self, audio: bytes) -> bytes:
        """ใส่ phone filter ให้เสียง CALLER (public method)"""
        segment = self._bytes_to_segment(audio)
        filtered = self._apply_phone_filter(segment)
        return self._segment_to_bytes(filtered)

    def _apply_phone_filter(self, segment: AudioSegment) -> AudioSegment:
        """band-pass filter 300-3400Hz + compression ให้เหมือนเสียงโทรศัพท์"""
        # high-pass: ตัดความถี่ต่ำกว่า 300Hz
        filtered = segment.high_pass_filter(PHONE_FILTER["highpass"])
        # low-pass: ตัดความถี่สูงกว่า 3400Hz
        filtered = filtered.low_pass_filter(PHONE_FILTER["lowpass"])
        # compress: ทำให้เสียงแน่นขึ้นแบบโทรศัพท์
        filtered = compress_dynamic_range(filtered)
        return filtered

    def add_bgm(self, audio: bytes, music_path: str, volume: float = 0.08) -> bytes:
        """ผสม BGM เบาๆ เข้ากับ audio หลัก"""
        if not Path(music_path).exists():
            logger.warning(f"ไม่พบไฟล์ BGM: {music_path} — ข้ามไป")
            return audio

        main = self._bytes_to_segment(audio)
        bgm = AudioSegment.from_file(music_path)

        # loop BGM ให้ยาวเท่า main audio
        while len(bgm) < len(main):
            bgm += bgm
        bgm = bgm[:len(main)]

        # ปรับ volume BGM (volume ratio → dB)
        import math
        db_adjustment = 20 * math.log10(volume) if volume > 0 else -60
        bgm = bgm + db_adjustment

        mixed = main.overlay(bgm)
        logger.info(f"ผสม BGM เสร็จ: {music_path} (volume={volume})")
        return self._segment_to_bytes(mixed)

    def _bytes_to_segment(self, audio_bytes: bytes) -> AudioSegment:
        """แปลง MP3 bytes → AudioSegment"""
        return AudioSegment.from_mp3(io.BytesIO(audio_bytes))

    def _segment_to_bytes(self, segment: AudioSegment) -> bytes:
        """แปลง AudioSegment → MP3 bytes"""
        buf = io.BytesIO()
        segment.export(buf, format="mp3", bitrate="128k")
        return buf.getvalue()
