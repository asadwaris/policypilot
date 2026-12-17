# PolicyPilot 🧭

**A multilingual compliance agent for GDPR, the EU AI Act and Saudi PDPL that answers with article-level citations.**

> ⚠️ PolicyPilot gives information, not legal advice.

![CI](https://github.com/asadwaris/policypilot/actions/workflows/ci.yml/badge.svg)

---

## The problem

Companies that work in both the **EU** and **Saudi Arabia** have to follow two data-protection regimes at once: **GDPR** (+ the new **EU AI Act**) and the **Saudi Personal Data Protection Law (PDPL)**. Questions like:

- *"Can we send customer data from Riyadh to a server in Frankfurt?"*
- *"Welche Pflichten hat ein Anbieter eines Hochrisiko-KI-Systems?"*
- *"Give me a checklist for launching a chatbot in KSA and the EU."*

need answers that cite the **exact article**, compare **two jurisdictions**, and work in **English, German and Arabic**. Generic chatbots hallucinate article numbers. PolicyPilot is built to be measurably correct, cheap and safe.

## What it does (target, built over 14 days)

| Capability | How |
|---|---|
| Cited answers | Article-level retrieval + citation verifier that refuses when evidence is missing |
| Cross-law comparison | Agent tool that retrieves matching provisions from GDPR and PDPL side by side |
| Multilingual | EN + DE official texts, Arabic PDPL; cross-lingual retrieval |
| Agentic | LangGraph agent with tools: `search_law`, `get_article`, `compare_provisions`, `make_checklist` |
| MCP | Same tools exposed as an MCP server for Claude Desktop / any MCP client |
| Reliability | Retries, timeouts, fallback models, circuit breaker, budget cap per request |
| Caching | Exact cache, semantic cache (with measured false-hit rate), provider prompt caching |
| Guardrails | NVIDIA NeMo Guardrails: topic, jailbreak, PII masking, "not legal advice" |
| Private mode | Queries with personal data go to a self-hosted Qwen model instead of an external API |
| Evaluation | 150-question golden set, retrieval + answer metrics, regression gate in CI |
| Observability | Langfuse traces (latency, tokens, cost) + NVIDIA NeMo Agent Toolkit profiling |
| Deployment | Docker, GitHub Actions, Cloud Run in Frankfurt (EU-hosted) |

## Architecture (target)

```mermaid
flowchart TD
    U[User: Web UI / Claude Desktop via MCP] --> API[FastAPI]
    API --> GI[NeMo Guardrails: input rails]
    GI --> C{Cache: exact / semantic}
    C -- hit --> API
    C -- miss --> AG[LangGraph agent]
    AG --> R[Router: lookup / compare / checklist / out-of-scope]
    R --> T[Tools]
    T --> Q[(Qdrant hybrid search + reranker)]
    AG --> V[Citation verifier]
    AG --> GW[LiteLLM gateway]
    GW --> G[Gemini - Vertex AI]
    GW --> O[OpenAI]
    GW --> N[Nemotron - NVIDIA NIM]
    GW --> L[Qwen3 self-hosted: private mode]
    V --> GO[NeMo Guardrails: output rails]
    GO --> API
    AG -.-> LF[Langfuse traces]
```

## Data

| Law | Languages | Source |
|---|---|---|
| GDPR (Regulation (EU) 2016/679) | EN, DE | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj) |
| EU AI Act (Regulation (EU) 2024/1689) | EN, DE | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) |
| Saudi PDPL + Implementing Regulations | EN, AR | [SDAIA](https://sdaia.gov.sa) |

Texts are parsed into **article-level units** with a **language-independent reference** (e.g. `gdpr:article:46`), so the same gold label works for English, German and Arabic evaluation questions. See [ADR 0001](docs/adr/0001-article-level-units.md).

## Results

*To be filled with measured numbers only.* Planned ablation:

| Variant | recall@5 | correctness | cost/query | p95 latency |
|---|---|---|---|---|
| Naive RAG (fixed chunks, dense) | – | – | – | – |
| + article-level units | – | – | – | – |
| + hybrid search | – | – | – | – |
| + reranker | – | – | – | – |
| + citation verifier | – | – | – | – |
| + caching | – | – | – | – |

## Quickstart

```bash
# 1. Install (requires uv: https://docs.astral.sh/uv/)
make setup

# 2. Download official texts (EUR-Lex may require a manual browser download; the CLI tells you how)
make download

# 3. Parse into article-level units + data-quality checks
make parse

# 4. Look at one article
uv run policypilot show gdpr:article:46 --lang de
```

Run checks: `make check` (ruff + pytest).

## Project status

| Day | Milestone | Status |
|---|---|---|
| 1 | Repo, CI, ingestion (EUR-Lex + PDPL parsers) | ✅ |
| 2 | Arabic PDPL, implementing regulations, real-data checks | ⏳ |
| 3–4 | Golden set + eval harness + baseline | ⏳ |
| 5 | Hybrid search, embedding comparison, reranker | ⏳ |
| 6–7 | LangGraph agent + citation verifier | ⏳ |
| 8–9 | LLM gateway + caching | ⏳ |
| 10 | NeMo Guardrails | ⏳ |
| 11–12 | MCP server, API, UI, observability | ⏳ |
| 13–14 | Deploy, load test, demo | ⏳ |

Full plan: [docs/ROADMAP.md](docs/ROADMAP.md) · Decisions: [docs/adr](docs/adr) · Log: [docs/PROGRESS.md](docs/PROGRESS.md)

## License

Code: MIT. Legal texts: © European Union (EUR-Lex); SDAIA (PDPL). Not legal advice.
