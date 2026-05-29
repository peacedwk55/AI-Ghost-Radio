"""Parse และวิเคราะห์ JSON script ที่ Claude เขียน"""
from src.utils.helpers import estimate_speech_duration
from src.utils.logger import get_logger

logger = get_logger(__name__)

THAI_SPEECH_RATE_WPM = 150
PAUSE_BETWEEN_TURNS_SEC = 0.8
# นาน MAX วินาทีที่ CALLER พูดต่อเนื่องได้โดยไม่มี HOST แทรก
MAX_CALLER_CONSECUTIVE_SEC = 35.0


class ScriptParser:
    """ตรวจสอบ normalize และวิเคราะห์ script JSON"""

    def parse(self, script_json: list) -> list[dict]:
        """ตรวจสอบ fields ครบ + เพิ่ม index และ estimated_duration"""
        result = []
        for i, turn in enumerate(script_json):
            # ตรวจสอบ fields จำเป็น
            if not isinstance(turn, dict):
                logger.warning(f"Turn {i} ไม่ใช่ dict ข้ามไป")
                continue
            if not turn.get("text", "").strip():
                logger.warning(f"Turn {i} ไม่มีเนื้อหา ข้ามไป")
                continue

            normalized = {
                "index": i,
                "speaker": turn.get("speaker", "HOST").upper(),
                "emotion": turn.get("emotion", "ปกติ"),
                "text": turn["text"].strip(),
                "estimated_duration_sec": estimate_speech_duration(turn["text"]),
            }
            result.append(normalized)

        logger.info(f"parse สคริปต์: {len(result)} turns จาก {len(script_json)}")
        return result

    def estimate_duration(self, script: list) -> float:
        """ประมาณความยาวสคริปต์รวม pause (หน่วย: นาที)"""
        total_sec = sum(t.get("estimated_duration_sec", 0) for t in script)
        total_sec += len(script) * PAUSE_BETWEEN_TURNS_SEC
        return total_sec / 60

    def get_host_lines(self, script: list) -> list[dict]:
        """กรองเฉพาะ turns ของ HOST"""
        return [t for t in script if t.get("speaker") == "HOST"]

    def get_caller_lines(self, script: list) -> list[dict]:
        """กรองเฉพาะ turns ของ CALLER"""
        return [t for t in script if t.get("speaker") == "CALLER"]

    def check_pacing(self, script: list) -> list[str]:
        """ตรวจ pacing — CALLER ห้ามพูดยาวเกิน 35 วินาทีโดยไม่มี HOST แทรก"""
        warnings = []
        consecutive_sec = 0.0

        for turn in script:
            if turn.get("speaker") == "CALLER":
                consecutive_sec += turn.get("estimated_duration_sec", 0)
                if consecutive_sec > MAX_CALLER_CONSECUTIVE_SEC:
                    warnings.append(
                        f"Turn {turn['index']}: CALLER พูดต่อเนื่อง {consecutive_sec:.0f}s "
                        f"(เกิน {MAX_CALLER_CONSECUTIVE_SEC}s)"
                    )
            else:
                consecutive_sec = 0.0  # HOST แทรกแล้ว reset

        return warnings
