"""Minimal CLI: python -m context_agent --mode job --source job.txt"""

import argparse
import sys
from pathlib import Path

from pydantic import BaseModel

from context_agent.config import load_settings
from context_agent.llm import create_llm
from context_agent.schemas import JobApplicationEmail, Mode, RecruiterReply

MODE_FLAGS = {"job": Mode.JOB_APPLICATION, "reply": Mode.RECRUITER_REPLY}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="context_agent")
    p.add_argument("--mode", choices=MODE_FLAGS, required=True, help="job = application email, reply = recruiter reply")
    p.add_argument("--source", required=True, help="Path to a text file with the source content, or '-' for stdin")
    p.add_argument("--instructions", default="", help="What you want to communicate (required for --mode reply)")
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


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    mode = MODE_FLAGS[args.mode]

    if mode is Mode.RECRUITER_REPLY and not args.instructions.strip():
        # Temporary guard. A later step turns this into a graph-level follow-up question.
        parser.error("--instructions is required for --mode reply")

    from context_agent.graph import build_graph  # lazy: the baseline script reuses this module without LangGraph

    graph = build_graph(create_llm(load_settings()))
    final_state = graph.invoke(
        {
            "mode": mode,
            "source_text": read_source(args.source),
            "instructions": args.instructions,
            "profile_dir": args.profile_dir,
        }
    )
    print(format_result(final_state["result"]))
    return 0
