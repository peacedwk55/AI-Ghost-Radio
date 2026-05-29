"""ฟังก์ชัน utility ทั่วไปที่ใช้หลาย module"""
import re
import time
from functools import wraps
from typing import Callable

from src.utils.logger import get_logger

logger = get_logger(__name__)


def retry(max_tries: int = 3, delay_seconds: float = 5.0):
    """decorator สำหรับ retry เมื่อ API ล้มเหลว"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_tries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_tries:
                        logger.error(f"{func.__name__} ล้มเหลวหลังลอง {max_tries} ครั้ง: {e}")
                        raise
                    logger.warning(f"{func.__name__} ครั้งที่ {attempt} ล้มเหลว: {e} — ลองใหม่ใน {delay_seconds}s")
                    time.sleep(delay_seconds)
        return wrapper
    return decorator


def clean_thai_text(text: str) -> str:
    """ทำความสะอาดข้อความภาษาไทย — ลบ whitespace เกิน, HTML tags"""
    # ลบ HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # ลบ whitespace เกิน
    text = re.sub(r"\s+", " ", text).strip()
    # ลบ emoji ที่อาจทำให้ TTS สับสน
    text = re.sub(r"[^฀-๿ -~\n]", "", text)
    return text


def estimate_speech_duration(text: str, wpm: int = 150) -> float:
    """ประมาณความยาวเสียงพูด (วินาที) จากจำนวนตัวอักษร"""
    # ภาษาไทย ~150 syllable/นาที ≈ 300 ตัวอักษร/นาที
    chars_per_minute = wpm * 2
    return (len(text) / chars_per_minute) * 60


def format_duration(seconds: float) -> str:
    """แปลงวินาทีเป็นรูปแบบ mm:ss"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def sanitize_filename(name: str) -> str:
    """ทำความสะอาดชื่อไฟล์ — ลบอักขระพิเศษ"""
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = name.strip()
    return name[:100]  # จำกัดความยาวชื่อไฟล์
