def request_human_approval(recommendation):

    print("Proposed action:")
    print(recommendation)

    approval = input(
        "Approve this action? (yes/no): "
    ).strip().lower()

    return approval == "yes"


def perform_registration_change(recommendation):

    approved = request_human_approval(
        recommendation
    )

    if not approved:
        return {
            "status": "rejected",
            "message": "Action was not authorized"
        }

    # Demonstration only:
    # No actual university registration is modified.
    return {
        "status": "approved",
        "message": "Authorized action can proceed"
    }


recommendation = {
    "student_id": "MSCS-001",
    "courses": [
        "Advanced Algorithms",
        "Software Architecture"
    ]
}

result = perform_registration_change(recommendation)

print(result)
