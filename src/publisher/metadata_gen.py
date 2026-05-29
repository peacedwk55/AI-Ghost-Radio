"""สร้าง title, description, tags สำหรับ YouTube ด้วย Claude"""
import json
import os
import re

import anthropic

from src.utils.logger import get_logger
from src.writer.prompts import METADATA_PROMPT

logger = get_logger(__name__)

CLAUDE_MODEL = "claude-haiku-4-5-20251001"


class MetadataGen:
    """ใช้ Claude สร้าง metadata YouTube ที่ดึงดูด + SEO"""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def generate(self, script: list, episode_number: int = 1) -> dict:
        """สร้าง metadata ครบชุดสำหรับ YouTube"""
        logger.info(f"สร้าง metadata EP.{episode_number}...")

        # แปลงสคริปต์เป็นข้อความธรรมดา ง่ายกว่าส่ง JSON
        lines = []
        for turn in script[:15]:
            speaker = turn.get("speaker", "")
            text = turn.get("text", "")
            lines.append(f"{speaker}: {text}")
        script_text = "\n".join(lines)

        prompt = METADATA_PROMPT.format(script=script_text[:2000])
        # เพิ่ม episode number ใน prompt
        prompt += f"\n\nหมายเหตุ: นี่คือ EP.{episode_number} ของรายการ"

        message = self.client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=1000,
            system="ตอบเป็น JSON เท่านั้น ห้ามมีข้อความอื่น",
            messages=[{"role": "user", "content": prompt}],
        )

        raw = re.sub(r"```(?:json)?\s*", "", message.content[0].text).strip().replace("```", "")
        try:
            metadata = json.loads(raw)
        except json.JSONDecodeError:
            # fallback
            metadata = {}

        # เพิ่ม EP number ใน title ถ้ายังไม่มี
        title = metadata.get("title", f"Ghost Hotline EP.{episode_number}")
        if f"EP.{episode_number}" not in title:
            title = f"EP.{episode_number} | {title}"
        metadata["title"] = title[:100]  # YouTube title limit 100 chars

        # tags พื้นฐานที่ต้องมีเสมอ
        base_tags = ["เรื่องผี", "เรื่องเล่าผี", "ผีไทย", "เรื่องน่ากลัว",
                     "ghost story", "thai horror", "Ghost Hotline"]
        existing_tags = metadata.get("tags", [])
        metadata["tags"] = list(dict.fromkeys(base_tags + existing_tags))[:15]

        logger.info(f"Title: {metadata['title']}")
        return metadata
