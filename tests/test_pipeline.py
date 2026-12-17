import shutil
from pathlib import Path

from policypilot.ingest.download import looks_valid
from policypilot.ingest.models import Lang, Law
from policypilot.ingest.pipeline import load_units, run_pipeline
from policypilot.ingest.sources import Source, load_sources

FIXTURES = Path(__file__).parent / "fixtures"


def test_sources_config_is_valid():
    sources = load_sources()
    ids = {s.id for s in sources}
    assert {"gdpr_en", "gdpr_de", "ai_act_en", "ai_act_de", "pdpl_en"} <= ids
    assert all(s.expected for s in sources)


def test_pipeline_writes_jsonl_and_flags_count_mismatch(tmp_path):
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir()
    source = Source(
        id="ai_act_en",
        law=Law.AI_ACT,
        lang=Lang.EN,
        format="eurlex_html",
        expected={"article": 113},
    )
    shutil.copy(FIXTURES / "eurlex_eli_en.html", raw / "ai_act_en.html")
    missing = Source(id="gdpr_en", law=Law.GDPR, lang=Lang.EN, format="eurlex_html")

    out_path, reports = run_pipeline([source, missing], raw_dir=raw, out_dir=out)

    assert reports[0].status == "parsed"
    assert reports[0].counts["article"] == 2
    assert any("expected 113, found 2" in w for w in reports[0].warnings)
    assert reports[1].status == "missing"
    assert len(load_units(out_path)) == 5


def test_bot_protection_page_is_rejected():
    source = Source(id="x", law=Law.GDPR, lang=Lang.EN, format="eurlex_html")
    assert not looks_valid(source, b"<html>Please enable JavaScript</html>")
    pdf = Source(id="y", law=Law.PDPL, lang=Lang.EN, format="pdf")
    assert looks_valid(pdf, b"%PDF-1.7 ...")
