"""Generate เรื่องผีต้นฉบับด้วย Claude จาก topic list"""
import json
import os
import re
import random

import anthropic

from src.utils.logger import get_logger

logger = get_logger(__name__)

# Topic pool — เพิ่มได้เรื่อยๆ
STORY_TOPICS = [
    # เล่นของ
    {"topic": "เล่นถ้วยแก้ว", "hook": "ถามว่าในห้องมีผีไหม มันสะกดชื่อคนที่อยู่ตรงนั้น"},
    {"topic": "กระดานอิจฉา", "hook": "เล่นคนเดียวดึกๆ แล้วมีอะไรตอบกลับมา"},
    {"topic": "ตุ๊กตาลูกเทพ", "hook": "ซื้อมาจากตลาดนัด แล้วมันย้ายที่เองได้"},
    {"topic": "สักยันต์ผิดพลาด", "hook": "ยันต์ที่สักมีอักขระผิด แล้วมีอะไรตามมา"},
    {"topic": "เครื่องรางของขลัง", "hook": "ซื้อมาจากพม่า แล้วบ้านเริ่มเกิดเรื่องแปลก"},

    # ผีเมือง / Urban Legend
    {"topic": "ลิฟต์คอนโดชั้น 13", "hook": "กดขึ้นชั้น 13 ทั้งที่ปุ่มไม่มี"},
    {"topic": "ผีห้องเช่า", "hook": "เจ้าของบอกว่าห้องนี้ไม่เคยว่างนานกว่า 1 เดือน"},
    {"topic": "กะเทยป้ายรถเมล์", "hook": "โทรมาบอกว่าพลาดรถ ทั้งที่เสียชีวิตไปแล้ว 3 วัน"},
    {"topic": "แท็กซี่กลางดึก", "hook": "ผู้โดยสารบอกที่อยู่ แต่ที่อยู่นั้นถูกรื้อไป 10 ปีแล้ว"},
    {"topic": "โรงแรมห้องต้องห้าม", "hook": "พนักงานบอกว่าห้อง 404 ไม่มีอยู่จริง แต่มีคนเคยอยู่"},

    # เทคโนโลยี / สมัยใหม่
    {"topic": "ไลน์จากคนตาย", "hook": "เพื่อนส่งข้อความมาหลังงานศพ 3 วัน"},
    {"topic": "รูปถ่ายมีเงา", "hook": "รูปงานวันเกิด มีคนแปลกหน้ายืนอยู่หลังทุกคน"},
    {"topic": "กล้องวงจรปิด", "hook": "ดูย้อนหลัง เห็นตัวเองเดินในห้อง ทั้งที่คืนนั้นไม่อยู่บ้าน"},
    {"topic": "เกมผีออนไลน์", "hook": "NPC ในเกมรู้ชื่อจริงและที่อยู่บ้าน"},
    {"topic": "Google Maps", "hook": "ค้นหาบ้านตัวเอง เห็นคนยืนหน้าบ้านที่ไม่รู้จัก"},

    # ที่ทำงาน / สถานที่
    {"topic": "ออฟฟิศกะดึก", "hook": "นั่งทำงานคนเดียว ได้ยินเสียงพิมพ์คีย์บอร์ดจากโต๊ะว่าง"},
    {"topic": "โรงพยาบาลกะดึก", "hook": "พยาบาลเดินตรวจคนไข้ แล้วเจอคนที่ไม่ได้อยู่ในทะเบียน"},
    {"topic": "โรงเรียนเก่า", "hook": "นักเรียนคนหนึ่งไม่เคยขาดเรียน แต่ไม่มีใครจำหน้าได้"},
    {"topic": "ร้านสะดวกซื้อตีสาม", "hook": "ลูกค้าคนหนึ่งมาซื้อของทุกคืน แต่กล้องไม่เคยจับภาพได้"},
    {"topic": "คนงานก่อสร้าง", "hook": "มีคนงานที่ไม่มีในทะเบียน แต่ทำงานดีที่สุด"},

    # ครอบครัว / ส่วนตัว
    {"topic": "ผีญาติมาบอกลา", "hook": "ฝันเห็นปู่มาบอกว่ามาเยี่ยม ตื่นมารู้ว่าปู่เพิ่งเสีย"},
    {"topic": "เด็กเห็นผี", "hook": "ลูกอายุ 3 ขวบคุยกับมุมห้องทุกคืน"},
    {"topic": "บ้านเก่าพ่อแม่", "hook": "กลับบ้านเกิดครั้งแรกในรอบ 10 ปี มีคนเปิดไฟรอ"},
    {"topic": "รูปถ่ายครอบครัวเก่า", "hook": "พบรูปเก่าในห้องใต้หลังคา มีคนในรูปที่ไม่มีใครจำได้"},
    {"topic": "เสียงในบ้าน", "hook": "ได้ยินเสียงคนเดินชั้นบน ทั้งที่บ้านมีแค่ชั้นเดียว"},
]


class StoryGenerator:
    """Generate เรื่องผีต้นฉบับด้วย Claude"""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def generate_story(self, topic: dict | None = None) -> dict | None:
        """Generate เรื่องผีใหม่จาก topic — คืนค่า story dict"""
        if topic is None:
            topic = random.choice(STORY_TOPICS)

        logger.info(f"Generate เรื่อง: {topic['topic']}")

        # สุ่มเพศผู้เล่า
        gender = random.choice(["ชาย", "หญิง"])
        pronoun = "ผม" if gender == "ชาย" else "หนู"
        polite = "ครับ" if gender == "ชาย" else "ค่ะ"
        greeting = f"สวัสดี{polite}"

        prompt = f"""เขียนเรื่องผีไทยสมัยใหม่สำหรับรายการ Ghost Hotline

Topic: {topic['topic']}
Hook: {topic['hook']}

ผู้เล่าเป็น{gender} — ใช้ "{pronoun}" และ "{polite}" ตลอด ห้ามปน

กฎสำคัญ:
- ขึ้นต้นด้วย "{greeting} {pronoun}ชื่อ[ชื่อตัวละคร]{polite}..." เสมอ
- ภาษาพูดธรรมชาติ ไม่เป็นทางการ ติดขัดบ้างได้
- มีชื่อตัวละคร สถานที่ เวลาชัดเจน
- build up ความหลอน → climax → จบแบบ open-ended
- ความยาว 300-500 คำ

ตอบเป็น JSON:
{{"title": "ชื่อเรื่องสั้นๆ", "content": "เนื้อเรื่อง...", "tags": ["tag1", "tag2"]}}"""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-6",  # ใช้ Sonnet — ภาษาไทยดีกว่า Haiku มาก
                max_tokens=2000,
                system="ตอบเป็น JSON เท่านั้น ห้ามมีข้อความอื่น",
                messages=[{"role": "user", "content": prompt}],
            )
            raw = re.sub(r"```(?:json)?\s*", "", message.content[0].text).strip().replace("```", "")
            story = json.loads(raw)
            story["source"] = "generated"
            story["original_title"] = story.pop("title", topic["topic"])
            story["original_content"] = story.pop("content", "")
            logger.info(f"Generate สำเร็จ: {story['original_title']}")
            return story
        except Exception as e:
            logger.error(f"Generate ล้มเหลว: {e}")
            return None

    def generate_batch(self, count: int = 5, topics: list | None = None) -> list[dict]:
        """Generate หลายเรื่องพร้อมกัน"""
        if topics is None:
            topics = random.sample(STORY_TOPICS, min(count, len(STORY_TOPICS)))

        stories = []
        for topic in topics[:count]:
            story = self.generate_story(topic)
            if story:
                stories.append(story)

        logger.info(f"Generate เสร็จ: {len(stories)}/{count} เรื่อง")
        return stories
