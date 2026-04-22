"""
Proxycurl LinkedIn enrichment [KTV]
Fetches LinkedIn profile data for known contacts.
Docs: https://nubela.co/proxycurl/docs

Pricing: ~$0.01/credit (person lookup), 10 free credits on signup.
Use sparingly — for HOT + WARM accounts only.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

_KEY     = os.getenv("PROXYCURL_API_KEY")
_BASE    = "https://nubela.co/proxycurl/api/v2"


def enrich_linkedin_profile(linkedin_url: str) -> dict:
    """Fetches full LinkedIn profile for a given LinkedIn URL."""
    if not _KEY or not linkedin_url:
        return {}

    params = {
        "linkedin_profile_url": linkedin_url,
        "extra":                "include",
        "github_profile_id":    "exclude",
        "facebook_profile_id":  "exclude",
        "twitter_profile_id":   "exclude",
        "personal_contact_number": "exclude",
        "personal_email":       "exclude",
        "inferred_salary":      "exclude",
        "skills":               "include",
        "use_cache":            "if-present",
        "fallback_to_cache":    "on-error",
    }

    try:
        resp = requests.get(
            f"{_BASE}/linkedin",
            params=params,
            headers={"Authorization": f"Bearer {_KEY}"},
            timeout=15,
        )
        if resp.status_code == 404:
            return {}
        resp.raise_for_status()
        data = resp.json()
        return _clean_profile(data)
    except Exception as e:
        print(f"[Proxycurl] Error for {linkedin_url}: {e}")
        return {}


def search_person_by_company(company_domain: str, title_keywords: list[str] = None) -> list[dict]:
    """
    Searches for people at a company by domain.
    Costs 3 credits per call — use for top accounts only.
    """
    if not _KEY:
        return []

    default_titles = ["CIO", "Chief Information Officer", "Chief Digital Officer",
                      "Rector", "VP IT", "Head of Digital Transformation"]
    titles = title_keywords or default_titles

    results = []
    for title in titles[:3]:  # limit to 3 title searches to save credits
        params = {
            "company_domain": company_domain,
            "search_depth":   "superficial",
            "page_size":      3,
            "keyword_regex":  title,
        }
        try:
            resp = requests.get(
                f"{_BASE}/search/person",
                params=params,
                headers={"Authorization": f"Bearer {_KEY}"},
                timeout=15,
            )
            if resp.status_code != 200:
                break
            data = resp.json()
            results.extend(data.get("results", []))
        except Exception as e:
            print(f"[Proxycurl] Search error for {company_domain}: {e}")
            break

    seen, unique = set(), []
    for r in results:
        url = r.get("linkedin_profile_url", "")
        if url and url not in seen:
            seen.add(url)
            unique.append({
                "name":         r.get("name", ""),
                "linkedin_url": url,
                "title":        "",
                "source":       "proxycurl_search",
            })
    return unique[:5]


def _clean_profile(data: dict) -> dict:
    exp = data.get("experiences", [])
    current_exp = next((e for e in exp if not e.get("ends_at")), {})
    return {
        "full_name":    data.get("full_name", ""),
        "title":        data.get("headline", ""),
        "current_role": current_exp.get("title", ""),
        "company":      current_exp.get("company", ""),
        "summary":      (data.get("summary") or "")[:300],
        "location":     data.get("city", "") or data.get("country_full_name", ""),
        "connections":  data.get("connections", 0),
        "skills":       [s.get("name", "") for s in (data.get("skills") or [])[:8]],
        "profile_pic":  data.get("profile_pic_url", ""),
    }
