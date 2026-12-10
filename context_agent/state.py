"""The graph's shared state."""

from typing import TypedDict

from pydantic import BaseModel

from context_agent.profile import Profile
from context_agent.schemas import Mode


class AgentState(TypedDict, total=False):
    # Inputs, supplied when the graph is invoked.
    mode: Mode
    source_text: str
    instructions: str
    profile_dir: str

    # Written by nodes.
    profile: Profile
    result: BaseModel
