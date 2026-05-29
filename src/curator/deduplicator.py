"""ตรวจสอบเรื่องซ้ำด้วย content hash"""
import hashlib
import re

from src.utils.db import get_connection
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Deduplicator:
    """ป้องกันเรื่องซ้ำโดยเปรียบเทียบ hash ของเนื้อหากับ DB"""

    def is_duplicate(self, story: dict) -> bool:
        """คืนค่า True ถ้าเรื่องนี้มีอยู่ใน DB แล้ว"""
        content = story.get("original_content", "")
        content_hash = self.compute_hash(content)

        with get_connection() as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM stories WHERE content_hash = ?",
                (content_hash,),
            ).fetchone()[0]

        return count > 0

    def compute_hash(self, content: str) -> str:
        """สร้าง SHA-256 hash จากเนื้อหา (normalize ก่อนเพื่อกัน whitespace ต่าง)"""
        # normalize: lowercase + ลด whitespace
        normalized = re.sub(r"\s+", " ", content.lower().strip())
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def mark_as_used(self, story_id: int) -> None:
        """อัปเดต status เป็น 'used' หลังสร้างคลิปเสร็จ"""
        from datetime import datetime
        with get_connection() as conn:
            conn.execute(
                "UPDATE stories SET status = 'used', used_at = ? WHERE id = ?",
                (datetime.now(), story_id),
            )
        logger.info(f"Mark story ID {story_id} เป็น used แล้ว")
