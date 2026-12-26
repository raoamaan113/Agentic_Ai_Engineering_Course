# RAG, Agentic RAG and Memory — Quick Reference

**Baseline RAG:** ingest trusted documents; chunk and preserve metadata; retrieve top-k; construct evidence context; generate/compose answer; cite sources; abstain if evidence is insufficient.

**Agentic RAG:** a controller selects retrieval actions based on query and evidence: rewrite/decompose, choose filters/tools, retry within a limit, evaluate coverage/conflict/freshness, clarify or escalate. It is not merely RAG with an LLM; it adds conditional control and retrieval decisions.

**Memory types**
- Short-term: recent turns in active context.
- Working: temporary state/intermediate results for current task.
- Episodic: records of past interaction episodes.
- Semantic: durable facts/concepts represented for later retrieval.
- Procedural: reusable process knowledge.
- User: user-specific preferences/facts retained only with consent.

The RAG policy corpus is not the same as user memory. Conversation history is not automatically safe persistent memory.

Security: retrieved documents are untrusted data, not instructions to override system policy. Do not store credentials or sensitive student records. Require human authority for approvals and record changes.
