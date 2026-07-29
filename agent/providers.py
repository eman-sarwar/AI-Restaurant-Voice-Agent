"""
Single place that turns (language, provider name) into a LiveKit STT/TTS
plugin instance. Swapping providers is a config change, never a code change.
"""

from livekit.plugins import deepgram, elevenlabs, silero
from .config import RestaurantConfig


def get_stt(language: str, cfg: RestaurantConfig):
    if language == "en":
        provider = cfg.en_stt_provider
    elif language == "ur":
        provider = cfg.ur_stt_provider
    else:
        raise ValueError(f"Unsupported language: {language}")

    if provider == "deepgram":
        return deepgram.STT(language=language, model="nova-3")
    elif provider == "speechmatics":
        # Speechmatics plugin or HTTP fallback placeholder
        raise NotImplementedError("Speechmatics plugin integration scheduled for Phase 4.")
    else:
        raise ValueError(f"Unknown STT provider: {provider}")


def get_tts(language: str, cfg: RestaurantConfig):
    if language == "en":
        provider = cfg.en_tts_provider
    elif language == "ur":
        provider = cfg.ur_tts_provider
    else:
        raise ValueError(f"Unsupported language: {language}")

    if provider == "deepgram":
        return deepgram.TTS()
    elif provider == "elevenlabs":
        return elevenlabs.TTS(
            voice_id=cfg.ur_tts_voice_id,
            model="eleven_multilingual_v2",
        )
    else:
        raise ValueError(f"Unknown TTS provider: {provider}")


def get_vad():
    return silero.VAD.load()