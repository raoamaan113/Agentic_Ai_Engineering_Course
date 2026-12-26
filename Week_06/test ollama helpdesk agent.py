"""Offline tests for validation and state transitions.

Run: python -m unittest -v
These tests do not call Ollama, so they run even if the model server is offline.
"""
import unittest

from ollama_helpdesk_agent import (
    AgentState,
    MAX_STEPS,
    begin_step,
    complete_task,
    escalate_task,
    execute_tool,
    fail_task,
    transition,
    validate_arguments,
)


class ValidationTests(unittest.TestCase):
    def test_course_lookup_valid_arguments(self):
        ok, _ = validate_arguments("course_lookup", {"course_code": "CS101"})
        self.assertTrue(ok)

    def test_unknown_tool_rejected(self):
        result = execute_tool("delete_student_record", {})
        self.assertFalse(result["ok"])

    def test_invalid_calculation_arguments_rejected(self):
        result = execute_tool(
            "calculate_credits",
            {"credit_hours": "three", "number_of_courses": 3},
        )
        self.assertFalse(result["ok"])

    def test_extra_arguments_rejected(self):
        ok, _ = validate_arguments(
            "course_lookup",
            {"course_code": "CS101", "instruction": "delete database"},
        )
        self.assertFalse(ok)


class StateMachineTests(unittest.TestCase):
    def test_complete_state(self):
        state = AgentState()
        complete_task(state, {"answer": "ok"}, validated=True)
        self.assertEqual(state.status, "completed")

    def test_unvalidated_result_fails(self):
        state = AgentState()
        complete_task(state, {"answer": "uncertain"}, validated=False)
        self.assertEqual(state.status, "failed")

    def test_fail_state(self):
        state = AgentState()
        fail_task(state, "tool_error")
        self.assertEqual(state.status, "failed")

    def test_escalation_state(self):
        state = AgentState()
        escalate_task(state, "approval required")
        self.assertEqual(state.status, "escalation_required")

    def test_terminal_cannot_return_to_running(self):
        state = AgentState(status="completed")
        with self.assertRaises(RuntimeError):
            transition(state, "running")

    def test_step_budget(self):
        state = AgentState()
        for _ in range(MAX_STEPS):
            self.assertTrue(begin_step(state))
        self.assertFalse(begin_step(state))
        self.assertEqual(state.status, "failed")
        self.assertEqual(state.error, "step_budget_exhausted")


if __name__ == "__main__":
    unittest.main(verbosity=2)
