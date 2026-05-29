"""
Configuration สำหรับ voice ทั้งหมดในรายการ

รวบรวม voice settings ของ HOST และ CALLER pool ไว้ที่เดียว
แก้ไขได้ง่ายโดยไม่ต้องแตะ logic code

การตั้งค่า ElevenLabs:
    stability    : ต่ำ = มี emotion สูง, สูง = เสียงนิ่ง
    similarity_boost: สูง = เสียงใกล้เคียง voice ต้นแบบ
    style        : สูง = ตีความ emotion มากขึ้น
"""

# ============================================================
# HOST VOICE CONFIG — พี่กานต์ พิธีกรประจำรายการ
# ใช้ voice เดียวกันทุกตอนเพื่อ brand consistency
# ============================================================
HOST_VOICE_CONFIG: dict = {
    # voice_id จาก ElevenLabs — HOST พิธีกรภาษาไทย
    "voice_id": "Z1XVFcqiErTtiTvuUMgy",

    # ใช้ multilingual model เพราะพูดภาษาไทย
    "model_id": "eleven_v3",

    # stability ต่ำ = เสียงมี emotion มาก เหมาะกับพิธีกรตื่นเต้น
    "stability": 0.35,

    # similarity_boost สูง = เสียงใกล้เคียง voice ต้นแบบ
    "similarity_boost": 0.75,

    # style สูง = ตีความ emotion ใน text มากขึ้น
    "style": 0.65,

    # speaker boost = เพิ่มความชัดของเสียงพิธีกร
    "use_speaker_boost": True,
}

# ============================================================
# CALLER VOICES POOL — หมุนเวียนตามตัวละครในแต่ละตอน
# เลือก voice ตาม persona ของตัวละครที่โทรเข้ามา
# ============================================================
CALLER_VOICES: list[dict] = [
    {
        # CALLER หญิง — ใช้กับตัวละครหญิงทุกประเภท
        "voice_id": "f0W78PUXNXAFSbkkLXGB",
        "persona": "หญิงไทย",
        "gender": "female",
        "age_range": "20-45",
        "model_id": "eleven_v3",
    },
    {
        # CALLER ชาย — ใช้กับตัวละครชายทุกประเภท
        "voice_id": "a1RJRd6z3UBwNdQZHbb0",
        "persona": "ชายไทย",
        "gender": "male",
        "age_range": "25-50",
        "model_id": "eleven_v3",
    },
]

# ============================================================
# PHONE FILTER CONFIG — ทำเสียง CALLER ให้เหมือนโทรศัพท์
# ใช้กับ AudioMixer.add_phone_filter()
# ============================================================
PHONE_FILTER: dict = {
    # ตัด frequency ต่ำกว่า 300Hz ออก (เสียงทุ้มหายไป)
    "highpass": 300,

    # ตัด frequency สูงกว่า 3400Hz ออก (เสียงแหลมหายไป)
    "lowpass": 3400,

    # ระดับเสียง static noise (dB) — เบามากๆ เป็น ambience
    "static_noise_db": -30,

    # อัตราส่วน compression เพื่อให้เสียงแน่นขึ้นแบบโทรศัพท์
    "compression_ratio": 4.0,
}
