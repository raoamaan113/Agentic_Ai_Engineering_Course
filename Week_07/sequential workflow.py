from unittest import result


def identify_student(student_id):
    return {
        "student_id": student_id,
        "program": "BSCS"
    }


def analyze_transcript(student):
    return {
        "student": student,
        "completed_courses": [
            "Machine Learning",
            "Database Systems"
        ]
    }


def identify_outstanding_courses(academic_record):
    return [
        "Advanced Algorithms",
        "Software Architecture"
    ]


def generate_recommendations(outstanding_courses):
    return outstanding_courses[:2]


def run_sequential_workflow(student_id):

    student = identify_student(student_id)

    academic_record = analyze_transcript(student)

    outstanding = identify_outstanding_courses(
        academic_record
    )

    recommendations = generate_recommendations(
        outstanding
    )

    return {
        "student": student,
        "outstanding": outstanding,
        "recommendations": recommendations
    }


#result = run_sequential_workflow("MSCS-001")

#print(result)

student_id = "FA23-BSCS-0151"

parts = student_id.split("-")

#print(parts[1])
#print(result)