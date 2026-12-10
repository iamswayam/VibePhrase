"""Runs the real LangGraph graph with a fake LLM. Skipped if langgraph is not installed."""

import pytest

pytest.importorskip("langgraph")

from context_agent.graph import build_graph  # noqa: E402
from context_agent.schemas import JobApplicationEmail, Mode, RecruiterReply  # noqa: E402
from tests.conftest import FakeLLM  # noqa: E402


def test_job_mode_end_to_end(example_profile_dir):
    fake = FakeLLM(JobApplicationEmail(subject="Backend role", recipient_email="a@b.example", body="Hi"))
    graph = build_graph(fake)

    state = graph.invoke(
        {
            "mode": Mode.JOB_APPLICATION,
            "source_text": "Backend dev, email a@b.example",
            "instructions": "",
            "profile_dir": str(example_profile_dir),
        }
    )

    assert state["result"].subject == "Backend role"
    assert state["profile"].facts is not None  # load_inputs wrote it
    assert len(fake.calls) == 1
    assert fake.calls[0]["schema"] is JobApplicationEmail
    assert "FastAPI" in fake.calls[0]["user"]


def test_reply_mode_without_profile_dir():
    fake = FakeLLM(RecruiterReply(body="Thanks, not for me."))
    graph = build_graph(fake)

    state = graph.invoke({"mode": Mode.RECRUITER_REPLY, "source_text": "Hello", "instructions": "Decline"})

    assert state["result"].body.startswith("Thanks")
    assert state["profile"].facts is None
    assert fake.calls[0]["schema"] is RecruiterReply
    assert "Make no personal claims" in fake.calls[0]["user"]
