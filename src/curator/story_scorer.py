"""ใช้ Claude API ให้คะแนนเรื่องผีตาม 5 เกณฑ์"""
import json
import os
import re

import anthropic

from src.utils.helpers import retry
from src.utils.logger import get_logger
from src.writer.prompts import STORY_SCORER_PROMPT

logger = get_logger(__name__)

# ใช้ Haiku — ถูก เร็ว เหมาะกับงานให้คะแนนซ้ำๆ
CLAUDE_MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 512


class StoryScorer:
    """ให้คะแนนเรื่องผีด้วย Claude เพื่อคัดเลือก top 5"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=api_key)

    @retry(max_tries=3, delay_seconds=5.0)
    def score_story(self, story: dict) -> dict:
        """ให้คะแนนเรื่อง — คืนค่า dict คะแนน 5 ด้านและ reasoning"""
        title = story.get("original_title", "ไม่มีชื่อ")
        content = story.get("original_content", "")

        logger.info(f"ให้คะแนน: {title[:40]}...")

        # ตัดเนื้อหายาวเกินออก — Haiku มี context limit
        content_preview = content[:3000] if len(content) > 3000 else content
        story_text = f"ชื่อเรื่อง: {title}\n\nเนื้อหา: {content_preview}"

        raw = self._call_claude(story_text)
        scores = self._parse_response(raw)

        # บันทึกคะแนนลง story dict ด้วยเพื่อใช้ต่อ
        scores["story_id"] = story.get("id")
        logger.info(f"คะแนน {title[:30]}: {scores.get('total', 0)}/50")
        return scores

    def _call_claude(self, story_content: str) -> str:
        """เรียก Claude API"""
        prompt = STORY_SCORER_PROMPT.format(story_content=story_content)
        message = self.client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    def _parse_response(self, response_text: str) -> dict:
        """Parse JSON จาก Claude response — handle markdown code blocks ด้วย"""
        # ลบ markdown code block ถ้ามี (Claude บางครั้งครอบ json ด้วย ```)
        text = re.sub(r"```(?:json)?\s*", "", response_text).strip()
        text = text.replace("```", "").strip()

        try:
            scores = json.loads(text)
        except json.JSONDecodeError:
            # ถ้า parse ไม่ได้ หา JSON ใน text
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                scores = json.loads(match.group())
            else:
                logger.warning("Parse คะแนนไม่ได้ ใช้ค่า default")
                scores = {"hook": 5, "drama": 5, "twist": 5, "visual": 5, "length": 5}

        # คำนวณ total ใหม่เสมอ (ไม่เชื่อ Claude เพราะบางครั้งส่ง average แทน sum)
        scores["total"] = sum(scores.get(k, 0) for k in ["hook", "drama", "twist", "visual", "length"])

        return scores
