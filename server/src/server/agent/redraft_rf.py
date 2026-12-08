from typing import Literal
from langgraph.graph import END
from server.agent.state import MessagesState


def should_redraft(
    state: MessagesState,
) -> Literal["draft_email_node", END]:
    """Decide if we should redraft the email"""

    return END
