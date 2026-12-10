"""Runtime settings, read from environment variables (and an optional .env file)."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    provider: str
    model: str
    temperature: float


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        provider=os.getenv("CONTEXT_AGENT_PROVIDER", "gemini").lower(),
        model=os.getenv("CONTEXT_AGENT_MODEL", "gemini-3.8-flash"),
        temperature=float(os.getenv("CONTEXT_AGENT_TEMPERATURE", "0.7")),
    )
