"""Graph assembly: the only place nodes and edges are wired together."""

from langgraph.graph import END, START, StateGraph

from context_agent.llm import StructuredLLM
from context_agent.nodes import load_inputs, make_generate_response
from context_agent.state import AgentState


def build_graph(llm: StructuredLLM):
    builder = StateGraph(AgentState)

    builder.add_node("load_inputs", load_inputs)
    builder.add_node("generate_response", make_generate_response(llm))

    builder.add_edge(START, "load_inputs")
    builder.add_edge("load_inputs", "generate_response")
    builder.add_edge("generate_response", END)

    return builder.compile()
