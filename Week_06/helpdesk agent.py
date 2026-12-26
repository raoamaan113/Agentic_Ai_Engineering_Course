COURSES = {
    "CS101": {
        "title": "Introduction to Computing",
        "credit_hours": 3,
        "description": "Foundation computing course."
    },
    "AI201": {
        "title": "Introduction to Artificial Intelligence",
        "credit_hours": 3,
        "description": "Introductory AI course."
    }
}


def course_lookup(course_code):
    if not isinstance(course_code, str):
        raise ValueError("course_code must be a string")

    course_code = course_code.strip().upper()

    if course_code not in COURSES:
        return {"found": False, "course_code": course_code}

    return {
        "found": True,
        "course_code": course_code,
        **COURSES[course_code]
    }


def calculate_credits(credit_hours, number_of_courses):
    if type(credit_hours) is not int or credit_hours <= 0:
        raise ValueError("credit_hours must be a positive integer")

    if type(number_of_courses) is not int or number_of_courses <= 0:
        raise ValueError(
            "number_of_courses must be a positive integer"
        )

    return {
        "total_credit_hours": credit_hours * number_of_courses
    }


print(course_lookup("CS101"))
print(course_lookup("UNKNOWN"))
print(calculate_credits(3, 3))
```
