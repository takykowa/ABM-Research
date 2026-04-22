"""
Clearbit (Breeze) company enrichment [KTV]
Returns firmographic data: size, tech stack, description, social links.
Docs: https://dashboard.clearbit.com/docs

Free tier: 100 calls/month via Clearbit Reveal.
Best for: employee count, tech stack, sub-industry.
"""

import os
import requests
from config import CLEARBIT_API_KEY

_KEY  = CLEARBIT_API_KEY or os.getenv("CLEARBIT_API_KEY")
_BASE = "https://company.clearbit.com/v2/companies/find"


def enrich_company(domain: str) -> dict:
    """Returns enriched company data dict. Empty dict if key missing or error."""
    if not _KEY:
        return {}

    try:
        resp = requests.get(
            _BASE,
            params={"domain": domain},
            auth=(_KEY, ""),
            timeout=10,
        )
        if resp.status_code == 404:
            return {}
        resp.raise_for_status()
        data = resp.json()
        return {
            "description":    data.get("description", ""),
            "employee_count": data.get("metrics", {}).get("employees", ""),
            "annual_revenue": data.get("metrics", {}).get("annualRevenue", ""),
            "founded_year":   data.get("foundedYear", ""),
            "industry":       data.get("category", {}).get("industry", ""),
            "sub_industry":   data.get("category", {}).get("subIndustry", ""),
            "tech_stack":     [t.get("name") for t in data.get("tech", [])],
            "twitter":        data.get("twitter", {}).get("handle", ""),
            "linkedin":       data.get("linkedin", {}).get("handle", ""),
            "logo_url":       data.get("logo", ""),
            "country":        data.get("geo", {}).get("country", ""),
        }
    except Exception as e:
        print(f"[Clearbit] Error for {domain}: {e}")
        return {}
