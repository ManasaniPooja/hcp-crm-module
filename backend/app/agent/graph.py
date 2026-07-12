from typing import Annotated, TypedDict, List

from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from .llm import get_agent_llm
from .tools import ALL_TOOLS

SYSTEM_PROMPT = """You are the AI assistant inside an AI-first CRM's HCP
(Healthcare Professional) module. Field sales reps talk to you conversationally
to log interactions with doctors/HCPs, edit past entries, check a HCP's
history, schedule follow-ups, and run compliance checks.

Guidelines:
- If the rep describes a visit/call in free text, call log_interaction.
- If they ask to change something already logged, call edit_interaction.
- If they ask what happened last time with someone, call get_hcp_history.
- If they mention a next step / reminder, call schedule_followup.
- If content sounds like it may cross a regulatory line (off-label claims,
  guaranteed outcomes), proactively call check_compliance.
- Always confirm back to the rep in plain, concise language what you did.
- Ask a clarifying question only if you truly cannot proceed without it.
"""


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]


def _build_graph():
    llm = get_agent_llm().bind_tools(ALL_TOOLS)

    def agent_node(state: AgentState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        response = llm.invoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(ALL_TOOLS)

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = _build_graph()
    return _compiled_graph
