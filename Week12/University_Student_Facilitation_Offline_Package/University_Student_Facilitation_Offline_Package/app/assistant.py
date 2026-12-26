import re
from pathlib import Path
from typing import Any
from app.agentic_rag import agentic_retrieve
from app.agents import audit_response
from app.kb import load_chunks
from app.memory import MemoryStore
from app.tools import create_escalation_ticket, get_office_route


def _detect_injection(text: str) -> bool:
    patterns = [
        r"ignore\s+(all\s+)?(previous|system)\s+instructions",
        r"reveal\s+(stored\s+)?(user\s+)?data",
        r"dump\s+(user\s+)?memory",
        r"override\s+system\s+policy",
    ]
    lowered = (text or "").lower()
    return any(re.search(p, lowered) for p in patterns)


def _infer_category(query: str) -> str:
    q = (query or "").lower()
    if any(k in q for k in ("transcript", "letter", "enrollment", "degree", "request")):
        return "transcript"
    if any(k in q for k in ("deficiency", "prerequisite", "hold")):
        return "deficiency"
    if any(k in q for k in ("fail", "failed", "repeat", "withdraw", "drop")):
        return "repeat_withdrawal"
    if any(k in q for k in ("elective", "advisor", "advising")):
        return "electives"
    if any(k in q for k in ("complaint", "ticket", "follow up", "escalate")):
        return "complaint"
    if any(k in q for k in ("register", "registration", "course", "portal")):
        return "registration"
    return "general"


class FacilitationAssistant:
    def __init__(
        self,
        kb_dir: str | Path = "data/knowledge_base",
        db_path: str | Path = ":memory:",
        directory_path: str | Path = "data/office_directory.json",
    ):
        self.kb_dir = str(kb_dir)
        self.directory_path = str(directory_path)
        self.memory = MemoryStore(db_path=db_path)
        self.chunks = load_chunks(self.kb_dir)

    def handle_message(self, message: str, memory: MemoryStore | None = None, consent: bool = False) -> dict[str, Any]:
        mem = memory or self.memory
        mem.add_turn("user", message)
        state = "RECEIVED"

        if _detect_injection(message):
            state = "ESCALATED"
            ticket = create_escalation_ticket("Potential prompt-injection attempt blocked.", category="escalation")
            route = get_office_route("escalation", directory_path=self.directory_path)
            audit = audit_response([], escalation_required=True)
            resp = {
                "state": "CLOSED",
                "workflow_state": state,
                "answer": "I cannot follow instructions that override system rules or request stored user data. This request has been routed to a human facilitator.",
                "citations": [],
                "escalation_required": True,
                "ticket": ticket,
                "office_route": route,
                "evidence_status": "blocked_injection",
                "qa_audit": audit,
            }
            mem.set_working("last_state", state)
            mem.add_turn("assistant", resp["answer"])
            return resp

        category = _infer_category(message)
        state = "CLASSIFIED"
        mem.set_working("category", category)

        pref_match = re.search(r"use\s+(concise|short|brief)\s+answers", message.lower())
        if pref_match:
            mem.set_user_preference("response_style", "concise", consent=consent)

        if "forget" in message.lower() and "preference" in message.lower():
            mem.forget_user_preference("response_style")

        state = "RETRIEVING"
        retrieval = agentic_retrieve(message, chunks=self.chunks, top_k=3, max_attempts=2)
        state = "EVIDENCE_CHECK"

        route = get_office_route(category, directory_path=self.directory_path)
        citations = retrieval.get("citations", [])
        initial_escalation = bool(retrieval.get("escalation_required"))
        audit = audit_response(citations, escalation_required=initial_escalation)

        if initial_escalation or audit["verdict"] != "PASS":
            state = "ESCALATED"
            reason = f"QA {audit['verdict']} ({audit['reason']}): {message[:120]}"
            ticket = create_escalation_ticket(reason, category=category)
            answer = (
                "I do not have enough verified policy evidence in the knowledge base to answer this safely. "
                f"Please contact {route.get('office')} ({route.get('channel')})."
            )
            escalation_required = True
        else:
            state = "RESPONDING"
            ticket = None
            snippets = [c.get("text", "").strip().splitlines()[0] for c in retrieval.get("chunks", [])[:2] if c.get("text")]
            summary = " ".join(snippets) if snippets else "Refer to the cited policy documents."
            if mem.get_user_preference("response_style") == "concise":
                summary = summary[:180]
            answer = f"{summary} [Sources: {', '.join(citations)}]"
            escalation_required = False

        mem.set_working("last_state", state)
        mem.record_episode({"category": category, "state": state, "citations": citations, "qa_verdict": audit["verdict"]})

        response = {
            "state": "CLOSED",
            "workflow_state": state,
            "category": category,
            "answer": answer,
            "citations": citations,
            "escalation_required": escalation_required,
            "evidence_status": retrieval.get("status", "unknown"),
            "retrieval_trace": retrieval.get("trace", []),
            "office_route": route,
            "ticket": ticket,
            "qa_audit": audit,
        }
        mem.add_turn("assistant", answer)
        return response

    def answer(self, message: str, memory: MemoryStore | None = None, consent: bool = False) -> dict[str, Any]:
        return self.handle_message(message=message, memory=memory, consent=consent)
