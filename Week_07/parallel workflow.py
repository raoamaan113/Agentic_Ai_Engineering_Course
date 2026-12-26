
# from concurrent.futures import ThreadPoolExecutor


# def analyze_completed_courses(transcript):
#     return ["Machine Learning", "Database Systems"]


# def calculate_credit_hours(transcript):
#     return 18


# def identify_failed_courses(transcript):
#     return ["Advanced Algorithms"]


# def analyze_transcript_in_parallel(transcript):

#     with ThreadPoolExecutor(max_workers=3) as executor:

#         future_courses = executor.submit(
#             analyze_completed_courses, transcript
#         )

#         future_credits = executor.submit(
#             calculate_credit_hours, transcript
#         )

#         future_failed = executor.submit(
#             identify_failed_courses, transcript
#         )

#         completed_courses = future_courses.result()
#         credit_hours = future_credits.result()
#         failed_courses = future_failed.result()

#     return {
#         "completed_courses": completed_courses,
#         "credit_hours": credit_hours,
#         "failed_courses": failed_courses
#     }


# transcript = "sample transcript"

# result = analyze_transcript_in_parallel(transcript)

# print(result)



from concurrent.futures import ThreadPoolExecutor

# University Course Credit Hours
COURSE_CREDIT_HOURS = {
    "Machine Learning": 3,
    "Database Systems": 3,
    "Artificial Intelligence": 3,
    "Software Engineering": 3,
    "Computer Networks": 3,
    "Advanced Algorithms": 3
}


# Task 1: Analyze Completed Courses
def analyze_completed_courses(transcript):
    return transcript


# Task 2: Calculate Credit Hours Automatically
def calculate_credit_hours(transcript):

    total_credits = 0
    unknown_courses = []

    for course in transcript:

        if course in COURSE_CREDIT_HOURS:
            total_credits += COURSE_CREDIT_HOURS[course]

        else:
            unknown_courses.append(course)

    return {
        "total_credit_hours": total_credits,
        "unknown_courses": unknown_courses
    }


# Task 3: Identify Failed Courses
def identify_failed_courses(transcript):
    return ["Advanced Algorithms"]


# Parallel Workflow
def analyze_transcript_in_parallel(transcript):

    with ThreadPoolExecutor(max_workers=3) as executor:

        future_courses = executor.submit(
            analyze_completed_courses, transcript
        )

        future_credits = executor.submit(
            calculate_credit_hours, transcript
        )

        future_failed = executor.submit(
            identify_failed_courses, transcript
        )

        completed_courses = future_courses.result()
        credit_hours = future_credits.result()
        failed_courses = future_failed.result()

    return {
        "completed_courses": completed_courses,
        "credit_hours": credit_hours,
        "failed_courses": failed_courses
    }


# User Input
user_input = input("Enter courses separated by comma: ")

transcript = [
    course.strip() for course in user_input.split(",")
    if course.strip()
]

# Execute Workflow
result = analyze_transcript_in_parallel(transcript)

print("\n----- STUDENT TRANSCRIPT ANALYSIS -----")
print("Completed Courses:", result["completed_courses"])
print("Credit Hours:", result["credit_hours"]["total_credit_hours"])
print("Unknown Courses:", result["credit_hours"]["unknown_courses"])
print("Failed Courses:", result["failed_courses"])
