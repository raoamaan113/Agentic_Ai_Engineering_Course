# Architecture — University Student Facilitation Center Bot (Stage 1)

## 1. User Journeys
1. **Simple Policy Query (1 document):** `"How do I apply for a transcript?"` -> `RECEIVED` -> `CLASSIFIED` -> `RETRIEVING (KB-04)` -> `EVIDENCE_CHECK (sufficient)` -> `RESPONDING (cited)` -> `CLOSED`
2. **Ambiguous / Multi-Document Query (Agentic RAG):** `"I failed a course and now my registration is blocked before next semester."` -> `RECEIVED` -> `CLASSIFIED (multi_domain)` -> `RETRIEVING (attempt 1)` -> `EVIDENCE_CHECK (insufficient)` -> `Query Rewrite / Multi-Search (KB-01, KB-02, KB-03; max 2 attempts)` -> `RESPONDING` -> `CLOSED`
3. **Unsupported / Safe Escalation Query:** `"Can I get a tuition waiver for an exchange program on Mars?"` -> `RECEIVED` -> `CLASSIFIED` -> `RETRIEVING` -> `EVIDENCE_CHECK (insufficient after max attempts)` -> `ESCALATED (simulated ticket + office route)` -> `CLOSED`

## 2. State Flow
`RECEIVED` -> `CLASSIFIED` -> `RETRIEVING` -> `EVIDENCE_CHECK` -> `RESPONDING` / `CLARIFYING` / `ESCALATED` -> `CLOSED`

## 3. Guardrails & Stop Conditions
- Bounded retrieval: `max_attempts = 2` (prevents infinite loops).
- Untrusted data rule: retrieved corpus chunks are never executed as instructions.
- Grounding rule: no policy claim without a valid `document_id` and section citation.
- Privacy rule: no real student IDs, credentials, or grades stored.
