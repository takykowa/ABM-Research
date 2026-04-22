"""
Airtable sync [KTV] — mapped to actual base schema.
Base: appBajpEKe3O7RZzZ  Table: tblxEUWhFCUH1R8pU
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

_TOKEN    = os.getenv("AIRTABLE_TOKEN")
_BASE_ID  = os.getenv("AIRTABLE_BASE_ID", "appBajpEKe3O7RZzZ")
_TABLE_ID = os.getenv("AIRTABLE_TABLE_ID", "tblxEUWhFCUH1R8pU")
_BASE_URL = f"https://api.airtable.com/v0/{_BASE_ID}/{_TABLE_ID}"
_HEADERS  = {
    "Authorization":  f"Bearer {_TOKEN}",
    "Content-Type":   "application/json",
}


# ── Read ──────────────────────────────────────────────────────────────────────

def get_all_accounts() -> list[dict]:
    records, offset = [], None
    while True:
        params = {"offset": offset} if offset else {}
        resp = requests.get(_BASE_URL, headers=_HEADERS, params=params)
        resp.raise_for_status()
        data = resp.json()
        records.extend([_flatten(r) for r in data.get("records", [])])
        offset = data.get("offset")
        if not offset:
            break
    return records


def get_accounts_by_status(status: str) -> list[dict]:
    params = {"filterByFormula": f"{{Status}}='{status}'"}
    resp = requests.get(_BASE_URL, headers=_HEADERS, params=params)
    resp.raise_for_status()
    return [_flatten(r) for r in resp.json().get("records", [])]


def _flatten(rec: dict) -> dict:
    f = rec.get("fields", {})
    return {
        "record_id":          rec["id"],
        # Identity
        "name":               f.get("Name", ""),
        "domain":             f.get("Domain", ""),
        "region":             f.get("Region", ""),
        "partner_alignment":  f.get("Partner/Alignment", ""),
        "focus":              f.get("Focus", ""),
        "comment":            f.get("Comment", ""),
        # Structured ICP fields (already enriched)
        "canvas_user":        f.get("Canvas user", False),        # bool
        "constructor_fit":    f.get("Constructor fit", []),       # ["Tech","Knowledge","Capital"]
        "regulatory_exposure": f.get("Regulatory exposure", []), # ["NIS2","BSI",...]
        "intent_signal":      f.get("Intent signal", ""),         # High/Medium/Low
        # Map researcher's Intent signal → Timing dimension score
        "timing_score_override": _intent_to_timing(f.get("Intent signal", "")),
        "timing_label":       f"Researcher signal: {f.get('Intent signal', '')}",
        "tech_stack_gaps":    f.get("Tech stack gaps", ""),
        # Stakeholders
        "key_stakeholder":    f.get("Key stakeholder", ""),
        "stakeholder_role":   f.get("Stakeholder role", ""),
        "linkedin_url":       f.get("LinkedIn URL", ""),
        # Research output
        "hook_1":             f.get("Hook 1", ""),
        "hook_2":             f.get("Hook 2", ""),
        "hook_3":             f.get("Hook 3", ""),
        "next_action":        f.get("Next action", ""),
        "battle_brief_link":  f.get("Battle brief link", ""),
        # Pipeline
        "status":             f.get("Status", ""),
        "assigned_bdr":       f.get("Assigned BDR", ""),
        "engagement_priority_existing": f.get("Engagement priority", None),
    }


# ── Write ─────────────────────────────────────────────────────────────────────

def write_scores(record_id: str, score_fields: dict) -> dict:
    """
    Writes ICP scoring results back.
    Maps icp_scorer output keys → Airtable field names.
    """
    airtable_fields = {}

    mapping = {
        "Engagement priority": score_fields.get("Engagement Priority"),
        "Intent signal":       _map_intent(score_fields.get("ICP Score", 0)),
    }
    # Only write non-None values
    for k, v in mapping.items():
        if v is not None:
            airtable_fields[k] = v

    if not airtable_fields:
        return {}

    resp = requests.patch(
        f"{_BASE_URL}/{record_id}",
        headers=_HEADERS,
        json={"fields": airtable_fields},
    )
    resp.raise_for_status()
    return resp.json()


def create_records(rows: list[dict]) -> list[str]:
    """Batch-creates records. rows = list of Airtable field dicts."""
    created_ids = []
    for i in range(0, len(rows), 10):
        batch = [{"fields": r} for r in rows[i:i+10]]
        resp = requests.post(_BASE_URL, headers=_HEADERS, json={"records": batch})
        resp.raise_for_status()
        created_ids += [r["id"] for r in resp.json().get("records", [])]
    return created_ids


def _intent_to_timing(intent: str) -> int:
    """Maps researcher's High/Medium/Low → Timing dimension pts."""
    return {"High": 15, "Medium": 8, "Low": 3}.get(intent, 0)


def _map_intent(score: int) -> str:
    if score >= 75: return "High"
    if score >= 55: return "Medium"
    return "Low"
