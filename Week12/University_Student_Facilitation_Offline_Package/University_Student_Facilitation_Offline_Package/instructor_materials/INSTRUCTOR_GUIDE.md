# Instructor Guide
Use the 180-minute schedule from the student brief. This ZIP supplies a starter baseline, not a finished submission.

Suggested checkpoints:
0–10 setup; 10–25 architecture; 25–40 corpus/chunk metadata; 40–60 baseline RAG; 60–80 Agentic RAG; 80–100 memory; 100–120 tools; 120–135 orchestration; 135–150 evaluation/security; 150–165 surprise change; 165–180 demo/viva.

Implementation caveats:
1. Retrieval is lexical token overlap, not embeddings or semantic similarity.
2. Evidence threshold is a heuristic and must be tested.
3. Answer composition displays retrieved evidence rather than calling a runtime LLM.
4. Agentic RAG uses a bounded synonym rewrite; extend with decomposition, metadata filters or reranking.
5. SQLite demonstrates local memory; students must prove per-user isolation.
6. Ticket IDs are simulated and never submitted to a real system.

Viva:
- Why is lexical overlap not semantic similarity?
- What does top-k control?
- Why can a high retrieval score still be insufficient?
- What distinguishes Agentic RAG from a fixed chain?
- Explain six memory types.
- How prevent cross-user memory leakage?
- What is a safe termination condition?
- Why is retrieved text untrusted?
- Which operations need human approval?
- What would be required for offline embeddings/local LLM?
