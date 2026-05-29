"""ทดสอบ True Crime pipeline — ดึงข่าวจริง + narrate"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

import anthropic
from src.collectors.news_scraper import NewsScraper
from src.voice.elevenlabs_client import ElevenLabsClient
from src.utils.logger import get_logger
logger = get_logger("test_truecrime")

claude = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
voice = ElevenLabsClient()

TRUECRIME_PROMPT = """คุณเป็นนักเขียนบทรายการ True Crime ช่อง Ghost Hotline

เขียนบท narration จากข่าวนี้:
{news}

กฎสำคัญ:
- ขึ้นต้นด้วย disclaimer: "เรื่องที่คุณกำลังจะได้ยินอิงจากเหตุการณ์จริง ชื่อบุคคลบางส่วนได้รับการเปลี่ยนแปลงเพื่อปกป้องความเป็นส่วนตัวครับ"
- เปลี่ยนชื่อคนทุกคนในเรื่อง (ยกเว้นชื่อสถานที่และชื่อคดีสาธารณะ)
- เล่าข้อเท็จจริงของคดีโดยไม่บิดเบือน
- สไตล์ documentary สร้างความตึงเครียด ตั้งคำถาม
- ใช้ "ทุกคน" ไม่ใช่ "เพื่อนๆ"
- จบด้วยคำถามที่ทำให้คิด
- ความยาว ~3 นาที (~450 คำ)

เขียนเป็น plain text บทพูดเลย"""


def generate_truecrime_script(news: dict) -> str:
    news_text = f"หัวข้อ: {news['title']}\n\nเนื้อหา: {news.get('full_content', news.get('summary', ''))}"
    msg = claude.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": TRUECRIME_PROMPT.format(news=news_text)}],
    )
    return msg.content[0].text


if __name__ == "__main__":
    print("=== ทดสอบ True Crime Pipeline ===\n")

    # Step 1: ดึงข่าว
    print("1. ดึงข่าวอาชญากรรม...")
    scraper = NewsScraper()
    news_list = scraper.fetch_crime_news(limit=5)

    if not news_list:
        print("ไม่มีข่าว — ลอง fallback topic")
        news_list = [{
            "title": "คดีหญิงสาวหายตัวในป่า จ.เชียงราย ยังคาราคาซัง",
            "summary": "ตำรวจสั่งปิดคดีแต่ครอบครัวไม่ยอมรับ หลังหญิงสาววัย 23 หายไปตั้งแต่ปลายปีที่แล้ว พบเพียงรถและกระเป๋าทิ้งไว้ริมป่า",
            "source": "fallback",
            "full_content": "",
        }]

    print(f"พบ {len(news_list)} ข่าว\n")
    for i, n in enumerate(news_list, 1):
        print(f"  {i}. {n['title'][:70]}")

    # ให้ user เลือกข่าวเอง
    choice = input(f"\nเลือกเลขที่ (1-{len(news_list)}): ").strip()
    idx = int(choice) - 1 if choice.isdigit() and 1 <= int(choice) <= len(news_list) else 0
    selected = news_list[idx]
    print(f"\nเลือก: {selected['title']}")

    # Step 2: ดึงเนื้อหาเต็ม
    if selected.get("url") and not selected.get("full_content"):
        print("2. ดึงเนื้อหาข่าวเต็ม...")
        selected["full_content"] = scraper.fetch_full_article(selected["url"])
        print(f"ได้ {len(selected.get('full_content',''))} ตัวอักษร")

    # Step 3: เขียนบท
    print("\n3. เขียนบท True Crime...")
    script = generate_truecrime_script(selected)
    print(f"บท ({len(script)} ตัวอักษร):")
    print(script[:400] + "...\n")

    # Step 4: สร้างเสียง
    print("4. สร้างเสียงพี่เป้ง...")
    audio = voice.generate_host_audio(script[:4000], emotion="ดราม่า")
    out = Path("output/audio/test_truecrime_real.mp3")
    out.write_bytes(audio)
    print(f"บันทึก: {out}")

    print("\n=== เสร็จ — ฟังที่ output/audio/test_truecrime_real.mp3 ===")
