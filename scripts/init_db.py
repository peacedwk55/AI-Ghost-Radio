"""สร้าง database ครั้งแรก — รันแค่ครั้งเดียวตอน setup"""
import sys
from pathlib import Path

# เพิ่ม root ลง path เพื่อ import src ได้
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.utils.db import init_db
from src.utils.logger import get_logger

logger = get_logger("init_db")


if __name__ == "__main__":
    logger.info("เริ่มสร้าง database...")
    init_db()
    logger.info("สร้าง database เสร็จแล้ว ✓")
    print("\nDatabase พร้อมใช้งานแล้ว!")
    print("ขั้นตอนต่อไป: python scripts/seed_folklore.py")
