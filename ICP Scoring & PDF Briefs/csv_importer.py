"""
CSV → Airtable importer [KTV]
Reads Accounts_list_clean.csv and uploads to Airtable in batches of 10.
Skips rows where Name already exists in Airtable (dedup by name).
"""

import pandas as pd
import sys
from pathlib import Path
from rich.console import Console
from rich.progress import track
import airtable_sync

console = Console()

CSV_DEFAULT = Path(__file__).parent / "../Working docs/Accounts_list_clean.csv"


def load_csv(path: str | Path = CSV_DEFAULT) -> list[dict]:
    df = pd.read_csv(path, dtype=str).fillna("")
    rows = []
    for _, row in df.iterrows():
        rows.append({
            "Name":               row.get("Name", "").strip(),
            "Partner/Alignment":  row.get("Partner/Alignment", "").strip(),
            "Focus":              row.get("Focus", "").strip(),
            "Region":             row.get("Region", "").strip(),
            "Comment":            row.get("Comment", "").strip(),
            "Status":             "New",
        })
    return [r for r in rows if r["Name"]]


def run(csv_path: str | Path = CSV_DEFAULT, dry_run: bool = False):
    console.print(f"[bold]Loading CSV:[/bold] {csv_path}")
    rows = load_csv(csv_path)
    console.print(f"Found [bold]{len(rows)}[/bold] accounts in CSV")

    # Dedup against existing Airtable records
    existing = {a["name"].lower() for a in airtable_sync.get_all_accounts()}
    console.print(f"Existing in Airtable: [bold]{len(existing)}[/bold]")

    new_rows = [r for r in rows if r["Name"].lower() not in existing]
    console.print(f"New records to upload: [bold cyan]{len(new_rows)}[/bold cyan]")

    if dry_run:
        console.print("[yellow]Dry run — no records written.[/yellow]")
        return

    if not new_rows:
        console.print("[green]Nothing to upload — all records already exist.[/green]")
        return

    ids = airtable_sync.create_records(new_rows)
    console.print(f"[green]Uploaded {len(ids)} records.[/green]")


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    path = CSV_DEFAULT
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            path = arg
    run(path, dry_run=dry)
