"""Generate ภาพ AI สำหรับวิดีโอด้วย Pollinations.ai (ฟรี ไม่ต้อง API key)"""
import json
import os
import re
import time
import urllib.parse
from pathlib import Path

import anthropic
import requests

from src.utils.logger import get_logger

logger = get_logger(__name__)

# Pollinations.ai — ฟรี ไม่ต้องสมัคร
POLLINATIONS_URL = "https://image.pollinations.ai/prompt/{prompt}"
CACHE_DIR = Path("assets/images/stock")
# รอหลัง generate แต่ละภาพ (วินาที) — Pollinations ต้องใช้เวลา render
GENERATION_DELAY = 3.0


class ImageFetcher:
    """Generate ภาพ AI ตรงกับเรื่องผีที่กำลังเล่าด้วย Pollinations.ai"""

    def __init__(self):
        self.claude = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def fetch_for_script(self, script: list, count: int = 1) -> list[Path]:
        """Generate ภาพ AI ที่ตรงกับเรื่อง — คืน list ของ image paths"""
        # ใช้ Claude สร้าง prompt ภาพที่ตรงกับเรื่อง
        prompts = self._generate_image_prompts(script, count)

        images = []
        for i, prompt in enumerate(prompts):
            path = self._generate_image(prompt, index=i)
            if path:
                images.append(path)
            if i < len(prompts) - 1:
                time.sleep(GENERATION_DELAY)

        logger.info(f"Generate ภาพได้ {len(images)} ภาพ")
        return images

    def _generate_image_prompts(self, script: list, count: int) -> list[str]:
        """ใช้ Claude สร้าง prompt สำหรับ generate ภาพหลอนๆ"""
        all_text = " ".join(t.get("text", "") for t in script[:15])

        try:
            message = self.claude.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=300,
                system="ตอบเป็น JSON array เท่านั้น ห้ามมีข้อความอื่น",
                messages=[{
                    "role": "user",
                    "content": (
                        f"จากเรื่องผีนี้: {all_text[:600]}\n\n"
                        f"สร้าง {count} prompt ภาษาอังกฤษ สำหรับ generate ภาพ AI "
                        "ที่ตรงกับเรื่องผีนี้ แต่ละ prompt ต้องสั้นมาก ไม่เกิน 80 ตัวอักษร "
                        "เน้นสถานที่ + บรรยากาศ เช่น: 'dark abandoned thai house night fog horror'\n"
                        f'ตอบเป็น JSON array {count} รายการ: ["prompt1", "prompt2"]'
                    ),
                }],
            )
            raw = re.sub(r"```(?:json)?\s*", "", message.content[0].text).strip().replace("```", "")
            prompts = json.loads(raw)
            if isinstance(prompts, list) and len(prompts) > 0:
                logger.info(f"Image prompts: {prompts}")
                return prompts[:count]
        except Exception as e:
            logger.warning(f"Claude prompt generation ล้มเหลว: {e}")

        # fallback prompt
        return ["dark abandoned haunted house thailand night, eerie atmosphere, horror cinematic, 4k"] * count

    def _generate_image(self, prompt: str, index: int = 0) -> Path | None:
        """Generate ภาพจาก Pollinations.ai แล้ว cache ไว้"""
        # ชื่อไฟล์จาก prompt (ย่อให้สั้น)
        safe_name = re.sub(r"[^a-zA-Z0-9]", "_", prompt[:30]).strip("_")
        filename = f"ai_{safe_name}_{index}.jpg"
        cache_path = CACHE_DIR / filename

        if cache_path.exists():
            logger.debug(f"ใช้ cache: {filename}")
            return cache_path

        # เพิ่ม style สำหรับบรรยากาศผี
        full_prompt = (
            f"{prompt}, dark horror atmosphere, cinematic lighting, "
            "no people, mysterious, haunting"
        )

        # Pollinations URL parameters
        params = {
            "width": 1920,
            "height": 1080,
            "model": "flux",
            "seed": index * 42,  # seed ต่างกันทุกภาพ
            "nologo": "true",
            "enhance": "true",
        }
        url = POLLINATIONS_URL.format(prompt=urllib.parse.quote(full_prompt))
        url += "?" + "&".join(f"{k}={v}" for k, v in params.items())

        logger.info(f"Generate ภาพ AI: {prompt[:50]}...")
        try:
            resp = requests.get(url, timeout=60)  # Pollinations ใช้เวลา render
            resp.raise_for_status()

            if resp.headers.get("content-type", "").startswith("image"):
                cache_path.write_bytes(resp.content)
                logger.info(f"Generate สำเร็จ: {filename} ({len(resp.content):,} bytes)")
                return cache_path
            else:
                logger.warning("Pollinations ไม่ได้ส่งรูปภาพกลับมา")
                return None
        except Exception as e:
            logger.warning(f"Generate ภาพล้มเหลว: {e}")
            return None
