"""
Apollo.io enrichment [KTV]
Finds C-level and decision-maker contacts for a given domain.
Docs: https://apolloio.github.io/apollo-api-docs/

Recommended plan: Apollo Free tier → 50 exports/month
Upgrade: Basic $49/mo → 1 000 exports, or Professional $79/mo → 2 000.
"""

import os
import requests
from config import APOLLO_API_KEY

_BASE = "https://api.apollo.io/v1"
_KEY  = APOLLO_API_KEY or os.getenv("APOLLO_API_KEY")

# Titles most relevant for edu-tech SIS/LMS deals
TARGET_TITLES = [
    "Chief Information Officer",
    "Chief Digital Officer",
    "Chief Technology Officer",
    "VP Information Technology",
    "Director of IT",
    "Head of Digital Transformation",
    "Rector",
    "President",
    "Provost",
    "Director of Academic Affairs",
]


def enrich_contacts(domain: str, max_results: int = 5) -> list[dict]:
    """Returns top decision-maker contacts for a domain."""
    if not _KEY:
        return []

    headers = {
        "X-Api-Key": _KEY,
        "Content-Type": "application/json",
        "Cache-Control": "no-cache",
    }
    payload = {
        "q_organization_domains": domain,
        "person_titles": TARGET_TITLES,
        "page": 1,
        "per_page": max_results,
    }

    try:
        resp = requests.post(f"{_BASE}/mixed_people/search", headers=headers, json=payload, timeout=10)
        resp.raise_for_status()
        people = resp.json().get("people", [])
        return [_clean_person(p) for p in people]
    except Exception as e:
        print(f"[Apollo] Error for {domain}: {e}")
        return []


def _clean_person(p: dict) -> dict:
    return {
        "name":         f"{p.get('first_name','')} {p.get('last_name','')}".strip(),
        "title":        p.get("title", ""),
        "email":        p.get("email", ""),
        "linkedin_url": p.get("linkedin_url", ""),
        "seniority":    p.get("seniority", ""),
        "department":   p.get("departments", [""])[0] if p.get("departments") else "",
    }
