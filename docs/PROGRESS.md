# Progress log

Write 3–5 lines per day: what you built, what you measured, what broke, what you decided. This log becomes your interview stories.

## Day 1 — 2026-12-17
- Repo set up: uv, ruff, pytest, pre-commit, GitHub Actions CI.
- Ingestion: EUR-Lex HTML parser (ELI + legacy layouts, EN/DE), PDPL English PDF parser (mixed heading styles, sequence check against in-text references), download with retries + bot-page detection, JSONL output + count checks.
- Decision: article-level units with language-independent refs (ADR 0001).
- TODO (Asad): run `make download && make parse` on real data, record counts below.

| Source | Articles | Recitals | Annexes | Warnings |
|---|---|---|---|---|
| gdpr_en | | | | |
| gdpr_de | | | | |
| ai_act_en | | | | |
| ai_act_de | | | | |
| pdpl_en | | | | |
