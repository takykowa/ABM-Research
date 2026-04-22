"""
Запускает researcher напрямую для Top-8 NURTURE аккаунтов [KTV].
Не требует статуса "To Research" — работает по record_id напрямую.
"""

import sys
sys.path.insert(0, ".")

from researcher import research_company
from airtable_client import update_record, extract_company_info
import requests, os
from dotenv import load_dotenv

load_dotenv()

TOKEN   = os.getenv("AIRTABLE_TOKEN")
BASE_ID = "appBajpEKe3O7RZzZ"
TABLE   = "tblxEUWhFCUH1R8pU"
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Top-8 по ICP Score (NURTURE tier)
TARGET_IDS = [
    "recdJSbnHSrgQwws9",  # University of Zurich        61
    "reccSECQVArUgPMZ8",  # TUM                         56
    "rec4V0YAiSOU7E2v5",  # University of St. Gallen    48
    "recCWK31lylaTF4BO",  # National Univ of Singapore  48
    "recLg41AuskskGi7h",  # TU Berlin                   48
    "recOV9BLxMV3XY1fZ",  # University of Freiburg      48
    "recVl3cn93ZWTnjPo",  # TU Wien                     48
    "recdoYjNedrbmpiUM",  # University of Cologne       48
    "recyZLjm7H28fczI6",  # LMU Munich                  48
]


def fetch_record(record_id: str) -> dict:
    resp = requests.get(f"https://api.airtable.com/v0/{BASE_ID}/{TABLE}/{record_id}", headers=HEADERS)
    resp.raise_for_status()
    return resp.json()


def run():
    print(f"Running researcher on {len(TARGET_IDS)} top accounts...\n")

    for i, rid in enumerate(TARGET_IDS, 1):
        try:
            raw = fetch_record(rid)
            company = extract_company_info(raw)
            name = company.get("name", rid)

            if company.get("status") == "Researched":
                print(f"[{i}/{len(TARGET_IDS)}] {name} — already Researched, skipping")
                continue

            print(f"[{i}/{len(TARGET_IDS)}] Researching: {name}")
            fields = research_company(company)
            update_record(rid, fields)
            print(f"  ✓ Done — hooks generated, status → Researched\n")

        except Exception as e:
            print(f"  ✗ Error for {rid}: {e}\n")
            continue

    print("All done.")


if __name__ == "__main__":
    run()
