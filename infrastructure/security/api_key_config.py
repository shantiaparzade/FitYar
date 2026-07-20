
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "config.json"

DEFAULT_CONFIG = {
    "groq_api_key": "PASTE_YOUR_GROQ_API_KEY_HERE",
    "language": "en",
    "groq_text_model": "llama-3.3-70b-versatile",
    "groq_vision_model": "meta-llama/llama-4-scout-17b-16e-instruct"
}


@dataclass
class AppConfig:
    groq_api_key: str
    language: str = "en"
    groq_text_model: str = "llama-3.3-70b-versatile"
    groq_vision_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"

    def has_valid_api_key(self) -> bool:
        return bool(self.groq_api_key) and self.groq_api_key != "PASTE_YOUR_GROQ_API_KEY_HERE"


def ensure_config_exists() -> None:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=2), encoding="utf-8")


def load_config() -> AppConfig:
    ensure_config_exists()
    try:
        raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        raw = DEFAULT_CONFIG
        CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=2), encoding="utf-8")

    return AppConfig(
        groq_api_key=raw.get("groq_api_key", ""),
        language=raw.get("language", "en"),
        groq_text_model=raw.get("groq_text_model", DEFAULT_CONFIG["groq_text_model"]),
        groq_vision_model=raw.get("groq_vision_model", DEFAULT_CONFIG["groq_vision_model"]),
    )


def save_config(config: AppConfig) -> None:
    CONFIG_PATH.write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
