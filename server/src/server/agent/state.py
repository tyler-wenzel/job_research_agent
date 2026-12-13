from langchain.messages import AnyMessage
from typing import Literal
from typing_extensions import TypedDict, Annotated
import operator

from server.models.outreach import Outreach


class EmailDraft(TypedDict):
    status: Literal["drafted", "revision", "final"]
    feedback: str | None
    to_name: str
    outreach: Outreach


def outreach_from_draft(draft: EmailDraft) -> Outreach:
    outreach = draft["outreach"]
    if isinstance(outreach, Outreach):
        return outreach
    return Outreach.model_validate(outreach)


class DraftApprovalInput(TypedDict):
    status: Literal["approve", "revise"]
    feedback: str | None


class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int
    draft: EmailDraft | None
