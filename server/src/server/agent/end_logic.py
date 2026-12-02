from typing import Literal
from langgraph.graph import END
from server.agent.state import MessagesState


def should_continue(
    state: MessagesState,
) -> Literal["tool_node", "draft_email_node", END]:
    """Decide if we should continue the loop or stop based upon whether the LLM made a tool call"""

    messages = state["messages"]
    last_message = messages[-1]

    # If the LLM makes a tool call, then perform an action
    if last_message.tool_calls:
        print(last_message.tool_calls)
        if any(call["name"] == "draft_email" for call in last_message.tool_calls):
            return "draft_email_node"
        return "tool_node"

    # Otherwise, we stop (reply to the user)
    return END
