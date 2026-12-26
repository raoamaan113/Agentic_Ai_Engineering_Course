"""Load and access the university's JSON data files."""
import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent / "data"

def load_json(filename: str) -> dict[str, Any]:
    """Read one JSON file from the data directory."""
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)

def get_student_record(student_id: str) -> dict[str, Any] | None:
    """Return a student's academic record, or None if not found."""
    return load_json("students.json").get(student_id)

def get_course_record(course_id: str) -> dict[str, Any] | None:
    """Return course information, or None if not found."""
    return load_json("courses.json").get(course_id)

def get_registration_policies() -> dict[str, Any]:
    """Return the university registration policies."""
    return load_json("policies.json")

def get_all_courses() -> dict[str, Any]:
    """Return all courses; useful when replanning."""
    return load_json("courses.json")
