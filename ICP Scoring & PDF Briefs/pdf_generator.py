"""
PDF Brief Generator [KTV]
Renders brief_template.html via Jinja2 → xhtml2pdf → PDF.
"""

from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa
from icp_scorer import ICPScore

TEMPLATE_DIR = Path(__file__).parent / "templates"
OUTPUT_DIR   = Path(__file__).parent / "output" / "pdfs"


def generate_pdf(
    account: dict,
    score: ICPScore,
    contacts: list[dict] = None,
    company: dict = None,
    news: dict = None,
    hooks: list[str] = None,
) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    template = env.get_template("brief_template.html")

    html_str = template.render(
        account=account,
        score=score,
        contacts=contacts or [],
        company=company or {},
        news=news or {},
        hooks=hooks or [],
        generated_date=date.today().strftime("%d %b %Y"),
    )

    safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in account["name"])
    out_path = OUTPUT_DIR / f"{safe_name}_{score.total}pts.pdf"

    with open(out_path, "wb") as f:
        pisa.CreatePDF(src=html_str, dest=f, encoding="utf-8")

    return out_path


def generate_batch(enriched_accounts: list[dict]) -> list[Path]:
    paths = []
    for item in enriched_accounts:
        path = generate_pdf(
            account=item["account"],
            score=item["score"],
            contacts=item.get("contacts"),
            company=item.get("company"),
            news=item.get("news"),
            hooks=item.get("hooks"),
        )
        paths.append(path)
        print(f"  ✓ PDF: {path.name}")
    return paths
