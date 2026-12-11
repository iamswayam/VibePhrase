"""Graph assembly: the only place nodes and edges are wired together."""

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from context_agent.llm import StructuredLLM
from context_agent.nodes import (
    ask_user,
    check_missing,
    load_inputs,
    make_extract_context,
    make_generate_response,
)
from context_agent.state import AgentState


def route_after_check(state: AgentState) -> str:
    """Router for the conditional edge. Reads one field and decides; it does no thinking."""
    return "ask_user" if state.get("questions") else "generate_response"


def build_graph(llm: StructuredLLM, checkpointer: BaseCheckpointSaver | None = None):
    builder = StateGraph(AgentState)

    # Node names must not equal a state key, so none of these clash with AgentState.
    builder.add_node("load_inputs", load_inputs)
    builder.add_node("extract_context", make_extract_context(llm))
    builder.add_node("check_missing", check_missing)
    builder.add_node("ask_user", ask_user)
    builder.add_node("generate_response", make_generate_response(llm))

    builder.add_edge(START, "load_inputs")
    builder.add_edge("load_inputs", "extract_context")
    builder.add_edge("extract_context", "check_missing")
    builder.add_conditional_edges(
        "check_missing",
        route_after_check,
        {"ask_user": "ask_user", "generate_response": "generate_response"},
    )
    builder.add_edge("ask_user", "generate_response")
    builder.add_edge("generate_response", END)

    # interrupt() cannot pause without a checkpointer. In memory for now; step 4 swaps in SQLite.
    return builder.compile(checkpointer=checkpointer or InMemorySaver())