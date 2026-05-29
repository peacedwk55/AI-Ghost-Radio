"""สร้าง subtitle ภาษาไทยจาก audio ด้วย Whisper"""
import re
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)


class SubtitleGen:
    """แปลง audio เป็น SRT subtitle ด้วย Whisper"""

    def __init__(self, model_size: str = "base"):
        # base = เล็ก เร็ว (~74MB) / medium = ดีกว่า (~769MB)
        self.model_size = model_size
        self._model = None  # lazy load

    def _load_model(self):
        """โหลด Whisper model ครั้งแรกที่ใช้"""
        if self._model is None:
            import whisper
            logger.info(f"โหลด Whisper model '{self.model_size}'...")
            self._model = whisper.load_model(self.model_size)
            logger.info("โหลด Whisper เสร็จ")
        return self._model

    def generate_srt(self, audio_path: str | Path, output_path: str | Path = None) -> Path:
        """แปลง audio เป็น .srt subtitle file"""
        audio_path = Path(audio_path)
        if output_path is None:
            output_path = audio_path.with_suffix(".srt")
        output_path = Path(output_path)

        logger.info(f"สร้าง subtitle จาก {audio_path.name}...")
        model = self._load_model()

        result = model.transcribe(
            str(audio_path),
            language="th",        # บังคับภาษาไทย
            task="transcribe",
            word_timestamps=True, # ได้ timestamp ระดับคำ
        )

        srt_content = self._segments_to_srt(result["segments"])
        output_path.write_text(srt_content, encoding="utf-8")
        logger.info(f"สร้าง subtitle เสร็จ: {output_path}")
        return output_path

    def _segments_to_srt(self, segments: list) -> str:
        """แปลง Whisper segments เป็น SRT format"""
        lines = []
        for i, seg in enumerate(segments, start=1):
            start = self._seconds_to_srt_time(seg["start"])
            end = self._seconds_to_srt_time(seg["end"])
            text = seg["text"].strip()

            # ตัด line ยาวเกิน 40 ตัวอักษรต่อบรรทัด
            text = self._wrap_text(text, max_chars=40)

            lines.append(f"{i}\n{start} --> {end}\n{text}\n")

        return "\n".join(lines)

    def _seconds_to_srt_time(self, seconds: float) -> str:
        """แปลงวินาทีเป็น HH:MM:SS,mmm"""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    def _wrap_text(self, text: str, max_chars: int = 40) -> str:
        """ตัดข้อความยาวเป็น 2 บรรทัด"""
        if len(text) <= max_chars:
            return text
        mid = len(text) // 2
        # หาจุดตัดที่ใกล้กลางที่สุด (เว้นวรรค หรือกลางคำ)
        for i in range(mid, min(mid + 10, len(text))):
            if text[i] == " ":
                return text[:i] + "\n" + text[i+1:]
        return text[:mid] + "\n" + text[mid:]
