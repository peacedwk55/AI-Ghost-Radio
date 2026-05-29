"""ดึงตำนานพื้นบ้านไทยจากไฟล์ JSON ใน data/folklore/"""
import json
import random
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)

FOLKLORE_DIR = Path("data/folklore")


class FolkloreDB:
    """โหลดและสุ่มเลือกตำนานพื้นบ้านจากไฟล์ JSON"""

    def __init__(self, folklore_dir: Path = FOLKLORE_DIR):
        self.folklore_dir = folklore_dir
        self._stories: list[dict] = []

    def _load_all(self) -> None:
        """โหลด JSON ทุกไฟล์ในโฟลเดอร์ folklore เข้า memory"""
        self._stories = []
        if not self.folklore_dir.exists():
            logger.warning(f"ไม่พบโฟลเดอร์ {self.folklore_dir}")
            return

        for json_file in sorted(self.folklore_dir.glob("*.json")):
            try:
                with open(json_file, encoding="utf-8") as f:
                    data = json.load(f)
                # รองรับทั้ง list และ single dict
                if isinstance(data, list):
                    self._stories.extend(data)
                elif isinstance(data, dict):
                    self._stories.append(data)
            except Exception as e:
                logger.warning(f"โหลดไฟล์ {json_file.name} ไม่ได้: {e}")

        logger.info(f"โหลดตำนานพื้นบ้านทั้งหมด {len(self._stories)} เรื่อง")

    def random_pick(self, count: int) -> list[dict]:
        """สุ่มเลือกตำนานพื้นบ้าน count เรื่อง (ไม่ซ้ำกันในแต่ละครั้ง)"""
        if not self._stories:
            self._load_all()

        if not self._stories:
            logger.warning("ไม่มีตำนานพื้นบ้านในระบบ")
            return []

        sample = random.sample(self._stories, min(count, len(self._stories)))

        # แปลงให้เป็น format มาตรฐานเดียวกับแหล่งอื่น
        result = []
        for story in sample:
            result.append({
                "source": "folklore",
                "source_url": "",
                "original_title": story.get("title", ""),
                "original_content": story.get("content", ""),
                "tags": story.get("tags", []),
            })
        return result

    def get_total_count(self) -> int:
        """คืนค่าจำนวนตำนานทั้งหมดที่โหลดมา"""
        if not self._stories:
            self._load_all()
        return len(self._stories)
