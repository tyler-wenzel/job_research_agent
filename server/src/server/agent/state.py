from langchain.messages import AnyMessage
from typing import Literal
from typing_extensions import TypedDict, Annotated
import operator


class EmailContent(TypedDict):
    to_name: str
    to_email: str
    subject: str
    body: str


class EmailDraft(TypedDict):
    status: Literal["drafted", "revision", "approved"]
    feedback: str | None
    content: EmailContent


class DraftApprovalInput(TypedDict):
    status: Literal["approve", "revise"]
    feedback: str | None


class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int
    draft: EmailDraft | None
