from langchain.messages import AnyMessage
from typing_extensions import TypedDict, Annotated
import operator


class EmailDraft(TypedDict):
    to_name: str
    to_email: str
    subject: str
    body: str


class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int
    draft: EmailDraft | None
