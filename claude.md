# 🎙️ Ghost Radio Bot — Project Blueprint

> **คำสั่งสำหรับ AI:** ไฟล์นี้คือ source of truth สำหรับโปรเจ็คนี้ทั้งหมด เมื่อ user เปิดแชทใหม่และอ้างถึงโปรเจ็คนี้ ให้อ่านไฟล์นี้ก่อนตอบคำถามใดๆ และยึดตามสเป็คที่ระบุที่นี่ ห้ามคิดสเป็คเอง

---

## 📋 META INFO

- **เจ้าของโปรเจ็ค:** [User]
- **OS:** Windows 10/11
- **ระดับ skill:** เขียน Python ได้นิดหน่อย ไม่เคยใช้ GitHub
- **งบประมาณ:** 1,500-2,000 บาท/เดือน
- **ภาษาในการสื่อสาร:** ไทย (default)
- **Code style:** comment เป็นภาษาไทย, อธิบายทุกบรรทัดสำคัญ
- **วันที่เริ่ม:** [กรอกตอนเริ่มจริง]

---

## 🎯 VISION & GOAL

### Vision
สร้าง YouTube channel เล่าเรื่องผีในรูปแบบ "AI Radio Show" ที่มีพิธีกร + คนโทรเข้า คุยกัน 2 เสียง — เป็นการผสมระหว่าง:
- Format "เรื่องจากทางบ้าน" ของ The Ghost Radio (77 ล้านบาท/ปี)
- Faceless channel ที่ใช้ AI voice automate ได้ทั้งหมด

### Why This Niche
- ❌ ในไทยยังไม่มีช่อง YouTube ที่ทำ format นี้ด้วย AI (Blue Ocean)
- ✅ ตลาดต้องการแน่นอน (พิสูจน์โดย Ghost Radio)
- ✅ Window of opportunity 3-6 เดือนก่อนคนอื่นทำตาม
- ✅ Faceless = scale ได้, ทำหลายช่องได้

### Long-term Plan (12 เดือน)
- **เดือน 1-3:** ช่องที่ 1 - "เรื่องเล่าจากเงามืด" (เรื่องผี)
- **เดือน 4-6:** ขยายเป็นช่องที่ 2 - True Crime
- **เดือน 7-9:** ขยายเป็นช่องที่ 3 - ประวัติศาสตร์/เรื่องน่ารู้
- **เดือน 10-12:** เพิ่ม multi-language (EN, CN) ในทุกช่อง

### Success Metrics
- เดือน 3: คลิปติด >10K วิว อย่างน้อย 1 คลิป
- เดือน 6: ผ่านเกณฑ์ YouTube Partner (1K subs + 4K watch hours)
- เดือน 9: รายได้ ads ≥ ค่าใช้จ่ายระบบ (break-even)
- เดือน 12: รายได้ 10K+ บาท/เดือน

---

## 🎬 CONTENT FORMAT SPEC

### ชื่อรายการ (working title)
"เรื่องเล่าจากเงามืด" (ปรับได้ตามที่เจ้าของชอบ)

### ตัวละครหลัก
**🎙️ พิธีกร (Host) — ชื่อ "พี่กานต์"**
- เสียง: ผู้ชายไทย วัย 30+ พลังงานสูง
- โทน: ตื่นเต้น สงสัย ตกใจ บางทีหัวเราะกลบเกลื่อน
- บุคลิก: คล้ายพี่แจ็ค The Ghost Radio (ไม่ใช่นุ่มใจเย็น!)
- ใช้ voice เดียวกันทุกตอน = brand consistency
- ElevenLabs voice config:
  - `stability`: 0.30-0.40 (ต่ำ = มี emotion)
  - `similarity_boost`: 0.75
  - `style`: 0.60-0.70 (สูง = ตื่นเต้นมาก)

**📞 คนโทรเข้า (Caller) — เปลี่ยนทุกตอน**
- หลายเสียง (ผู้หญิง/ผู้ชาย หลายอายุ)
- เสียงผ่าน band-pass filter (300-3400Hz) ให้เหมือนเสียงโทรศัพท์
- มี static noise เบาๆ
- เปลี่ยนตามตัวละครในเรื่อง

### Format โครงสร้างคลิป

**คลิปยาว YouTube (10-15 นาที):**
```
[00:00-00:15] Intro เพลงประจำรายการ + พิธีกรเปิด
[00:15-00:45] รับสาย ทักทาย แนะนำตัว
[00:45-02:00] ปูเรื่อง (ใคร ที่ไหน ทำอะไร)
[02:00-06:00] เริ่มเหตุการณ์ พิธีกรแทรกถามทุก 30-60 วินาที
[06:00-09:00] Climax ส่วนน่ากลัวที่สุด
[09:00-11:00] ทวิสต์/บทสรุป
[11:00-12:30] พิธีกรปิดท้าย + เชิญติดตาม
[12:30-13:00] Outro
```

**Shorts/Reels (60 วินาที):**
```
[0-3s]   Hook: ประโยคที่น่ากลัวที่สุดของเรื่อง
[3-15s]  ปูบริบทเร็วๆ
[15-45s] เหตุการณ์หลอนแบบกระชับ
[45-55s] Climax
[55-60s] "ดูเรื่องเต็มในช่อง"
```

### Emotion Tags ที่ Claude ต้องใส่ใน script
ทุก dialogue ของ HOST ต้องมี emotion tag:
- `[ตื่นเต้น]`, `[สงสัย]`, `[ตกใจ]`, `[กลัว]`, `[หัวเราะกลบเกลื่อน]`
- `[ดราม่า]`, `[กระซิบ]`, `[เน้น]`
- ElevenLabs vocal bursts: `[gasp]`, `[laugh]`, `[sigh]`, `[whisper]`

### Pacing Rules
- พิธีกร**ต้อง**แทรกทุก 30-60 วินาที
- มี pause 0.5-1.5 วินาทีระหว่างประโยคใหญ่
- ตอน climax เสียงพิธีกร**ต้องลด volume** เป็นกระซิบ
- ตอน gasp/ตกใจ **เพิ่ม volume**

---

## 🛠️ TECH STACK

### ภาษาและ Runtime
- **Python 3.12+**
- **Node.js 20+** (เผื่อต้องใช้ tool บางตัว)

### Dependencies หลัก (pip install)
```
anthropic              # Claude API
elevenlabs             # TTS
pydub                  # audio processing
moviepy                # video editing (alternative ของ ffmpeg)
beautifulsoup4         # web scraping Pantip
requests               # HTTP
praw                   # Reddit API
google-api-python-client  # YouTube upload
python-telegram-bot    # Telegram notifications
openai-whisper         # subtitle generation
sqlalchemy             # database ORM
python-dotenv          # env vars
schedule               # cron jobs
```

### System Tools ที่ต้องลง
- **FFmpeg** — สำหรับ video/audio processing
- **Git** — version control
- **VSCode** — IDE

### External APIs
| API | Purpose | Cost |
|-----|---------|------|
| Claude API (Anthropic) | สคริปต์, คัดเรื่อง, แปลภาษา | ~500-700฿/เดือน |
| ElevenLabs Creator | TTS Thai 2 voices | $22 (~800฿) |
| Reddit API | ดึงเรื่องจาก r/nosleep | ฟรี |
| YouTube Data API v3 | upload, analytics | ฟรี (quota 10K/วัน) |
| Telegram Bot API | แจ้งเตือน | ฟรี |
| Pexels API | ภาพ stock | ฟรี |
| Freesound API | sound effects | ฟรี |

### Deployment
- **Development:** local Windows machine
- **Production:** Railway.app (~$5/เดือน) หรือ run บนเครื่องตัวเอง
- **Database:** SQLite (เก็บใน /data/ghost_radio.db)
- **File storage:** local filesystem (/output/, /assets/)

---

## 📁 PROJECT STRUCTURE

```
ghost-radio-bot/
├── CLAUDE.md                    # ไฟล์นี้ — source of truth
├── README.md                    # คู่มือ user
├── .env                         # API keys (ห้าม commit!)
├── .env.example                 # template
├── .gitignore                   # ignore .env, /output, /__pycache__
├── requirements.txt             # Python dependencies
├── config.yaml                  # config ปรับได้
│
├── src/
│   ├── __init__.py
│   ├── main.py                  # entry point
│   ├── orchestrator.py          # ควบคุม pipeline ทั้งหมด
│   │
│   ├── collectors/              # ดึงเรื่องจากแหล่งต่างๆ
│   │   ├── pantip_scraper.py
│   │   ├── reddit_collector.py
│   │   ├── folklore_db.py
│   │   └── news_rss.py
│   │
│   ├── curator/                 # คัดเลือก + ให้คะแนน
│   │   ├── story_scorer.py      # Claude ให้คะแนนแต่ละเรื่อง
│   │   └── deduplicator.py      # กันใช้ซ้ำ
│   │
│   ├── writer/                  # เขียนสคริปต์
│   │   ├── script_writer.py     # Claude เขียนบทสนทนา
│   │   ├── prompts.py           # prompt templates
│   │   └── script_parser.py     # parse [HOST] [CALLER] tags
│   │
│   ├── voice/                   # TTS
│   │   ├── elevenlabs_client.py
│   │   ├── voice_config.py      # config voice ของ host/caller
│   │   └── audio_mixer.py       # ต่อเสียง 2 คน + effect
│   │
│   ├── video/                   # สร้างวิดีโอ
│   │   ├── image_fetcher.py     # ดึงภาพจาก Pexels
│   │   ├── ffmpeg_compositor.py # ประกอบวิดีโอ
│   │   ├── subtitle_gen.py      # Whisper สร้าง subtitle
│   │   └── shorts_cutter.py     # ตัด 60s จากคลิปยาว
│   │
│   ├── publisher/               # อัปโหลด
│   │   ├── youtube_uploader.py
│   │   ├── tiktok_uploader.py
│   │   └── metadata_gen.py      # title, description, tags
│   │
│   ├── monitor/                 # ติดตามผล
│   │   ├── telegram_bot.py      # ส่งแจ้งเตือน
│   │   └── analytics.py         # ดึงสถิติคลิป
│   │
│   └── utils/
│       ├── db.py                # SQLite helper
│       ├── logger.py            # logging
│       └── helpers.py
│
├── data/
│   ├── ghost_radio.db           # SQLite DB
│   ├── folklore/                # ตำนานพื้นบ้าน (JSON)
│   └── used_stories.json        # log เรื่องที่ใช้แล้ว
│
├── assets/
│   ├── audio/
│   │   ├── intro_music.mp3
│   │   ├── outro_music.mp3
│   │   ├── ambient_loop.mp3
│   │   └── sfx/                 # sound effects
│   ├── images/
│   │   └── stock/               # ภาพ cache
│   └── voices/                  # voice samples ทดสอบ
│
├── output/
│   ├── scripts/                 # สคริปต์ที่เขียนแล้ว
│   ├── audio/                   # ไฟล์เสียงที่ render
│   ├── videos/                  # คลิปที่ render
│   │   ├── long/                # YouTube
│   │   └── shorts/              # Shorts/Reels
│   └── thumbnails/              # thumbnail ที่ทำ
│
├── tests/
│   ├── test_collectors.py
│   ├── test_writer.py
│   └── test_voice.py
│
└── scripts/                     # one-off scripts
    ├── seed_folklore.py         # โหลดตำนานเข้า DB
    └── test_pipeline.py         # ทดสอบ pipeline end-to-end
```

---

## 🔄 PIPELINE — STAGE BY STAGE

### Stage 1: Story Collection (ทุกเช้า 8:00)
**Input:** ไม่มี (รัน auto)  
**Output:** ~50 stories ใน DB

```python
# pseudocode
stories = []
stories += pantip_scraper.fetch_today()      # 20 stories
stories += reddit_collector.fetch_top_24h()  # 15 stories
stories += folklore_db.random_pick(10)       # 10 stories
stories += news_rss.fetch_paranormal()       # 5 stories

for story in stories:
    if not deduplicator.is_duplicate(story):
        db.save(story)
```

**สัดส่วนแหล่ง:**
- Pantip 40%
- ตำนานพื้นบ้าน 30%
- Reddit แปล 20%
- ข่าวลี้ลับ 10%

### Stage 2: Curation (ทันทีหลัง Stage 1)
**Input:** stories ที่เก็บไว้  
**Output:** Top 5 stories ส่งให้ user เลือก

```python
# Claude ให้คะแนนแต่ละเรื่อง 1-10 ตามเกณฑ์:
# - Hook strength (มี hook ดีไหม)
# - Drama level
# - Twist potential
# - Visual potential (จินตนาการได้ไหม)
# - Story length (พอทำคลิป 10 นาทีไหม)

scored_stories = []
for story in db.get_unused_stories():
    score = claude.score_story(story)
    scored_stories.append((story, score))

top_5 = sorted(scored_stories, key=lambda x: x[1])[-5:]
telegram_bot.send_picks(top_5)  # ส่งให้ user เลือก
```

### Stage 3: Script Writing (หลัง user เลือก)
**Input:** เรื่องที่ user เลือก  
**Output:** สคริปต์ JSON พร้อม [HOST] [CALLER] tags

```python
# Claude เขียนสคริปต์ตาม template:
script = claude.write_script(
    story=selected_story,
    format="dialogue_2person",
    duration_target=12,  # นาที
    pacing="ghost_radio_style",
    emotion_tags=True
)

# Output format:
[
    {"speaker": "HOST", "emotion": "ตื่นเต้น", "text": "สวัสดีครับ..."},
    {"speaker": "CALLER", "emotion": "เสียงสั่น", "text": "สวัสดีค่ะพี่..."},
    ...
]
```

### Stage 4: Voice Generation
**Input:** Script JSON  
**Output:** audio.mp3

```python
# 1. Generate host lines (เสียงเดียวทั้งหมด)
host_audios = []
for line in script if line.speaker == "HOST":
    audio = elevenlabs.tts(line.text, voice="ghost_host_v1", emotion=line.emotion)
    host_audios.append(audio)

# 2. Generate caller lines (เสียง caller ที่กำหนด)
caller_voice = pick_caller_voice(story)  # สุ่มตามอายุ/เพศตัวละคร
caller_audios = []
for line in script if line.speaker == "CALLER":
    audio = elevenlabs.tts(line.text, voice=caller_voice)
    audio = apply_phone_filter(audio)  # band-pass 300-3400Hz
    audio = add_static_noise(audio, volume=0.05)
    caller_audios.append(audio)

# 3. Stitch ตามลำดับใน script + เพิ่ม pause
final_audio = audio_mixer.stitch(host_audios, caller_audios, script)
final_audio = audio_mixer.add_bgm(final_audio, "ambient_loop.mp3", volume=0.1)
```

### Stage 5: Video Production
**Input:** audio.mp3 + script  
**Output:** video.mp4

```python
# 1. ดึงภาพประกอบ (3-5 ภาพ ตาม keywords ใน script)
keywords = extract_keywords(script)  # "บ้านร้าง", "ทางเดิน", "กระจก"
images = pexels.search(keywords, count=5)

# 2. สร้าง subtitle
subtitle = whisper.transcribe(audio, language="th")

# 3. ประกอบวิดีโอด้วย FFmpeg
ffmpeg.compose(
    audio=audio,
    images=images,  # ภาพ ken-burns effect
    subtitle=subtitle,
    background_loop=True,
    aspect="16:9",  # หรือ "9:16" สำหรับ shorts
    output="video.mp4"
)

# 4. ตัด Shorts จากคลิปยาว
climax_segment = find_climax(script, audio)
shorts_cutter.cut(video, climax_segment, "shorts.mp4")
```

### Stage 6: Publishing (หลัง user อนุมัติคลิป)
**Input:** video.mp4 + metadata  
**Output:** อัปโหลดเสร็จ + Telegram notification

```python
# 1. Generate metadata (title, description, tags)
metadata = claude.generate_metadata(script, story)
# title: "เรื่องเล่าจากเงามืด EP.X | [hook น่ากลัว]"
# tags: ["เรื่องเล่าผี", "เรื่องผี", "ผีไทย", ...]

# 2. Upload YouTube
yt_url = youtube.upload(
    video="video.mp4",
    title=metadata.title,
    description=metadata.description,
    tags=metadata.tags,
    thumbnail="thumbnail.png"
)

# 3. Upload Shorts
shorts_url = youtube.upload_shorts("shorts.mp4", metadata.shorts_metadata)
tiktok_url = tiktok.upload("shorts.mp4", metadata.tiktok_caption)

# 4. แจ้ง user
telegram.notify(f"✅ อัปโหลดเสร็จ\nYT: {yt_url}\nShorts: {shorts_url}")
```

### Stage 7: Analytics (รายวัน)
**Input:** ไม่มี  
**Output:** สรุปผ่าน Telegram

```python
stats = youtube.get_analytics(last_24h=True)
telegram.send_daily_report(stats)
```

---

## 🎙️ VOICE CONFIGURATION

### Host Voice (Primary)
ทดสอบ 3 voices ใน ElevenLabs ก่อนเลือก final:
1. **"Bill"** - male thai capable, deep
2. **"Antoni"** - male energetic
3. **"Liam"** - male warm but excited

**Final pick:** [จะตัดสินใจหลัง test สัปดาห์ 2]

**Settings:**
```python
HOST_VOICE_CONFIG = {
    "voice_id": "TBD",
    "model_id": "eleven_multilingual_v2",
    "stability": 0.35,
    "similarity_boost": 0.75,
    "style": 0.65,
    "use_speaker_boost": True
}
```

### Caller Voices (Pool)
สร้าง pool 5-7 voices หมุนเวียน:

| Voice ID | Gender | Age | Persona |
|----------|--------|-----|---------|
| V1 | Female | 20-25 | นักศึกษา หอพัก |
| V2 | Female | 30-40 | แม่บ้าน ครอบครัว |
| V3 | Female | 50+ | ผู้สูงอายุ เล่าอดีต |
| V4 | Male | 25-35 | คนทำงานออฟฟิศ |
| V5 | Male | 40-50 | คนงาน/ลุง |
| V6 | Female | 15-18 | วัยรุ่น โรงเรียน |
| V7 | Male | 60+ | คุณตา ตำนานเก่า |

### Phone Effect (สำหรับ Caller)
```python
PHONE_FILTER = {
    "highpass": 300,   # Hz
    "lowpass": 3400,   # Hz
    "static_noise_db": -30,
    "compression_ratio": 4.0
}
```

---

## 🤖 CLAUDE PROMPTS LIBRARY

### Prompt 1: Story Scorer
```
คุณเป็นบรรณาธิการรายการเล่าเรื่องผี ให้คะแนนเรื่องนี้ 1-10 ในแต่ละด้าน:

เรื่อง: {story_content}

ประเมิน:
1. Hook strength (1-10) - มี hook น่าสนใจไหม
2. Drama level (1-10)
3. Twist (1-10)
4. Visualization (1-10) - จินตนาการเป็นภาพได้ไหม
5. Length suitability (1-10) - เหมาะทำคลิป 10-15 นาทีไหม

ตอบเป็น JSON เท่านั้น:
{"hook": X, "drama": X, "twist": X, "visual": X, "length": X, "total": X, "reasoning": "..."}
```

### Prompt 2: Script Writer (สำคัญที่สุด)
```
คุณเป็นนักเขียนบทรายการ "เรื่องเล่าจากเงามืด" ที่เลียนแบบ The Ghost Radio

เขียนสคริปต์เป็นบทสนทนาระหว่าง:
- HOST: พิธีกรชาย (พลังงานสูง ตื่นเต้น สงสัย เหมือนพี่แจ็ค Ghost Radio)
- CALLER: คนโทรเข้าเล่าเรื่อง

โดยอิงจากเรื่อง: {story}

กฎสำคัญ:
1. ดัดแปลงเรื่อง - เปลี่ยนชื่อ สถานที่ รายละเอียดเล็กๆ
2. HOST แทรกทุก 30-60 วินาที
3. ใส่ emotion tag ทุก dialogue: [ตื่นเต้น] [สงสัย] [ตกใจ] [กระซิบ] [gasp]
4. มี hook ใน 30 วินาทีแรก
5. มี climax กลางเรื่อง
6. จบแบบ cliffhanger หรือทวิสต์
7. ความยาวเป้าหมาย: 10-15 นาที (ประมาณ 1,800-2,200 คำ)
8. CALLER ห้ามพูดยาวเกิน 30 วินาทีโดยไม่มี HOST แทรก

Output เป็น JSON array:
[
  {"speaker": "HOST", "emotion": "ตื่นเต้น", "text": "..."},
  {"speaker": "CALLER", "emotion": "เสียงสั่น", "text": "..."},
  ...
]
```

### Prompt 3: Metadata Generator
```
สร้าง metadata YouTube สำหรับคลิป:

สคริปต์: {script}

ตอบเป็น JSON:
{
  "title": "ความยาว 50-70 ตัวอักษร มี hook น่ากลัว",
  "description": "200-300 คำ มี timestamp + เชิญติดตาม",
  "tags": ["array 10-15 tags ภาษาไทย+อังกฤษ"],
  "shorts_title": "30-50 ตัวอักษร",
  "thumbnail_concept": "อธิบายภาพ thumbnail ที่ดราม่าที่สุด"
}
```

---

## 📊 STORY DATABASE SCHEMA

```sql
CREATE TABLE stories (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,        -- 'pantip', 'reddit', 'folklore', 'news'
    source_url TEXT,
    original_title TEXT,
    original_content TEXT,
    fetched_at TIMESTAMP,
    
    -- Curation
    hook_score INTEGER,
    drama_score INTEGER,
    twist_score INTEGER,
    visual_score INTEGER,
    length_score INTEGER,
    total_score INTEGER,
    
    -- Status
    status TEXT,                  -- 'new', 'selected', 'used', 'rejected'
    used_in_video_id TEXT,
    used_at TIMESTAMP,
    
    -- Metadata
    tags TEXT,                    -- JSON array
    content_hash TEXT UNIQUE      -- ป้องกัน dup
);

CREATE TABLE videos (
    id TEXT PRIMARY KEY,          -- uuid
    story_id INTEGER,
    script_json TEXT,
    audio_path TEXT,
    video_path TEXT,
    shorts_path TEXT,
    youtube_id TEXT,
    youtube_url TEXT,
    tiktok_url TEXT,
    status TEXT,                  -- 'draft', 'review', 'approved', 'published'
    created_at TIMESTAMP,
    published_at TIMESTAMP,
    
    -- Stats
    views INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    
    FOREIGN KEY(story_id) REFERENCES stories(id)
);

CREATE TABLE voice_usage (
    id INTEGER PRIMARY KEY,
    video_id TEXT,
    voice_id TEXT,
    characters_used INTEGER,
    used_at TIMESTAMP,
    FOREIGN KEY(video_id) REFERENCES videos(id)
);
```

---

## 📅 ROADMAP — 8 WEEKS BUILD PLAN

### Week 1: Foundation
**Goal:** Environment setup, hello world ทำงาน

Tasks:
- [ ] ลง Python 3.12+ บน Windows (ติ๊ก Add to PATH!)
- [ ] ลง VSCode + Python extension + Pylance
- [ ] ลง Git
- [ ] สมัคร GitHub account
- [ ] สร้าง folder `ghost-radio-bot`
- [ ] เขียน `hello.py` ทดสอบ
- [ ] `git init` + first commit
- [ ] สร้าง GitHub repo (private) + push

Deliverable: เครื่อง dev ใช้งานได้ + repo บน GitHub

### Week 2: API Setup
**Goal:** ทดสอบเรียก Claude + ElevenLabs ได้

Tasks:
- [ ] สมัคร Anthropic API + ใส่เครดิต $5
- [ ] สมัคร ElevenLabs Free → ทดสอบ → upgrade Creator plan
- [ ] สร้าง `.env` เก็บ API keys
- [ ] เขียน `test_claude.py` — เรียก Claude เขียน 1 paragraph
- [ ] เขียน `test_eleven.py` — TTS Thai 1 ประโยค
- [ ] เลือก HOST voice (test 3-5 voices) — บันทึก voice_id
- [ ] เลือก CALLER voices pool (5-7 voices)

Deliverable: ทดสอบ API ผ่าน + ได้ voice ที่จะใช้

### Week 3: Story Collection
**Goal:** ดึงเรื่องจาก Pantip + Reddit ได้

Tasks:
- [ ] เขียน `pantip_scraper.py` — ดึงกระทู้ห้องลานเรื่องเล่าวิญญาณ
- [ ] เขียน `reddit_collector.py` — ดึง r/nosleep + r/Thaihorror
- [ ] สร้าง SQLite DB schema
- [ ] เตรียม folklore database (เริ่ม seed 100 เรื่อง)
- [ ] ทดสอบ run ดึงเรื่อง 1 รอบ → เก็บใน DB

Deliverable: DB มี ~150 เรื่องพร้อมใช้

### Week 4: Script Generation
**Goal:** Claude เขียนสคริปต์บทสนทนาได้

Tasks:
- [ ] เขียน prompt template สำหรับ script writer
- [ ] ทดสอบ generate 5 สคริปต์
- [ ] ปรับ prompt จนได้ output ที่ดี (มี emotion tag ครบ, pacing ถูก)
- [ ] เขียน script parser (parse JSON → speaker turns)
- [ ] เขียน story scorer
- [ ] รวมเข้าเป็น curation pipeline

Deliverable: ให้ Claude อ่านเรื่อง → ได้สคริปต์พร้อมใช้

### Week 5: Voice Production
**Goal:** Render audio file สมบูรณ์

Tasks:
- [ ] เขียน `elevenlabs_client.py`
- [ ] เขียน audio mixer (pydub) — ต่อเสียง host + caller
- [ ] ใส่ phone filter ให้ caller
- [ ] เพิ่ม background music + SFX
- [ ] ทดสอบ render audio 5 นาทีจริง

Deliverable: ได้ audio file ที่ฟังเหมือน radio show

### Week 6: Video Production
**Goal:** สร้างวิดีโอ + Shorts

Tasks:
- [ ] เขียน image fetcher (Pexels)
- [ ] เขียน subtitle generator (Whisper)
- [ ] เขียน FFmpeg compositor
- [ ] ทำ Shorts cutter (ตัด climax 60s)
- [ ] ทำ thumbnail generator

Deliverable: ได้ video.mp4 + shorts.mp4 พร้อมอัปโหลด

### Week 7: Publishing
**Goal:** อัปโหลดอัตโนมัติได้

Tasks:
- [ ] สร้าง YouTube channel + verify
- [ ] ขอ YouTube Data API access + OAuth
- [ ] เขียน YouTube uploader
- [ ] เขียน metadata generator (Claude)
- [ ] ทดสอบ upload 1 คลิป (private)

Deliverable: ระบบอัปคลิปได้

### Week 8: Automation + Polish
**Goal:** ระบบทำงานเต็ม pipeline + auto

Tasks:
- [ ] เขียน orchestrator (ควบคุม pipeline ทั้งหมด)
- [ ] เขียน Telegram bot (approval workflow)
- [ ] Deploy Railway หรือ run local + cron
- [ ] ทดสอบ run end-to-end
- [ ] ปล่อยคลิปแรกขึ้น public!

Deliverable: ระบบ live, อัปคลิป 2-3 ครั้ง/สัปดาห์

---

## 💰 BUDGET TRACKING

### Monthly Recurring (~1,500-1,700 บาท)
| Item | Cost (THB) |
|------|-----------|
| Claude API (~5M tokens/เดือน) | 500-700 |
| ElevenLabs Creator | 800 |
| Railway Server | 180 |
| **TOTAL** | **~1,500-1,700** |

### One-time
| Item | Cost |
|------|------|
| Domain (ถ้าจะมีเว็บ) | ~400/ปี |
| Canva Pro (ถ้าใช้) | ~300/เดือน |

### Free tier limits ที่ต้องระวัง
- YouTube Data API: 10,000 quota/วัน (1 upload = 1600 quota → ~6 uploads/วัน max)
- Pexels API: 200 requests/ชม
- Reddit API: 60 requests/นาที

---

## ⚠️ CRITICAL RULES

### 1. Copyright & Ethics
- ❌ ห้าม copy เนื้อหา Pantip ตรงๆ
- ✅ ต้อง paraphrase + เปลี่ยนชื่อ/สถานที่
- ✅ ใส่ disclaimer "ดัดแปลงจากเรื่องเล่าทางบ้าน"
- ❌ ห้ามใช้ภาพ/เสียงที่มีลิขสิทธิ์โดยไม่ได้รับอนุญาต

### 2. Content Guidelines
- ❌ ห้ามเล่าเรื่องที่อาจสร้างความเสียหายต่อบุคคลจริง
- ❌ ห้ามเรื่องที่ส่งเสริม self-harm
- ❌ ห้ามเนื้อหา 18+ (จะโดน demonetize)
- ✅ เรื่องผี/ลี้ลับ/สยอง = OK
- ✅ ตำนานพื้นบ้าน = OK

### 3. Human-in-the-loop
- ระบบ**ไม่ผลิตคลิปแบบ full auto**
- คุณ**ต้อง approve** ทุกคลิปก่อนอัปโหลด
- มี Telegram bot ส่งคลิปให้ดูก่อน

### 4. Security
- API keys อยู่ใน `.env` เท่านั้น
- `.env` ต้องอยู่ใน `.gitignore`
- ห้าม commit API keys ขึ้น GitHub
- ใช้ environment variables ใน production

### 5. Backup
- DB backup ทุกวัน (ส่งเข้า Google Drive)
- Code อยู่บน GitHub (private repo)
- Asset สำคัญ (intro music, voice samples) backup แยก

---

## 🎓 LEARNING RESOURCES (สำหรับ owner)

### Python Basics
- [Real Python](https://realpython.com/) - tutorials ภาษาอังกฤษ
- [SkillLane Python คอร์ส](https://www.skilllane.com)

### Git & GitHub
- [GitHub Docs](https://docs.github.com/en/get-started)
- Git commands ที่จำเป็น: `clone`, `add`, `commit`, `push`, `pull`

### Claude API
- [Claude API Docs](https://docs.claude.com)
- ฟังก์ชันสำคัญ: `messages.create()`

### ElevenLabs
- [ElevenLabs Docs](https://elevenlabs.io/docs)
- Voice Library: https://elevenlabs.io/app/voice-library

### FFmpeg
- [FFmpeg Basics](https://ffmpeg.org/ffmpeg.html)
- ใช้ MoviePy แทนถ้าง่ายกว่า

---

## 🚀 QUICK START COMMANDS

### Setup (ครั้งแรก)
```bash
# 1. Clone repo
git clone https://github.com/YOUR_USERNAME/ghost-radio-bot.git
cd ghost-radio-bot

# 2. สร้าง virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# 3. ลง dependencies
pip install -r requirements.txt

# 4. Setup .env
copy .env.example .env
# แก้ไข .env ใส่ API keys

# 5. Init database
python scripts/init_db.py

# 6. Seed folklore
python scripts/seed_folklore.py
```

### Daily Operation
```bash
# รัน collector ดึงเรื่องใหม่
python -m src.main collect

# รัน scorer คัดเรื่อง
python -m src.main curate

# สร้างคลิปจากเรื่อง ID 42
python -m src.main produce --story-id 42

# ดู status
python -m src.main status
```

### Run Full Auto Pipeline
```bash
python -m src.main run --auto
```

---

## 🐛 TROUBLESHOOTING (common issues)

| Issue | Solution |
|-------|----------|
| `python` ไม่รู้จัก | ลง Python ใหม่ ติ๊ก "Add to PATH" |
| ภาษาไทยแสดงเป็น `???` ใน terminal | พิมพ์ `chcp 65001` ก่อนรัน |
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| FFmpeg ไม่ทำงาน | ลง FFmpeg + add ลง PATH |
| ElevenLabs quota เต็ม | upgrade plan หรือรอ reset เดือนหน้า |
| Claude API rate limit | ลด concurrent requests, ใช้ retry logic |
| YouTube quota exceeded | รอ reset 00:00 PT หรือขอเพิ่ม quota |

---

## 📝 CHANGELOG

### v0.1 - 2026-05-27
- Initial blueprint created
- Pipeline design finalized
- Tech stack decided

### [Future versions จะ track ที่นี่]

---

## 🤝 INSTRUCTIONS FOR FUTURE AI ASSISTANTS

เมื่อ user เปิดแชทใหม่และอ้างถึงโปรเจ็คนี้:

1. **อ่านไฟล์นี้ทั้งหมด**ก่อนตอบ
2. **ยึดตาม spec** ที่ระบุ — ห้ามคิดเอง
3. **ถามถึงสถานะปัจจุบัน** — อยู่สัปดาห์ที่เท่าไหร่ของ roadmap
4. **เช็ค changelog** — มีอะไรเปลี่ยนแปลงไหม
5. **เขียนโค้ดเป็นภาษาไทย** (comment + variable names ที่อ่านง่าย)
6. **อธิบายทีละสเต็ป** — owner ไม่ใช่ programmer มืออาชีพ
7. **ตรวจสอบงบประมาณ** — อย่าแนะนำ tool ที่เกินงบ
8. **เน้น human-in-the-loop** — อย่าทำ full auto

### หากต้อง generate code ใหม่:
- ใช้ project structure ที่กำหนดไว้
- ใช้ tech stack ที่ระบุ ห้ามเปลี่ยน
- ใส่ comment ภาษาไทย
- ใส่ error handling
- ใส่ logging

### หาก user ขอเปลี่ยน spec:
- ถาม confirm ก่อน
- update CLAUDE.md ทันที
- เพิ่ม entry ใน changelog

---

**END OF BLUEPRINT**

ไฟล์นี้คือ source of truth — เมื่อมีการเปลี่ยนแปลง update ที่นี่