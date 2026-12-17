# ADR 0001 — Article-level units with language-independent references

**Status:** Accepted · **Date:** 2026-12-17

## Context
Legal texts have a natural structure (articles, recitals, annexes). Generic RAG splits text into fixed-size chunks, which cuts articles in half and makes citations unreliable. We also need to evaluate German and Arabic questions without the author being fluent in those languages.

## Decision
1. Parse every law into **units = one article / recital / annex in one language**.
2. Give each unit a **language-independent `ref`**, e.g. `gdpr:article:46`, plus a per-language `uid` (`gdpr:article:46:de`).
3. Official translations keep article numbering identical, so **gold labels in the evaluation set are refs**, valid for every language.
4. Long articles may later be split into paragraphs **inside** a unit (keeping the parent `ref`), never across units.

## Consequences
- ✅ Citations map 1:1 to real articles; citation precision is measurable.
- ✅ Cross-lingual evaluation without fluency.
- ⚠️ Very long articles (e.g. definitions) may exceed embedding limits → paragraph-level sub-chunks, measured in the Day 5 ablation against fixed-size chunking.
