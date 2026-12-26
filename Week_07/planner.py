
 # STATIC WORKFLOW
def planner(user_request):

    plan = [
        {
            "task": "analyze_transcript",
            "description": "Analyze completed courses"
        },
        {
            "task": "identify_outstanding",
            "description": "Identify outstanding courses"
        },
        {
            "task": "check_prerequisites",
            "description": "Check course prerequisites"
        },
        {
            "task": "generate_recommendations",
            "description": "Recommend suitable courses"
        }
    ]

    return plan


def analyze_transcript():
    return ["Machine Learning", "Database Systems"]


def identify_outstanding():
    return ["Advanced Algorithms", "Software Architecture"]


def check_prerequisites():
    return {
        "Advanced Algorithms": "Eligible",
        "Software Architecture": "Eligible"
    }


def generate_recommendations():
    return [
        "Advanced Algorithms",
        "Software Architecture"
    ]


def executor(plan):

    results = {}

    task_registry = {
        "analyze_transcript": analyze_transcript,
        "identify_outstanding": identify_outstanding,
        "check_prerequisites": check_prerequisites,
        "generate_recommendations": generate_recommendations
    }

    for step in plan:

        task_name = step["task"]

        function = task_registry.get(task_name)

        if function is None:
            raise ValueError(
                f"Unknown task: {task_name}"
            )

        print("Executing:", task_name)

        results[task_name] = function()

    return results


def main():

    request = (
        "Prepare a semester plan for an MSCS student"
    )

    plan = planner(request)

    results = executor(plan)

    print("\nFinal Results:")
    print(results)


if __name__ == "__main__":
    main()
