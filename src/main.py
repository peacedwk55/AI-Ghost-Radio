"""Entry point ของ Ghost Radio Bot — รันจาก command line"""
import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

# โหลด .env ก่อนเสมอ
load_dotenv()

from src.utils.db import init_db
from src.utils.logger import get_logger

logger = get_logger(__name__)


def cmd_collect(args) -> None:
    """Stage 1: ดึงเรื่องใหม่จากทุกแหล่ง"""
    from src.orchestrator import Orchestrator
    orch = Orchestrator()
    count = orch.run_collection()
    logger.info(f"ดึงเรื่องใหม่ {count} เรื่อง")


def cmd_curate(args) -> None:
    """Stage 2: ให้ Claude คัดเรื่องและส่ง top 5 ให้เลือก"""
    from src.orchestrator import Orchestrator
    orch = Orchestrator()
    orch.run_curation()


def cmd_produce(args) -> None:
    """Stage 3-6: สร้างคลิปจากเรื่องที่เลือก"""
    if not args.story_id:
        print("ต้องระบุ --story-id เช่น: python -m src.main produce --story-id 42")
        sys.exit(1)
    from src.orchestrator import Orchestrator
    orch = Orchestrator()
    video_path = orch.run_production(story_id=args.story_id)
    logger.info(f"สร้างคลิปเสร็จ: {video_path}")


def cmd_status(args) -> None:
    """แสดงสถานะระบบและสถิติ database"""
    from src.utils.db import get_connection

    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
        unused = conn.execute(
            "SELECT COUNT(*) FROM stories WHERE status = 'new'"
        ).fetchone()[0]
        videos = conn.execute("SELECT COUNT(*) FROM videos").fetchone()[0]
        published = conn.execute(
            "SELECT COUNT(*) FROM videos WHERE status = 'published'"
        ).fetchone()[0]

    print("\n=== Ghost Radio Bot Status ===")
    print(f"เรื่องทั้งหมดใน DB : {total}")
    print(f"เรื่องรอใช้งาน    : {unused}")
    print(f"วิดีโอทั้งหมด     : {videos}")
    print(f"อัปโหลดแล้ว       : {published}")
    print("==============================\n")


def cmd_run_auto(args) -> None:
    """รัน full pipeline อัตโนมัติ (ต้องการ human approval ผ่าน Telegram)"""
    from src.orchestrator import Orchestrator
    orch = Orchestrator()
    orch.run_full_pipeline()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ghost Radio Bot — สร้างคลิป AI Radio Show เรื่องผีอัตโนมัติ"
    )
    subparsers = parser.add_subparsers(dest="command", help="คำสั่งที่ใช้ได้")

    # คำสั่ง collect
    subparsers.add_parser("collect", help="ดึงเรื่องใหม่จากทุกแหล่ง")

    # คำสั่ง curate
    subparsers.add_parser("curate", help="คัดเรื่องและส่ง top 5 ให้เลือก")

    # คำสั่ง produce
    produce_parser = subparsers.add_parser("produce", help="สร้างคลิปจากเรื่องที่เลือก")
    produce_parser.add_argument("--story-id", type=int, help="ID ของเรื่องที่จะสร้างคลิป")

    # คำสั่ง status
    subparsers.add_parser("status", help="แสดงสถานะระบบ")

    # คำสั่ง run (full auto)
    run_parser = subparsers.add_parser("run", help="รัน full pipeline")
    run_parser.add_argument("--auto", action="store_true", help="รันแบบอัตโนมัติ")

    args = parser.parse_args()

    # ตรวจสอบว่ามี DB แล้วหรือยัง
    init_db()

    # routing ไปแต่ละ command
    commands = {
        "collect": cmd_collect,
        "curate": cmd_curate,
        "produce": cmd_produce,
        "status": cmd_status,
        "run": cmd_run_auto,
    }

    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
