"""Find an alternative course if the requested course cannot be taken."""

def replan(student: dict, requested_course_id: str,
           requested_course: dict, all_courses: dict) -> list[dict]:
    """Return available, not-yet-completed courses with passed prerequisites."""
    if requested_course.get("available", False):
        return []

    print("Original plan is invalid: requested course is unavailable.")
    print("Replanning: searching for available alternatives...")

    completed = set(student.get("completed_courses", []))
    alternatives = []

    for course_id, course in all_courses.items():
        # Never recommend the course the student originally requested.
        if course_id == requested_course_id:
            continue

        # A course already completed is not a useful registration alternative.
        if course_id in completed:
            continue

        # Alternatives must be available and all prerequisites must be passed.
        if not course.get("available", False):
            continue
        if all(req in completed for req in course.get("prerequisites", [])):
            alternatives.append({
                "course_id": course_id,
                "name": course.get("name", course_id),
            })

    print("Suitable alternatives:", alternatives or "None found")
    return alternatives
