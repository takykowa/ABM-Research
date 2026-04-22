"""
Crunchbase enrichment [KTV]
Returns recent news, funding events, and key people for an org.
Docs: https://data.crunchbase.com/docs/using-the-api

Free: limited. Basic API key via crunchbase.com/pages/crunchbase-basic-api
Best for: funding history, strategic news, key leadership, recent events.
"""

import os
import requests
from config import CRUNCHBASE_API_KEY

_KEY  = CRUNCHBASE_API_KEY or os.getenv("CRUNCHBASE_API_KEY")
_BASE = "https://api.crunchbase.com/api/v4"


def enrich_news(org_name: str, domain: str = "") -> dict:
    """Returns recent news and funding signals for an org."""
    if not _KEY:
        return {}

    entity = _find_entity(org_name, domain)
    if not entity:
        return {}

    return {
        "short_description": entity.get("short_description", ""),
        "founded_on":        entity.get("founded_on", {}).get("value", ""),
        "num_employees":     entity.get("num_employees_enum", ""),
        "last_funding_type": entity.get("last_funding_type", ""),
        "last_funding_date": entity.get("last_funding_at", ""),
        "total_funding_usd": entity.get("total_funding_usd", ""),
        "num_news_articles": entity.get("num_articles", 0),
        "website":           entity.get("website", {}).get("value", ""),
    }


def _find_entity(name: str, domain: str) -> dict:
    try:
        resp = requests.get(
            f"{_BASE}/autocompletes",
            params={
                "query":         name,
                "collection_ids": "organizations",
                "limit":         1,
                "user_key":      _KEY,
            },
            timeout=10,
        )
        resp.raise_for_status()
        entities = resp.json().get("entities", [])
        if not entities:
            return {}
        permalink = entities[0].get("identifier", {}).get("permalink", "")
        return _get_org(permalink)
    except Exception as e:
        print(f"[Crunchbase] Error for {name}: {e}")
        return {}


def _get_org(permalink: str) -> dict:
    try:
        resp = requests.get(
            f"{_BASE}/entities/organizations/{permalink}",
            params={
                "user_key": _KEY,
                "field_ids": ",".join([
                    "short_description", "founded_on", "num_employees_enum",
                    "last_funding_type", "last_funding_at", "total_funding_usd",
                    "num_articles", "website",
                ])
            },
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json().get("properties", {})
    except Exception:
        return {}
