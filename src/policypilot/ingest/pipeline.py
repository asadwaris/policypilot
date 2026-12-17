"""Parse all downloaded sources into one JSONL file and run data-quality checks."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from policypilot.ingest.eurlex import parse_eurlex_html
from policypilot.ingest.models import LegalUnit
from policypilot.ingest.pdpl import parse_pdpl_pdf
from policypilot.ingest.sources import PROCESSED_DIR, RAW_DIR, Source

UNITS_FILE = "units.jsonl"


@dataclass
class SourceReport:
    source_id: str
    status: str  # "parsed" | "missing" | "skipped"
    counts: dict[str, int] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def parse_source(source: Source, raw_dir: Path = RAW_DIR) -> list[LegalUnit]:
    path = source.raw_path(raw_dir)
    if source.format == "eurlex_html":
        html = path.read_text(encoding="utf-8", errors="ignore")
        return parse_eurlex_html(html, source.law, source.lang, source.url)
    return parse_pdpl_pdf(path, source.lang, source.url)


def quality_checks(source: Source, units: list[LegalUnit]) -> tuple[dict[str, int], list[str]]:
    counts = dict(Counter(str(u.unit_type) for u in units))
    warnings = []
    for unit_type, expected in source.expected.items():
        found = counts.get(unit_type, 0)
        if found != expected:
            warnings.append(f"{unit_type}: expected {expected}, found {found}")
    empty = [u.number for u in units if not u.paragraphs]
    if empty:
        warnings.append(f"{len(empty)} units with empty text (e.g. {empty[:5]})")
    return counts, warnings


def run_pipeline(
    sources: list[Source], raw_dir: Path = RAW_DIR, out_dir: Path = PROCESSED_DIR
) -> tuple[Path, list[SourceReport]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / UNITS_FILE
    reports: list[SourceReport] = []
    with out_path.open("w", encoding="utf-8") as f:
        for source in sources:
            if not source.raw_path(raw_dir).exists():
                reports.append(SourceReport(source.id, "missing"))
                continue
            try:
                units = parse_source(source, raw_dir)
            except NotImplementedError as exc:
                reports.append(SourceReport(source.id, "skipped", warnings=[str(exc)]))
                continue
            counts, warnings = quality_checks(source, units)
            for unit in units:
                f.write(unit.model_dump_json() + "\n")
            reports.append(SourceReport(source.id, "parsed", counts, warnings))
    return out_path, reports


def load_units(path: Path) -> list[LegalUnit]:
    with path.open(encoding="utf-8") as f:
        return [LegalUnit.model_validate_json(line) for line in f if line.strip()]
