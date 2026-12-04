import unittest
from demos.agent_gate import run_objective


class TestAgentGate(unittest.TestCase):
    def test_requires_validation_and_review(self):
        outcome = run_objective("demo", lambda _, n: f"v{n}",
                                lambda x: x != "v1", lambda x: x == "v2")
        self.assertEqual(outcome.status, "ready_for_human_review")
        self.assertEqual(outcome.artifact, "v2")
        self.assertIn((1, "validation_failed"), outcome.events)
        self.assertIn((2, "review_accepted"), outcome.events)

    def test_review_rejects_all_attempts(self):
        outcome = run_objective("demo", lambda *_: "candidate",
                                lambda _: True, lambda _: False, 3)
        self.assertEqual(outcome.status, "rejected")
        self.assertIsNone(outcome.artifact)
        self.assertEqual(sum(event == "build" for _, event in outcome.events), 3)

    def test_fail_closed_on_error(self):
        def fail(*_):
            raise RuntimeError("private diagnostic")
        outcome = run_objective("demo", fail, lambda _: True, lambda _: True, 1)
        self.assertEqual(outcome.status, "rejected")
        self.assertEqual(outcome.events[-1], (1, "execution_error"))
        self.assertNotIn("private diagnostic", str(outcome))

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            run_objective("demo", str, bool, bool, 0)

