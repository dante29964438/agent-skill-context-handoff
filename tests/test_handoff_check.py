import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from handoff_check import render, validate  # noqa: E402

VALID = {
    "goal": "Publish the weekly changelog",
    "status": "in_progress",
    "done": ["Collected merged pull requests for the week"],
    "decisions": ["Group entries by user impact, not by team"],
    "open_questions": [],
    "next_steps": ["Draft the breaking-changes section", "Ask for review"],
    "artifacts": [{"path": "draft.md", "purpose": "Changelog draft"}],
    "risks": ["A late merge could be missed"],
    "verification": ["Cross-checked PR list against the release tag"],
}


class ValidateTests(unittest.TestCase):
    def test_valid_handoff_passes(self):
        errors, _ = validate(copy.deepcopy(VALID))
        self.assertEqual(errors, [])

    def test_missing_field_is_an_error(self):
        bad = copy.deepcopy(VALID)
        del bad["next_steps"]
        errors, _ = validate(bad)
        self.assertTrue(any("next_steps" in e for e in errors))

    def test_unfinished_without_next_steps_is_an_error(self):
        bad = copy.deepcopy(VALID)
        bad["next_steps"] = []
        errors, _ = validate(bad)
        self.assertTrue(any("next_steps is empty" in e for e in errors))

    def test_blocked_must_name_the_blocker(self):
        bad = copy.deepcopy(VALID)
        bad["status"] = "blocked"
        errors, _ = validate(bad)
        self.assertTrue(any("open_questions" in e for e in errors))

    def test_done_must_say_how_it_was_verified(self):
        bad = copy.deepcopy(VALID)
        bad["status"] = "done"
        bad["next_steps"] = []
        bad["verification"] = []
        errors, _ = validate(bad)
        self.assertTrue(any("verification" in e for e in errors))

    def test_unknown_status_is_an_error(self):
        bad = copy.deepcopy(VALID)
        bad["status"] = "almost"
        errors, _ = validate(bad)
        self.assertTrue(any("status must be one of" in e for e in errors))

    def test_vague_phrase_warns_then_errors_when_strict(self):
        bad = copy.deepcopy(VALID)
        bad["done"] = ["Did the migration as discussed"]
        errors, warnings = validate(bad)
        self.assertEqual(errors, [])
        self.assertTrue(warnings)
        errors, _ = validate(bad, strict=True)
        self.assertTrue(errors)

    def test_artifact_needs_path_and_purpose(self):
        bad = copy.deepcopy(VALID)
        bad["artifacts"] = [{"path": "draft.md"}]
        errors, _ = validate(bad)
        self.assertTrue(any("purpose" in e for e in errors))


class RenderTests(unittest.TestCase):
    def test_render_contains_goal_and_next_steps(self):
        text = render(copy.deepcopy(VALID))
        self.assertIn("Publish the weekly changelog", text)
        self.assertIn("Draft the breaking-changes section", text)
        self.assertIn("`draft.md`", text)


if __name__ == "__main__":
    unittest.main()
