"""SQLite helper — จัดการ database ทั้งหมดของโปรเจ็ค"""
import hashlib
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Generator, Optional

from src.utils.logger import get_logger

logger = get_logger(__name__)

# path ของ database (อ่านจาก .env หรือใช้ค่า default)
DB_PATH = Path(os.getenv("DB_PATH", "data/ghost_radio.db"))


def init_db() -> None:
    """สร้างตารางทั้งหมดถ้ายังไม่มี"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS stories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                source_url TEXT,
                original_title TEXT,
                original_content TEXT,
                fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                -- คะแนนจาก Claude
                hook_score INTEGER,
                drama_score INTEGER,
                twist_score INTEGER,
                visual_score INTEGER,
                length_score INTEGER,
                total_score INTEGER,

                -- สถานะ
                status TEXT DEFAULT 'new',
                used_in_video_id TEXT,
                used_at TIMESTAMP,

                -- metadata
                tags TEXT,
                content_hash TEXT UNIQUE
            );

            CREATE TABLE IF NOT EXISTS videos (
                id TEXT PRIMARY KEY,
                story_id INTEGER,
                script_json TEXT,
                audio_path TEXT,
                video_path TEXT,
                shorts_path TEXT,
                youtube_id TEXT,
                youtube_url TEXT,
                tiktok_url TEXT,
                status TEXT DEFAULT 'draft',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                published_at TIMESTAMP,

                views INTEGER DEFAULT 0,
                likes INTEGER DEFAULT 0,
                comments INTEGER DEFAULT 0,

                FOREIGN KEY(story_id) REFERENCES stories(id)
            );

            CREATE TABLE IF NOT EXISTS voice_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT,
                voice_id TEXT,
                characters_used INTEGER,
                used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(video_id) REFERENCES videos(id)
            );
        """)
    logger.info(f"สร้าง database ที่ {DB_PATH}")


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """context manager สำหรับ database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # ให้ผลลัพธ์เป็น dict-like
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def save_story(
    source: str,
    title: str,
    content: str,
    source_url: str = "",
    tags: list = None,
) -> Optional[int]:
    """บันทึกเรื่องลง DB — คืนค่า id ถ้าสำเร็จ, None ถ้าซ้ำ"""
    # สร้าง hash เพื่อป้องกันเรื่องซ้ำ
    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

    with get_connection() as conn:
        try:
            cursor = conn.execute(
                """
                INSERT INTO stories (source, source_url, original_title,
                    original_content, tags, content_hash)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    source,
                    source_url,
                    title,
                    content,
                    json.dumps(tags or [], ensure_ascii=False),
                    content_hash,
                ),
            )
            logger.debug(f"บันทึกเรื่องใหม่: {title[:50]}...")
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # content_hash ซ้ำ — เรื่องนี้มีแล้ว
            logger.debug(f"เรื่องซ้ำ ข้ามไป: {title[:50]}...")
            return None


def get_unused_stories(min_score: int = 0, limit: int = 100) -> list:
    """ดึงเรื่องที่ยังไม่เคยใช้ เรียงตามคะแนน"""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM stories
            WHERE status = 'new'
            AND (total_score IS NULL OR total_score >= ?)
            ORDER BY total_score DESC NULLS LAST
            LIMIT ?
            """,
            (min_score, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def update_story_scores(story_id: int, scores: dict) -> None:
    """อัปเดตคะแนนที่ได้จาก Claude"""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE stories SET
                hook_score = ?, drama_score = ?, twist_score = ?,
                visual_score = ?, length_score = ?, total_score = ?
            WHERE id = ?
            """,
            (
                scores.get("hook"),
                scores.get("drama"),
                scores.get("twist"),
                scores.get("visual"),
                scores.get("length"),
                scores.get("total"),
                story_id,
            ),
        )


def mark_story_used(story_id: int, video_id: str) -> None:
    """ทำเครื่องหมายว่าเรื่องนี้ถูกใช้แล้ว"""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE stories SET status = 'used', used_in_video_id = ?, used_at = ?
            WHERE id = ?
            """,
            (video_id, datetime.now(), story_id),
        )
