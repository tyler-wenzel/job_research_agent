import os

from dotenv import load_dotenv
from supabase import Client, create_client

from server.models.outreach import Outreach, OutreachStatus, OutreachType
from server.models.person import Person, Status

load_dotenv()


class SupabaseClient:
    def __init__(self):
        self.client: Client = create_client(
            os.environ.get("SUPABASE_URL"),
            os.environ.get("SUPABASE_SECRET_KEY"),
        )

    def get_people(
        self,
        company: str | None = None,
        status: Status | None = None,
    ):
        query = self.client.table("People").select("*")
        if company:
            query = query.eq("company", company)
        if status:
            query = query.eq("status", status)
        rows = query.execute().data
        return [Person.model_validate(row) for row in rows]

    def get_person(self, id: int):
        rows = self.client.table("People").select("*").eq("id", id).execute().data
        if not rows:
            return None
        return Person.model_validate(rows[0])

    def get_person_by_email(self, email: str):
        rows = (
            self.client.table("People")
            .select("*")
            .eq("email", email)
            .limit(1)
            .execute()
        ).data
        if not rows:
            return None
        return Person.model_validate(rows[0])

    def insert_person(self, name: str, email: str, title: str, company: str):
        person = Person(name=name, email=email, title=title, company=company)
        saved = (
            self.client.table("People")
            .insert(
                {
                    "name": person.name,
                    "email": person.email,
                    "title": person.title,
                    "company": person.company,
                    "status": person.status,
                }
            )
            .execute()
        )
        return Person.model_validate(saved.data[0])

    def update_status(self, id: int, status: Status):
        saved = (
            self.client.table("People")
            .update({"status": status})
            .eq("id", id)
            .execute()
        )
        if not saved.data:
            return None
        return Person.model_validate(saved.data[0])

    def save_outreach(
        self,
        to_email: str,
        subject: str,
        body: str,
        type: OutreachType,
        status: OutreachStatus = OutreachStatus.INITIAL,
        person_id: int | None = None,
        gmail_draft_id: str | None = None,
    ):
        outreach = Outreach(
            to_email=to_email,
            subject=subject,
            body=body,
            type=type,
            status=status,
            person_id=person_id,
            gmail_draft_id=gmail_draft_id,
        )
        saved = (
            self.client.table("Outreach")
            .insert(
                {
                    "person_id": outreach.person_id,
                    "to_email": outreach.to_email,
                    "subject": outreach.subject,
                    "body": outreach.body,
                    "status": outreach.status,
                    "type": outreach.type,
                    "gmail_draft_id": outreach.gmail_draft_id,
                }
            )
            .execute()
        )
        return Outreach.model_validate(saved.data[0])
