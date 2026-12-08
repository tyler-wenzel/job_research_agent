from typing import Literal

from server.agent.state import MessagesState


def should_redraft(
    state: MessagesState,
) -> Literal["draft_email_node", "gmail_draft_node"]:
    """Route on draft.status after human review."""

    if state["draft"]["status"] == "revision":
        return "draft_email_node"
    return "gmail_draft_node"
