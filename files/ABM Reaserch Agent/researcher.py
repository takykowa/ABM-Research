import anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL
import perplexity_client

claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are an expert ABM (Account-Based Marketing) researcher and sales strategist.
Your job is to analyze company research data and produce actionable sales intelligence.
Be specific, concise, and focused on what a BDR needs to start a conversation."""


def research_company(company: dict) -> dict:
    """
    Полный цикл ресёрча по одной компании.
    Возвращает словарь с полями для записи в Airtable.
    """
    name = company["name"]
    domain = company["domain"]

    print(f"\n[{name}] Запускаю ресёрч...")

    # 1. Веб-ресёрч через Tavily
    print(f"[{name}] Поиск в Tavily...")
    company_research = perplexity_client.research_company(name, domain)
    intent_signals   = perplexity_client.research_intent_signals(name, domain)
    dm_research      = perplexity_client.find_decision_maker(name)

    # 2. Генерация хуков и анализ через Claude
    print(f"[{name}] Анализирую через Claude...")
    analysis = _analyze_with_claude(name, domain, company_research, intent_signals, dm_research)

    # 3. Собираем поля для Airtable
    fields = {
        "Hook 1":        analysis.get("hook_1", ""),
        "Hook 2":        analysis.get("hook_2", ""),
        "Hook 3":        analysis.get("hook_3", ""),
        "Tech stack gaps": analysis.get("tech_stack_gaps", ""),
        "Focus":         analysis.get("focus", ""),
        "Intent signal": analysis.get("intent_signal", ""),
        "Status":        "Researched",
    }

    # Записываем ЛПРа только если не был указан вручную
    if not company.get("key_stakeholder"):
        if analysis.get("stakeholder_name"):
            fields["Key stakeholder"] = analysis["stakeholder_name"]
        if analysis.get("stakeholder_role"):
            fields["Stakeholder role"] = analysis["stakeholder_role"]
        if analysis.get("stakeholder_linkedin"):
            fields["LinkedIn URL"] = analysis["stakeholder_linkedin"]

    return fields


def _analyze_with_claude(
    company_name: str,
    domain: str,
    company_research: str,
    intent_signals: str,
    dm_research: str,
) -> dict:
    """Анализирует собранные данные и генерирует хуки через Claude."""

    prompt = f"""
Analyze this company for ABM outreach:

COMPANY: {company_name} ({domain})

COMPANY RESEARCH:
{company_research}

INTENT SIGNALS:
{intent_signals}

DECISION MAKER SEARCH RESULTS:
{dm_research or "Not found"}

Generate a JSON response with these exact keys:
{{
  "hook_1": "First personalized outreach angle (1-2 sentences, reference specific company initiative)",
  "hook_2": "Second outreach angle from different perspective (pain point or competitive angle)",
  "hook_3": "Third angle (timing/urgency based on intent signals or recent news)",
  "tech_stack_gaps": "Identified gaps or pain points in their current tech stack (2-3 sentences)",
  "focus": "Current strategic focus of the company (1-2 sentences)",
  "intent_signal": "High, Medium, or Low — based on evidence of active buying signals",
  "stakeholder_name": "Full name of the most senior IT/Digital decision maker found (CIO, CDO, Rector). Empty string if not found.",
  "stakeholder_role": "Their exact job title. Empty string if not found.",
  "stakeholder_linkedin": "Their linkedin.com/in/... URL if found in search results. Empty string if not found."
}}

Rules:
- Hooks must be specific to THIS company — reference actual initiatives, news, or signals
- For stakeholder fields: only include if you found a real named person, not a generic role title
- LinkedIn URL must be a real linkedin.com/in/ URL from the search results — do not invent one
- Be direct and actionable for a BDR
"""

    response = claude.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    import json, re
    text = response.content[0].text
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return json.loads(match.group())

    return {"hook_1": text, "hook_2": "", "hook_3": "", "tech_stack_gaps": "",
            "focus": "", "intent_signal": "Medium",
            "stakeholder_name": "", "stakeholder_role": "", "stakeholder_linkedin": ""}
