# ICP Scoring & PDF Briefs [KTV]

ABM module that scores accounts against Constructor Tech's ICP, enriches them via external APIs, generates PDF briefs, and exports a scoring widget for Sales.

## Run commands

```bash
cd "ICP Scoring & PDF Briefs"
pip install -r requirements.txt

python main.py --import-csv          # Upload CSV → Airtable (dedup)
python main.py --score               # Score all accounts, write to Airtable
python main.py --score --csv         # Score from CSV directly (no Airtable)
python main.py --pdf                 # PDF briefs for Hot + Warm accounts
python main.py --pdf --all           # PDF for every account
python main.py --widget              # Export widget JSON + update HTML
python main.py --full                # Full pipeline: score + PDF + widget
```

## ICP Scoring Framework (5 dimensions → normalized to /100)

| Dimension | Max | Criteria |
|-----------|-----|---------|
| Technographic | 30 | Canvas member +15, Fragmented EdTech +10, Manual scheduling +5 |
| Firmographic | 25 | Multi-campus +10, 10k+ exam capacity +10, Life Sci/IT Eng +5 |
| Pain Points | 25 | Space utilisation +10, Two-Sigma personalisation +8, Compliance gap +7 |
| Psychographic | 20 | Academic-enterprise mindset +12, Innovation Factory appetite +8 |
| **Timing / Triggers** | **20** | **Active RFP +20, Leadership change +15, Transformation announced +12, Budget event +10, Conference signal +8, CIO vacancy +7** |
| **Raw total** | **120** | **Normalized to /100 for headline ICP Score** |

**Tiers (normalized /100):** 🔴 Hot (≥85) · 🟠 Warm (≥65) · 🟡 Nurture (≥45) · ⚪ Monitor (<45)

**Timing dimension** requires enrichment run (Perplexity / Crunchbase). Defaults to 0 on static CSV scoring.
Without Timing: max displayable score = 83/100. With Timing: up to 100/100.

## Enrichment sources

| Source | What it provides | Priority |
|--------|-----------------|----------|
| Apollo.io | C-level contacts, emails, LinkedIn URLs | High |
| Clearbit | Firmographics, tech stack, employee count | High |
| Crunchbase | Funding, news, strategic events | Medium |
| Perplexity | Web research (reuse from ABM Research Agent) | Medium |

## Architecture [KTV]

```
main.py             → CLI orchestrator
icp_scorer.py       → ICP scoring model (4 dimensions, 100 pts)
airtable_sync.py    → Read accounts / write scores to Airtable
csv_importer.py     → CSV → Airtable upload with dedup
pdf_generator.py    → Jinja2 + WeasyPrint → PDF briefs
enrichment/         → Apollo, Clearbit, Crunchbase clients
scoring_widget/     → Standalone HTML widget for Sales review
templates/          → HTML template for PDF briefs
output/pdfs/        → Generated PDF output
```

## Environment variables

Copy `.env.example` → `.env` and fill in keys:
- `AIRTABLE_TOKEN` + `AIRTABLE_BASE_ID` + `AIRTABLE_TABLE_ID`
- `ANTHROPIC_API_KEY`
- `APOLLO_API_KEY` (apollo.io)
- `CLEARBIT_API_KEY` (clearbit.com/docs)
- `CRUNCHBASE_API_KEY` (crunchbase.com/pages/crunchbase-basic-api)
- `PERPLEXITY_API_KEY` (optional, reuse from ABM Research Agent)

## Visualization — where to send Sales reps

**Recommended:** Airtable Interface Designer (zero extra cost, native to your data).
Set up a Gallery view filtered by ICP Tier with the scoring widget embedded.

**Alternatives:**
- Retool — best custom internal app, drag-and-drop widgets
- Streamlit — host `scoring_widget/` as a Python web app (free on Streamlit Cloud)
- Notion — embed Airtable + widget iframe in a shared page
