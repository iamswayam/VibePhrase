"""Graph nodes.

A node is a plain function: it receives the current state and returns a dict
with only the keys it wants to update. LangGraph merges that dict into the state.
"""

from collections.abc import Callable
from pathlib import Path

from context_agent.llm import StructuredLLM
from context_agent.profile import load_profile
from context_agent.prompts import build_system_prompt, build_user_prompt
from context_agent.schemas import OUTPUT_MODELS
from context_agent.state import AgentState


def load_inputs(state: AgentState) -> dict:
    """Read the optional profile files from disk into state."""
    profile_dir = state.get("profile_dir")
    return {"profile": load_profile(Path(profile_dir) if profile_dir else None)}


def make_generate_response(llm: StructuredLLM) -> Callable[[AgentState], dict]:
    """Build the generate node with the LLM bound in.

    LangGraph nodes only take state, so dependencies such as the LLM are
    supplied by closing over them in a factory like this one.
    """

    def generate_response(state: AgentState) -> dict:
        mode = state["mode"]
        result = llm.generate(
            schema=OUTPUT_MODELS[mode],
            system=build_system_prompt(mode),
            user=build_user_prompt(
                mode,
                state["source_text"],
                state.get("instructions", ""),
                state["profile"],
            ),
        )
        return {"result": result}

    return generate_response
