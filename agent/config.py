"""
Loads per-restaurant configuration from environment variables and Google Sheets.
Nothing restaurant- or provider-specific should be hardcoded anywhere else in the agent.
"""

from dataclasses import dataclass
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()


@dataclass
class RestaurantConfig:
    restaurant_id: str
    restaurant_name: str
    languages_enabled: List[str]
    en_stt_provider: str
    en_tts_provider: str
    ur_stt_provider: str
    ur_tts_provider: str
    ur_tts_voice_id: str
    currency: str
    payment_provider: str
    whatsapp_number: str
    sheet_id: str


def _fetch_config_row(restaurant_id: str) -> Dict[str, Any]:
    """
    Loads config from environment variables with fallbacks.
    In Phase 1+, this can be backed by a direct Sheets read or n8n tool call.
    """
    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": os.getenv("RESTAURANT_NAME", "Sara's Bistro"),
        "languages_enabled": os.getenv("LANGUAGES_ENABLED", "en,ur"),
        "en_stt_provider": os.getenv("EN_STT_PROVIDER", "deepgram"),
        "en_tts_provider": os.getenv("EN_TTS_PROVIDER", "deepgram"),
        "ur_stt_provider": os.getenv("UR_STT_PROVIDER", "speechmatics"),
        "ur_tts_provider": os.getenv("UR_TTS_PROVIDER", "elevenlabs"),
        "ur_tts_voice_id": os.getenv("UR_TTS_VOICE_ID", ""),
        "currency": os.getenv("CURRENCY", "PKR"),
        "payment_provider": os.getenv("PAYMENT_PROVIDER", "jazzcash"),
        "whatsapp_number": os.getenv("WHATSAPP_NUMBER", ""),
        "sheet_id": os.getenv("GOOGLE_SHEET_ID", ""),
    }


def load_config() -> RestaurantConfig:
    restaurant_id = os.environ.get("RESTAURANT_ID", "demo_01")
    row = _fetch_config_row(restaurant_id)
    return RestaurantConfig(
        restaurant_id=row["restaurant_id"],
        restaurant_name=row["restaurant_name"],
        languages_enabled=[lang.strip() for lang in row["languages_enabled"].split(",") if lang.strip()],
        en_stt_provider=row["en_stt_provider"],
        en_tts_provider=row["en_tts_provider"],
        ur_stt_provider=row["ur_stt_provider"],
        ur_tts_provider=row["ur_tts_provider"],
        ur_tts_voice_id=row["ur_tts_voice_id"],
        currency=row["currency"],
        payment_provider=row["payment_provider"],
        whatsapp_number=row["whatsapp_number"],
        sheet_id=row["sheet_id"],
    )