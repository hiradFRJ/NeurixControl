from __future__ import annotations
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

@dataclass(frozen=True)
class Settings:
    ai_base_url: str = os.getenv("NEURIX_AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    ai_api_key: str = os.getenv("NEURIX_AI_API_KEY", "")
    ai_model: str = os.getenv("NEURIX_AI_MODEL", "gpt-4.1-mini")
    host: str = os.getenv("NEURIX_HOST", "127.0.0.1")
    port: int = int(os.getenv("NEURIX_PORT", "8000"))
    api_token: str = os.getenv("NEURIX_API_TOKEN", "")
    max_steps: int = max(1, min(int(os.getenv("NEURIX_MAX_STEPS", "12")), 30))

settings = Settings()
