"""Environment-based configuration for GeographyTutor."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    api_base_url: str
    model: str
    timeout_seconds: int
    knowledge_base_path: Path


def load_config() -> AppConfig:
    """Load optional LLM settings; the app works without an API key."""
    load_dotenv(PROJECT_DIR / ".env")
    return AppConfig(
        api_key=os.getenv("LLM_API_KEY", "").strip(),
        api_base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
        model=os.getenv("LLM_MODEL", "gpt-4o-mini").strip(),
        timeout_seconds=15,
        knowledge_base_path=PROJECT_DIR / "templates.json",
    )
