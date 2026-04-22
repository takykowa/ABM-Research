import requests
from typing import Optional
from config import AIRTABLE_BASE_ID, AIRTABLE_TABLE_ID, STATUS_TO_RESEARCH

# Airtable Personal Access Token — добавьте в .env как AIRTABLE_TOKEN
import os
from dotenv import load_dotenv
load_dotenv()

AIRTABLE_TOKEN = os.getenv("AIRTABLE_TOKEN")
BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
HEADERS = {"Authorization": f"Bearer {AIRTABLE_TOKEN}", "Content-Type": "application/json"}


def get_companies_to_research() -> list[dict]:
    """Возвращает все записи со статусом 'To Research'."""
    params = {"filterByFormula": f"{{Status}}='{STATUS_TO_RESEARCH}'"}
    resp = requests.get(BASE_URL, headers=HEADERS, params=params)
    resp.raise_for_status()
    return resp.json().get("records", [])


def get_all_companies() -> list[dict]:
    """Возвращает все записи из таблицы."""
    records, offset = [], None
    while True:
        params = {"offset": offset} if offset else {}
        resp = requests.get(BASE_URL, headers=HEADERS, params=params)
        resp.raise_for_status()
        data = resp.json()
        records.extend(data.get("records", []))
        offset = data.get("offset")
        if not offset:
            break
    return records


def update_record(record_id: str, fields: dict) -> dict:
    """Обновляет поля одной записи."""
    resp = requests.patch(
        f"{BASE_URL}/{record_id}",
        headers=HEADERS,
        json={"fields": fields}
    )
    resp.raise_for_status()
    return resp.json()


def extract_company_info(record: dict) -> dict:
    """Извлекает нужные поля из записи Airtable."""
    f = record.get("fields", {})
    return {
        "record_id": record["id"],
        "name": f.get("Name", ""),
        "domain": f.get("Domain", ""),
        "linkedin_url": f.get("LinkedIn URL", ""),
        "key_stakeholder": f.get("Key stakeholder", ""),
        "stakeholder_role": f.get("Stakeholder role", ""),
        "region": f.get("Region", ""),
        "status": f.get("Status", ""),
    }
