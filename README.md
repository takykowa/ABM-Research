# ABM Account Research — ICP Scoring & Enrichment Pipeline

An end-to-end Account-Based Marketing (ABM) research system that scores accounts against a 5-dimension Ideal Customer Profile (ICP), enriches them with decision-maker contacts via web research, and produces a scoring widget for Sales.

Built for **Constructor Tech** — adapts to any B2B EdTech or SaaS ICP.

---

## What It Does

1. **ICP Scoring** — reads 173+ accounts from Airtable, scores each on 5 dimensions (max 100 pts), writes tier and priority back to Airtable
2. **Stakeholder Enrichment** — finds the real CIO / CDO / Rector at each HOT+WARM account using Tavily web search + Claude, writes name to Airtable
3. **Scoring Widget** — a standalone HTML dashboard showing all accounts with scores, tiers, tags, hooks, and contacts — ready for Sales to use

---

## Architecture

```
ABM Account Research/
├── ICP Scoring & PDF Briefs/     ← main scoring module
│   ├── main.py                   ← CLI entry point
│   ├── icp_scorer.py             ← 5-dimension scoring model
│   ├── airtable_sync.py          ← read accounts / write scores
│   ├── enrichment/               ← Apollo, Proxycurl clients
│   ├── scoring_widget/           ← standalone HTML widget for Sales
│   │   ├── index.html
│   │   ├── widget.js
│   │   └── accounts_data.sample.json   ← sample data (real data gitignored)
│   └── templates/                ← PDF brief template (optional)
│
└── files/ABM Reaserch Agent/     ← web research + stakeholder enrichment
    ├── researcher.py             ← full research cycle per account
    ├── perplexity_client.py      ← Tavily web search (company + DM)
    ├── enrich_stakeholders.py    ← finds CIO/Rector name for HOT+WARM
    ├── airtable_client.py        ← Airtable CRUD
    └── run_top_accounts.py       ← batch research runner
```

---

## ICP Scoring Model

| Dimension | Max | Key Signals |
|---|---|---|
| Technographic | 30 | Canvas LMS member +15, Fragmented EdTech +10, Manual scheduling +5 |
| Firmographic | 25 | Multi-campus +10, 10k+ exam capacity +10, Research fit +5 |
| Pain Points | 25 | Space utilisation pressure +10, Personalisation at scale +8, Compliance gap +7 |
| Psychographic | 20 | Academic-enterprise mindset +12, Innovation appetite +8 |
| Timing / Triggers | 20 | Active RFP +20, New CIO/CDO +15, Digital initiative +12, Budget event +10 |

**Scoring:** Base 4 dimensions → /100. Timing is a direct bonus (+15/+10/+5/0).
**Tiers:** 🔴 HOT ≥85 · 🟠 WARM ≥65 · 🟡 NURTURE ≥45 · ⚪ MONITOR <45

> To adapt the model to your ICP: edit the keyword lists and point values in `icp_scorer.py`.

---

## Prerequisites

- Python 3.11+
- An [Airtable](https://airtable.com) base with the required schema (see below)
- [Anthropic API key](https://console.anthropic.com) (Claude Sonnet)
- [Tavily API key](https://tavily.com) — free tier, 1,000 searches/month

---

## Airtable Schema

Your Airtable table must have these fields:

| Field | Type | Notes |
|---|---|---|
| Name | Single line text | Account name |
| Domain | URL | e.g. `https://tu-berlin.de` |
| Region | Single line text | |
| Partner/Alignment | Single line text | e.g. "Canvas official partnership" |
| Canvas user | Checkbox | Is the account a Canvas LMS user? |
| Constructor fit | Multiple select | Options: Tech, Knowledge, Capital |
| Regulatory exposure | Multiple select | Options: NIS2, BSI, GDPR, ... |
| Intent signal | Single select | Options: High, Medium, Low |
| Key stakeholder | Single line text | Filled by enrichment script |
| LinkedIn URL | URL | Filled by enrichment script |
| Hook 1 / Hook 2 / Hook 3 | Long text | Filled by Research Agent |
| Tech stack gaps | Long text | Filled by Research Agent |
| Focus | Long text | Filled by Research Agent |
| Engagement priority | Number | Written by scorer (0–10) |
| Status | Single select | New → Researched → Brief ready → ... |

---

## Setup

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/abm-icp-scorer.git
cd abm-icp-scorer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env — add your Airtable token, base ID, table ID, Anthropic key, Tavily key

# 4. Copy .env to both modules
cp .env "ICP Scoring & PDF Briefs/.env"
cp .env "files/ABM Reaserch Agent/.env"
```

---

## Usage

### Score all accounts

```bash
cd "ICP Scoring & PDF Briefs"
python main.py --score
```

Reads all records from Airtable, scores them, writes `Engagement priority` and `Intent signal` back.

### Export scoring widget

```bash
python main.py --widget
```

Generates `scoring_widget/accounts_data.json` and injects it into `index.html`.
Open `scoring_widget/index.html` in any browser — no server needed.

### Enrich decision-maker contacts (HOT + WARM only)

```bash
cd "../files/ABM Reaserch Agent"
python enrich_stakeholders.py
```

Uses Tavily + Claude to find the CIO / Rector / CDO name at each top account and writes it to the `Key stakeholder` field in Airtable.

### Full pipeline

```bash
cd "ICP Scoring & PDF Briefs"
python main.py --score --widget
```

### Research a batch of accounts (hooks + tech stack gaps)

```bash
cd "files/ABM Reaserch Agent"
python run_top_accounts.py
```

Add your target record IDs to `TARGET_IDS` in `run_top_accounts.py`.

---

## Scoring Widget

Open `ICP Scoring & PDF Briefs/scoring_widget/index.html` in a browser.

Features:
- Filter by Tier (HOT / WARM / NURTURE / MONITOR) and Region
- Score bars with colour coding
- ICP tags per account
- Outreach hooks
- Decision-maker contact card

To preview with sample data without running the scorer, copy `accounts_data.sample.json` to `accounts_data.json`.

---

## API Keys — What's Free

| Service | Free Tier | Used For |
|---|---|---|
| Anthropic | Pay-per-token (~$0.003/1k tokens) | Scoring analysis, hook generation, DM extraction |
| Tavily | 1,000 searches/month | Company research, intent signals, DM search |
| Airtable | Up to 1,000 records | Account storage |
| Apollo.io | ⚠️ Free tier blocks People Search API | Not usable without paid plan |
| Proxycurl | 10 free credits | LinkedIn profile enrichment (optional) |

---

## Customising for Your ICP

1. **Scoring model** — edit keyword lists and point values in `icp_scorer.py`
2. **Timing signals** — update `TIMING_CRITERIA` list in `icp_scorer.py`
3. **Target titles for DM search** — edit `TARGET_TITLES` in `enrichment/apollo_client.py` and the search query in `perplexity_client.find_decision_maker()`
4. **Airtable base** — update `AIRTABLE_BASE_ID` and `AIRTABLE_TABLE_ID` in your `.env`

---

## Project [KTV]

Built by [KTV](https://github.com/YOUR_USERNAME) — internal ABM tooling for Constructor Tech go-to-market.
