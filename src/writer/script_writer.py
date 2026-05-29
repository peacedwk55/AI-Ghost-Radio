"""เขียนสคริปต์บทสนทนา HOST/CALLER ด้วย Claude API"""
import json
import os
import re

import anthropic

from src.utils.helpers import retry
from src.utils.logger import get_logger
from src.writer.prompts import SCRIPT_WRITER_PROMPT

logger = get_logger(__name__)

# ใช้ Sonnet — สร้างสรรค์ เหมาะกับงานเขียนสคริปต์
CLAUDE_MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 8192


class ScriptWriter:
    """เขียนสคริปต์บทสนทนาในสไตล์ Ghost Radio ด้วย Claude"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=api_key)

    @retry(max_tries=2, delay_seconds=10.0)
    def write_script(self, story: dict, duration_minutes: int = 12) -> list[dict]:
        """เขียนสคริปต์จากเรื่องที่ได้รับ — คืนค่า list ของ dialogue turns"""
        title = story.get("original_title", "ไม่มีชื่อ")
        content = story.get("original_content", "")

        logger.info(f"เขียนสคริปต์: {title[:40]}... (เป้าหมาย {duration_minutes} นาที)")

        story_text = f"ชื่อเรื่อง: {title}\n\nเนื้อหาต้นฉบับ:\n{content}"
        raw = self._call_claude(story_text, duration_minutes)
        script = self._parse_response(raw)

        logger.info(f"สคริปต์เสร็จ: {len(script)} turns")
        return script

    def _call_claude(self, story_content: str, duration_minutes: int) -> str:
        """เรียก Claude API ด้วย system prompt บังคับ JSON output"""
        story_with_duration = (
            f"{story_content}\n\n"
            f"ความยาวเป้าหมาย: {duration_minutes} นาที = ประมาณ {duration_minutes * 150} คำ"
        )
        prompt = SCRIPT_WRITER_PROMPT.format(story=story_with_duration)

        # system prompt บังคับให้ตอบเป็น JSON เท่านั้น
        message = self.client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=MAX_TOKENS,
            system="คุณตอบเป็น JSON array เท่านั้น ห้ามมีข้อความนำหน้าหรือตามหลัง ห้ามใช้ markdown code block",
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    def _parse_response(self, response_text: str) -> list[dict]:
        """Parse JSON array จาก Claude response — รับมือ markdown block และ truncated JSON"""
        # ลบ markdown code block (```json ... ``` หรือ ``` ... ```)
        text = re.sub(r"```(?:json)?\s*", "", response_text).strip()
        text = text.replace("```", "").strip()

        # ลอง parse ตรงๆ ก่อน
        try:
            script = json.loads(text)
            if isinstance(script, list):
                return script
        except json.JSONDecodeError:
            pass

        # หา JSON array ใน text (กรณีมีข้อความหน้าหลัง)
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        # กรณี JSON ถูกตัดกลาง — หา objects ที่สมบูรณ์แล้ว assemble
        logger.warning("JSON ไม่สมบูรณ์ พยายาม repair...")
        items = re.findall(r'\{[^{}]*"speaker"[^{}]*"emotion"[^{}]*"text"[^{}]*\}', text, re.DOTALL)
        if items:
            try:
                result = [json.loads(item) for item in items]
                logger.warning(f"Repair สำเร็จ: ได้ {len(result)} turns จาก JSON ที่ถูกตัด")
                return result
            except json.JSONDecodeError:
                pass

        logger.error(f"Parse สคริปต์ไม่ได้ — response เริ่มต้น: {text[:100]}")
        return []
