"""ดึงกระทู้เรื่องผีจาก Pantip ผ่าน search"""
import json
import time

import requests
from bs4 import BeautifulSoup

from src.utils.helpers import clean_thai_text, retry
from src.utils.logger import get_logger

logger = get_logger(__name__)

# คำค้นหาที่ใช้ดึงกระทู้เรื่องผี
SEARCH_KEYWORDS = [
    "เรื่องผี",
    "เรื่องเล่าวิญญาณ",
    "ผีหลอก",
    "ประสบการณ์ผี",
]
# รอระหว่าง request ไม่ให้โดน rate limit
REQUEST_DELAY = 2.0
DEFAULT_FETCH_LIMIT = 20


class PantipScraper:
    """ดึงกระทู้เรื่องผีจาก Pantip ผ่าน search"""

    def __init__(self, fetch_limit: int = DEFAULT_FETCH_LIMIT):
        self.fetch_limit = fetch_limit
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "th-TH,th;q=0.9,en;q=0.8",
            "Referer": "https://pantip.com/",
        })

    @retry(max_tries=3, delay_seconds=5.0)
    def fetch_today(self) -> list[dict]:
        """ดึงกระทู้เรื่องผีจาก Pantip search"""
        logger.info(f"กำลังดึงกระทู้จาก Pantip (limit={self.fetch_limit})...")

        # รวม topic URLs จากหลาย keyword
        all_urls = []
        for keyword in SEARCH_KEYWORDS:
            urls = self._search_topics(keyword)
            all_urls.extend(urls)
            if len(all_urls) >= self.fetch_limit * 2:
                break

        # deduplicate รักษาลำดับ
        seen = set()
        unique_urls = []
        for url in all_urls:
            if url not in seen:
                seen.add(url)
                unique_urls.append(url)

        logger.info(f"พบ {len(unique_urls)} กระทู้ไม่ซ้ำ กำลังดึงเนื้อหา...")

        stories = []
        for url in unique_urls[:self.fetch_limit]:
            try:
                story = self._fetch_topic(url)
                if story and len(story.get("original_content", "")) > 200:
                    stories.append(story)
                    logger.debug(f"ดึงสำเร็จ: {story['original_title'][:40]}...")
                time.sleep(REQUEST_DELAY)
            except Exception as e:
                logger.warning(f"ดึงกระทู้ {url} ไม่ได้: {e}")

        logger.info(f"ดึงกระทู้จาก Pantip ได้ {len(stories)} เรื่อง")
        return stories

    def _search_topics(self, keyword: str) -> list[str]:
        """ค้นหากระทู้ใน Pantip แล้วคืนรายการ URLs"""
        import urllib.parse
        search_url = (
            f"https://pantip.com/search"
            f"?q={urllib.parse.quote(keyword)}&type=topic"
        )

        try:
            resp = self.session.get(search_url, timeout=15)
            resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "lxml")
            urls = []

            for a in soup.find_all("a", href=True):
                href = a["href"]
                # เอาเฉพาะ topic links ที่ไม่มี /comment
                if "/topic/" in href and "/comment" not in href:
                    # ตรวจสอบว่าเป็น URL เต็ม
                    if href.startswith("http"):
                        urls.append(href)
                    else:
                        urls.append(f"https://pantip.com{href}")

            # deduplicate
            return list(dict.fromkeys(urls))

        except Exception as e:
            logger.warning(f"search '{keyword}' ไม่ได้: {e}")
            return []

    @retry(max_tries=2, delay_seconds=3.0)
    def _fetch_topic(self, url: str) -> dict | None:
        """ดึงเนื้อหากระทู้แต่ละอัน"""
        resp = self.session.get(url, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # ลอง parse จาก __NEXT_DATA__ ก่อน (เชื่อถือได้กว่า HTML parsing)
        story = self._parse_from_nextdata(soup, url)
        if story:
            return story

        # fallback: parse จาก HTML โดยตรง
        return self._parse_from_html(soup, url)

    def _parse_from_nextdata(self, soup: BeautifulSoup, url: str) -> dict | None:
        """ดึงเนื้อหาจาก __NEXT_DATA__ JSON (Next.js)"""
        try:
            next_data_tag = soup.find("script", id="__NEXT_DATA__")
            if not next_data_tag:
                return None

            data = json.loads(next_data_tag.string)
            # หา topic object ใน nested JSON
            topic = self._find_topic_object(data)
            if not topic:
                return None

            title = topic.get("title") or topic.get("subject") or ""
            content = topic.get("bodyText") or topic.get("body") or topic.get("content") or ""

            # ถ้าไม่มีเนื้อหาพอก็ใช้ HTML แทน
            if not title or len(content) < 100:
                return None

            title = clean_thai_text(title)
            content = clean_thai_text(content)

            tags = topic.get("tags") or []
            if isinstance(tags, list):
                tags = [t.get("name", t) if isinstance(t, dict) else str(t) for t in tags]
            tags = list(set(tags + ["เรื่องผี", "pantip"]))

            return {
                "source": "pantip",
                "source_url": url,
                "original_title": title,
                "original_content": content,
                "tags": tags,
            }
        except Exception:
            return None

    def _find_topic_object(self, obj, depth: int = 0) -> dict | None:
        """ค้นหา topic object ใน nested JSON"""
        if depth > 10:
            return None
        if isinstance(obj, dict):
            # topic มักมี key เหล่านี้พร้อมกัน
            if ("title" in obj or "subject" in obj) and ("bodyText" in obj or "body" in obj):
                return obj
            for v in obj.values():
                result = self._find_topic_object(v, depth + 1)
                if result:
                    return result
        elif isinstance(obj, list):
            for item in obj:
                result = self._find_topic_object(item, depth + 1)
                if result:
                    return result
        return None

    def _parse_from_html(self, soup: BeautifulSoup, url: str) -> dict | None:
        """fallback: parse จาก HTML elements โดยตรง"""
        # หา title
        title = ""
        for selector in [
            ("h1", {}),
            ("h2", {"class": lambda c: c and "title" in c.lower()}),
        ]:
            tag = soup.find(selector[0], **selector[1])
            if tag:
                title = clean_thai_text(tag.get_text())
                break

        # หา content
        content = ""
        content_div = soup.find("div", class_=lambda c: c and any(
            k in c.lower() for k in ["main-post", "post-content", "display-post", "topic-content"]
        ))
        if content_div:
            content = clean_thai_text(content_div.get_text())
        else:
            # fallback: รวม paragraphs ยาวๆ
            paras = [p.get_text() for p in soup.find_all("p") if len(p.get_text()) > 50]
            content = clean_thai_text(" ".join(paras[:20]))

        if not title or len(content) < 200:
            return None

        return {
            "source": "pantip",
            "source_url": url,
            "original_title": title,
            "original_content": content,
            "tags": ["เรื่องผี", "pantip"],
        }
