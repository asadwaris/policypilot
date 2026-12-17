# ADR 0002 — Python tooling

**Status:** Accepted · **Date:** 2026-12-17

## Decision
| Concern | Choice | Reason |
|---|---|---|
| Packaging / env | **uv** + `pyproject.toml` | Fast, reproducible lockfile, one tool |
| Lint + format | **ruff** | Replaces flake8/isort/black, very fast |
| Tests | **pytest** with HTML/text fixtures | Parsers are tested offline; no network in CI |
| CLI | **typer** + rich | Readable commands, nice tables for data-quality checks |
| Data models | **pydantic v2** | Validation + JSON serialisation for JSONL |
| Hooks | **pre-commit** | Same checks locally and in CI |
| CI | **GitHub Actions** | Lint + tests on every push / PR |

## Consequences
CI never downloads law texts (EUR-Lex may block bots). Parsers are validated against fixtures that copy both EUR-Lex layouts, and against real data locally with `make parse` (count checks: GDPR 99 articles, AI Act 113, PDPL 43).
