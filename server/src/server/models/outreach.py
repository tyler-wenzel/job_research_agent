from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel


class OutreachStatus(StrEnum):
    INITIAL = "initial"
    REVISION = "revision"
    FINAL = "final"


class OutreachType(StrEnum):
    EMAIL = "email"
    DM = "dm"


class Outreach(BaseModel):
    id: int | None = None
    created_at: datetime | None = None
    person_id: int | None = None
    to_email: str
    subject: str
    body: str
    status: OutreachStatus = OutreachStatus.INITIAL
    type: OutreachType
    gmail_draft_id: str | None = None
