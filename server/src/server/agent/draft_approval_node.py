from langchain.messages import HumanMessage
from langgraph.types import interrupt

from server.agent.state import MessagesState


def draft_approval_node(state: MessagesState) -> MessagesState:
    response = interrupt(
        "Please review the draft email and approve or request changes. If approved, return 'approved'. If changes are needed, return the changes in a list of strings."
    )
    return {"messages": [HumanMessage(content=response)]}
