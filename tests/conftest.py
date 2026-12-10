from pathlib import Path

import pytest
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_PROFILE_DIR = ROOT / "profile.example"


class FakeLLM:
    """Stands in for a real model: records its inputs and returns a canned object."""

    def __init__(self, response: BaseModel) -> None:
        self.response = response
        self.calls: list[dict] = []

    def generate(self, schema, system, user):
        self.calls.append({"schema": schema, "system": system, "user": user})
        return self.response


@pytest.fixture
def example_profile_dir() -> Path:
    return EXAMPLE_PROFILE_DIR
