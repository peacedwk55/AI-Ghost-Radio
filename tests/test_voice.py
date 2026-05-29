"""ทดสอบ voice generation — ElevenLabs TTS"""
import pytest


class TestElevenLabsClient:
    """ทดสอบ ElevenLabsClient"""

    def test_generate_returns_bytes(self):
        """generate_audio ต้องคืนค่าเป็น bytes"""
        pytest.skip("ElevenLabsClient ยังไม่ได้ implement (Week 5)")

    def test_phone_filter_changes_audio(self):
        """phone filter ต้องเปลี่ยน audio ที่รับเข้า"""
        pytest.skip("AudioMixer ยังไม่ได้ implement (Week 5)")


class TestAudioMixer:
    """ทดสอบ AudioMixer"""

    def test_stitch_preserves_order(self):
        """ลำดับเสียงต้องตรงกับลำดับใน script"""
        pytest.skip("AudioMixer ยังไม่ได้ implement (Week 5)")

    def test_bgm_volume(self):
        """BGM ต้อง mix ที่ volume ที่กำหนด (ไม่ดังกว่าเสียงหลัก)"""
        pytest.skip("AudioMixer ยังไม่ได้ implement (Week 5)")


class TestVoiceConfig:
    """ทดสอบ voice config — ค่าตาม spec"""

    def test_host_config_values(self):
        """HOST voice config ต้องมีค่าตาม CLAUDE.md"""
        from src.voice.voice_config import HOST_VOICE_CONFIG

        assert HOST_VOICE_CONFIG["stability"] == pytest.approx(0.35, abs=0.05)
        assert HOST_VOICE_CONFIG["similarity_boost"] == pytest.approx(0.75, abs=0.05)
        assert HOST_VOICE_CONFIG["style"] == pytest.approx(0.65, abs=0.05)

    def test_caller_voices_pool_size(self):
        """ต้องมี caller voices อย่างน้อย 5 คน"""
        from src.voice.voice_config import CALLER_VOICES

        assert len(CALLER_VOICES) >= 5, "ต้องมี caller voices ≥ 5 คน"

    def test_phone_filter_frequency_range(self):
        """phone filter ต้องใช้ 300-3400 Hz ตาม spec"""
        from src.voice.voice_config import PHONE_FILTER

        assert PHONE_FILTER["highpass_hz"] == 300
        assert PHONE_FILTER["lowpass_hz"] == 3400
