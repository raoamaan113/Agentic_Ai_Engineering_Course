
"""Planning module for the Student Facilitation Agent.

This module demonstrates:
1. Forward planning using a list of logical agents.
2. Backward planning (we will complete this in Step 2).
"""


# --------------------------------------------------
# 1. DEFINE THE AGENT LIST
# --------------------------------------------------

AGENT_LIST = [
    {
        "name": "Student Identification Agent",
        "task": "identify_student",
        "responsibility": "Identify the student using the student ID."
    },
    {
        "name": "Transcript Agent",
        "task": "retrieve_transcript",
        "responsibility": "Retrieve the student's academic history."
    },
    {
        "name": "Course Information Agent",
        "task": "retrieve_course",
        "responsibility": "Retrieve course details and prerequisites."
    },
    {
        "name": "Policy Agent",
        "task": "retrieve_policy",
        "responsibility": "Retrieve university registration policies."
    },
    {
        "name": "Prerequisite Agent",
        "task": "check_prerequisites",
        "responsibility": "Check whether required courses are completed."
    },
    {
        "name": "Restriction Agent",
        "task": "check_restrictions",
        "responsibility": "Check whether the student has a registration hold."
    },
    {
        "name": "Availability Agent",
        "task": "check_availability",
        "responsibility": "Check whether the requested course is available."
    },
    {
        "name": "Eligibility Agent",
        "task": "determine_eligibility",
        "responsibility": "Determine whether registration requirements are satisfied."
    },
    {
        "name": "Response Agent",
        "task": "generate_response",
        "responsibility": "Generate the final registration decision."
    }
]


# --------------------------------------------------
# 2. CREATE THE TASK PLAN
# --------------------------------------------------

def create_plan() -> list[str]:
    """Return the sequence of tasks for registration."""

    return [agent["task"] for agent in AGENT_LIST]


# --------------------------------------------------
# 3. FORWARD PLANNING
# --------------------------------------------------

def forward_planning(student: dict, course: dict) -> list[str]:
    """
    Execute a forward-planning demonstration.

    Start from the initial state, apply agent actions,
    and move towards the final registration goal.
    """

    print("\n" + "=" * 55)
    print("             FORWARD PLANNING")
    print("=" * 55)

    # Initial state
    student_id = student.get("student_id", "Unknown")
    course_id = course.get("course_id", "Unknown")

    print("\nINITIAL STATE:")
    print(f"Student ID: {student_id}")
    print(f"Requested Course: {course_id}")

    # Display all available agents
    print("\nAVAILABLE AGENTS:")

    for number, agent in enumerate(AGENT_LIST, start=1):
        print(f"\n{number}. {agent['name']}")
        print(f"   Task: {agent['task']}")
        print(f"   Responsibility: {agent['responsibility']}")

    # Apply actions in forward order
    print("\nFORWARD EXECUTION:")

    steps = []

    completed = student.get("completed_courses", [])
    required = course.get("prerequisites", [])

    missing = [
        item for item in required
        if item not in completed
    ]

    prerequisites_passed = len(missing) == 0
    no_registration_hold = not student.get(
        "registration_hold", False
    )
    course_available = course.get("available", False)

    for number, agent in enumerate(AGENT_LIST, start=1):

        task = agent["task"]

        # Each agent performs or represents its assigned action.
        if task == "identify_student":
            result = f"Student identified: {student_id}"

        elif task == "retrieve_transcript":
            result = f"Completed courses: {completed}"

        elif task == "retrieve_course":
            result = f"Course retrieved: {course_id}"

        elif task == "retrieve_policy":
            result = "Registration policies retrieved"

        elif task == "check_prerequisites":
            result = (
                "PASSED" if prerequisites_passed
                else f"FAILED. Missing: {missing}"
            )

        elif task == "check_restrictions":
            result = (
                "No registration hold"
                if no_registration_hold
                else "Registration hold exists"
            )

        elif task == "check_availability":
            result = (
                "Course available"
                if course_available
                else "Course unavailable"
            )

        elif task == "determine_eligibility":
            eligible = (
                prerequisites_passed
                and no_registration_hold
                and course_available
            )
            result = (
                "Student is ELIGIBLE"
                if eligible
                else "Student is NOT ELIGIBLE"
            )

        else:
            result = "Final registration response generated"

        step = f"{agent['name']}: {result}"
        steps.append(step)

        print(f"\n{number}. {agent['name']}")
        print(f"   Action: {result}")

    # Final goal
    print("\nFINAL GOAL:")
    print("Determine student registration eligibility.")

    print("\nFORWARD PLANNING COMPLETED")
    print("=" * 55)

    return steps


# --------------------------------------------------
# 4. BACKWARD PLANNING
# --------------------------------------------------


# --------------------------------------------------
# 4. BACKWARD PLANNING USING COMPLETE DAG
# --------------------------------------------------

def backward_planning(student: dict, course: dict) -> list[str]:
    """
    Start from the final goal and recursively trace
    all dependencies backwards using the complete DAG.
    """

    # Import the existing dependency graph.
    from dependency_graph import build_graph

    # Build the complete registration workflow DAG.
    graph = build_graph()

    # Our final goal.
    goal = "generate_response"

    print("\n" + "=" * 60)
    print("                  BACKWARD PLANNING")
    print("=" * 60)

    print("\nINITIAL INFORMATION:")
    print("Student ID:", student.get("student_id", "Unknown"))
    print("Requested Course:", course.get("course_id", "Unknown"))

    # Display the final goal.
    print("\nFINAL GOAL:")
    print(goal)

    # Display all nodes in the complete DAG.
    print("\nCOMPLETE DAG - ALL TASK NODES:")

    for number, node in enumerate(graph.nodes, start=1):
        print(f"{number}. {node}")

    # Display all dependency edges.
    print("\nCOMPLETE DAG - DEPENDENCY EDGES:")
    print("(Source task --> Dependent task)")

    for source, destination in graph.edges:
        print(f"{source} --> {destination}")

    # Validate the graph before backward traversal.
    import networkx as nx

    if not nx.is_directed_acyclic_graph(graph):
        print("\nERROR: The dependency graph contains a cycle.")
        return []

    # Keep track of visited nodes to avoid duplicates.
    visited = set()

    # Store the backward traversal sequence.
    backward_steps = []

    # Recursively trace dependencies from the goal.
    def trace_dependencies(task):

        # Avoid processing a task more than once.
        if task in visited:
            return

        visited.add(task)

        # Start with the current goal or dependency.
        backward_steps.append(task)

        print(f"\nTracing: {task}")

        # Find all tasks required by the current task.
        predecessors = sorted(graph.predecessors(task))

        if not predecessors:
            print("  No previous dependencies. Initial task reached.")

        for predecessor in predecessors:
            print(f"  Requires: {predecessor}")

            # Continue working backwards.
            trace_dependencies(predecessor)

    # Start backward planning from the final goal.
    trace_dependencies(goal)

    # Display the complete backward traversal.
    print("\nBACKWARD PLANNING EXECUTION ORDER:")

    for number, task in enumerate(backward_steps, start=1):
        print(f"{number}. {task}")

    print("\nALL REQUIRED DEPENDENCIES IDENTIFIED.")
    print("BACKWARD PLANNING COMPLETED.")
    print("=" * 60)

    return backward_steps
