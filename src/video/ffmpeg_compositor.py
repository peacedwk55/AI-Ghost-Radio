"""ประกอบวิดีโอจาก audio + ภาพ + subtitle ด้วย moviepy"""
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)

# ความละเอียดวิดีโอ
RESOLUTION_16_9 = (1920, 1080)
RESOLUTION_9_16 = (1080, 1920)
FPS = 30
# เวลาแต่ละภาพแสดง (วินาที) — ถ้ามีภาพน้อยกว่าความยาว audio จะ loop
IMAGE_DURATION_SEC = 8.0


class FFmpegCompositor:
    """ประกอบ audio + ภาพ + subtitle เป็น video ไฟล์"""

    def compose(
        self,
        audio_path: str | Path,
        image_paths: list[Path],
        subtitle_path: str | Path | None,
        output_path: str | Path,
        aspect: str = "16:9",
    ) -> Path:
        """สร้าง video จาก audio + ภาพ"""
        from moviepy import (
            AudioFileClip,
            ImageClip,
            concatenate_videoclips,
        )

        audio_path = Path(audio_path)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        resolution = RESOLUTION_16_9 if aspect == "16:9" else RESOLUTION_9_16
        logger.info(f"ประกอบวิดีโอ {aspect} จาก {len(image_paths)} ภาพ...")

        # โหลด audio
        audio = AudioFileClip(str(audio_path))
        total_duration = audio.duration

        if not image_paths:
            logger.warning("ไม่มีภาพ — ใช้พื้นหลังดำแทน")
            image_paths = []

        # สร้าง image clips
        clips = []
        if image_paths:
            # กระจายภาพให้ครบความยาว audio
            images_needed = max(1, int(total_duration / IMAGE_DURATION_SEC) + 1)
            looped_images = (image_paths * (images_needed // len(image_paths) + 1))[:images_needed]

            for idx, img_path in enumerate(looped_images):
                clip = (
                    ImageClip(str(img_path), duration=IMAGE_DURATION_SEC)
                    .resized(resolution)
                )
                # Ken Burns effect — สลับ zoom in / zoom out ทีละภาพ
                clip = self._ken_burns(clip, zoom_in=(idx % 2 == 0))
                clips.append(clip)
        else:
            # พื้นหลังดำถ้าไม่มีภาพ
            from moviepy import ColorClip
            clips = [ColorClip(resolution, color=(0, 0, 0), duration=total_duration)]

        # ต่อภาพ
        video = concatenate_videoclips(clips).with_duration(total_duration)
        video = video.with_audio(audio)

        # export
        logger.info(f"Export video → {output_path.name}...")
        video.write_videofile(
            str(output_path),
            fps=FPS,
            codec="libx264",
            audio_codec="aac",
            logger=None,  # ปิด moviepy progress bar ใน log
        )

        audio.close()
        video.close()
        logger.info(f"วิดีโอเสร็จ: {output_path}")
        return output_path

    def add_subtitles(self, video_path: Path, subtitle_path: Path, output_path: Path) -> Path:
        """เพิ่ม subtitle ลงวิดีโอด้วย FFmpeg โดยตรง"""
        import subprocess

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # ใช้ FFmpeg subtitles filter — รองรับ UTF-8 ภาษาไทย
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-vf", f"subtitles={str(subtitle_path)}:force_style='FontName=Sarabun,FontSize=28,PrimaryColour=&Hffffff,OutlineColour=&H000000,BorderStyle=3'",
            "-c:a", "copy",
            str(output_path),
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logger.error(f"FFmpeg subtitle error: {result.stderr[-500:]}")
            raise RuntimeError("เพิ่ม subtitle ไม่สำเร็จ")

        logger.info(f"เพิ่ม subtitle เสร็จ: {output_path}")
        return output_path

    def _ken_burns(self, clip, zoom_in: bool = True):
        """Ken Burns effect — zoom in หรือ zoom out ช้าๆ ตลอดความยาวภาพ"""
        from moviepy import VideoClip
        import numpy as np

        w, h = clip.size
        duration = clip.duration
        # zoom ระหว่าง 1.0 → 1.08 (zoom in) หรือ 1.08 → 1.0 (zoom out)
        scale_start, scale_end = (1.0, 1.08) if zoom_in else (1.08, 1.0)

        def make_frame(t):
            # interpolate scale ตาม time
            progress = t / duration
            scale = scale_start + (scale_end - scale_start) * progress

            # ดึง frame จาก clip เดิม
            frame = clip.get_frame(t)

            # zoom: resize แล้ว crop กลาง
            new_w = int(w * scale)
            new_h = int(h * scale)
            from PIL import Image
            img = Image.fromarray(frame)
            img = img.resize((new_w, new_h), Image.LANCZOS)
            # crop กลาง
            left = (new_w - w) // 2
            top = (new_h - h) // 2
            img = img.crop((left, top, left + w, top + h))
            return np.array(img)

        return VideoClip(make_frame, duration=duration).with_fps(FPS)
