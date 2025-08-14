from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("DEXSCREENER_BASE_URL", "https://api.dexscreener.com")
    timeout: int = int(os.getenv("DEXSCREENER_TIMEOUT", "10"))
    max_retries: int = int(os.getenv("DEXSCREENER_MAX_RETRIES", "3"))
    backoff_factor: float = float(os.getenv("DEXSCREENER_BACKOFF_FACTOR", "1.5"))
    api_key: Optional[str] = os.getenv("DEXSCREENER_API_KEY") or None

SETTINGS = Settings()
