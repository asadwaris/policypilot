"""Parser for the Saudi Personal Data Protection Law (PDPL), English PDF.

Saudi English translations write headings in several styles:
"Article 1", "Article (1)", "Article One", "Article Twenty-First: Definitions".
Line-wrapped PDFs can also start a line with an in-text reference such as
"Article 5 of this Law ...". To avoid false headings we only accept a heading
whose number is exactly the previous article number + 1.
"""

from __future__ import annotations

import re
from pathlib import Path

from policypilot.ingest.eurlex import clean_text
from policypilot.ingest.models import Lang, Law, LegalUnit, UnitType

_UNITS = {
    "one": 1,
    "first": 1,
    "two": 2,
    "second": 2,
    "three": 3,
    "third": 3,
    "four": 4,
    "fourth": 4,
    "five": 5,
    "fifth": 5,
    "six": 6,
    "sixth": 6,
    "seven": 7,
    "seventh": 7,
    "eight": 8,
    "eighth": 8,
    "nine": 9,
    "ninth": 9,
    "ten": 10,
    "tenth": 10,
    "eleven": 11,
    "eleventh": 11,
    "twelve": 12,
    "twelfth": 12,
    "thirteen": 13,
    "thirteenth": 13,
    "fourteen": 14,
    "fourteenth": 14,
    "fifteen": 15,
    "fifteenth": 15,
    "sixteen": 16,
    "sixteenth": 16,
    "seventeen": 17,
    "seventeenth": 17,
    "eighteen": 18,
    "eighteenth": 18,
    "nineteen": 19,
    "nineteenth": 19,
}
_TENS = {
    "twenty": 20,
    "twentieth": 20,
    "thirty": 30,
    "thirtieth": 30,
    "forty": 40,
    "fortieth": 40,
    "fifty": 50,
    "fiftieth": 50,
}

HEADING_RE = re.compile(
    r"^\s*Article\s+"
    r"(?:\(\s*(?P<paren>\d+)\s*\)|(?P<digits>\d+)|(?P<words>[A-Za-z]+(?:[\s-][A-Za-z]+)?))"
    r"\s*(?:[:.\-\u2013\u2014]\s*(?P<title>.*))?$"
)
MAX_HEADING_LENGTH = 90
NEW_PARAGRAPH_RE = re.compile(r"^\s*(?:\d+|[a-z])\s*[-.)]\s+")
PAGE_NUMBER_RE = re.compile(r"^\s*\d+\s*(?:/\s*\d+)?\s*$")


def words_to_number(words: str) -> int | None:
    """'Twenty-First' -> 21, 'Forty Three' -> 43, 'Seventh' -> 7. None if not a number."""
    total = 0
    for part in re.split(r"[\s-]+", words.strip().lower()):
        if part in _TENS:
            total += _TENS[part]
        elif part in _UNITS:
            total += _UNITS[part]
        else:
            return None
    return total or None


def _heading_number(line: str) -> tuple[int, str | None] | None:
    if len(line) > MAX_HEADING_LENGTH:
        return None
    m = HEADING_RE.match(line)
    if not m:
        return None
    if m.group("paren") or m.group("digits"):
        number = int(m.group("paren") or m.group("digits"))
    else:
        parsed = words_to_number(m.group("words"))
        if parsed is None:
            return None
        number = parsed
    title = clean_text(m.group("title")) if m.group("title") else None
    return number, title or None


def _looks_like_title(line: str) -> bool:
    return (
        len(line) <= 60
        and not line.endswith((".", ":", ";", ","))
        and not NEW_PARAGRAPH_RE.match(line)
    )


def parse_pdpl_text(
    text: str, lang: Lang = Lang.EN, source_url: str | None = None
) -> list[LegalUnit]:
    """Split extracted PDPL text into articles."""
    units: list[LegalUnit] = []
    current: dict | None = None
    expected_next = 1

    def flush() -> None:
        if current is not None:
            paragraphs = [clean_text(p) for p in current["paragraphs"] if clean_text(p)]
            units.append(
                LegalUnit(
                    law=Law.PDPL,
                    lang=lang,
                    unit_type=UnitType.ARTICLE,
                    number=str(current["number"]),
                    title=current["title"],
                    paragraphs=paragraphs,
                    source_url=source_url,
                )
            )

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or PAGE_NUMBER_RE.match(line):
            continue
        heading = _heading_number(line)
        if heading and heading[0] == expected_next:
            flush()
            current = {"number": heading[0], "title": heading[1], "paragraphs": []}
            expected_next += 1
            continue
        if current is None:
            continue  # preamble before Article 1
        if current["title"] is None and not current["paragraphs"] and _looks_like_title(line):
            current["title"] = line  # short title on the line after "Article N"
        elif not current["paragraphs"] or NEW_PARAGRAPH_RE.match(line):
            current["paragraphs"].append(line)
        else:
            current["paragraphs"][-1] += " " + line
    flush()
    return units


def extract_pdf_text(path: Path) -> str:
    import fitz  # PyMuPDF; imported lazily so the HTML pipeline works without it

    with fitz.open(path) as doc:
        return "\n".join(page.get_text("text") for page in doc)


def parse_pdpl_pdf(
    path: Path, lang: Lang = Lang.EN, source_url: str | None = None
) -> list[LegalUnit]:
    if lang != Lang.EN:
        raise NotImplementedError("Arabic PDPL parsing is planned for Day 2.")
    return parse_pdpl_text(extract_pdf_text(path), lang=lang, source_url=source_url)
