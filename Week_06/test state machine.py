"""Activity 4 state-machine tests. Run: python -m unittest -v test_activity4_state_machine.py"""
import unittest

from activity4_state_machine import (
    AgentState,
    MAX_STEPS,
    begin_step,
    complete_task,
    escalate_task,
    fail_task,
    record_observation,
    transition,
)


class StateMachineTests(unittest.TestCase):
    def test_running_to_completed(self):
        state = AgentState()
        self.assertTrue(begin_step(state))
        complete_task(state, {"answer": "CS101 has 3 credit hours"}, validated=True)
        self.assertEqual(state.status, "completed")

    def test_running_to_failed(self):
        state = AgentState()
        fail_task(state, "unrecoverable_tool_error")
        self.assertEqual(state.status, "failed")
        self.assertEqual(state.error, "unrecoverable_tool_error")

    def test_running_to_escalation_required(self):
        state = AgentState()
        escalate_task(state, "human approval required")
        self.assertEqual(state.status, "escalation_required")

    def test_running_to_running_after_observation(self):
        state = AgentState()
        record_observation(state, {"credit_hours": 3})
        self.assertEqual(state.status, "running")
        self.assertEqual(len(state.observations), 1)

    def test_unvalidated_result_fails(self):
        state = AgentState()
        complete_task(state, {"answer": "maybe"}, validated=False)
        self.assertEqual(state.status, "failed")
        self.assertEqual(state.error, "result_missing_or_not_validated")

    def test_step_budget_exhaustion_fails(self):
        state = AgentState()
        for _ in range(MAX_STEPS):
            self.assertTrue(begin_step(state))
            record_observation(state, {"progress": "incomplete"})
        self.assertFalse(begin_step(state))
        self.assertEqual(state.status, "failed")
        self.assertEqual(state.error, "step_budget_exhausted")

    def test_terminal_state_cannot_return_to_running(self):
        for terminal in ("completed", "failed", "escalation_required"):
            with self.subTest(terminal=terminal):
                state = AgentState(status=terminal)
                with self.assertRaises(RuntimeError):
                    transition(state, "running", "must be rejected")

    def test_terminal_state_cannot_transition_to_another_terminal_state(self):
        state = AgentState(status="completed")
        with self.assertRaises(RuntimeError):
            transition(state, "failed", "must be rejected")

    def test_unknown_state_rejected(self):
        state = AgentState()
        with self.assertRaises(ValueError):
            transition(state, "waiting_for_magic", "invalid state")


if __name__ == "__main__":
    unittest.main(verbosity=2)
