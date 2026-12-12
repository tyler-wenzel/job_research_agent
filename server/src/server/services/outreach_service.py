from server.clients.gmail_client import GmailClient
from server.clients.supabase_client import SupabaseClient
from server.models.outreach import OutreachStatus, OutreachType


class OutreachService:
    def __init__(self):
        self.gmail_client = GmailClient()
        self.supabase_client = SupabaseClient()

    def create_email_draft(
        self,
        to_email: str,
        subject: str,
        body: str,
        status: OutreachStatus = OutreachStatus.INITIAL,
    ):
        gmail_draft = self.gmail_client.create_draft(to_email, subject, body)
        outreach = self.supabase_client.save_outreach(
            to_email=to_email,
            subject=subject,
            body=body,
            type=OutreachType.EMAIL,
            gmail_draft_id=gmail_draft["id"],
            status=status,
        )
        return outreach
