"""
Enriches Key stakeholder + LinkedIn URL for HOT/WARM accounts [KTV].
Uses Tavily web search + Claude to find the real decision maker name.
Only writes stakeholder fields — does not overwrite hooks or status.
"""

import sys, os, requests
sys.path.insert(0, ".")

import perplexity_client
from airtable_client import update_record, extract_company_info
from dotenv import load_dotenv
import anthropic

load_dotenv()

TOKEN   = os.getenv("AIRTABLE_TOKEN")
BASE_ID = "appBajpEKe3O7RZzZ"
TABLE   = "tblxEUWhFCUH1R8pU"
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
claude = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# HOT + WARM accounts (record IDs from ICP scoring run)
TARGET_IDS = {
    "recLg41AuskskGi7h": "Technical University of Berlin",
    "reccSECQVArUgPMZ8": "Technical University of Munich (TUM)",
    "recCWK31lylaTF4BO": "National University of Singapore",
    "recdoYjNedrbmpiUM": "University of Cologne",
    "rec4V0YAiSOU7E2v5": "University of St. Gallen",
    "recOV9BLxMV3XY1fZ": "University of Freiburg",
    "recVl3cn93ZWTnjPo": "TU Wien",
    "recdJSbnHSrgQwws9": "University of Zurich",
    "recyZLjm7H28fczI6": "LMU Munich",
}

# ETH Zurich needs its record ID — fetch it by name
ETH_NAME = "ETH Zurich"


def fetch_record(record_id: str) -> dict:
    resp = requests.get(f"https://api.airtable.com/v0/{BASE_ID}/{TABLE}/{record_id}", headers=HEADERS)
    resp.raise_for_status()
    return resp.json()


def find_eth_record_id() -> str | None:
    """Searches for ETH Zurich record ID since it wasn't in original TARGET_IDS."""
    resp = requests.get(
        f"https://api.airtable.com/v0/{BASE_ID}/{TABLE}",
        headers=HEADERS,
        params={"filterByFormula": "{Name}='ETH Zurich'", "maxRecords": 1},
    )
    if resp.ok:
        records = resp.json().get("records", [])
        if records:
            return records[0]["id"]
    return None


def extract_stakeholder_with_claude(company_name: str, domain: str) -> dict:
    """Searches web for the decision maker and extracts structured info via Claude."""
    print(f"  Searching web for DM at {company_name}...")
    dm_research = perplexity_client.find_decision_maker(company_name)

    if not dm_research:
        return {}

    prompt = f"""
From the search results below, extract the most senior IT or Digital decision maker at {company_name} ({domain}).

SEARCH RESULTS:
{dm_research}

Return JSON with exactly these keys:
{{
  "name": "Full name of the person (empty string if not clearly identified as working at {company_name})",
  "role": "Their exact job title (empty string if unknown)",
  "linkedin": "Their linkedin.com/in/... URL if found verbatim in results (empty string if not found — do NOT invent)"
}}

Rules:
- Only return a person if they clearly work at {company_name} — not at other organisations
- The linkedin URL must appear literally in the search results
- If uncertain, return empty strings
"""

    response = claude.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )

    import json, re
    text = response.content[0].text
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {}


def run():
    targets = dict(TARGET_IDS)

    eth_id = find_eth_record_id()
    if eth_id:
        targets[eth_id] = ETH_NAME
    else:
        print(f"[warn] Could not find ETH Zurich record ID")

    print(f"Enriching stakeholders for {len(targets)} HOT+WARM accounts...\n")

    for rid, fallback_name in targets.items():
        try:
            raw = fetch_record(rid)
            company = extract_company_info(raw)
            name   = company.get("name") or fallback_name
            domain = (company.get("domain") or "").replace("https://", "").replace("http://", "").rstrip("/")

            existing = company.get("key_stakeholder", "")
            if existing and "/" not in existing:
                # Skip if already has a real name (not a role like "CIO / VP...")
                print(f"[skip] {name} — already has stakeholder: {existing}")
                continue

            print(f"[enrich] {name}")
            result = extract_stakeholder_with_claude(name, domain)

            fields = {}
            if result.get("name"):
                # Include role in parentheses within the name field since Stakeholder role is a singleSelect
                name_val = result["name"]
                if result.get("role"):
                    name_val = f"{result['name']} ({result['role']})"
                fields["Key stakeholder"] = name_val
                print(f"  -> {name_val}")
            if result.get("linkedin"):
                fields["LinkedIn URL"] = result["linkedin"]
                print(f"     LinkedIn: {result['linkedin']}")

            if fields:
                update_record(rid, fields)
                print(f"  ✓ Airtable updated\n")
            else:
                print(f"  - No stakeholder found\n")

        except Exception as e:
            print(f"  ✗ Error for {rid} ({fallback_name}): {e}\n")

    print("Done.")


if __name__ == "__main__":
    run()
