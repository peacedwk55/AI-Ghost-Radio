"""สร้างวิดีโอ + ภาพ AI + ข้อความ overlay"""
import sys, io, os, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv; load_dotenv()

import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import AudioFileClip, ImageClip, VideoClip, CompositeVideoClip
from src.utils.logger import get_logger
logger = get_logger("make_video")

# ============================================================
# Config
# ============================================================
AUDIO_PATH = Path("output/audio/kaengkrachan_full.mp3")
OUTPUT_PATH = Path("output/videos/long/kaengkrachan_ep1.mp4")
RESOLUTION = (1920, 1080)
FPS = 30

# ข้อความ hook (Option B)
TITLE_LINE1 = "แก่งกระจาน"
TITLE_LINE2 = "ป่าที่เรียกเก็บหนี้เลือด"
SUBTITLE = "Ghost Hotline | ป่าลึกลับในไทย EP.1"

# Image prompt สำหรับ Pollinations
IMAGE_PROMPT = "dark misty thai jungle at night, dense fog between trees, eerie atmosphere, cinematic horror, no people, deep shadows, ominous, 4k"

FONT_PATH = r"C:\Windows\Fonts\tahoma.ttf"
FONT_PATH_BOLD = r"C:\Windows\Fonts\tahomabd.ttf"


def generate_background() -> Path:
    """Generate ภาพ background จาก Pollinations.ai"""
    cache_path = Path("assets/images/stock/kaengkrachan_bg.jpg")
    if cache_path.exists():
        logger.info("ใช้ภาพ cache")
        return cache_path

    logger.info("Generate ภาพ background...")
    full_prompt = IMAGE_PROMPT + ", dark horror atmosphere, cinematic lighting, mysterious"
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(full_prompt)}?width=1920&height=1080&model=flux&seed=42&nologo=true"

    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(resp.content)
    logger.info(f"ภาพ: {cache_path}")
    return cache_path


def add_text_overlay(img_array: np.ndarray, duration: float) -> "VideoClip":
    """เพิ่มข้อความ hook overlay ลงบนภาพ"""

    h, w = img_array.shape[:2]
    img = Image.fromarray(img_array)
    draw = ImageDraw.Draw(img)

    # gradient overlay สีดำที่ด้านล่าง ให้ข้อความอ่านง่าย
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for i in range(h // 2):
        alpha = int(180 * (i / (h // 2)))
        overlay_draw.line([(0, h // 2 + i), (w, h // 2 + i)], fill=(0, 0, 0, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    # ===== ชื่อเรื่องหลัก =====
    try:
        font_title = ImageFont.truetype(FONT_PATH_BOLD, 110)
        font_sub_title = ImageFont.truetype(FONT_PATH_BOLD, 65)
        font_channel = ImageFont.truetype(FONT_PATH, 40)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub_title = font_title
        font_channel = font_title

    def draw_text_centered(draw, text, font, y, color=(255, 255, 255), shadow=True):
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        x = (w - text_w) // 2
        if shadow:
            # shadow
            draw.text((x + 4, y + 4), text, font=font, fill=(0, 0, 0, 180))
        draw.text((x, y), text, font=font, fill=color)

    # วาดตัวอักษร
    draw_text_centered(draw, TITLE_LINE1, font_title, h // 2 + 60)
    draw_text_centered(draw, TITLE_LINE2, font_sub_title, h // 2 + 185, color=(220, 180, 100))

    # ชื่อช่อง (มุมขวาล่าง)
    bbox = draw.textbbox((0, 0), SUBTITLE, font=font_channel)
    sub_w = bbox[2] - bbox[0]
    draw.text((w - sub_w - 40, h - 60), SUBTITLE, font=font_channel, fill=(180, 180, 180))

    return np.array(img)


if __name__ == "__main__":
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # 1. โหลด audio
    logger.info("โหลด audio...")
    audio = AudioFileClip(str(AUDIO_PATH))
    duration = audio.duration
    logger.info(f"ความยาว: {duration:.1f}s ({duration/60:.1f} นาที)")

    # 2. Generate ภาพ
    bg_path = generate_background()
    bg_img = np.array(Image.open(bg_path).convert("RGB").resize(RESOLUTION))

    # 3. เพิ่มข้อความ overlay
    logger.info("เพิ่มข้อความ overlay...")
    bg_with_text = add_text_overlay(bg_img, duration)

    # 4. Ken Burns effect + ข้อความ
    def make_frame(t):
        progress = t / duration
        scale = 1.0 + 0.06 * progress  # zoom in ช้าๆ
        new_w = int(RESOLUTION[0] * scale)
        new_h = int(RESOLUTION[1] * scale)
        img = Image.fromarray(bg_with_text)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        left = (new_w - RESOLUTION[0]) // 2
        top = (new_h - RESOLUTION[1]) // 2
        img = img.crop((left, top, left + RESOLUTION[0], top + RESOLUTION[1]))
        return np.array(img)

    # 5. ประกอบวิดีโอ
    logger.info("ประกอบวิดีโอ...")
    video = VideoClip(make_frame, duration=duration).with_fps(FPS)
    video = video.with_audio(audio)

    logger.info(f"Export → {OUTPUT_PATH}...")
    video.write_videofile(
        str(OUTPUT_PATH),
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        logger=None,
    )

    size_mb = OUTPUT_PATH.stat().st_size / 1_000_000
    logger.info(f"เสร็จ! {OUTPUT_PATH} ({size_mb:.1f} MB)")
    print(f"\nวิดีโอพร้อมแล้ว: {OUTPUT_PATH}")
    print(f"ขนาด: {size_mb:.1f} MB | ความยาว: {duration/60:.1f} นาที")
