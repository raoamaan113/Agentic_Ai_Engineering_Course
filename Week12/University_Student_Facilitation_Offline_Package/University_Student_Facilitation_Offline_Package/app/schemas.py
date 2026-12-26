from dataclasses import dataclass, field
from typing import Any, Literal

WorkflowState = Literal[
    "RECEIVED",
    "CLASSIFIED",
    "RETRIEVING",
    "EVIDENCE_CHECK",
    "RESPONDING",
    "CLARIFYING",
    "ESCALATED",
    "CLOSED",
]

QAVerdict = Literal["PASS", "REVISE", "ESCALATE"]


@dataclass
class ChunkSchema:
    document_id: str
    title: str
    version: str
    effective_date: str
    section: str
    chunk_id: str
    text: str


@dataclass
class RetrievalAttempt:
    attempt: int
    query: str
    hits_count: int
    source_ids: list[str]
    evidence_status: str
    reason: str


@dataclass
class FacilitationResponseSchema:
    answer: str
    citations: list[str]
    next_steps: list[str]
    confidence: float
    evidence_status: str
    escalation_required: bool
    state: WorkflowState = "CLOSED"
    office_route: dict[str, Any] = field(default_factory=dict)
    ticket: dict[str, Any] | None = None
    qa_verdict: QAVerdict = "PASS"
