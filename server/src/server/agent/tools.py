from langchain.tools import tool
from langchain.chat_models import init_chat_model
from server.clients.hunter_client import JobTitle, Seniority
from server.models.person import Status
from server.services.people_service import PeopleService
import json

model = init_chat_model("claude-sonnet-4-6")


@tool
def find_person(name: str, company: str) -> str:
    """Find one person's email from their name and company.

    Args:
        name: The person's full name
        company: The company they work
    """
    return json.dumps(PeopleService().find_person(name=name, company=company))


@tool
def get_contacts(
    company: str,
    job_title: JobTitle,
    seniority: Seniority,
    limit: int = 5,
    offset: int = 0,
) -> str:
    """Fetch people at a company by title and seniority, including their emails.

    Use this to browse a role. To find one named person, use find_person.

    Args:
        company: The company name, such as Stripe
        job_title: One of solutions engineer, software engineer, product manager, forward deployed engineer, solutions architect, sales engineer, or ai engineer
        seniority: junior or senior, default is senior
        limit: The number of people to fetch
        offset: The number of matches to skip
    """
    return json.dumps(
        PeopleService().get_contacts(
            company=company,
            job_title=job_title,
            seniority=seniority,
            limit=limit,
            offset=offset,
        )
    )


@tool
def save_person(name: str, email: str, raw_title: str, company: str) -> str:
    """Save a person returned by get_contacts. Skips a person who is already saved.

    Args:
        name: The person's name from get_contacts
        email: The person's email from get_contacts
        raw_title: The person's raw title from get_contacts
        company: The company on that person, the domain from the search
    """
    return (
        PeopleService()
        .save_person(
            name=name,
            email=email,
            raw_title=raw_title,
            company=company,
        )
        .model_dump_json()
    )


@tool
def query_people(
    company: str | None = None,
    status: Status | None = None,
) -> str:
    """Query the people saved in the database.

    Args:
        company: Company domain to match, such as stripe.com
        status: One of Created, Contacted, Active, or Closed
    """
    return json.dumps(
        [
            person.model_dump(mode="json")
            for person in PeopleService().query_people(
                company=company,
                status=status,
            )
        ]
    )


@tool
def update_status(
    id: int,
    status: Status,
) -> str:
    """Update the status of a person in the database.

    Args:
        id: The id of the person to update
        status: One of Created, Contacted, Active, or Closed
    """
    return PeopleService().update_status(id=id, status=status).model_dump_json()


@tool
def draft_email(name: str, email: str) -> str:
    """Request an email draft to this person.

    Args:
        name: The recipient's name
        email: The recipient's email address
    """
    raise RuntimeError("draft_email is handled by draft_email_node")


# Augment the LLM with tools
tools = [find_person, get_contacts, save_person, query_people, update_status]
tools_by_name = {tool.name: tool for tool in tools}
model_with_tools = model.bind_tools([*tools, draft_email])
