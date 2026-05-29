# Ghost Radio Bot 🎙️

ระบบ AI สร้างคลิป YouTube เล่าเรื่องผีแบบ "AI Radio Show" มี 2 เสียง — พิธีกร + คนโทรเข้า

## Setup (ครั้งแรก)

```bash
# 1. สร้าง virtual environment
python -m venv venv
venv\Scripts\activate

# 2. ลง dependencies
pip install -r requirements.txt

# 3. ตั้งค่า API keys
copy .env.example .env
# แก้ไข .env ใส่ API keys จริง

# 4. สร้าง database
python scripts/init_db.py

# 5. Seed ตำนานพื้นบ้าน
python scripts/seed_folklore.py

# 6. ทดสอบระบบ
python scripts/test_pipeline.py
```

## คำสั่งใช้งาน

```bash
# ดูสถานะระบบ
python -m src.main status

# ดึงเรื่องใหม่
python -m src.main collect

# คัดเรื่อง top 5 ส่ง Telegram
python -m src.main curate

# สร้างคลิปจากเรื่อง ID 42
python -m src.main produce --story-id 42

# รัน full pipeline
python -m src.main run --auto
```

## Roadmap

| สัปดาห์ | งาน | สถานะ |
|---------|-----|-------|
| Week 1 | Foundation + project structure | ✅ เสร็จ |
| Week 2 | API Setup (Claude + ElevenLabs) | ⏳ |
| Week 3 | Story Collection (Pantip + Reddit) | ⏳ |
| Week 4 | Script Generation | ⏳ |
| Week 5 | Voice Production | ⏳ |
| Week 6 | Video Production | ⏳ |
| Week 7 | Publishing | ⏳ |
| Week 8 | Automation + Launch | ⏳ |

## ค่าใช้จ่าย (~1,500-1,700 บาท/เดือน)

- Claude API: ~500-700 บาท
- ElevenLabs Creator: ~800 บาท
- Railway Server: ~180 บาท

ดู spec เต็มได้ที่ [CLAUDE.md](CLAUDE.md)
