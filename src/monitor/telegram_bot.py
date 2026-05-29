"""Telegram bot สำหรับ approval workflow และแจ้งเตือน"""
import os
from pathlib import Path

import requests

from src.utils.logger import get_logger

logger = get_logger(__name__)

TELEGRAM_API = "https://api.telegram.org/bot{token}/{method}"


class TelegramBot:
    """ส่งแจ้งเตือนและรับ approve/reject ผ่าน Telegram"""

    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID", "")

        if not self.token or not self.chat_id:
            logger.warning("ยังไม่ได้ตั้งค่า TELEGRAM_BOT_TOKEN หรือ TELEGRAM_CHAT_ID")

    def _api(self, method: str, **kwargs) -> dict:
        """เรียก Telegram Bot API"""
        url = TELEGRAM_API.format(token=self.token, method=method)
        resp = requests.post(url, timeout=30, **kwargs)
        resp.raise_for_status()
        return resp.json()

    def send_message(self, text: str) -> None:
        """ส่งข้อความธรรมดา"""
        self._api("sendMessage", json={
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "HTML",
        })
        logger.info(f"Telegram: {text[:50]}...")

    def send_video_for_approval(
        self,
        video_path: Path,
        title: str,
        youtube_url: str,
        video_id: str,
    ) -> None:
        """ส่งวิดีโอให้ approve — พร้อม inline buttons"""
        caption = (
            f"🎙️ <b>คลิปใหม่พร้อม approve!</b>\n\n"
            f"📌 {title}\n"
            f"🔗 {youtube_url}\n\n"
            f"ฟังแล้วตอบ:\n"
            f"✅ /approve_{video_id}\n"
            f"❌ /reject_{video_id}"
        )

        if video_path.exists() and video_path.stat().st_size < 50 * 1024 * 1024:
            # ส่งไฟล์วิดีโอถ้าขนาดไม่เกิน 50MB
            with open(video_path, "rb") as f:
                self._api("sendVideo", data={
                    "chat_id": self.chat_id,
                    "caption": caption,
                    "parse_mode": "HTML",
                }, files={"video": f})
        else:
            # ถ้าไฟล์ใหญ่เกินไป ส่งแค่ข้อความ
            self.send_message(caption)

        logger.info(f"ส่ง approval request: {title}")

    def send_audio_for_approval(
        self,
        audio_path: Path,
        title: str,
        video_id: str,
        youtube_url: str = "",
    ) -> None:
        """ส่งไฟล์เสียงหรือ link ให้ฟังก่อน approve"""
        caption = (
            f"🎙️ <b>ฟังก่อน approve!</b>\n\n"
            f"📌 {title}\n\n"
            f"🔗 ดูบน YouTube (private): {youtube_url}\n\n"
            f"ตอบหลังฟัง:\n"
            f"✅ /approve_{video_id}\n"
            f"❌ /reject_{video_id}"
        )

        audio_path = Path(audio_path)
        max_size = 45 * 1024 * 1024  # 45MB (เผื่อ buffer)

        if audio_path.exists() and audio_path.stat().st_size < max_size:
            # ไฟล์เล็กพอ ส่งได้เลย
            with open(audio_path, "rb") as f:
                self._api("sendAudio", data={
                    "chat_id": self.chat_id,
                    "caption": caption,
                    "parse_mode": "HTML",
                }, files={"audio": f})
        else:
            # ไฟล์ใหญ่เกิน 45MB — ส่งแค่ข้อความ + link YouTube
            size_mb = audio_path.stat().st_size / 1_000_000 if audio_path.exists() else 0
            caption += f"\n\n⚠️ ไฟล์เสียง {size_mb:.0f}MB (ใหญ่เกิน) — ฟังผ่าน YouTube link ด้านบน"
            self.send_message(caption)

        logger.info(f"ส่ง approval request: {title}")

    def wait_for_approval(self, video_id: str, timeout_minutes: int = 60) -> bool:
        """รอ /approve_xxx หรือ /reject_xxx จาก user — คืน True ถ้า approve"""
        import time
        logger.info(f"รอ approval สำหรับ {video_id}...")

        deadline = time.time() + timeout_minutes * 60
        last_update_id = 0

        while time.time() < deadline:
            try:
                result = self._api("getUpdates", json={
                    "offset": last_update_id + 1,
                    "timeout": 30,
                    "allowed_updates": ["message"],
                })

                for update in result.get("result", []):
                    last_update_id = update["update_id"]
                    text = update.get("message", {}).get("text", "")

                    if f"/approve_{video_id}" in text:
                        self.send_message(f"✅ Approved! กำลัง publish...")
                        return True
                    elif f"/reject_{video_id}" in text:
                        self.send_message(f"❌ Rejected — ยกเลิกคลิปนี้แล้ว")
                        return False

            except Exception as e:
                logger.warning(f"getUpdates error: {e}")
                time.sleep(5)

        self.send_message(f"⏰ Timeout — ยังไม่ได้ approve {video_id}")
        return False

    def notify_published(self, title: str, youtube_url: str) -> None:
        """แจ้งเมื่ออัปโหลด public แล้ว"""
        self.send_message(
            f"🚀 <b>คลิปขึ้น Public แล้ว!</b>\n\n"
            f"📌 {title}\n"
            f"🔗 {youtube_url}"
        )

    def send_daily_report(self, stats: list) -> None:
        """ส่งรายงานสถิติประจำวัน"""
        if not stats:
            return
        lines = ["📊 <b>รายงานประจำวัน</b>\n"]
        for s in stats[:5]:
            lines.append(f"▶️ {s.get('title', '')[:30]}: {s.get('views', 0):,} views")
        self.send_message("\n".join(lines))
