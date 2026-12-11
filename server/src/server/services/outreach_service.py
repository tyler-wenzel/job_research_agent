from server.clients.gmail_client import GmailClient
from server.clients.supabase_client import SupabaseClient
from server.models.outreach import OutreachStatus, OutreachType


class OutreachService:
    def __init__(self):
        self.gmail_client = GmailClient()
        self.supabase_client = SupabaseClient()

    def _create_outreach_draft(self, to: str, subject: str, body: str):
        return self.gmail_client.create_draft(to, subject, body)

    def save_outreach(
        self,
        to_email: str,
        subject: str,
        body: str,
        type: OutreachType,
        gmail_draft_id: str,
    ):
        person = self.supabase_client.get_person_by_email(to_email)
        person_id = person.id if person else None
        return self.supabase_client.save_outreach(
            to_email,
            subject,
            body,
            type,
            person_id=person_id,
            gmail_draft_id=gmail_draft_id,
        )

    def create_email_draft(
        self,
        to_email: str,
        subject: str,
        body: str,
        status: OutreachStatus = OutreachStatus.INITIAL,
    ):
        email_draft = self.gmail_client.create_draft(to_email, subject, body)
        outreach = self.save_outreach(
            to_email=email_draft.to,
            subject=email_draft.subject,
            body=email_draft.body,
            type=OutreachType.EMAIL,
            gmail_draft_id=email_draft.id,
        )
        return outreach
