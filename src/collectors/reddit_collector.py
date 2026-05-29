"""ดึงเรื่องผีจาก Reddit — r/nosleep และ r/Thaihorror"""
import os

import praw

from src.utils.helpers import clean_thai_text, retry
from src.utils.logger import get_logger

logger = get_logger(__name__)

TARGET_SUBREDDITS = ["nosleep", "Thaihorror"]
DEFAULT_FETCH_LIMIT = 15
MIN_UPVOTES = 10
# ความยาวขั้นต่ำของเรื่อง (ตัวอักษร) — กรองโพสต์สั้นที่ไม่มีเนื้อหาพอ
MIN_CONTENT_LENGTH = 500


class RedditCollector:
    """ดึง top posts จาก Reddit ใน 24 ชั่วโมงที่ผ่านมา"""

    def __init__(self):
        self.client_id = os.getenv("REDDIT_CLIENT_ID")
        self.client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.user_agent = os.getenv("REDDIT_USER_AGENT", "GhostRadioBot/1.0")
        self._reddit: praw.Reddit | None = None

    def _get_client(self) -> praw.Reddit:
        """สร้าง Reddit client แบบ lazy (สร้างครั้งแรกที่ใช้)"""
        if self._reddit is None:
            if not self.client_id or not self.client_secret:
                raise ValueError(
                    "ไม่พบ REDDIT_CLIENT_ID หรือ REDDIT_CLIENT_SECRET ใน .env\n"
                    "วิธีสมัคร: ไปที่ reddit.com/prefs/apps → create another app → script"
                )
            self._reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent,
            )
        return self._reddit

    @retry(max_tries=3, delay_seconds=5.0)
    def fetch_top_24h(self) -> list[dict]:
        """ดึง top posts ใน 24 ชั่วโมงจากทุก subreddit"""
        reddit = self._get_client()
        stories = []

        for subreddit_name in TARGET_SUBREDDITS:
            try:
                subreddit = reddit.subreddit(subreddit_name)
                posts = subreddit.top(time_filter="day", limit=DEFAULT_FETCH_LIMIT)

                count = 0
                for post in posts:
                    # กรองโพสต์คุณภาพต่ำออก
                    if post.score < MIN_UPVOTES:
                        continue
                    if len(post.selftext) < MIN_CONTENT_LENGTH:
                        continue
                    if post.stickied:  # ข้ามโพสต์ที่ pin ไว้
                        continue

                    story = self._parse_submission(post, subreddit_name)
                    if story:
                        stories.append(story)
                        count += 1

                logger.info(f"r/{subreddit_name}: ดึงได้ {count} เรื่อง")

            except Exception as e:
                logger.warning(f"ดึง r/{subreddit_name} ไม่ได้: {e}")

        logger.info(f"Reddit รวม: {len(stories)} เรื่อง")
        return stories

    def _parse_submission(self, post, subreddit_name: str) -> dict | None:
        """แปลง Reddit post เป็น dict มาตรฐาน"""
        title = clean_thai_text(post.title)
        content = clean_thai_text(post.selftext)

        if not title or not content:
            return None

        # เรื่องจาก r/nosleep เป็นภาษาอังกฤษ — ใส่ tag เพื่อ translate ทีหลัง
        is_english = subreddit_name == "nosleep"
        tags = [f"r/{subreddit_name}", "reddit"]
        if is_english:
            tags.append("needs_translation")
        if post.link_flair_text:
            tags.append(post.link_flair_text)

        return {
            "source": "reddit",
            "source_url": f"https://reddit.com{post.permalink}",
            "original_title": title,
            "original_content": content,
            "tags": tags,
            "upvotes": post.score,
            "is_english": is_english,
        }
