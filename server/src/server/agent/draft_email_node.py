import json

from langchain.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from typing_extensions import TypedDict

from server.agent.state import EmailDraft, MessagesState
from server.agent.tools import model


class WrittenEmail(TypedDict):
    subject: str
    body: str


writer = model.with_structured_output(WrittenEmail)


def draft_email_node(state: MessagesState):
    """LLM writes the email for a draft_email tool call"""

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
    draft: EmailDraft = {
        "to_name": args["name"],
        "to_email": args["email"],
        "subject": written["subject"],
        "body": written["body"],
    }
    return {
        "messages": [
            ToolMessage(content=json.dumps(draft), tool_call_id=tool_call["id"]),
            AIMessage(
                content=f"To: {draft['to_name']} <{draft['to_email']}>\nSubject: {draft['subject']}\n\n{draft['body']}"
            ),
        ],
        "draft": draft,
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
