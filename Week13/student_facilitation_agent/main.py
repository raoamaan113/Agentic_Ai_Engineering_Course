
"""Entry point: run the student course-registration facilitation agent."""

import asyncio
import networkx as nx

from planner import (
    create_plan,
    forward_planning,
    backward_planning
)

from dependency_graph import build_graph
from mcp_client import UniversityMCPClient
from replanner import replan


async def registration_agent(student_id: str, course_id: str) -> str:
    """Coordinate planning, MCP data retrieval, checks and recommendation."""

    print("\n=== STUDENT FACILITATION AGENT ===")
    print(f"Student: {student_id} | Requested course: {course_id}")

    # --------------------------------------------------
    # 1. GOAL DECOMPOSITION
    # --------------------------------------------------

    print("\nPLANNING WORKFLOW")

    for number, task in enumerate(create_plan(), start=1):
        print(f"{number}. Executing: {task}")

    # --------------------------------------------------
    # 2. DAG VALIDATION
    # --------------------------------------------------

    graph = build_graph()

    if not nx.is_directed_acyclic_graph(graph):
        return "Workflow error: dependency graph contains a cycle."

    print("\nDAG execution order:", list(nx.topological_sort(graph)))

    # --------------------------------------------------
    # 3. MCP DATA RETRIEVAL
    # --------------------------------------------------

    async with UniversityMCPClient() as university:

        try:
            print("\nRetrieving student record through MCP...")
            student = await university.get_student(student_id)

            print("Retrieving course information through MCP...")
            course = await university.get_course(course_id)

            # --------------------------------------------------
            # 4. FORWARD PLANNING
            # --------------------------------------------------

            print("\n" + "=" * 60)
            print("FORWARD PLANNING")
            print("=" * 60)

            forward_steps = forward_planning(student, course)

            # --------------------------------------------------
            # 5. BACKWARD PLANNING
            # --------------------------------------------------

            print("\n" + "=" * 60)
            print("BACKWARD PLANNING")
            print("=" * 60)

            backward_steps = backward_planning(student, course)

            # --------------------------------------------------
            # 6. REGISTRATION POLICY
            # --------------------------------------------------

            print("\nRetrieving registration policy through MCP...")
            policy = await university.get_policy()

            # --------------------------------------------------
            # 7. PREREQUISITE CHECK
            # --------------------------------------------------

            print("\nChecking prerequisites through MCP...")

            prerequisite_result = await university.check_prerequisites(
                student_id, course_id
            )

        except (ValueError, RuntimeError) as error:
            return f"Unable to complete registration check: {error}"

        # --------------------------------------------------
        # 8. REGISTRATION CHECKS
        # --------------------------------------------------

        has_hold = student.get("registration_hold", False)
        available = course.get("available", False)
        prerequisites_passed = prerequisite_result.get("passed", False)

        print("\nREGISTRATION CHECKS")

        print(
            "Prerequisites:",
            "PASSED" if prerequisites_passed else "FAILED"
        )

        print("Registration hold:", "YES" if has_hold else "NO")

        print(
            "Course availability:",
            "AVAILABLE" if available else "UNAVAILABLE"
        )

        print(
            "Applicable policies:",
            policy.get("registration_rules", [])
        )

        # --------------------------------------------------
        # 9. FINAL ELIGIBILITY DECISION
        # --------------------------------------------------

        if prerequisites_passed and not has_hold and available:
            return (
                f"{student.get('name', student_id)} "
                f"is eligible to register for {course_id}."
            )

        # Identify all failed conditions.
        reasons = []

        if not prerequisites_passed:
            reasons.append(
                f"Missing prerequisites: "
                f"{prerequisite_result.get('missing_courses', [])}"
            )

        if has_hold:
            reasons.append(
                "Registration blocked due to an administrative hold."
            )

        if not available:
            reasons.append(
                f"{course_id} is unavailable in the current semester."
            )

        # --------------------------------------------------
        # 10. REPLANNING
        # --------------------------------------------------

        if not available:

            print("\nCourse unavailable. Starting replanning...")

            all_courses = await university.get_courses()

            alternatives = replan(
                student,
                course_id,
                course,
                all_courses
            )

            if alternatives:
                names = [
                    f"{item['course_id']} ({item['name']})"
                    for item in alternatives
                ]

                reasons.append(
                    "Available alternatives: " + ", ".join(names)
                )

            else:
                reasons.append(
                    "No suitable available alternative was found."
                )

        return "Not eligible. " + " ".join(reasons)


# --------------------------------------------------
# 11. MAIN EXECUTION
# --------------------------------------------------

async def main():
    """Run the four required test cases."""

    test_cases = [
        ("S101", "CS401"),
        ("S102", "CS401"),
        ("S103", "CS401"),
        ("S101", "CS402"),
    ]

    for student_id, course_id in test_cases:

        result = await registration_agent(student_id, course_id)

        print("\nFINAL RESULT:")
        print(result)

        print("\n" + "=" * 65)


if __name__ == "__main__":
    asyncio.run(main())
