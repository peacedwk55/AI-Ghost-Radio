"""
ดึงข่าวลี้ลับและเหนือธรรมชาติจาก RSS feeds ต่างๆ

หน้าที่หลัก:
- ดึง RSS feeds จากแหล่งข่าวที่รายงานเรื่องลึกลับ/เหนือธรรมชาติ
- แปลงข่าวเป็น dict มาตรฐานสำหรับ pipeline
- คิดเป็น 10% ของเรื่องทั้งหมดใน pipeline
- เรื่องจากแหล่งนี้มักมีบริบทจริง ทำให้น่าเชื่อถือ
"""

from datetime import datetime  # สำหรับ parse วันที่จาก RSS

import feedparser  # library สำหรับ parse RSS/Atom feeds
import requests  # สำหรับ HTTP request ดึง feed

from src.utils.logger import get_logger

# สร้าง logger ของ module นี้
logger = get_logger(__name__)

# รายชื่อ RSS feed URLs ที่จะดึง (เรื่องลึกลับ/เหนือธรรมชาติ)
RSS_FEED_URLS = [
    # ข่าวลึกลับจากไทย
    "https://www.khaosod.co.th/category/weird-news/feed",
    # ข่าวเหนือธรรมชาติสากล (ภาษาอังกฤษ ต้องแปล)
    "https://www.unexplained-mysteries.com/feed.xml",
]

# จำนวนข่าวที่ดึงต่อครั้ง
DEFAULT_FETCH_LIMIT = 5


class NewsRSSCollector:
    """
    Collector สำหรับดึงข่าวลี้ลับจาก RSS feeds

    ดึงข้อมูลจาก RSS feeds หลายแหล่ง กรองเฉพาะข่าวที่เกี่ยวกับ
    เรื่องเหนือธรรมชาติ ลึกลับ หรือสยองขวัญ
    """

    def __init__(self, feed_urls: list[str] = None):
        """
        สร้าง NewsRSSCollector

        Args:
            feed_urls: รายการ RSS feed URLs (ถ้าไม่ระบุใช้ค่า default)
        """
        # ใช้ feed URLs ที่กำหนดไว้ หรือ default ถ้าไม่ได้ระบุ
        self.feed_urls = feed_urls or RSS_FEED_URLS

        # session สำหรับ reuse HTTP connection
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": "GhostRadioBot/1.0 RSS Reader"}
        )

        logger.info(
            f"NewsRSSCollector พร้อมใช้งาน ({len(self.feed_urls)} feeds)"
        )

    def fetch_paranormal(self) -> list[dict]:
        """
        ดึงข่าวลี้ลับ/เหนือธรรมชาติจากทุก RSS feed

        วนดึงทุก feed ใน self.feed_urls แล้วรวมเป็นรายการเดียว
        กรองเฉพาะข่าวที่มี keyword เกี่ยวกับเรื่องผี/ลึกลับ

        Returns:
            list[dict]: รายการข่าวแต่ละชิ้นมี keys:
                - source (str): 'news'
                - source_url (str): URL ข่าวต้นฉบับ
                - original_title (str): หัวข้อข่าว
                - original_content (str): เนื้อหาข่าว (สรุป)
                - content_hash (str): MD5 hash ของเนื้อหา
                - tags (list[str]): category จาก feed
                - published_at (datetime): วันที่เผยแพร่

        Raises:
            NotImplementedError: ยังไม่ได้ implement (TODO: Week 3)
        """
        logger.info(f"กำลังดึงข่าวจาก {len(self.feed_urls)} RSS feeds...")
        raise NotImplementedError(
            "TODO: Week 3 — implement RSS feed fetcher"
        )

    def _parse_feed_entry(self, entry: "feedparser.FeedParserDict") -> dict:
        """
        แปลง feedparser entry เป็น dict มาตรฐาน

        Args:
            entry: feedparser FeedParserDict object ของข่าวหนึ่งชิ้น

        Returns:
            dict: ข้อมูลข่าวในรูปแบบมาตรฐาน

        Raises:
            NotImplementedError: ยังไม่ได้ implement (TODO: Week 3)
        """
        raise NotImplementedError(
            "TODO: Week 3 — implement feed entry parser"
        )

    def _is_paranormal_content(self, title: str, content: str) -> bool:
        """
        ตรวจสอบว่าข่าวนี้เกี่ยวกับเรื่องเหนือธรรมชาติหรือไม่

        ใช้ keyword matching กรองข่าวที่ไม่เกี่ยวข้องออก

        Args:
            title: หัวข้อข่าว
            content: เนื้อหาข่าว

        Returns:
            bool: True ถ้าเป็นข่าวเหนือธรรมชาติ

        Raises:
            NotImplementedError: ยังไม่ได้ implement (TODO: Week 3)
        """
        raise NotImplementedError(
            "TODO: Week 3 — implement paranormal keyword filter"
        )
