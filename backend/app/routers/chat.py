from fastapi import APIRouter
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from .. import schemas
from ..agent.graph import get_graph

router = APIRouter(prefix="/api/chat", tags=["chat"])


def _history_to_messages(history: list[dict] | None):
    messages = []
    for turn in history or []:
        role = turn.get("role")
        content = turn.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    return messages


@router.post("/", response_model=schemas.ChatMessageOut)
def chat(payload: schemas.ChatMessageIn):
    graph = get_graph()
    messages = _history_to_messages(payload.history) + [HumanMessage(content=payload.message)]

    result = graph.invoke({"messages": messages})
    out_messages = result["messages"]

    tool_calls = []
    for m in out_messages:
        if isinstance(m, ToolMessage):
            tool_calls.append({"tool": m.name, "result": m.content})

    final_ai = next(
        (m for m in reversed(out_messages) if isinstance(m, AIMessage) and m.content),
        None,
    )
    reply = final_ai.content if final_ai else "Done."

    return schemas.ChatMessageOut(reply=reply, session_id=payload.session_id, tool_calls=tool_calls)
