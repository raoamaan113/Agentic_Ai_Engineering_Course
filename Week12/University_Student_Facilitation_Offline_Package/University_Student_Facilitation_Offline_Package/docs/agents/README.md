# 10-Agent Architecture — University Student Facilitation Center Bot

1. **Intake & Guardrail Agent** — Detects prompt injection, strips/rejects PII persistence attempts, initializes state (`RECEIVED`).
2. **Intent & Routing Classifier** — Maps queries into allowed categories (`CLASSIFIED`).
3. **Clarification Agent** — Flags underspecified requests before retrieval when needed (`CLARIFYING`).
4. **Query Planner / Rewriter** — Expands multi-domain queries on retry (`max_attempts = 2`).
5. **Retriever Agent (`app/kb.py`)** — Loads chunks from `data/knowledge_base` and scores lexical/section matches.
6. **Evidence Grader (`app/agentic_rag.py`)** — Evaluates whether retrieved chunks satisfy grounding thresholds.
7. **Specialist Policy Synthesizer** — Drafts answers strictly from retrieved chunks with `document_id` citations.
8. **Memory & Consent Steward (`app/memory.py`)** — Enforces explicit consent for SQLite preferences and supports forget/redaction.
9. **QA & Grounding Auditor** — Verifies citations, blocks ungrounded claims, and assigns `PASS` / `REVISE` / `ESCALATE`.
10. **Escalation & Ticketing Agent (`app/tools.py`)** — Routes to `data/office_directory.json` and creates `SIMULATED_NOT_SUBMITTED` tickets.
