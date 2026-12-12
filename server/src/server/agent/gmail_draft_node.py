from langchain.messages import AIMessage

from server.agent.state import MessagesState
from server.services.outreach_service import OutreachService


def gmail_draft_node(state: MessagesState):
    """Save state['draft']['content'] as a Gmail draft."""

    content = state["draft"]["content"]
    outreach = OutreachService().create_email_draft(
        to_email=content["to_email"],
        subject=content["subject"],
        body=content["body"],
    )
    return {
        "messages": [
            AIMessage(
                content=(
                    f"Saved Gmail draft (id: {outreach.id}) to {content['to_name']} "
                    f"<{content['to_email']}> — {content['subject']}"
                )
            )
        ],
    }
