from server.clients.gmail_client import GmailClient
from server.clients.supabase_client import SupabaseClient
from server.models.outreach import Outreach, OutreachStatus, OutreachType


class OutreachService:
    def __init__(self):
        self.gmail_client = GmailClient()
        self.supabase_client = SupabaseClient()

    def publish_email_draft(self, outreach: Outreach):
        gmail_draft = self.gmail_client.create_draft(
            outreach.to_email, outreach.subject, outreach.body
        )
        return self.save_email_draft(
            outreach.model_copy(update={"gmail_draft_id": gmail_draft["id"]})
        )

    def save_email_draft(self, outreach: Outreach) -> Outreach:
        email = outreach.model_copy(update={"type": OutreachType.EMAIL})
        if email.id is None:
            return self.supabase_client.save_outreach(email)
        return self.supabase_client.update_outreach(email)
