from policypilot.ingest.eurlex import clean_text, parse_eurlex_html
from policypilot.ingest.models import Lang, Law, UnitType


def _by_ref(units):
    return {u.ref: u for u in units}


def test_eli_layout_extracts_articles_recitals_and_annexes(fixture_text):
    units = parse_eurlex_html(fixture_text("eurlex_eli_en.html"), Law.AI_ACT, Lang.EN)
    refs = _by_ref(units)

    assert set(refs) == {
        "ai_act:recital:1",
        "ai_act:recital:2",
        "ai_act:article:1",
        "ai_act:article:2",
        "ai_act:annex:III",
    }
    assert refs["ai_act:article:1"].title == "Subject matter"
    assert refs["ai_act:article:2"].title == "Scope"
    assert refs["ai_act:annex:III"].title == "High-risk AI systems referred to in Article 6(2)"


def test_recital_number_prefix_is_removed(fixture_text):
    units = _by_ref(parse_eurlex_html(fixture_text("eurlex_eli_en.html"), Law.AI_ACT, Lang.EN))
    assert units["ai_act:recital:1"].text.startswith("The purpose of this Regulation")


def test_points_become_one_paragraph_per_row_without_duplicates(fixture_text):
    article = _by_ref(parse_eurlex_html(fixture_text("eurlex_eli_en.html"), Law.AI_ACT, Lang.EN))[
        "ai_act:article:1"
    ]
    assert article.paragraphs[0].startswith("1. The purpose")
    assert any(p.startswith("(a) harmonised rules") for p in article.paragraphs)
    assert any(p.startswith("(b) prohibitions") for p in article.paragraphs)
    # nested point (i) appears once, inside row (a), not as its own paragraph
    assert sum("nested point text" in p for p in article.paragraphs) == 1
    # headings are not body text
    assert not any(p.startswith("Article") for p in article.paragraphs)


def test_legacy_layout_german_stops_at_next_article_and_chapter(fixture_text):
    units = parse_eurlex_html(fixture_text("eurlex_legacy_de.html"), Law.GDPR, Lang.DE)
    refs = _by_ref(units)

    assert set(refs) == {"gdpr:article:1", "gdpr:article:2", "gdpr:article:5"}
    assert all(u.unit_type == UnitType.ARTICLE for u in units)
    art2 = refs["gdpr:article:2"]
    assert art2.title == "Sachlicher Anwendungsbereich"
    assert len(art2.paragraphs) == 2  # paragraph + point a), chapter heading excluded
    assert "KAPITEL" not in art2.text
    assert refs["gdpr:article:5"].lang == Lang.DE


def test_ref_is_language_independent(fixture_text):
    de = parse_eurlex_html(fixture_text("eurlex_legacy_de.html"), Law.GDPR, Lang.DE)[0]
    assert de.ref == "gdpr:article:1"
    assert de.uid == "gdpr:article:1:de"
    assert de.citation == "GDPR Art. 1"


def test_clean_text_handles_nbsp_and_whitespace():
    assert clean_text("Article\xa01 \n  text") == "Article 1 text"
