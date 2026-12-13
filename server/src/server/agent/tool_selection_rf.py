from typing import Literal
from langgraph.graph import END
from server.agent.state import MessagesState


def select_tool(
    state: MessagesState,
) -> (
    Literal["tool_node", "draft_email_node", END]
    | list[Literal["tool_node", "draft_email_node"]]
):
    """Decide if we should continue the loop or stop based upon whether the LLM made a tool call"""

    messages = state["messages"]
    last_message = messages[-1]

    if not last_message.tool_calls:
        return END

    print(last_message.tool_calls)
    has_draft = any(call["name"] == "draft_email" for call in last_message.tool_calls)
    has_other = any(call["name"] != "draft_email" for call in last_message.tool_calls)
    if has_draft and has_other:
        return ["tool_node", "draft_email_node"]
    if has_draft:
        return "draft_email_node"
    return "tool_node"


def after_tools(state: MessagesState) -> Literal["llm_call", "show_draft"]:
    """Join the draft when this same reply also requested one."""

    for message in reversed(state["messages"]):
        tool_calls = getattr(message, "tool_calls", None)
        if tool_calls:
            if any(call["name"] == "draft_email" for call in tool_calls):
                return "show_draft"
            return "llm_call"
    return "llm_call"
