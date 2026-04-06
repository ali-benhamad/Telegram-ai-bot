"""
Centralized configuration for Telegram AI Bot.

Loads and validates environment variables, defines available AI models,
and provides global settings for rate limiting, conversation history, etc.
"""

import os
import sys
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AIModel:
    """Represents an available AI model."""
    id: str
    name: str
    description: str
    emoji: str


# ── Available AI Models ──────────────────────────────────────────────────────
AVAILABLE_MODELS: list[AIModel] = [
    AIModel(
        id="mistralai/mixtral-8x7b-instruct",
        name="Mixtral 8x7B",
        description="Fast & versatile — great for most tasks",
        emoji="⚡",
    ),
    AIModel(
        id="meta-llama/llama-3.1-8b-instruct:free",
        name="Llama 3.1 8B",
        description="Meta's latest — strong reasoning",
        emoji="🦙",
    ),
    AIModel(
        id="google/gemma-2-9b-it:free",
        name="Gemma 2 9B",
        description="Google's model — concise & accurate",
        emoji="💎",
    ),
]

DEFAULT_MODEL_ID = AVAILABLE_MODELS[0].id


def get_model_by_id(model_id: str) -> AIModel | None:
    """Look up a model by its OpenRouter ID."""
    return next((m for m in AVAILABLE_MODELS if m.id == model_id), None)


# ── Environment Configuration ────────────────────────────────────────────────

@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    # Required
    telegram_token: str = ""
    openrouter_api_key: str = ""

    # AI behaviour
    system_prompt: str = (
        "You are a helpful, concise, and friendly AI assistant on Telegram. "
        "Reply in the same language the user writes in. "
        "Use Markdown formatting when it improves readability."
    )
    default_model: str = DEFAULT_MODEL_ID
    max_tokens: int = 1024
    temperature: float = 0.7

    # Conversation history
    max_history_messages: int = 20
    history_ttl_minutes: int = 60

    # Rate limiting
    rate_limit_messages: int = 20
    rate_limit_window_seconds: int = 60

    # Logging
    log_level: str = "INFO"

    def validate(self) -> None:
        """Ensure required settings are present."""
        errors: list[str] = []
        if not self.telegram_token:
            errors.append("TELEGRAM_TOKEN is missing")
        if not self.openrouter_api_key:
            errors.append("OPENROUTER_API_KEY is missing")
        if errors:
            for e in errors:
                print(f"❌ Configuration error: {e}")
            sys.exit(1)


def load_settings() -> Settings:
    """Load settings from environment variables."""
    settings = Settings(
        telegram_token=os.getenv("TELEGRAM_TOKEN", ""),
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
        system_prompt=os.getenv(
            "SYSTEM_PROMPT",
            Settings.system_prompt,
        ),
        default_model=os.getenv("DEFAULT_MODEL", DEFAULT_MODEL_ID),
        max_tokens=int(os.getenv("MAX_TOKENS", "1024")),
        temperature=float(os.getenv("TEMPERATURE", "0.7")),
        max_history_messages=int(os.getenv("MAX_HISTORY", "20")),
        history_ttl_minutes=int(os.getenv("HISTORY_TTL_MINUTES", "60")),
        rate_limit_messages=int(os.getenv("RATE_LIMIT_MESSAGES", "20")),
        rate_limit_window_seconds=int(os.getenv("RATE_LIMIT_WINDOW", "60")),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )
    settings.validate()
    return settings
