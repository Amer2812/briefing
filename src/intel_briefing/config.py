"""Configuration and schedule-edition helpers loaded from environment variables."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


DEFAULT_TIMEZONE = "Asia/Riyadh"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"


def _parse_recipients(raw: str) -> list[str]:
    parts = [item.strip() for item in re.split(r"[,;\n]+", raw) if item.strip()]
    return parts


def _parse_float(env_name: str, default: float) -> float:
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
        return value if value > 0 else default
    except ValueError:
        return default


def _parse_int(env_name: str, default: int) -> int:
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
        return value if value > 0 else default
    except ValueError:
        return default


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Runtime configuration populated exclusively from environment variables."""

    gemini_api_key: str
    gemini_model: str
    openai_api_key: str
    openai_model: str
    gmail_sender: str
    gmail_app_password: str
    gmail_recipients: list[str]
    timezone_name: str = DEFAULT_TIMEZONE
    http_timeout: float = 15.0
    llm_timeout: float = 90.0
    max_regional_news: int = 24
    max_global_news: int = 24

    @classmethod
    def from_env(cls) -> AppConfig:
        # Gmail app passwords are often copied with spaces every 4 characters.
        raw_app_password = os.getenv("GMAIL_APP_PASSWORD", "").strip()
        cleaned_app_password = re.sub(r"\s+", "", raw_app_password)

        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
            gemini_model=os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip()
            or DEFAULT_GEMINI_MODEL,
            openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
            openai_model=os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL).strip()
            or DEFAULT_OPENAI_MODEL,
            gmail_sender=os.getenv("GMAIL_SENDER", "").strip(),
            gmail_app_password=cleaned_app_password,
            gmail_recipients=_parse_recipients(os.getenv("GMAIL_RECIPIENT", "")),
            timezone_name=os.getenv("BRIEFING_TIMEZONE", DEFAULT_TIMEZONE).strip()
            or DEFAULT_TIMEZONE,
            http_timeout=_parse_float("HTTP_TIMEOUT_SECONDS", 15.0),
            llm_timeout=_parse_float("LLM_TIMEOUT_SECONDS", 90.0),
            max_regional_news=_parse_int("MAX_REGIONAL_NEWS", 24),
            max_global_news=_parse_int("MAX_GLOBAL_NEWS", 24),
        )

    def has_llm_credentials(self) -> bool:
        return bool(self.gemini_api_key or self.openai_api_key)

    def missing_email_secrets(self) -> list[str]:
        missing: list[str] = []
        if not self.gmail_sender:
            missing.append("GMAIL_SENDER")
        if not self.gmail_app_password:
            missing.append("GMAIL_APP_PASSWORD")
        if not self.gmail_recipients:
            missing.append("GMAIL_RECIPIENT")
        return missing

    def now_pair(self) -> tuple[datetime, datetime]:
        """Return (local_riyadh_dt, utc_dt)."""
        utc_now = datetime.now(timezone.utc)
        tz = ZoneInfo(self.timezone_name)
        return utc_now.astimezone(tz), utc_now


def get_edition_label(local_dt: datetime) -> str:
    """Determine Morning / Midday / Evening edition based on Riyadh local hour."""
    hour = local_dt.hour
    if hour < 11:
        return "Morning Edition"
    if hour < 17:
        return "Midday Edition"
    return "Evening Edition"
