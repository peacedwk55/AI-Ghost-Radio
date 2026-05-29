"""ทดสอบ collectors — ดึงเรื่องจากแหล่งต่างๆ"""
import pytest
from unittest.mock import patch, MagicMock


class TestPantipScraper:
    """ทดสอบ PantipScraper"""

    def test_fetch_returns_list(self):
        """fetch_today ต้องคืนค่าเป็น list"""
        # TODO: Week 3 — implement จริง
        pytest.skip("PantipScraper ยังไม่ได้ implement")

    def test_story_has_required_fields(self):
        """เรื่องที่ดึงมาต้องมี title, content, source_url"""
        pytest.skip("PantipScraper ยังไม่ได้ implement")


class TestRedditCollector:
    """ทดสอบ RedditCollector"""

    def test_fetch_returns_list(self):
        """fetch_top_24h ต้องคืนค่าเป็น list"""
        pytest.skip("RedditCollector ยังไม่ได้ implement")

    def test_translate_to_thai(self):
        """เรื่องจาก Reddit ต้องแปลเป็นไทยก่อนบันทึก"""
        pytest.skip("RedditCollector ยังไม่ได้ implement")


class TestFolkloreDB:
    """ทดสอบ FolkloreDB"""

    def test_random_pick_count(self, tmp_path):
        """random_pick(n) ต้องคืนค่าไม่เกิน n เรื่อง"""
        pytest.skip("FolkloreDB ยังไม่ได้ implement")
