"""TikTok uploader — placeholder สำหรับ Week 8+"""
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TikTokUploader:
    """อัปโหลด Shorts ขึ้น TikTok — จะ implement ใน Phase 2"""

    def upload(self, video_path: str, caption: str) -> str:
        # TikTok API ต้องสมัคร TikTok Developer Account
        # และผ่าน review process ก่อน — ข้ามไปก่อน
        logger.warning("TikTok upload ยังไม่ได้ implement — upload เอง manual ก่อน")
        return ""
