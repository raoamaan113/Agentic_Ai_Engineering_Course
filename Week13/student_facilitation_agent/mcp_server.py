"""MCP server exposing university registration services."""
import json
from mcp.server.fastmcp import FastMCP
from environment import (
    get_student_record, get_course_record,
    get_registration_policies, get_all_courses
)

mcp = FastMCP("UniversityServices")

@mcp.tool()
def get_student(student_id: str) -> str:
    """Retrieve a student's academic record."""
    student = get_student_record(student_id)
    return json.dumps(student if student else {"error": "Student not found"})

@mcp.tool()
def get_course(course_id: str) -> str:
    """Retrieve information about a course."""
    course = get_course_record(course_id)
    return json.dumps(course if course else {"error": "Course not found"})

@mcp.tool()
def get_policy() -> str:
    """Retrieve university registration policies."""
    return json.dumps(get_registration_policies())

@mcp.tool()
def get_courses() -> str:
    """Retrieve all courses for alternative-course searches."""
    return json.dumps(get_all_courses())

@mcp.tool()
def check_prerequisites(student_id: str, course_id: str) -> str:
    """Check whether the student completed all course prerequisites."""
    student = get_student_record(student_id)
    course = get_course_record(course_id)

    if student is None or course is None:
        return json.dumps({"error": "Student or course not found"})

    completed = student.get("completed_courses", [])
    required = course.get("prerequisites", [])
    missing = [item for item in required if item not in completed]

    return json.dumps({
        "passed": len(missing) == 0,
        "missing_courses": missing
    })

@mcp.resource("university://policies/registration")
def registration_policy() -> str:
    """Registration policy resource."""
    return json.dumps(get_registration_policies())

@mcp.prompt()
def analyze_registration(student_id: str, course_id: str) -> str:
    """Prompt template for a registration eligibility analysis."""
    return (
        f"Analyze registration eligibility for student {student_id} "
        f"and course {course_id}. Check prerequisites, restrictions, "
        "availability and university policy. Explain the evidence."
    )

if __name__ == "__main__":
    # stdio is used because the Python MCP client launches this server as a subprocess.
    mcp.run(transport="stdio")
