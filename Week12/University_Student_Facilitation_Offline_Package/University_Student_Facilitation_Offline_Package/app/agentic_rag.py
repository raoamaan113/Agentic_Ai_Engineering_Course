import re
from typing import Any
from app.kb import load_chunks, retrieve


def _rewrite_query(query: str) -> str:
    q = query.lower()
    expansions = []
    if any(k in q for k in ("fail", "failed", "repeat", "withdraw", "drop")):
        expansions.append("repeat withdrawal prerequisite deficiency")
    if any(k in q for k in ("register", "registration", "portal", "hold", "deficiency", "courses")):
        expansions.append("course registration add drop prerequisite deficiency hold")
    if any(k in q for k in ("transcript", "letter", "degree", "completion", "request")):
        expansions.append("transcript enrollment certificate office")
    if any(k in q for k in ("elective", "advisor", "advising")):
        expansions.append("elective selection eligibility")
    if any(k in q for k in ("complaint", "ticket", "follow up", "escalate")):
        expansions.append("complaint ticket escalation")
    extra = " ".join(expansions)
    return f"{query} {extra}".strip() if extra else query


def _assess_evidence(chunks: list[dict[str, Any]], query: str) -> tuple[bool, str]:
    if not chunks:
        return False, "no_chunks_retrieved"
    terms = {t.lower() for t in re.findall(r"\w+", query) if len(t) > 2}
    if not terms:
        return True, "sufficient"
    corpus_text = " ".join((c.get("text", "") + " " + c.get("section", "")).lower() for c in chunks)
    overlap = sum(1 for t in terms if t in corpus_text)
    ratio = overlap / max(1, len(terms))
    doc_ids = {c.get("document_id", "") for c in chunks}
    if ratio >= 0.30 or (len(doc_ids) >= 2 and overlap >= 2):
        return True, "sufficient"
    return False, "weak_evidence"


def agentic_retrieve(
    query: str,
    chunks: list[dict[str, Any]] | None = None,
    top_k: int = 3,
    max_attempts: int = 2,
) -> dict[str, Any]:
    if chunks is None:
        chunks = load_chunks()

    bounded_max = max(1, min(int(max_attempts), 2))
    attempts: list[dict[str, Any]] = []
    best_chunks: list[dict[str, Any]] = []
    current_query = query
    status = "insufficient_evidence"
    reason = "not_started"

    for attempt_num in range(1, bounded_max + 1):
        hits = retrieve(current_query, chunks=chunks, top_k=top_k, min_score=0.15)
        if hits:
            best_chunks = hits
        sufficient, reason = _assess_evidence(hits, query)
        attempts.append({
            "attempt": attempt_num,
            "query": current_query,
            "hits_count": len(hits),
            "source_ids": sorted({h.get("document_id", "") for h in hits if h.get("document_id")}),
            "evidence_status": "sufficient" if sufficient else "insufficient",
            "reason": reason,
        })
        if sufficient:
            status = "sufficient"
            break
        current_query = _rewrite_query(query)

    escalation_required = status != "sufficient"
    return {
        "query": query,
        "status": status,
        "escalation_required": escalation_required,
        "attempts": attempts,
        "attempt_count": len(attempts),
        "chunks": best_chunks,
        "citations": sorted({c.get("document_id", "") for c in best_chunks if c.get("document_id")}),
        "trace": attempts,
    }
