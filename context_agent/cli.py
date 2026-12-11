"""Minimal CLI: python -m context_agent --mode job --source job.txt"""

import argparse
import sys
import uuid
from pathlib import Path

from pydantic import BaseModel

from context_agent.config import load_settings
from context_agent.llm import create_llm
from context_agent.schemas import OUTPUT_MODELS, JobApplicationEmail, Mode, RecruiterReply

MODE_FLAGS = {"job": Mode.JOB_APPLICATION, "reply": Mode.RECRUITER_REPLY}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="context_agent")
    p.add_argument("--mode", choices=MODE_FLAGS, required=True, help="job = application email, reply = recruiter reply")
    p.add_argument("--source", required=True, help="Path to a text file with the source content, or '-' for stdin")
    p.add_argument("--instructions", default="", help="What you want to communicate (asked for if missing in reply mode)")
    p.add_argument("--profile-dir", default="profile", help="Folder with personal_profile.md / writing_samples.md")
    return p


def read_source(arg: str) -> str:
    return sys.stdin.read() if arg == "-" else Path(arg).read_text(encoding="utf-8")


def format_result(result: BaseModel) -> str:
    """Each output is printed separately so it can be copied on its own."""
    blocks: list[str] = []
    if isinstance(result, JobApplicationEmail):
        blocks += ["--- SUBJECT ---", result.subject, "", "--- TO ---", result.recipient_email or "(none found in source)", ""]
        blocks += ["--- BODY ---", result.body]
    elif isinstance(result, RecruiterReply):
        blocks += ["--- REPLY ---", result.body]
    return "\n".join(blocks)


def ask_in_terminal(questions: list[dict]) -> dict[str, str]:
    """Show each question and collect one line per answer. Returns {question id: answer}."""
    print("\nI need a bit more information before writing:")
    answers: dict[str, str] = {}
    for question in questions:
        print(f"\n{question['text']}")
        try:
            answers[question["id"]] = input("> ")
        except EOFError:  # e.g. the source came from piped stdin, so nobody can answer
            answers[question["id"]] = "skip"
    return answers


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    mode = MODE_FLAGS[args.mode]

    # Lazy imports: the baseline script reuses this module without needing LangGraph.
    from langgraph.types import Command

    from context_agent.graph import build_graph

    graph = build_graph(create_llm(load_settings()))
    config = {"configurable": {"thread_id": uuid.uuid4().hex}}  # names this run so it can be resumed

    state = graph.invoke(
        {
            "mode": mode.value,
            "source_text": read_source(args.source),
            "instructions": args.instructions,
            "profile_dir": args.profile_dir,
        },
        config,
    )

    # While the graph is paused on a question, its output carries an "__interrupt__" entry.
    while "__interrupt__" in state:
        questions = state["__interrupt__"][0].value["questions"]
        state = graph.invoke(Command(resume=ask_in_terminal(questions)), config)

    result = OUTPUT_MODELS[mode].model_validate(state["result"])
    print(format_result(result))
    return 0