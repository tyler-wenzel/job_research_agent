import json

from langchain.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from typing_extensions import TypedDict

from server.agent.state import EmailDraft, MessagesState, outreach_from_draft
from server.agent.tools import model
from server.services.outreach_service import OutreachService
from server.models.outreach import Outreach, OutreachStatus, OutreachType


class WrittenEmail(TypedDict):
    subject: str
    body: str


writer = model.with_structured_output(WrittenEmail)


def _format_draft_message(draft: EmailDraft) -> str:
    outreach = outreach_from_draft(draft)
    return (
        f"To: {draft['to_name']} <{outreach.to_email}>\n"
        f"Subject: {outreach.subject}\n\n{outreach.body}"
    )


def _draft_payload(draft: EmailDraft) -> str:
    return json.dumps(
        {
            "status": draft["status"],
            "feedback": draft["feedback"],
            "to_name": draft["to_name"],
            "outreach": outreach_from_draft(draft).model_dump(mode="json"),
        }
    )


def draft_email_node(state: MessagesState):
    """Write a new draft from a tool call, or revise an existing draft from feedback."""

    existing = state.get("draft")

    if existing and existing["status"] == "revision":
        current = outreach_from_draft(existing)
        feedback = existing.get("feedback") or ""
        written = writer.invoke(
            [
                SystemMessage(
                    content=(
                        "Revise this job-hunt email using the feedback. "
                        "Return the subject and the body."
                    )
                ),
                HumanMessage(
                    content=(
                        f"Current email:\n{_format_draft_message(existing)}\n\n"
                        f"Feedback:\n{feedback}"
                    )
                ),
            ]
        )
        saved = OutreachService().save_email_draft(
            current.model_copy(
                update={
                    "id": None,
                    "created_at": None,
                    "gmail_draft_id": None,
                    "subject": written["subject"],
                    "body": written["body"],
                    "status": OutreachStatus.REVISION,
                }
            )
        )
        draft: EmailDraft = {
            "status": "drafted",
            "feedback": None,
            "to_name": existing["to_name"],
            "outreach": saved,
        }
        return {
            "draft": draft,
            "llm_calls": state.get("llm_calls", 0) + 1,
        }

    tool_call = next(
        call
        for call in state["messages"][-1].tool_calls
        if call["name"] == "draft_email"
    )
    args = tool_call["args"]
    written = writer.invoke(
        [
            SystemMessage(
                content="Write a short, direct job-hunt email. Return the subject and the body."
            ),
            *state["messages"][:-1],
            HumanMessage(
                content=f"Write the email to {args['name']} <{args['email']}>."
            ),
        ]
    )
    saved = OutreachService().save_email_draft(
        Outreach(
            to_email=args["email"],
            subject=written["subject"],
            body=written["body"],
            status=OutreachStatus.INITIAL,
            type=OutreachType.EMAIL,
        )
    )
    draft: EmailDraft = {
        "status": "drafted",
        "feedback": None,
        "to_name": args["name"],
        "outreach": saved,
    }
    return {
        "messages": [
            ToolMessage(content=_draft_payload(draft), tool_call_id=tool_call["id"]),
        ],
        "draft": draft,
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


def show_draft(state: MessagesState):
    """Show the draft once every tool call from this turn has a result."""

    return {"messages": [AIMessage(content=_format_draft_message(state["draft"]))]}
