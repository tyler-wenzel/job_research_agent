from langchain.messages import HumanMessage
from langgraph.types import interrupt

from server.agent.state import (
    DraftApprovalInput,
    EmailDraft,
    MessagesState,
    outreach_from_draft,
)
from server.models.outreach import OutreachStatus
from server.services.outreach_service import OutreachService


def draft_approval_node(state: MessagesState):
    response: DraftApprovalInput = interrupt(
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
        saved = OutreachService().save_email_draft(
            outreach_from_draft(existing).model_copy(
                update={"status": OutreachStatus.FINAL}
            )
        )
        draft = {
            **existing,
            "status": "final",
            "feedback": None,
            "outreach": saved,
        }
        message_content = "approve"

    return {
        "draft": draft,
        "messages": [HumanMessage(content=message_content)],
    }
