from dataclasses import dataclass
from typing import Any


@dataclass
class AgentSpec:
    agent_id: int
    name: str
    role: str
    module: str
    state_transition: str


AGENT_REGISTRY: list[AgentSpec] = [
    AgentSpec(1, "intake_guardrail", "Prompt-injection & PII defense", "app.assistant", "RECEIVED"),
    AgentSpec(2, "intent_classifier", "Allowed category classification", "app.assistant", "CLASSIFIED"),
    AgentSpec(3, "clarification_agent", "Ambiguity check before synthesis", "app.assistant", "CLARIFYING"),
    AgentSpec(4, "query_rewriter", "Bounded query expansion", "app.agentic_rag", "RETRIEVING"),
    AgentSpec(5, "kb_retriever", "Corpus chunk loader & ranker", "app.kb", "RETRIEVING"),
    AgentSpec(6, "evidence_grader", "Sufficiency & grounding check", "app.agentic_rag", "EVIDENCE_CHECK"),
    AgentSpec(7, "policy_synthesizer", "Citation-backed response builder", "app.assistant", "RESPONDING"),
    AgentSpec(8, "memory_steward", "Consent-gated SQLite preferences", "app.memory", "RESPONDING"),
    AgentSpec(9, "qa_auditor", "Verdict gate (PASS/REVISE/ESCALATE)", "app.agents", "EVIDENCE_CHECK"),
    AgentSpec(10, "escalation_agent", "Office routing & simulated tickets", "app.tools", "ESCALATED"),
]


def audit_response(citations: list[str], escalation_required: bool) -> dict[str, Any]:
    if escalation_required:
        return {"verdict": "ESCALATE", "grounded": True, "reason": "insufficient_evidence_or_guardrail"}
    if not citations:
        return {"verdict": "REVISE", "grounded": False, "reason": "missing_citations"}
    return {"verdict": "PASS", "grounded": True, "reason": "citations_present"}
