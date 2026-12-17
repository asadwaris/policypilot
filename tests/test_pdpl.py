import pytest

from policypilot.ingest.pdpl import parse_pdpl_text, words_to_number


@pytest.mark.parametrize(
    ("words", "expected"),
    [("One", 1), ("Seventh", 7), ("Twenty-First", 21), ("Forty Three", 43), ("Chapter", None)],
)
def test_words_to_number(words, expected):
    assert words_to_number(words) == expected


def test_parses_mixed_heading_styles_in_order(fixture_text):
    units = parse_pdpl_text(fixture_text("pdpl_en.txt"))
    assert [u.number for u in units] == ["1", "2", "3"]
    assert units[0].title == "Definitions"
    assert units[1].title == "Scope of Application"
    assert units[2].title is None  # body text on the next line is not mistaken for a title


def test_in_text_reference_does_not_start_new_article(fixture_text):
    art2 = parse_pdpl_text(fixture_text("pdpl_en.txt"))[1]
    assert "Article 5 of this Law shall not apply" in art2.text
    assert art2.paragraphs[0].startswith("1- This Law shall apply")
    assert art2.paragraphs[-1].startswith("2- This Law shall also apply")


def test_page_numbers_and_wrapped_lines(fixture_text):
    art1 = parse_pdpl_text(fixture_text("pdpl_en.txt"))[0]
    # wrapped line joined, page number "3" dropped
    assert "identifying an individual specifically." in art1.text
    assert not any(p.strip() == "3" for p in art1.paragraphs)
    assert art1.ref == "pdpl:article:1"


def test_pdf_end_to_end(tmp_path, fixture_text):
    import fitz

    from policypilot.ingest.pdpl import parse_pdpl_pdf

    pdf_path = tmp_path / "pdpl_en.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((40, 40), fixture_text("pdpl_en.txt"), fontsize=8)
    doc.save(pdf_path)
    doc.close()

    units = parse_pdpl_pdf(pdf_path)
    assert [u.number for u in units] == ["1", "2", "3"]
