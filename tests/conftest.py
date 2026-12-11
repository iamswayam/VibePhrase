from pathlib import Path

import pytest
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_PROFILE_DIR = ROOT / "profile.example"


class FakeLLM:
    """Stands in for a real model: records its inputs and returns a canned object per schema."""

    def __init__(self, responses: dict[type[BaseModel], BaseModel]) -> None:
        self.responses = responses
        self.calls: list[dict] = []

    def generate(self, schema, system, user):
        self.calls.append({"schema": schema, "system": system, "user": user})
        return self.responses[schema]

    @property
    def schemas_called(self) -> list[type[BaseModel]]:
        return [call["schema"] for call in self.calls]


@pytest.fixture
def example_profile_dir() -> Path:
    return EXAMPLE_PROFILE_DIR