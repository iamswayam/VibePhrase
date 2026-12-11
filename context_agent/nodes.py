"""Graph nodes.

A node is a plain function: it receives the current state and returns a dict
with only the keys it wants to update. LangGraph merges that dict into the state.
"""

from collections.abc import Callable
from pathlib import Path

from langgraph.types import interrupt

from context_agent.gaps import find_questions
from context_agent.llm import StructuredLLM
from context_agent.profile import Profile, load_profile
from context_agent.prompts import build_extraction_prompts, build_system_prompt, build_user_prompt
from context_agent.schemas import OUTPUT_MODELS, ContextAnalysis, Mode
from context_agent.state import AgentState


def load_inputs(state: AgentState) -> dict:
    """Read the optional profile files from disk into state."""
    profile_dir = state.get("profile_dir")
    profile = load_profile(Path(profile_dir) if profile_dir else None)
    return {"profile_facts": profile.facts, "writing_samples": profile.writing_samples}


def make_extract_context(llm: StructuredLLM) -> Callable[[AgentState], dict]:
    """LLM call: what does the source ask for, and which of it do we already have?"""

    def extract_context(state: AgentState) -> dict:
        system, user = build_extraction_prompts(
            Mode(state["mode"]),
            state["source_text"],
            state.get("instructions", ""),
            state.get("profile_facts"),
        )
        analysis = llm.generate(ContextAnalysis, system, user)
        return {"analysis": analysis.model_dump()}

    return extract_context


def check_missing(state: AgentState) -> dict:
    """Plain Python, no LLM: turn the analysis into a list of questions (possibly empty)."""
    questions = find_questions(
        mode=Mode(state["mode"]),
        instructions=state.get("instructions", ""),
        profile_facts=state.get("profile_facts"),
        analysis=ContextAnalysis.model_validate(state["analysis"]),
    )
    return {"questions": [q.model_dump() for q in questions]}


def ask_user(state: AgentState) -> dict:
    """Pause the graph, wait for the user's answers, then fold them into state.

    interrupt() saves the state through the checkpointer and stops the run. When
    the caller resumes with Command(resume=...), THIS WHOLE NODE RUNS AGAIN from
    its first line, and interrupt() now returns the resume value instead of
    pausing. So nothing with side effects may come before the interrupt() call.
    """
    questions = state["questions"]
    answers = interrupt({"questions": questions})

    updates: dict = {}
    extra_info = dict(state.get("extra_info", {}))
    for question in questions:
        answer = (answers.get(question["id"]) or "").strip()
        if not answer or answer.lower() == "skip":
            continue
        if question["kind"] == "intent":
            updates["instructions"] = answer
        elif question["kind"] == "profile":
            updates["profile_facts"] = answer
        else:
            extra_info[question["detail"]] = answer
    updates["extra_info"] = extra_info
    return updates


def make_generate_response(llm: StructuredLLM) -> Callable[[AgentState], dict]:
    """Build the generate node with the LLM bound in.

    LangGraph nodes only take state, so dependencies such as the LLM are
    supplied by closing over them in a factory like this one.
    """

    def generate_response(state: AgentState) -> dict:
        mode = Mode(state["mode"])
        profile = Profile(facts=state.get("profile_facts"), writing_samples=state.get("writing_samples"))
        result = llm.generate(
            schema=OUTPUT_MODELS[mode],
            system=build_system_prompt(mode),
            user=build_user_prompt(
                mode,
                state["source_text"],
                state.get("instructions", ""),
                profile,
                state.get("extra_info"),
            ),
        )
        return {"result": result.model_dump()}

    return generate_response