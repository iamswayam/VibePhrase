"""Runs the real LangGraph graph with a fake LLM. Skipped if langgraph is not installed."""

import pytest

pytest.importorskip("langgraph.graph")

from langgraph.types import Command  # noqa: E402

from context_agent.graph import build_graph  # noqa: E402
from context_agent.schemas import (  # noqa: E402
    ContextAnalysis,
    JobApplicationEmail,
    RecruiterReply,
    RequestedDetail,
)
from tests.conftest import FakeLLM  # noqa: E402

EMAIL = JobApplicationEmail(subject="Backend role", recipient_email="a@b.example", body="Hi")
REPLY = RecruiterReply(body="Thanks, not for me.")
NOTHING_REQUESTED = ContextAnalysis(ask_summary="A job post.", requested_details=[])


def config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def test_job_without_questions_runs_straight_through(example_profile_dir):
    fake = FakeLLM({ContextAnalysis: NOTHING_REQUESTED, JobApplicationEmail: EMAIL})
    graph = build_graph(fake)

    state = graph.invoke(
        {"mode": "job_application", "source_text": "Backend dev", "instructions": "", "profile_dir": str(example_profile_dir)},
        config("t1"),
    )

    assert "__interrupt__" not in state
    assert state["result"]["subject"] == "Backend role"
    assert state["profile_facts"] is not None  # load_inputs wrote it
    assert fake.schemas_called == [ContextAnalysis, JobApplicationEmail]
    assert "FastAPI" in fake.calls[1]["user"]


def test_reply_without_instructions_pauses_then_resumes():
    fake = FakeLLM({ContextAnalysis: NOTHING_REQUESTED, RecruiterReply: REPLY})
    graph = build_graph(fake)
    cfg = config("t2")

    paused = graph.invoke({"mode": "recruiter_reply", "source_text": "Hello", "instructions": ""}, cfg)

    assert "__interrupt__" in paused
    questions = paused["__interrupt__"][0].value["questions"]
    assert [q["id"] for q in questions] == ["intent"]
    assert "result" not in paused  # generation has not happened yet
    assert fake.schemas_called == [ContextAnalysis]

    done = graph.invoke(Command(resume={"intent": "Decline politely"}), cfg)

    assert "__interrupt__" not in done
    assert done["result"]["body"].startswith("Thanks")
    # Resuming continued from the pause. It did not re-run extraction.
    assert fake.schemas_called == [ContextAnalysis, RecruiterReply]
    assert "<instructions>\nDecline politely\n</instructions>" in fake.calls[1]["user"]


def test_requested_detail_is_asked_and_answer_reaches_the_prompt():
    analysis = ContextAnalysis(
        ask_summary="Recruiter wants salary details.",
        requested_details=[RequestedDetail(detail="expected CTC", supporting_quote=None)],
    )
    fake = FakeLLM({ContextAnalysis: analysis, RecruiterReply: REPLY})
    graph = build_graph(fake)
    cfg = config("t3")

    paused = graph.invoke({"mode": "recruiter_reply", "source_text": "Share your CTC", "instructions": "Interested."}, cfg)
    assert [q["detail"] for q in paused["__interrupt__"][0].value["questions"]] == ["expected CTC"]

    graph.invoke(Command(resume={"detail_1": "14 LPA"}), cfg)

    assert "<additional_info>\n- expected CTC: 14 LPA\n</additional_info>" in fake.calls[-1]["user"]


def test_skipped_answer_adds_nothing():
    analysis = ContextAnalysis(
        ask_summary="Recruiter wants salary details.",
        requested_details=[RequestedDetail(detail="expected CTC", supporting_quote=None)],
    )
    fake = FakeLLM({ContextAnalysis: analysis, RecruiterReply: REPLY})
    graph = build_graph(fake)
    cfg = config("t4")

    graph.invoke({"mode": "recruiter_reply", "source_text": "Share your CTC", "instructions": "Interested."}, cfg)
    graph.invoke(Command(resume={"detail_1": "skip"}), cfg)

    assert "<additional_info>" not in fake.calls[-1]["user"]


def test_job_without_profile_uses_the_background_the_user_types():
    fake = FakeLLM({ContextAnalysis: NOTHING_REQUESTED, JobApplicationEmail: EMAIL})
    graph = build_graph(fake)
    cfg = config("t5")

    paused = graph.invoke({"mode": "job_application", "source_text": "Python dev job", "instructions": ""}, cfg)
    assert [q["id"] for q in paused["__interrupt__"][0].value["questions"]] == ["profile"]

    graph.invoke(Command(resume={"profile": "Three years of Python."}), cfg)

    assert "<profile>\nThree years of Python.\n</profile>" in fake.calls[-1]["user"]


def test_two_runs_on_different_threads_do_not_mix():
    fake = FakeLLM({ContextAnalysis: NOTHING_REQUESTED, RecruiterReply: REPLY})
    graph = build_graph(fake)

    graph.invoke({"mode": "recruiter_reply", "source_text": "A", "instructions": ""}, config("one"))
    graph.invoke({"mode": "recruiter_reply", "source_text": "B", "instructions": ""}, config("two"))
    graph.invoke(Command(resume={"intent": "Decline"}), config("two"))

    assert graph.get_state(config("one")).next == ("ask_user",)  # still paused
    assert graph.get_state(config("two")).next == ()  # finished