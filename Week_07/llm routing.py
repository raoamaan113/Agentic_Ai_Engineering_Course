import requests
import json


# --------------------------------
# Configuration
# --------------------------------

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "smollm:135M"

CONFIDENCE_THRESHOLD = 0.70

# Only these intents and handlers are permitted.
ALLOWED_ROUTES = {
    "admission": "admission_handler",
    "registration": "registration_handler",
    "fee": "fee_handler",
    "academic": "academic_handler"
}


# --------------------------------
# LLM-based intent classification
# --------------------------------

def classify_request(user_query):

    system_prompt = """
You are an intent classification component
for a university student support system.

Your responsibility is to identify the user's
PRIMARY INTENT based on what the user wants
help with NOW.

Available intents and handlers:

1. admission
   Handler: admission_handler
   For admission applications, eligibility,
   admission requirements and admission deadlines.

2. registration
   Handler: registration_handler
   For course selection, course registration,
   registration portal problems and course enrollment.

3. fee
   Handler: fee_handler
   For fee payments, outstanding dues and fee deadlines.

4. academic
   Handler: academic_handler
   For degree requirements, academic progress,
   transcripts, completed courses and outstanding courses.

IMPORTANT RULES:

- Classify the actual problem, not just keywords.
- Consider the complete sentence and its context.
- If admission is already completed and the user
  has a course selection problem, classify it as registration.
- Do not select an intent simply because its keyword appears.
- If the request is ambiguous, use intent "unclear".
- Confidence must be a number between 0 and 1.
- Return JSON only. Do not include explanations or Markdown.

Required JSON format:

{
    "intent": "registration",
    "confidence": 0.94,
    "handler": "registration_handler"
}

For unclear requests, return:

{
    "intent": "unclear",
    "confidence": 0.30,
    "handler": "clarification_required"
}
"""

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_query
            }
        ],
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        response_data = response.json()

        model_output = response_data["message"]["content"]

        result = json.loads(model_output)

        return result

    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to Ollama.")
        print("Make sure Ollama is running.")
        return None

    except requests.exceptions.Timeout:
        print("Error: Ollama request timed out.")
        return None

    except requests.exceptions.RequestException as error:
        print("Ollama API error:", error)
        return None

    except (KeyError, json.JSONDecodeError):
        print("Error: Invalid JSON response from the model.")
        return None


# --------------------------------
# Validate the LLM routing decision
# --------------------------------

def validate_route(result):

    if not isinstance(result, dict):
        return None

    intent = result.get("intent")
    confidence = result.get("confidence")
    handler = result.get("handler")

    # Check whether intent is allowed
    if intent not in ALLOWED_ROUTES:
        print("Unrecognized or ambiguous intent.")
        return None

    # Check confidence value
    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        print("Invalid confidence value.")
        return None

    # Check confidence threshold
    if confidence < CONFIDENCE_THRESHOLD:
        print("Confidence is below the required threshold.")
        return None

    # Check whether handler exists and matches the intent
    expected_handler = ALLOWED_ROUTES[intent]

    if handler != expected_handler:
        print("Invalid handler for the selected intent.")
        return None

    return {
        "intent": intent,
        "confidence": confidence,
        "handler": expected_handler
    }


# --------------------------------
# Define request handlers
# --------------------------------

def admission_handler(query):
    return "Processing admission-related request."


def registration_handler(query):
    return "Processing course registration request."


def fee_handler(query):
    return "Processing fee-related request."


def academic_handler(query):
    return "Processing academic information request."


# --------------------------------
# Execute the selected handler
# --------------------------------

def execute_handler(route, query):

    handlers = {
        "admission_handler": admission_handler,
        "registration_handler": registration_handler,
        "fee_handler": fee_handler,
        "academic_handler": academic_handler
    }

    handler_name = route["handler"]

    handler = handlers.get(handler_name)

    if handler is None:
        return "Error: Handler does not exist."

    return handler(query)


# --------------------------------
# Main routing function
# --------------------------------

def process_request(user_query):

    print("\nStudent Query:", user_query)

    # Step 1: Ask the LLM to classify the query
    result = classify_request(user_query)

    if result is None:
        return "Unable to classify request. Please try again."

    print("\nLLM Classification:")
    print(json.dumps(result, indent=4))

    # Step 2: Validate the LLM's decision
    validated_route = validate_route(result)

    if validated_route is None:
        return (
            "Your request is unclear or could not be "
            "confidently classified. Please provide "
            "more details."
        )

    # Step 3: Execute the approved handler
    print("\nSelected Handler:", validated_route["handler"])

    response = execute_handler(
        validated_route,
        user_query
    )

    return response


# --------------------------------
# Run the application
# --------------------------------

if __name__ == "__main__":

    while True:

        query = input(
            "\nEnter your question (or type exit): "
        ).strip()

        if query.lower() == "exit":
            break

        if not query:
            print("Please enter a question.")
            continue

        answer = process_request(query)

        print("\nSystem Response:")
        print(answer)
