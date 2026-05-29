"""ลบเรื่องที่ไม่ต้องการออกจาก DB"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

from src.utils.db import get_connection

remove_titles = ["แม่นาคพระโขนง", "ผีเสื้อสมุทร"]

with get_connection() as conn:
    for title in remove_titles:
        conn.execute("UPDATE stories SET status='rejected' WHERE original_title=?", (title,))
        print(f"ลบ: {title}")

    remaining = conn.execute("SELECT COUNT(*) FROM stories WHERE status='new'").fetchone()[0]
    print(f"\nเหลือเรื่องพร้อมใช้: {remaining} เรื่อง")
