# Roadmap — 14 days × 4–5 h

| Day | Work | Output |
|---|---|---|
| 1 | Repo, CI, download + parse EUR-Lex/PDPL | `units.jsonl` + count checks |
| 2 | Arabic PDPL parser, PDPL Implementing Regulations, fix real-data edge cases | All sources parsed, 0 warnings |
| 3 | Golden set v1 (LLM-drafted) + start manual verification | `eval/golden.jsonl` (~150 items) |
| 4 | Finish golden set; retrieval eval harness; **naive baseline** | First ablation row |
| 5 | Qdrant hybrid; embedding comparison (bge-m3 / NVIDIA / Vertex / OpenAI); reranker | Ablation rows 2–4 |
| 6 | LangGraph agent: router, tools, cited answers (Pydantic) | Working agent |
| 7 | Citation verifier, refusals; LLM-as-judge + calibration on 40 human labels | Answer metrics |
| 8 | LiteLLM gateway: Gemini/OpenAI/Nemotron, retries, fallback, cost cap; private mode (Qwen) | Reliability tests |
| 9 | Caching (exact + semantic + prompt); tune threshold; hit / false-hit rate | Cost + latency numbers |
| 10 | NeMo Guardrails (topic, jailbreak, PII, disclaimer) + injection tests | Guardrail metrics |
| 11 | MCP server (FastMCP) + FastAPI streaming | Claude Desktop demo |
| 12 | Streamlit UI; Langfuse tracing; NeMo Agent Toolkit profiling | Traces + profile report |
| 13 | Docker, CI eval gate, deploy to Cloud Run (Frankfurt) | Live URL |
| 14 | Load test, final eval, README results, demo video | Done ✅ |
