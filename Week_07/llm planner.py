# DYNAMIC WORKFLOW
import json
import requests
from collections import deque

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:7b"
MAX_TASKS = 10

STUDENT = {
    "student_id": "MSCS-001",
    "program": "MS Computer Science",
    "completed_courses": [
        "Programming Fundamentals",
        "Data Structures",
        "Database Systems",
        "Software Engineering"
    ],
    "completed_credit_hours": 12
}

PROGRAM_REQUIREMENTS = {
    "maximum_semester_credits": 12,
    "prerequisites": {
        "Machine Learning": ["Data Structures"],
        "Deep Learning": ["Machine Learning"],
        "Data Mining": ["Database Systems"]
    }
}

AVAILABLE_COURSES = [
    "Machine Learning",
    "Deep Learning",
    "Data Mining",
    "Software Architecture"
]


# --------------------------------------------------
# 2. APPROVED TASKS AND DEPENDENCIES
# --------------------------------------------------

APPROVED_TASKS = {
    "analyze_transcript": "academic_record",
    "identify_outstanding": "outstanding_courses",
    "check_prerequisites": "prerequisite_status",
    "check_course_availability": "course_availability",
    "generate_recommendations": "recommendations",
    "validate_recommendations": "validation_result"
}

REQUIRED_DEPENDENCIES = {
    "analyze_transcript": [],
    "identify_outstanding": ["analyze_transcript"],
    "check_prerequisites": [
        "identify_outstanding",
        "analyze_transcript"
    ],
    "check_course_availability": ["identify_outstanding"],
    "generate_recommendations": [
        "check_prerequisites",
        "check_course_availability"
    ],
    "validate_recommendations": [
        "generate_recommendations",
        "analyze_transcript"
    ]
}


# --------------------------------------------------
# 3. LLM-BASED PLANNER
# --------------------------------------------------

SYSTEM_PROMPT = """
You are a task planner for a university academic support system.

Convert the user's request into a sequence of tasks.

You may ONLY use these approved tasks:

1. analyze_transcript
2. identify_outstanding
3. check_prerequisites
4. check_course_availability
5. generate_recommendations
6. validate_recommendations

Return ONLY valid JSON using this structure:

{
  "tasks": [
    {
      "task_id": "T1",
      "task": "analyze_transcript",
      "depends_on": [],
      "expected_output": "academic_record"
    }
  ]
}

Rules:
- Use only approved tasks.
- Each task must have a unique task_id.
- Do not repeat the same task.
- Every task must have the correct dependencies.
- Do not invent additional task names.
- Do not include explanations outside JSON.
- Use only tasks relevant to the user's request.
- For a complete course recommendation workflow,
  include all six tasks and their required dependencies.
"""


def generate_plan(user_request):

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_request
            }
        ],
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()
    return json.loads(result["message"]["content"])


# --------------------------------------------------
# 4. PLAN VALIDATION
# --------------------------------------------------

def validate_plan(plan):

    if not isinstance(plan, dict):
        raise ValueError("Plan must be a JSON object.")

    tasks = plan.get("tasks")

    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Plan must contain a non-empty tasks list.")

    if len(tasks) > MAX_TASKS:
        raise ValueError("Plan exceeds maximum task limit.")

    task_map = {}
    used_operations = set()

    for item in tasks:

        if not isinstance(item, dict):
            raise ValueError("Each task must be an object.")

        required_fields = {
            "task_id",
            "task",
            "depends_on",
            "expected_output"
        }

        if set(item.keys()) != required_fields:
            raise ValueError("Invalid task structure.")

        task_id = item["task_id"]
        task_name = item["task"]

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("Invalid task ID.")

        if task_id in task_map:
            raise ValueError("Duplicate task ID.")

        if task_name not in APPROVED_TASKS:
            raise ValueError(f"Unauthorized task: {task_name}")

        if task_name in used_operations:
            raise ValueError(f"Duplicate operation: {task_name}")

        if item["expected_output"] != APPROVED_TASKS[task_name]:
            raise ValueError("Invalid expected output.")

        if not isinstance(item["depends_on"], list):
            raise ValueError("Dependencies must be a list.")

        task_map[task_id] = item
        used_operations.add(task_name)

    # Check dependency IDs
    for item in tasks:

        for dependency in item["depends_on"]:

            if dependency not in task_map:
                raise ValueError(
                    f"Unknown dependency: {dependency}"
                )

            if dependency == item["task_id"]:
                raise ValueError("A task cannot depend on itself.")

    # Check semantic dependencies
    for item in tasks:

        task_name = item["task"]

        actual_dependency_names = {
            task_map[dependency]["task"]
            for dependency in item["depends_on"]
        }

        required_names = set(
            REQUIRED_DEPENDENCIES[task_name]
        )

        missing = required_names - actual_dependency_names

        if missing:
            raise ValueError(
                f"{task_name} is missing dependencies: {missing}"
            )

    # Check circular dependencies
    topological_sort(tasks, task_map)

    return True


# --------------------------------------------------
# 5. TOPOLOGICAL SORT
# --------------------------------------------------

def topological_sort(tasks, task_map):

    indegree = {
        item["task_id"]: len(item["depends_on"])
        for item in tasks
    }

    queue = deque(
        task_id
        for task_id, degree in indegree.items()
        if degree == 0
    )

    ordered = []

    while queue:

        current = queue.popleft()
        ordered.append(task_map[current])

        for item in tasks:

            if current in item["depends_on"]:

                indegree[item["task_id"]] -= 1

                if indegree[item["task_id"]] == 0:
                    queue.append(item["task_id"])

    if len(ordered) != len(tasks):
        raise ValueError("Circular dependency detected.")

    return ordered


# --------------------------------------------------
# 6. TASK EXECUTION FUNCTIONS
# --------------------------------------------------

def analyze_transcript(context):

    return {
        "completed_courses": STUDENT["completed_courses"],
        "completed_credit_hours":
            STUDENT["completed_credit_hours"]
    }


def identify_outstanding(context):

    completed = context["academic_record"]["completed_courses"]

    return [
        course for course in AVAILABLE_COURSES
        if course not in completed
    ]


def check_prerequisites(context):

    completed = context["academic_record"]["completed_courses"]
    outstanding = context["outstanding_courses"]

    results = {}

    for course in outstanding:

        required = PROGRAM_REQUIREMENTS["prerequisites"].get(
            course, []
        )

        results[course] = all(
            prerequisite in completed
            for prerequisite in required
        )

    return results


def check_course_availability(context):

    return {
        course: course in AVAILABLE_COURSES
        for course in context["outstanding_courses"]
    }


def generate_recommendations(context):

    prerequisites = context["prerequisite_status"]
    availability = context["course_availability"]

    recommendations = []

    for course in context["outstanding_courses"]:

        if prerequisites.get(course, False) and availability.get(course, False):
            recommendations.append(course)

    return recommendations


def validate_recommendations(context):

    recommendations = context["recommendations"]

    total_credits = len(recommendations) * 3

    maximum = PROGRAM_REQUIREMENTS[
        "maximum_semester_credits"
    ]

    return {
        "recommended_courses": recommendations,
        "estimated_credit_hours": total_credits,
        "within_credit_limit": total_credits <= maximum
    }


# --------------------------------------------------
# 7. APPROVED EXECUTION REGISTRY
# --------------------------------------------------

TASK_REGISTRY = {
    "analyze_transcript": analyze_transcript,
    "identify_outstanding": identify_outstanding,
    "check_prerequisites": check_prerequisites,
    "check_course_availability": check_course_availability,
    "generate_recommendations": generate_recommendations,
    "validate_recommendations": validate_recommendations
}


# --------------------------------------------------
# 8. PLAN EXECUTOR
# --------------------------------------------------

def execute_plan(plan):

    validate_plan(plan)

    task_map = {
        item["task_id"]: item
        for item in plan["tasks"]
    }

    ordered_tasks = topological_sort(
        plan["tasks"],
        task_map
    )

    context = {}
    execution_results = {}

    for item in ordered_tasks:

        task_name = item["task"]
        task_id = item["task_id"]

        print(f"\nExecuting: {task_name}")

        # Ensure dependencies have completed
        for dependency in item["depends_on"]:

            if dependency not in execution_results:
                raise RuntimeError(
                    f"Dependency {dependency} not completed."
                )

        # Execute approved Python function
        function = TASK_REGISTRY[task_name]

        output = function(context)

        # Store output in shared context
        context[item["expected_output"]] = output

        execution_results[task_id] = output

        print(json.dumps(output, indent=4))

    return context


# --------------------------------------------------
# 9. MAIN PROGRAM
# --------------------------------------------------

def main():

    print("UNIVERSITY ACADEMIC SUPPORT AGENT")
    print("---------------------------------")

    user_request = input(
        "\nWhat would you like the agent to do? "
    )

    try:

        # Step 1: LLM generates plan
        print("\nGenerating plan using Ollama...")

        plan = generate_plan(user_request)

        print("\nGenerated Plan:")
        print(json.dumps(plan, indent=4))

        # Step 2: Validate plan
        print("\nValidating plan...")

        validate_plan(plan)

        print("Plan validation successful.")

        # Step 3: Execute plan
        print("\nExecuting plan...")

        results = execute_plan(plan)

        print("\nFINAL RESULTS")
        print("-------------")

        print(json.dumps(results, indent=4))

    except requests.RequestException as error:

        print(f"Ollama connection error: {error}")

    except (ValueError, RuntimeError, KeyError) as error:

        print(f"Planning or execution error: {error}")

    except json.JSONDecodeError as error:

        print(f"Invalid JSON returned by model: {error}")


if __name__ == "__main__":
    main()
