import json

from langchain.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from typing_extensions import TypedDict

from server.agent.state import EmailContent, EmailDraft, MessagesState
from server.agent.tools import model


class WrittenEmail(TypedDict):
    subject: str
    body: str


writer = model.with_structured_output(WrittenEmail)


def _format_draft_message(content: EmailContent) -> str:
    return (
        f"To: {content['to_name']} <{content['to_email']}>\n"
        f"Subject: {content['subject']}\n\n{content['body']}"
    )


def draft_email_node(state: MessagesState):
    """Write a new draft from a tool call, or revise an existing draft from feedback."""

    existing = state.get("draft")

    if existing and existing["status"] == "revision":
        content = existing["content"]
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
                        f"Current email:\n{_format_draft_message(content)}\n\n"
                        f"Feedback:\n{feedback}"
                    )
                ),
            ]
        )
        updated_content: EmailContent = {
            **content,
            "subject": written["subject"],
            "body": written["body"],
        }
        draft: EmailDraft = {
            "status": "drafted",
            "feedback": None,
            "content": updated_content,
        }
        return {
            "messages": [AIMessage(content=_format_draft_message(updated_content))],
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
    content: EmailContent = {
        "to_name": args["name"],
        "to_email": args["email"],
        "subject": written["subject"],
        "body": written["body"],
    }
    draft: EmailDraft = {
        "status": "drafted",
        "feedback": None,
        "content": content,
    }
    return {
        "messages": [
            ToolMessage(content=json.dumps(draft), tool_call_id=tool_call["id"]),
            AIMessage(content=_format_draft_message(content)),
        ],
        "draft": draft,
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
