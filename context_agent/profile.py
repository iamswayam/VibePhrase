"""Loads personal context from Markdown files.

Facts and writing samples are kept apart on purpose: facts are the only thing
the agent may claim about you, samples only guide tone and rhythm.
"""

from dataclasses import dataclass
from pathlib import Path

PROFILE_FILE = "personal_profile.md"
SAMPLES_FILE = "writing_samples.md"


@dataclass(frozen=True)
class Profile:
    facts: str | None = None
    writing_samples: str | None = None


def _read_optional(path: Path) -> str | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8").strip()
    return text or None


def load_profile(directory: Path | None) -> Profile:
    """No directory, missing files and empty files all yield None fields."""
    if directory is None:
        return Profile()
    return Profile(
        facts=_read_optional(directory / PROFILE_FILE),
        writing_samples=_read_optional(directory / SAMPLES_FILE),
    )
