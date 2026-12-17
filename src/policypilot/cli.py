"""Command-line interface: `policypilot download | parse | show`."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from policypilot.ingest.download import ManualDownloadRequired, download_source
from policypilot.ingest.pipeline import UNITS_FILE, load_units, run_pipeline
from policypilot.ingest.sources import PROCESSED_DIR, load_sources

app = typer.Typer(help="PolicyPilot: compliance agent for GDPR, EU AI Act and Saudi PDPL.")
console = Console()


@app.command()
def download(
    only: Annotated[str | None, typer.Option(help="Download a single source id")] = None,
    force: Annotated[bool, typer.Option(help="Re-download even if the file exists")] = False,
) -> None:
    """Download the official law texts into data/raw/."""
    for source in load_sources():
        if only and source.id != only:
            continue
        try:
            path = download_source(source, force=force)
            console.print(f"[green]OK[/green] {source.id} -> {path}")
        except ManualDownloadRequired as exc:
            console.print(f"[yellow]MANUAL[/yellow] {exc}")


@app.command()
def parse() -> None:
    """Parse data/raw/* into data/processed/units.jsonl and print quality checks."""
    out_path, reports = run_pipeline(load_sources())
    table = Table(title=f"Parsed units -> {out_path}")
    for col in ("source", "status", "articles", "recitals", "annexes", "warnings"):
        table.add_column(col)
    for r in reports:
        table.add_row(
            r.source_id,
            r.status,
            str(r.counts.get("article", "-")),
            str(r.counts.get("recital", "-")),
            str(r.counts.get("annex", "-")),
            "\n".join(r.warnings) or "-",
        )
    console.print(table)


@app.command()
def show(
    ref: Annotated[str, typer.Argument(help="e.g. gdpr:article:46")], lang: str = "en"
) -> None:
    """Print one parsed unit, e.g. `policypilot show gdpr:article:46 --lang de`."""
    for unit in load_units(PROCESSED_DIR / UNITS_FILE):
        if unit.ref == ref and unit.lang == lang:
            console.rule(f"{unit.citation} ({unit.lang}) — {unit.title or ''}")
            console.print(unit.text)
            return
    console.print(f"[red]Not found:[/red] {ref} ({lang})")
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
