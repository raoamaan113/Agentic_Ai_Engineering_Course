def generate_answer():
    return [
        "Advanced Algorithms",
        "Machine Learning",
        "Software Architecture"
    ]


def review_answer(recommendations, completed_courses):

    revised = []

    for course in recommendations:

        if course not in completed_courses:
            revised.append(course)

    return revised


completed = [
    "Machine Learning",
    "Database Systems"
]

initial_answer = generate_answer()

final_answer = review_answer(
    initial_answer,
    completed
)

print("Initial:", initial_answer)
print("Revised:", final_answer)
