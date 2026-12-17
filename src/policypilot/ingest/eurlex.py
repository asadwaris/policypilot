"""Parser for EUR-Lex HTML (GDPR, EU AI Act) in any EU language.

EUR-Lex serves two HTML layouts:

* **ELI layout** (newer acts, e.g. the AI Act): every article is wrapped in
  ``<div class="eli-subdivision" id="art_N">``, recitals in ``id="rct_N"`` and
  annexes in ``id="anx_X"``.
* **Legacy layout** (older acts): a flat list of ``<p>`` elements where an
  article starts at ``<p class="ti-art">Article N</p>``.

We try the ELI layout first and fall back to the legacy layout. Points such as
"(a) ..." live in tables; each table row becomes one paragraph.
"""

from __future__ import annotations

import re

from bs4 import BeautifulSoup, Tag

from policypilot.ingest.models import Lang, Law, LegalUnit, UnitType

ARTICLE_HEADING_CLASSES = {"ti-art", "oj-ti-art"}
SUBTITLE_CLASSES = {"sti-art", "oj-sti-art"}
DOC_TITLE_CLASSES = {"doc-ti", "oj-doc-ti"}
SECTION_CLASSES = {
    "ti-section-1",
    "ti-section-2",
    "oj-ti-section-1",
    "oj-ti-section-2",
    *DOC_TITLE_CLASSES,
}
# Paragraph classes that are headings, not body text.
NON_BODY_CLASSES = ARTICLE_HEADING_CLASSES | SUBTITLE_CLASSES | SECTION_CLASSES

ARTICLE_ID_RE = re.compile(r"^art_(\d+[a-z]?)$")
RECITAL_ID_RE = re.compile(r"^rct_(\d+)$")
ANNEX_ID_RE = re.compile(r"^anx_([IVXLC]+)$")
# "Article 46" (EN), "Artikel 46" (DE), "Article 46" (FR) ...
ARTICLE_HEADING_RE = re.compile(
    r"^\s*(?:Article|Artikel|Artículo|Articolo)\s+(\d+[a-z]?)\s*$", re.I
)
LEADING_RECITAL_NUMBER_RE = re.compile(r"^\(\d+\)\s*")


def clean_text(text: str) -> str:
    """Collapse whitespace (including non-breaking spaces) into single spaces."""
    return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()


def _classes(el: Tag) -> set[str]:
    return set(el.get("class") or [])


def _inside(el: Tag, ancestor_name: str, stop: Tag) -> bool:
    """True if `el` has an ancestor named `ancestor_name` below `stop`."""
    parent = el.parent
    while parent is not None and parent is not stop:
        if parent.name == ancestor_name:
            return True
        parent = parent.parent
    return False


def _table_rows(table: Tag) -> list[str]:
    """One paragraph per top-level table row, e.g. '(a) the data subject has ...'."""
    rows = []
    for tr in table.find_all("tr"):
        if tr.find_parent("table") is not table:
            continue  # row of a nested table: already included in its parent cell's text
        cells = [clean_text(td.get_text(" ")) for td in tr.find_all("td", recursive=False)]
        row_text = " ".join(c for c in cells if c)
        if row_text:
            rows.append(row_text)
    return rows


def _body_paragraphs(container: Tag) -> list[str]:
    """Body text of an article/annex container, in document order."""
    paragraphs: list[str] = []
    for el in container.find_all(["p", "table"]):
        if _inside(el, "table", container):
            continue
        if el.name == "table":
            paragraphs.extend(_table_rows(el))
        elif not (_classes(el) & NON_BODY_CLASSES):
            text = clean_text(el.get_text(" "))
            if text:
                paragraphs.append(text)
    return paragraphs


def _first_text(container: Tag, classes: set[str]) -> str | None:
    el = container.find("p", class_=lambda c: c in classes)
    return clean_text(el.get_text(" ")) if el else None


def _parse_eli(soup: BeautifulSoup, law: Law, lang: Lang, url: str | None) -> list[LegalUnit]:
    units: list[LegalUnit] = []

    for div in soup.find_all("div", id=RECITAL_ID_RE):
        number = RECITAL_ID_RE.match(div["id"]).group(1)  # type: ignore[union-attr]
        text = LEADING_RECITAL_NUMBER_RE.sub("", clean_text(div.get_text(" ")))
        if text:
            units.append(
                LegalUnit(
                    law=law,
                    lang=lang,
                    unit_type=UnitType.RECITAL,
                    number=number,
                    paragraphs=[text],
                    source_url=url,
                )
            )

    for div in soup.find_all("div", id=ARTICLE_ID_RE):
        number = ARTICLE_ID_RE.match(div["id"]).group(1)  # type: ignore[union-attr]
        units.append(
            LegalUnit(
                law=law,
                lang=lang,
                unit_type=UnitType.ARTICLE,
                number=number,
                title=_first_text(div, SUBTITLE_CLASSES),
                paragraphs=_body_paragraphs(div),
                source_url=url,
            )
        )

    for div in soup.find_all("div", id=ANNEX_ID_RE):
        number = ANNEX_ID_RE.match(div["id"]).group(1)  # type: ignore[union-attr]
        doc_titles = [
            clean_text(p.get_text(" "))
            for p in div.find_all("p", class_=lambda c: c in DOC_TITLE_CLASSES)
        ]
        # First doc-title is "ANNEX III", the second (if any) is the annex name.
        title = doc_titles[1] if len(doc_titles) > 1 else (doc_titles[0] if doc_titles else None)
        units.append(
            LegalUnit(
                law=law,
                lang=lang,
                unit_type=UnitType.ANNEX,
                number=number,
                title=title,
                paragraphs=_body_paragraphs(div),
                source_url=url,
            )
        )
    return units


def _parse_legacy(soup: BeautifulSoup, law: Law, lang: Lang, url: str | None) -> list[LegalUnit]:
    """Walk flat <p> siblings: an article runs until the next article or section heading."""
    units: list[LegalUnit] = []
    headings = [
        p
        for p in soup.find_all("p", class_=lambda c: c in ARTICLE_HEADING_CLASSES)
        if ARTICLE_HEADING_RE.match(clean_text(p.get_text(" ")))
    ]
    for heading in headings:
        number = ARTICLE_HEADING_RE.match(clean_text(heading.get_text(" "))).group(1)  # type: ignore[union-attr]
        title: str | None = None
        paragraphs: list[str] = []
        for sib in heading.find_next_siblings():
            if not isinstance(sib, Tag):
                continue
            classes = _classes(sib)
            if classes & (ARTICLE_HEADING_CLASSES | SECTION_CLASSES):
                break
            if classes & SUBTITLE_CLASSES and title is None:
                title = clean_text(sib.get_text(" "))
            elif sib.name == "table":
                paragraphs.extend(_table_rows(sib))
            elif sib.name == "p":
                text = clean_text(sib.get_text(" "))
                if text:
                    paragraphs.append(text)
        units.append(
            LegalUnit(
                law=law,
                lang=lang,
                unit_type=UnitType.ARTICLE,
                number=number,
                title=title,
                paragraphs=paragraphs,
                source_url=url,
            )
        )
    return units


def parse_eurlex_html(
    html: str, law: Law, lang: Lang, source_url: str | None = None
) -> list[LegalUnit]:
    """Parse a EUR-Lex HTML document into articles, recitals and annexes."""
    soup = BeautifulSoup(html, "lxml")
    units = _parse_eli(soup, law, lang, source_url)
    if not any(u.unit_type == UnitType.ARTICLE for u in units):
        units = _parse_legacy(soup, law, lang, source_url)

    # De-duplicate (EUR-Lex sometimes repeats anchors) keeping the first occurrence.
    seen: set[str] = set()
    unique = []
    for unit in units:
        if unit.uid not in seen:
            seen.add(unit.uid)
            unique.append(unit)
    return unique
