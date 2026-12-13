from langchain.messages import AIMessage

from server.agent.state import MessagesState, outreach_from_draft
from server.services.outreach_service import OutreachService


def gmail_draft_node(state: MessagesState):
    """Create a Gmail draft for the approved outreach row."""

    draft = state["draft"]
    saved = OutreachService().publish_email_draft(outreach_from_draft(draft))
    return {
        "draft": {**draft, "outreach": saved},
        "messages": [
            AIMessage(
                content=(
                    f"Saved Gmail draft (id: {saved.gmail_draft_id}) to {draft['to_name']} "
                    f"<{saved.to_email}> — {saved.subject}"
                )
            )
        ],
    }
