"""
ABM ICP Scoring & PDF Brief Generator [KTV]
Orchestrates: CSV/Airtable → ICP scoring → enrichment → PDF + widget data.

Usage:
  python main.py --score           Score all accounts, write to Airtable
  python main.py --score --csv     Score from CSV (no Airtable read)
  python main.py --pdf             Generate PDF briefs for Hot + Warm accounts
  python main.py --pdf --all       PDF for every account
  python main.py --widget          Export widget data JSON
  python main.py --import-csv      Upload CSV → Airtable (dedup)
  python main.py --full            Full pipeline: score + enrich top 20 + PDF + widget
"""

import sys
import json
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box

import icp_scorer
import airtable_sync
import csv_importer
from enrichment import enrich_contacts, enrich_company, enrich_news
from config import TIER_WARM, CSV_PATH, PDF_OUTPUT_DIR

console = Console()
WIDGET_JSON = Path(__file__).parent / "scoring_widget" / "accounts_data.json"


# ── Sub-commands ──────────────────────────────────────────────────────────────

def cmd_score(use_csv: bool = False):
    """Score all accounts and optionally write back to Airtable."""
    if use_csv:
        import pandas as pd
        df = pd.read_csv(CSV_PATH, dtype=str).fillna("")
        accounts = [
            {
                "name":              row.get("Name", ""),
                "partner_alignment": row.get("Partner/Alignment", ""),
                "focus":             row.get("Focus", ""),
                "region":            row.get("Region", ""),
                "comment":           row.get("Comment", ""),
            }
            for _, row in df.iterrows()
        ]
    else:
        accounts = airtable_sync.get_all_accounts()

    scores = icp_scorer.score_batch(accounts)

    # Print summary table
    t = Table(title="ICP Scores [KTV]", box=box.ROUNDED, show_lines=False)
    t.add_column("Account",    style="bold", max_width=40)
    t.add_column("Score",      justify="right")
    t.add_column("Tech",       justify="right", style="blue")
    t.add_column("Firm",       justify="right", style="magenta")
    t.add_column("Pain",       justify="right", style="green")
    t.add_column("Psych",      justify="right", style="yellow")
    t.add_column("Priority",   justify="right")
    t.add_column("Tier")

    tier_ascii = {"🔴 Hot": "HOT", "🟠 Warm": "WARM", "🟡 Nurture": "NURTURE", "⚪ Monitor": "MONITOR"}
    for s in scores[:30]:
        t.add_row(
            s.account_name[:40],
            str(s.total),
            str(s.technographic),
            str(s.firmographic),
            str(s.pain_points),
            str(s.psychographic),
            f"{s.engagement_priority}/10",
            tier_ascii.get(s.tier, s.tier),
        )

    console.print(t)
    console.print(f"\nTotal accounts scored: [bold]{len(scores)}[/bold]")

    if not use_csv:
        _write_scores_to_airtable(accounts, scores)

    return accounts, scores


def _write_scores_to_airtable(accounts, scores):
    id_map = {a["name"]: a.get("record_id") for a in accounts}
    written = 0
    for s in scores:
        rid = id_map.get(s.account_name)
        if not rid:
            continue
        try:
            airtable_sync.write_scores(rid, s.to_dict())
            written += 1
        except Exception as e:
            console.print(f"[red]Airtable write error for {s.account_name}: {e}[/red]")
    console.print(f"[green]Wrote scores to {written} Airtable records.[/green]")


def cmd_pdf(accounts, scores, all_accounts: bool = False):
    """Generate PDF briefs. Default: Hot + Warm only."""
    threshold = 0 if all_accounts else TIER_WARM

    to_generate = []
    acct_map  = {a["name"]: a for a in accounts}

    for s in scores:
        if s.total < threshold:
            continue
        account = acct_map.get(s.account_name, {"name": s.account_name})

        # Optional enrichment — gracefully skips if no API keys
        raw_domain = account.get("domain", "")
        domain = raw_domain.removeprefix("https://").removeprefix("http://").rstrip("/")
        contacts = enrich_contacts(domain) if domain else []
        company  = enrich_company(domain)  if domain else {}
        news     = enrich_news(s.account_name, domain)
        hooks    = [
            account.get("Hook 1", ""),
            account.get("Hook 2", ""),
            account.get("Hook 3", ""),
        ]
        hooks = [h for h in hooks if h]

        to_generate.append({
            "account":  account,
            "score":    s,
            "contacts": contacts,
            "company":  company,
            "news":     news,
            "hooks":    hooks,
        })

    if not to_generate:
        console.print("[yellow]No accounts meet threshold for PDF generation.[/yellow]")
        return

    import pdf_generator
    console.print(f"\nGenerating [bold]{len(to_generate)}[/bold] PDF briefs -> {PDF_OUTPUT_DIR}")
    paths = pdf_generator.generate_batch(to_generate)
    console.print(f"[green]Done. {len(paths)} PDFs saved.[/green]")


def cmd_widget(accounts, scores):
    """Export scored accounts to JSON for the scoring widget."""
    acct_map  = {a["name"]: a for a in accounts}

    data = []
    for s in scores:
        a = acct_map.get(s.account_name, {})
        hooks = [h for h in [a.get("hook_1",""), a.get("hook_2",""), a.get("hook_3","")] if h]

        # Build contacts from Airtable fields (populated by ABM Research Agent)
        contacts = []
        if a.get("key_stakeholder"):
            contacts.append({
                "name":         a.get("key_stakeholder", ""),
                "title":        a.get("stakeholder_role", ""),
                "linkedin_url": a.get("linkedin_url", ""),
                "email":        "",
                "source":       "airtable",
            })

        data.append({
            "name":             s.account_name,
            "region":           a.get("region", ""),
            "partner_alignment": a.get("partner_alignment", ""),
            "focus":            a.get("focus", ""),
            "comment":          a.get("comment", ""),
            "domain":           a.get("domain", "").removeprefix("https://").removeprefix("http://").rstrip("/"),
            "total":            s.total,
            "technographic":    s.technographic,
            "firmographic":     s.firmographic,
            "pain_points":      s.pain_points,
            "psychographic":    s.psychographic,
            "timing":           s.timing,
            "engagement_priority": s.engagement_priority,
            "tier":             s.tier,
            "urgency":          s.urgency,
            "tags":             s.tags,
            "hooks":            hooks,
            "contacts":         contacts,
            "next_action":      a.get("next_action", ""),
        })

    WIDGET_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # Also inject as window.ACCOUNTS_DATA into widget HTML
    inject_path = WIDGET_JSON.parent / "index.html"
    if inject_path.exists():
        html = inject_path.read_text(encoding="utf-8")
        script_tag = f'<script>window.ACCOUNTS_DATA = {json.dumps(data, ensure_ascii=False)};</script>'
        if "window.ACCOUNTS_DATA" in html:
            import re
            html = re.sub(r'<script>window\.ACCOUNTS_DATA.*?</script>', script_tag, html, flags=re.DOTALL)
        else:
            html = html.replace("<script src=\"widget.js\">", f"{script_tag}\n<script src=\"widget.js\">")
        inject_path.write_text(html, encoding="utf-8")

    console.print(f"[green]Widget data exported: {WIDGET_JSON}[/green]")
    console.print(f"[green]Open scoring_widget/index.html in browser to view.[/green]")


def cmd_enrich_contacts(accounts, scores):
    """
    Enrich contacts for HOT+WARM accounts via Proxycurl LinkedIn search.
    Results are merged into accounts_data.json (contacts cache).
    Skips accounts that already have a contact from Airtable.
    """
    from enrichment.proxycurl_client import search_person_by_company, enrich_linkedin_profile

    cache_path = WIDGET_JSON.parent / "contacts_cache.json"
    cache = {}
    if cache_path.exists():
        cache = json.loads(cache_path.read_text(encoding="utf-8"))

    acct_map = {a["name"]: a for a in accounts}
    to_enrich = [s for s in scores if s.total >= TIER_WARM]

    console.print(f"\nEnriching contacts for [bold]{len(to_enrich)}[/bold] HOT+WARM accounts via Proxycurl...")

    for s in to_enrich:
        name = s.account_name
        if name in cache:
            console.print(f"  [dim]skip {name} (cached)[/dim]")
            continue

        a = acct_map.get(name, {})
        domain = a.get("domain", "").removeprefix("https://").removeprefix("http://").rstrip("/")

        # Use existing LinkedIn URL from Airtable if available
        existing_linkedin = a.get("linkedin_url", "")
        contacts = []

        if existing_linkedin:
            console.print(f"  Enriching existing contact for {name}...")
            profile = enrich_linkedin_profile(existing_linkedin)
            contacts.append({
                "name":         a.get("key_stakeholder", profile.get("full_name", "")),
                "title":        profile.get("title") or a.get("stakeholder_role", ""),
                "current_role": profile.get("current_role", ""),
                "linkedin_url": existing_linkedin,
                "summary":      profile.get("summary", ""),
                "location":     profile.get("location", ""),
                "skills":       profile.get("skills", []),
                "profile_pic":  profile.get("profile_pic", ""),
                "source":       "proxycurl_profile",
            })
        elif domain:
            console.print(f"  Searching contacts for {name} ({domain})...")
            found = search_person_by_company(domain)
            for person in found:
                if person.get("linkedin_url"):
                    profile = enrich_linkedin_profile(person["linkedin_url"])
                    contacts.append({
                        "name":         profile.get("full_name") or person["name"],
                        "title":        profile.get("title", ""),
                        "current_role": profile.get("current_role", ""),
                        "linkedin_url": person["linkedin_url"],
                        "summary":      profile.get("summary", ""),
                        "location":     profile.get("location", ""),
                        "skills":       profile.get("skills", []),
                        "profile_pic":  profile.get("profile_pic", ""),
                        "source":       "proxycurl_search",
                    })

        cache[name] = contacts
        console.print(f"  [green]+ {name}: {len(contacts)} contact(s)[/green]")

    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    console.print(f"[green]Contacts saved to {cache_path}[/green]")
    return cache


def cmd_full():
    """Full pipeline."""
    console.print("[bold blue]Full pipeline: score -> enrich -> PDF -> widget[/bold blue]")
    accounts, scores = cmd_score()
    cmd_widget(accounts, scores)
    cmd_pdf(accounts, scores, all_accounts=False)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    args = sys.argv[1:]

    if "--import-csv" in args:
        csv_importer.run()
    elif "--full" in args:
        cmd_full()
    else:
        accounts, scores = cmd_score(use_csv="--csv" in args)
        if "--enrich" in args:
            cmd_enrich_contacts(accounts, scores)
        if "--widget" in args:
            cmd_widget(accounts, scores)
        if "--pdf" in args:
            cmd_pdf(accounts, scores, all_accounts="--all" in args)
