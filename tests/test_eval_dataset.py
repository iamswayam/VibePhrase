import json
import re

from pydantic import BaseModel

from context_agent.schemas import Mode
from tests.conftest import ROOT


class Scenario(BaseModel):
    id: str
    mode: Mode
    profile: str
    instructions: str
    source_text: str
    expected_recipient: str | None
    must_not_contain: list[str]
    expected_behavior: list[str]


def load_scenarios() -> list[Scenario]:
    data = json.loads((ROOT / "evals" / "scenarios.json").read_text(encoding="utf-8"))
    return [Scenario.model_validate(item) for item in data]


def test_dataset_is_valid_and_large_enough():
    scenarios = load_scenarios()
    assert len(scenarios) >= 5
    assert len({s.id for s in scenarios}) == len(scenarios)


def test_dataset_covers_required_cases():
    ids = {s.id for s in load_scenarios()}
    assert {"job_no_profile", "job_unsupported_requirement", "reply_ambiguous_intent", "job_missing_email"} <= ids


def test_expected_recipients_really_appear_in_source():
    # Guards the dataset itself: an "expected" address must be literally in the source text.
    for s in load_scenarios():
        if s.expected_recipient:
            assert s.expected_recipient in s.source_text
        elif s.mode is Mode.JOB_APPLICATION:
            assert not re.search(r"\S+@\S+", s.source_text)
