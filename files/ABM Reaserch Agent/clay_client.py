import requests
from config import CLAY_API_KEY

API_URL = "https://api.clay.com/v1"
HEADERS = {
    "Authorization": f"Bearer {CLAY_API_KEY}",
    "Content-Type": "application/json",
}


def find_decision_makers(company_name: str, domain: str, roles: list[str] = None) -> list[dict]:
    """
    Ищет ЛПРов по компании через Clay People Search.
    roles — например: ["CMO", "VP Marketing", "Head of Growth", "CEO"]
    """
    if roles is None:
        roles = ["CMO", "VP Marketing", "Chief Marketing Officer",
                 "VP Growth", "Head of Marketing", "CEO", "CRO"]

    results = []
    for role in roles:
        resp = requests.post(
            f"{API_URL}/sources/people-search",
            headers=HEADERS,
            json={
                "company_domain": domain,
                "title": role,
                "limit": 3,
            }
        )
        if resp.status_code == 200:
            people = resp.json().get("data", [])
            results.extend(people)

    return _deduplicate(results)


def enrich_person(linkedin_url: str) -> dict:
    """Обогащает данные о человеке по LinkedIn URL."""
    resp = requests.post(
        f"{API_URL}/sources/linkedin-profile",
        headers=HEADERS,
        json={"linkedin_url": linkedin_url}
    )
    if resp.status_code == 200:
        return resp.json().get("data", {})
    return {}


def enrich_company(domain: str) -> dict:
    """Обогащает данные о компании."""
    resp = requests.post(
        f"{API_URL}/sources/company-search",
        headers=HEADERS,
        json={"domain": domain}
    )
    if resp.status_code == 200:
        return resp.json().get("data", {})
    return {}


def format_stakeholder(person: dict) -> str:
    """Форматирует данные ЛПРа для записи в Airtable."""
    name = f"{person.get('first_name', '')} {person.get('last_name', '')}".strip()
    title = person.get("title", "")
    linkedin = person.get("linkedin_url", "")
    email = person.get("email", "")

    parts = [p for p in [name, title, linkedin, email] if p]
    return " | ".join(parts)


def _deduplicate(people: list[dict]) -> list[dict]:
    seen, unique = set(), []
    for p in people:
        key = (p.get("first_name", ""), p.get("last_name", ""), p.get("company_domain", ""))
        if key not in seen:
            seen.add(key)
            unique.append(p)
    return unique
