from dataclasses import dataclass, field
from typing import Any

MAX_STEPS = 5
VALID_STATES = {"running", "completed", "failed", "escalation_required"}
TERMINAL_STATES = {"completed", "failed", "escalation_required"}

COURSES = {
    "CS101": {
        "title": "Introduction to Computing",
        "credit_hours": 3,
        "description": "Foundation computing course.",
    },
    "AI201": {
        "title": "Introduction to Artificial Intelligence",
        "credit_hours": 3,
        "description": "Introductory AI course.",
    },
}

# Only these tools may be executed. Do not add side-effecting tools for this lab.
ALLOWED_TOOLS = {"course_lookup", "calculate_credits"}


@dataclass
class AgentState:
    status: str = "running"
    step_count: int = 0
    observations: list[Any] = field(default_factory=list)
    result: Any = None
    error: str | None = None


# -------------------------- Tools (Activity 2) --------------------------

def course_lookup(course_code: str) -> dict[str, Any]:
    if not isinstance(course_code, str):
        raise ValueError("course_code must be a string")
    code = course_code.strip().upper()
    if code not in COURSES:
        return {"found": False, "course_code": code}
    return {"found": True, "course_code": code, **COURSES[code]}


def calculate_credits(credit_hours: int, number_of_courses: int) -> dict[str, int]:
    if type(credit_hours) is not int or credit_hours <= 0:
        raise ValueError("credit_hours must be a positive integer")
    if type(number_of_courses) is not int or number_of_courses <= 0:
        raise ValueError("number_of_courses must be a positive integer")
    return {"total_credit_hours": credit_hours * number_of_courses}


TOOLS = {
    "course_lookup": course_lookup,
    "calculate_credits": calculate_credits,
}


# ----------------------- State machine (Activity 4) ---------------------

def transition(state: AgentState, next_status: str, reason: str = "") -> None:
    if state.status not in VALID_STATES:
        raise ValueError(f"Unknown current state: {state.status!r}")
    if next_status not in VALID_STATES:
        raise ValueError(f"Unknown next state: {next_status!r}")
    if state.status in TERMINAL_STATES:
        raise RuntimeError(
            f"Terminal state {state.status!r} cannot transition to {next_status!r}"
        )
    old_status = state.status
    state.status = next_status
    print(
        f"STATE TRANSITION: {old_status} -> {next_status}"
        + (f" | reason: {reason}" if reason else "")
    )


def begin_step(state: AgentState) -> bool:
    if state.status != "running":
        return False
    if state.step_count >= MAX_STEPS:
        state.error = "step_budget_exhausted"
        transition(state, "failed", state.error)
        return False
    state.step_count += 1
    print(f"Step budget: {state.step_count}/{MAX_STEPS}")
    return True


def record_observation(state: AgentState, tool_name: str, observation: Any) -> None:
    if state.status != "running":
        raise RuntimeError("Cannot record an observation after termination")
    state.observations.append({"tool": tool_name, "observation": observation})
    transition(state, "running", "valid tool result received; more work may be needed")


def complete_task(state: AgentState, result: Any, validated: bool = True) -> None:
    if state.status != "running":
        raise RuntimeError("Cannot complete a task after termination")
    if not validated or result is None:
        state.error = "result_missing_or_not_validated"
        transition(state, "failed", state.error)
        return
    state.result = result
    transition(state, "completed", "task result validated")


def fail_task(state: AgentState, reason: str) -> None:
    if state.status != "running":
        raise RuntimeError("Cannot fail a run after termination")
    state.error = reason
    transition(state, "failed", reason)


def escalate_task(state: AgentState, reason: str) -> None:
    if state.status != "running":
        raise RuntimeError("Cannot escalate a run after termination")
    state.error = reason
    transition(state, "escalation_required", reason)


# -------------------------- Validation / ReAct --------------------------

def validate_action(action: dict[str, Any]) -> tuple[bool, str]:
    if not isinstance(action, dict):
        return False, "action must be a dictionary"
    tool_name = action.get("tool")
    arguments = action.get("arguments")

    if not isinstance(tool_name, str) or tool_name not in ALLOWED_TOOLS:
        return False, f"unknown or prohibited tool: {tool_name!r}"
    if not isinstance(arguments, dict):
        return False, "arguments must be a dictionary"

    if tool_name == "course_lookup":
        if set(arguments) != {"course_code"}:
            return False, "course_lookup requires only course_code"
        if not isinstance(arguments["course_code"], str):
            return False, "course_code must be a string"

    elif tool_name == "calculate_credits":
        if set(arguments) != {"credit_hours", "number_of_courses"}:
            return False, "calculate_credits requires credit_hours and number_of_courses"
        for name in ("credit_hours", "number_of_courses"):
            value = arguments[name]
            if type(value) is not int or value <= 0:
                return False, f"{name} must be a positive integer"

    return True, "validation passed"


def run_react_agent(plan: list[dict[str, Any]]) -> AgentState:
    """Execute a fixed plan, logging decision, validation, action and observation."""
    state = AgentState()
    print("=" * 68)
    print("UNIVERSITY HELPDESK AGENT — ReAct + State Machine")
    print("=" * 68)

    for action in plan:
        if state.status != "running":
            break
        if not begin_step(state):
            break

        # In a real LLM agent, the model would generate this action.
        # In this deterministic teaching version, the plan simulates that decision.
        print(f"\nSTEP {state.step_count}")
        print("MODEL DECISION (simulated)")
        print(f"Tool: {action.get('tool')}")
        print(f"Arguments: {action.get('arguments')}")

        print("\nVALIDATION")
        valid, message = validate_action(action)
        print(message)
        if not valid:
            fail_task(state, message)
            break

        tool_name = action["tool"]
        print("\nTOOL EXECUTION")
        try:
            observation = TOOLS[tool_name](**action["arguments"])
        except Exception as exc:
            fail_task(state, f"unrecoverable_tool_error: {exc}")
            break

        print("\nOBSERVATION")
        print(observation)
        record_observation(state, tool_name, observation)

        # The demonstration's final action is the calculation. In a live system,
        # a model would decide whether more work is needed or whether to finish.
        if tool_name == "calculate_credits":
            if "total_credit_hours" not in observation:
                fail_task(state, "invalid_internal_result")
                break
            complete_task(
                state,
                {
                    "course_code": "CS101",
                    "credit_hours_per_course": 3,
                    "number_of_courses": action["arguments"]["number_of_courses"],
                    "total_credit_hours": observation["total_credit_hours"],
                },
                validated=True,
            )

    # If the plan ends without a validated final result, do not silently succeed.
    if state.status == "running":
        fail_task(state, "plan_ended_without_validated_final_result")

    print("\n" + "=" * 68)
    print("FINAL TERMINATION")
    print(f"State: {state.status}")
    if state.status == "completed":
        print(f"Final result: {state.result}")
        print(
            f"Final response: {state.result['number_of_courses']} courses "
            f"at {state.result['credit_hours_per_course']} credit hours each "
            f"total {state.result['total_credit_hours']} credit hours."
        )
    else:
        print(f"Reason: {state.error}")
    print("=" * 68)
    return state


def run_authorization_demo() -> AgentState:
    """Example of a request that must be referred for human approval."""
    print("\nAUTHORIZATION DEMO")
    state = AgentState()
    if begin_step(state):
        escalate_task(
            state,
            "Changing a student's registration requires human authorization.",
        )
    print(f"Final state: {state.status}; reason: {state.error}")
    return state


if __name__ == "__main__":
    demo_plan = [
        {"tool": "course_lookup", "arguments": {"course_code": "CS101"}},
        {
            "tool": "calculate_credits",
            "arguments": {"credit_hours": 3, "number_of_courses": 3},
        },
    ]
    run_react_agent(demo_plan)
    run_authorization_demo()

