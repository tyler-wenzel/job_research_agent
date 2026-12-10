from langchain.messages import AIMessage

from server.agent.state import MessagesState
from server.clients.gmail_client import GmailClient


def gmail_draft_node(state: MessagesState):
    """Save state['draft']['content'] as a Gmail draft."""

    content = state["draft"]["content"]
    created = GmailClient().create_draft(
        to=content["to_email"],
        subject=content["subject"],
        body=content["body"],
    )
    return {
        "messages": [
            AIMessage(
                content=(
                    f"Saved Gmail draft (id: {created['id']}) to {content['to_name']} "
                    f"<{content['to_email']}> — {content['subject']}"
                )
            )
        ],
    }
