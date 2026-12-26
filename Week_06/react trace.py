from helpdesk_agent import (
    AgentState,
    TOOLS,
    validate_action,
    MAX_STEPS,
)


def run_react_agent(plan):
    state = AgentState()

    print("=" * 60)
    print("UNIVERSITY HELPDESK AGENT")
    print("=" * 60)

    for step, action in enumerate(plan, start=1):

        # 1. Check the execution budget
        if step > MAX_STEPS:
            state.status = "failed"
            state.error = "Step budget exhausted"
            print("\nTermination: step budget exhausted.")
            break

        if state.status != "running":
            break

        state.step_count += 1

        print(f"\n--- STEP {step} ---")

        # 2. Model decision (simulated for this lab)
        tool_name = action.get("tool")
        arguments = action.get("arguments", {})

        print("MODEL DECISION")
        print(f"Selected tool: {tool_name}")
        print(f"Arguments: {arguments}")

        # 3. Validate the proposed action BEFORE execution
        print("\nVALIDATION")
        valid, message = validate_action(action)
        print(message)

        if not valid:
            state.status = "failed"
            state.error = message
            print("State update: failed")
            break

        # 4. Execute the validated tool
        print("\nTOOL EXECUTION")

        try:
            tool_function = TOOLS[tool_name]
            observation = tool_function(**arguments)
            print(f"Executed: {tool_name}")
        except Exception as error:
            state.status = "failed"
            state.error = str(error)
            print(f"Tool error: {error}")
            print("State update: failed")
            break

        # 5. Record the observation
        print("\nOBSERVATION")
        print(observation)

        state.observations.append({
            "tool": tool_name,
            "observation": observation,
        })

        # 6. Update state
        state.result = observation
        print("\nSTATE UPDATE")
        print(f"Steps completed: {state.step_count}")
        print(f"Observations recorded: {len(state.observations)}")
        print(f"Current state: {state.status}")

        # 7. Demonstration plan: continue to the next action.
        # The fixed plan determines the next decision.

    # 8. Final termination decision
    if state.status == "running":
        if state.result is not None:
            state.status = "completed"
        else:
            state.status = "failed"
            state.error = "No result produced"

    print("\n" + "=" * 60)
    print("FINAL TERMINATION")
    print("=" * 60)
    print(f"Final state: {state.status}")

    if state.status == "completed":
        print(f"Final tool observation: {state.result}")
    else:
        print(f"Failure reason: {state.error}")

    return state


if __name__ == "__main__":

    # Simulated model decisions for the lab scenario.
    action_plan = [
        {
            "tool": "course_lookup",
            "arguments": {
                "course_code": "CS101"
            },
        },
        {
            "tool": "calculate_credits",
            "arguments": {
                "credit_hours": 3,
                "number_of_courses": 3,
            },
        },
    ]

    result = run_react_agent(action_plan)

    if result.status == "completed":
        print("\nFINAL RESPONSE")
        print(
            "CS101 has 3 credit hours. "
            "Three courses at 3 credit hours each total 9 credit hours."
        )

