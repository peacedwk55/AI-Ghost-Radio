"""ดึงข่าวอาชญากรรมจาก Khaosod และ Sanook"""
import time

import requests
from bs4 import BeautifulSoup

from src.utils.helpers import clean_thai_text, retry
from src.utils.logger import get_logger

logger = get_logger(__name__)

# RSS feeds ข่าวอาชญากรรม
NEWS_SOURCES = [
    # ข่าวไทย
    {"name": "khaosod",  "rss": "https://www.khaosod.co.th/feed",            "lang": "th"},
    {"name": "thairath", "rss": "https://www.thairath.co.th/rss/news.xml",   "lang": "th"},
    {"name": "matichon", "rss": "https://www.matichon.co.th/feed",            "lang": "th"},
    {"name": "dailynews","rss": "https://www.dailynews.co.th/feed",           "lang": "th"},
    # ข่าวต่างประเทศ — Claude จะแปลให้อัตโนมัติ
    {"name": "bbc_world","rss": "http://feeds.bbci.co.uk/news/world/rss.xml","lang": "en"},
    {"name": "bbc_crime","rss": "http://feeds.bbci.co.uk/news/rss.xml",      "lang": "en"},
]

REQUEST_DELAY = 1.0


class NewsScraper:
    """ดึงข่าวอาชญากรรมจากแหล่งข่าวไทย"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0",
            "Accept-Language": "th-TH,th;q=0.9",
        })

    @retry(max_tries=3, delay_seconds=3.0)
    def fetch_crime_news(self, limit: int = 10) -> list[dict]:
        """ดึงข่าวอาชญากรรม/ลึกลับจากทุกแหล่ง"""
        all_news = []

        for source in NEWS_SOURCES:
            try:
                news = self._fetch_rss(source, limit=limit)
                all_news.extend(news)
                logger.info(f"{source['name']}: ดึงได้ {len(news)} ข่าว")
                time.sleep(REQUEST_DELAY)
            except Exception as e:
                logger.warning(f"{source['name']} ล้มเหลว: {e}")

        # กรองเฉพาะข่าวที่มีคำสำคัญ
        filtered = [n for n in all_news if self._is_crime_related(n)]
        logger.info(f"ข่าวอาชญากรรม/ลึกลับ: {len(filtered)} ข่าว")
        return filtered[:limit]

    def _fetch_rss(self, source: dict, limit: int = 10) -> list[dict]:
        """ดึงข่าวจาก RSS feed"""
        resp = self.session.get(source["rss"], timeout=15)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.content, "xml")
        items = soup.find_all("item")[:limit * 2]

        news = []
        for item in items:
            title = clean_thai_text(item.find("title").get_text() if item.find("title") else "")
            link = item.find("link").get_text() if item.find("link") else ""
            description = clean_thai_text(item.find("description").get_text() if item.find("description") else "")
            pub_date = item.find("pubDate").get_text() if item.find("pubDate") else ""

            if title:
                news.append({
                    "source": source["name"],
                    "title": title,
                    "url": link,
                    "summary": description[:500],
                    "pub_date": pub_date,
                })

        return news

    @retry(max_tries=2, delay_seconds=3.0)
    def fetch_full_article(self, url: str) -> str:
        """ดึงเนื้อหาข่าวเต็มจาก URL"""
        if not url:
            return ""

        resp = self.session.get(url, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # ลอง selectors ต่างๆ
        content = ""
        for selector in [
            "div.article-content",
            "div.entry-content",
            "div.post-content",
            "article",
            "div.content",
        ]:
            div = soup.select_one(selector)
            if div:
                content = clean_thai_text(div.get_text())
                break

        if not content:
            # fallback: รวม paragraphs ยาวๆ
            paras = [p.get_text() for p in soup.find_all("p") if len(p.get_text()) > 50]
            content = clean_thai_text(" ".join(paras[:20]))

        return content[:3000]

    def _is_crime_related(self, news: dict) -> bool:
        """Whitelist เท่านั้น — ผ่านแค่ถ้า title มี keyword เหล่านี้จริงๆ"""
        title = news.get("title", "")

        whitelist = [
            # คดีอาชญากรรม (ยาวพอไม่ชนกับคำอื่น)
            "ฆ่า", "พบศพ", "เจอศพ", "ศพถูก", "ศพของ",
            "สูญหาย", "หายตัวไป", "ฆาตกรรม", "คดีฆ่า",
            "ถูกยิง", "ถูกแทง", "ถูกข่มขืน", "จมน้ำตาย",
            "ระเบิด", "วางเพลิง", "ลักพาตัว",
            # ลี้ลับ
            "ลึกลับ", "ปริศนา", "ไม่ทราบสาเหตุ",
            # การเมือง/ทุจริต
            "คอร์รัปชัน", "ทุจริต", "ฉ้อโกง", "ยักยอก", "ลอบสังหาร",
            # สงคราม
            "สงคราม", "โจมตี", "ยิงถล่ม", "รุกราน",
            # English
            "murder", "missing person", "body found", "killed",
            "mystery", "unsolved", "bomb", "war", "attack",
            "massacre", "stabbed", "shooting", "hostage",
        ]
        return any(kw in title for kw in whitelist)
