def route_request(query):

    query = query.lower()

    if "admission" in query or "eligibility" in query:
        return "admission"

    elif "register" in query or "registration" in query:
        return "registration"

    elif "fee" in query or "payment" in query:
        return "fee"

    elif "course" in query or "program" in query:
        return "academic"

    else:
        return "general"


def handle_admission(query):
    return "Processing admission query"


def handle_registration(query):
    return "Processing registration query"


def handle_fee(query):
    return "Processing fee query"


def handle_academic(query):
    return "Processing academic query"


def process_request(query):

    route = route_request(query)

    handlers = {
        "admission": handle_admission,
        "registration": handle_registration,
        "fee": handle_fee,
        "academic": handle_academic
    }

    handler = handlers.get(route)

    if handler is None:
        return "Request requires general assistance"

    return handler(query)


query = "I want to know the Fees of Current Semester"

print(process_request(query))
