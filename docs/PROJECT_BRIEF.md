# Project Brief — PolicyPilot

## Objective
Build a production-style, multilingual compliance agent that answers questions about **GDPR**, the **EU AI Act** and the **Saudi PDPL** with **article-level citations**, and prove its quality, cost and reliability with **measured numbers**.

## Why this project
- **Real problem:** companies operating in the EU and the Gulf must comply with both regimes; answers must be cited and comparable across jurisdictions.
- **Target markets:** Germany (GDPR, data sovereignty, German-language use cases) and the Gulf (PDPL enforcement, Arabic).
- **Skills shown:** agentic RAG, MCP, caching, evaluation harness, guardrails, observability, deployment, NVIDIA NeMo tooling.

## Users
Compliance officers, privacy engineers and product teams who need a fast first answer with sources they can verify.

## In scope
- GDPR + EU AI Act (EN, DE), Saudi PDPL (EN, AR)
- Cited Q&A, GDPR-vs-PDPL comparison, compliance checklists
- MCP server, web UI, REST API
- Evaluation harness with golden set + CI regression gate

## Out of scope (non-goals)
- Legal advice or legal opinions
- Other jurisdictions, case law, national implementation laws
- User accounts / multi-tenancy

## Success metrics (targets — results will be reported only as measured)
| Metric | Target |
|---|---|
| Retrieval recall@5 (golden set) | ≥ 0.90 |
| Citation precision | ≥ 0.90 |
| Correct refusal on unanswerable questions | ≥ 0.90 |
| p95 latency (cache miss) | < 8 s |
| Cost per query (avg) | measured and reduced vs naive baseline |

## Definition of done
Live URL · README with results table · tests green in CI · 3-minute demo video · MCP demo in Claude Desktop.
