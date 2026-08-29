import unittest

from src.workflow import run_case


class WorkflowTests(unittest.TestCase):
    def test_latest_claim_wins_and_conflict_is_visible(self):
        result = run_case({"id": "x", "notes": "Service: api. SEV1 declared. Later downgraded to SEV2. Owner: Ana. Status monitoring."})
        self.assertEqual(result["severity"], "SEV2")
        self.assertIn("conflicting_severity", result["warnings"])

    def test_risky_action_needs_approval(self):
        result = run_case({"id": "x", "notes": "Service: api. SEV2. Owner: Ana. Status identified. Next restart database."})
        self.assertTrue(result["next_actions"][0]["approval_required"])
        self.assertIn("human_approval_required", result["warnings"])

    def test_missing_data_prevents_ready_state(self):
        result = run_case({"id": "x", "notes": "SEV3. Status investigating."})
        self.assertFalse(result["ready_for_handoff"])


if __name__ == "__main__":
    unittest.main()
