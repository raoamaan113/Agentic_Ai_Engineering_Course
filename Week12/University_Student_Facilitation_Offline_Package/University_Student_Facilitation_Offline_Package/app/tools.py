import json
import re
import uuid
from pathlib import Path
from typing import Any

ALLOWED_CATEGORIES = {
    "registration",
    "deficiency",
    "repeat_withdrawal",
    "transcript",
    "electives",
    "complaint",
    "escalation",
    "general",
}


def _load_directory(path: str = "data/office_directory.json") -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def get_office_route(issue_type: str, directory_path: str = "data/office_directory.json") -> dict[str, Any]:
    normalized = (issue_type or "").strip().lower()
    if normalized not in ALLOWED_CATEGORIES:
        raise ValueError(f"Unsupported issue_type: {issue_type}")

    directory = _load_directory(directory_path)
    if isinstance(directory, dict):
        if normalized in directory and isinstance(directory[normalized], dict):
            entry = directory[normalized]
            return {
                "issue_type": normalized,
                "office": entry.get("office", "Student Facilitation Desk"),
                "channel": entry.get("channel", "portal"),
                "next_step": entry.get("next_step", "Submit a facilitation request."),
                "status": "ok",
            }
        offices = directory.get("offices")
        if isinstance(offices, list):
            for item in offices:
                if isinstance(item, dict) and normalized in [c.lower() for c in item.get("categories", [])]:
                    return {
                        "issue_type": normalized,
                        "office": item.get("name", "Student Facilitation Desk"),
                        "channel": item.get("channel", "portal"),
                        "next_step": item.get("next_step", "Submit a facilitation request."),
                        "status": "ok",
                    }

    return {
        "issue_type": normalized,
        "office": "Registrar & Student Facilitation Center",
        "channel": "in-person / portal",
        "next_step": "Verify policy reference and submit a support inquiry.",
        "status": "fallback",
    }


def create_escalation_ticket(summary: str, category: str = "escalation") -> dict[str, Any]:
    normalized_cat = (category or "escalation").strip().lower()
    if normalized_cat not in ALLOWED_CATEGORIES:
        raise ValueError(f"Unsupported ticket category: {category}")

    clean_summary = re.sub(r"\s+", " ", (summary or "")).strip()[:240]
    if not clean_summary:
        raise ValueError("Ticket summary cannot be empty.")

    ticket_id = f"SIM-{uuid.uuid4().hex[:8].upper()}"
    return {
        "ticket_id": ticket_id,
        "category": normalized_cat,
        "summary": clean_summary,
        "status": "SIMULATED_NOT_SUBMITTED",
        "simulated": True,
    }
