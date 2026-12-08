from langchain.messages import HumanMessage
from langgraph.types import interrupt

from server.agent.state import EmailDraft, MessagesState


def draft_approval_node(state: MessagesState):
    # When resumed, this is the dict from Command(resume=...) in the harness:
    # {"status": "approve"|"revise", "feedback": str | None}
    response = interrupt(
        "Please review the draft email. Reply 'approve' or 'revise'."
    )

    existing = state["draft"]
    harness_status = response["status"]
    feedback = response.get("feedback")

    if harness_status == "revise":
        draft: EmailDraft = {
            **existing,
            "status": "revision",
            "feedback": feedback,
        }
        message_content = feedback or "revise"
    else:
        draft = {
            **existing,
            "status": "approved",
            "feedback": None,
        }
        message_content = "approve"

    return {
        "draft": draft,
        "messages": [HumanMessage(content=message_content)],
    }
