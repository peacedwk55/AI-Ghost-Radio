"""ทดสอบ script writer — Claude เขียนบทสนทนา"""
import pytest


SAMPLE_STORY = {
    "id": 1,
    "title": "ทดสอบเรื่องผีในหอพัก",
    "content": "คืนนั้นฉันนอนไม่หลับ ได้ยินเสียงเดินบนเพดาน...",
    "source": "test",
}


class TestScriptWriter:
    """ทดสอบ ScriptWriter"""

    def test_script_has_host_and_caller(self):
        """สคริปต์ต้องมีทั้ง HOST และ CALLER"""
        pytest.skip("ScriptWriter ยังไม่ได้ implement (Week 4)")

    def test_host_has_emotion_tag(self):
        """ทุก line ของ HOST ต้องมี emotion field"""
        pytest.skip("ScriptWriter ยังไม่ได้ implement (Week 4)")

    def test_host_interrupts_regularly(self):
        """HOST ต้องแทรกทุก 30-60 วินาที — ไม่มี CALLER พูดยาวเกินไป"""
        pytest.skip("ScriptWriter ยังไม่ได้ implement (Week 4)")


class TestScriptParser:
    """ทดสอบ ScriptParser"""

    def test_parse_valid_json(self):
        """parse JSON array ของสคริปต์ได้ถูกต้อง"""
        from src.writer.script_parser import ScriptParser

        sample = [
            {"speaker": "HOST", "emotion": "ตื่นเต้น", "text": "สวัสดีครับ"},
            {"speaker": "CALLER", "emotion": "เสียงสั่น", "text": "สวัสดีค่ะ"},
        ]
        parser = ScriptParser()
        # TODO: Week 4 — implement จริง แล้วลบ skip
        pytest.skip("ScriptParser ยังไม่ได้ implement (Week 4)")

    def test_estimate_duration(self):
        """ประมาณความยาวเสียงจากจำนวนตัวอักษร"""
        from src.utils.helpers import estimate_speech_duration

        # ~300 ตัวอักษร = ~1 นาที
        duration = estimate_speech_duration("ก" * 300)
        assert 50 < duration < 70, f"ความยาวที่คาด: ~60 วินาที แต่ได้ {duration}"
