"""
Web search client [KTV]
Uses Tavily API (free 1000/month). Falls back to empty string if key missing.
Keeps same interface as original perplexity_client so researcher.py needs no changes.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

_TAVILY_KEY = os.getenv("TAVILY_API_KEY")
_TAVILY_URL = "https://api.tavily.com/search"


def _tavily_search(query: str) -> str:
    if not _TAVILY_KEY:
        return ""
    try:
        resp = requests.post(_TAVILY_URL, json={
            "api_key": _TAVILY_KEY,
            "query": query,
            "search_depth": "advanced",
            "max_results": 5,
            "include_answer": True,
        }, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        # Tavily returns a synthesized answer + source snippets
        parts = []
        if data.get("answer"):
            parts.append(data["answer"])
        for r in data.get("results", [])[:3]:
            parts.append(f"[{r.get('title','')}] {r.get('content','')[:300]}")
        return "\n\n".join(parts)
    except Exception as e:
        print(f"[Tavily] skipped: {e}")
        return ""


def research_company(company_name: str, domain: str) -> str:
    """Собирает ключевую информацию о компании через Tavily."""
    return _tavily_search(
        f"{company_name} {domain} digital transformation strategy 2024 2025 "
        f"technology stack LMS SIS exam management"
    )


def research_intent_signals(company_name: str, domain: str) -> str:
    """Ищет сигналы намерения — найм, тендеры, новые инициативы."""
    return _tavily_search(
        f"{company_name} 2024 2025 RFP tender CIO appointment digital initiative "
        f"edtech procurement leadership change"
    )


def find_decision_maker(company_name: str) -> str:
    """
    Ищет ЛПРа двумя запросами:
    1. Руководство IT/Digital на сайте самой организации
    2. LinkedIn профиль с именем и должностью
    Результаты объединяются — Claude выбирает наиболее конкретного человека.
    """
    site_query = (
        f"\"{company_name}\" CIO OR \"Chief Information Officer\" OR \"Chief Digital Officer\" "
        f"OR Rector OR Provost OR \"VP IT\" OR \"Vice President IT\" OR \"Head of IT\" "
        f"OR \"Head of Digital\" name 2024 2025"
    )
    linkedin_query = (
        f"\"{company_name}\" CIO OR Rector OR \"Chief Digital\" linkedin.com/in"
    )
    part1 = _tavily_search(site_query)
    part2 = _tavily_search(linkedin_query)
    combined = "\n\n---\n\n".join(filter(None, [part1, part2]))
    return combined
