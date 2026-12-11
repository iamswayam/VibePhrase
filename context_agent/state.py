"""The graph's shared state.

Everything stored here is a plain type (str, list, dict, None). A checkpointer
saves the state after every step and reloads it on resume, and plain types are
the safest thing to save and load.
"""

from typing import TypedDict


class AgentState(TypedDict, total=False):
    # Inputs, supplied when the graph is invoked.
    mode: str  # a Mode value, e.g. "job_application"
    source_text: str
    instructions: str
    profile_dir: str

    # Written by load_inputs.
    profile_facts: str | None
    writing_samples: str | None

    # Written by extract_context (a ContextAnalysis as a dict).
    analysis: dict

    # Written by check_missing (a list of Question dicts).
    questions: list[dict]

    # Written by ask_user: detail name -> the user's answer.
    extra_info: dict[str, str]

    # Written by generate_response (an output model as a dict).
    result: dict