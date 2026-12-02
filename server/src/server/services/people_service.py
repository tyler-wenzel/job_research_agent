from server.clients.findymail_client import FindymailClient
from server.clients.hunter_client import HunterClient, JobTitle, Seniority
from server.clients.supabase_client import SupabaseClient
from server.models.person import SaveResult, Status, UpdateResult


class PeopleService:
    def __init__(self):
        self.hunter_client = HunterClient()
        self.supabase_client = SupabaseClient()
        self.findymail_client = FindymailClient()

    def get_people_from_company(
        self, company_name: str, job_titles: list[str], limit: int
    ):
        employees = self.findymail_client.search_employees(
            website=company_name,
            job_titles=job_titles,
            count=limit,
        )
        return [
            self.findymail_client.find_email(
                name=employee["name"],
                domain=employee.get("companyWebsite") or company_name,
            )
            for employee in employees
        ]

    def get_contacts(
        self,
        company: str,
        job_title: JobTitle | None = None,
        seniority: Seniority | None = None,
        limit: int = 5,
        offset: int = 0,
    ):
        match = self.hunter_client.find_domain(company)
        if not match:
            return {"error": "no domain found", "company": company}

        domain = match["domain"]
        print(domain)
        people = self.hunter_client.domain_search(
            domain=domain,
            job_title=job_title,
            seniority=seniority,
            limit=limit,
            offset=offset,
        )
        for person in people:
            person["company"] = domain
        return people

    def find_person(self, name: str, company: str):
        match = self.hunter_client.find_domain(company)
        domain = match["domain"] if match else company

        result = self.findymail_client.find_email(name=name, domain=domain)
        if result.get("error"):
            return {"error": result["error"], "name": name, "company": domain}

        contact = result.get("contact") or {}
        email = contact.get("email")
        if not email:
            return {"error": "no email found", "name": name, "company": domain}

        return {
            "name": contact.get("name") or name,
            "email": email,
            "company": contact.get("domain") or domain,
        }

    def save_person(self, name: str, email: str, raw_title: str, company: str):
        existing = self.supabase_client.get_person_by_email(email)
        if existing:
            return SaveResult(saved=False, reason="already_stored", person=existing)

        person = self.supabase_client.insert_person(
            name=name,
            email=email,
            title=raw_title,
            company=company,
        )
        return SaveResult(saved=True, person=person)

    def query_people(
        self,
        company: str | None = None,
        status: Status | None = None,
    ):
        return self.supabase_client.get_people(
            company=company,
            status=status,
        )

    def update_status(self, id: int, status: Status):
        existing = self.supabase_client.get_person(id)
        if not existing:
            return UpdateResult(updated=False, reason="not_found")

        person = self.supabase_client.update_status(id=id, status=status)
        if not person:
            return UpdateResult(updated=False, reason="not_found")

        return UpdateResult(
            updated=True,
            field="status",
            previous_value=existing.status,
            person=person,
        )
