"""dev-kit 3.34.0: the findings of the third hello-world lifecycle run (3.33.0).

- a preauthorized maintenance_open adds the allow rule Claude Code's auto mode needs to run `maintenance`;
- feedback reads "a/b." as two words before punctuation; a question raised with an assumption does not stop the
  release; `notify` says what it did; `tests record --from-job`; `backlog --json --fields`.
Run: python3 -I -m unittest discover -s .claude/plugins/dev-kit/skills/core/tests -p 'test_lifecycle_round3.py' -v
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from test_lifecycle_fixes import Base  # noqa: E402

import dev_state  # noqa: E402
import dev_telemetry as tel  # noqa: E402


class MaintenanceRule(Base):
    def test_preauthorize_writes_the_allow_rule(self) -> None:
        settings = self.root / ".claude" / "settings.local.json"
        self.ds("set", "autonomy.pause_policy.maintenance_open", "ask")
        self.assertFalse(settings.exists())
        self.ds("set", "autonomy.pause_policy.maintenance_open", json.dumps({"action": "preauthorize", "limit": {"severities": ["low"]}}))
        allow = json.loads(settings.read_text(encoding="utf-8"))["permissions"]["allow"]
        self.assertEqual(allow, [dev_state.MAINTENANCE_RULE])
        self.ds("set", "autonomy.pause_policy.maintenance_open", json.dumps({"action": "preauthorize", "limit": {"severities": ["low"]}}))
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8"))["permissions"]["allow"], [dev_state.MAINTENANCE_RULE])


class FeedbackPunctuation(unittest.TestCase):
    def test_slash_before_punctuation(self) -> None:
        self.assertEqual(tel.check_note("issue/maintenance.", set()), "issue or maintenance.")
        self.assertEqual(tel.check_note("plan/review, then", set()), "plan or review, then")
        with self.assertRaises(ValueError):
            tel.check_note("a/b.c", set())


class AssumedQuestions(Base):
    def test_question_with_an_assumption_does_not_block(self) -> None:
        self.ds("add-question", "Reject an empty name?", "--assumption", "reject it, exit 2", "--impact", "low")
        self.ds("add-question", "Which licence?")
        store = dev_state.Store(self.root)
        store.load()
        self.assertEqual(dev_state.count_open_questions(store), 2)
        self.assertEqual(dev_state.count_open_questions(store, blocking=True), 1)


class Notify(Base):
    def test_notify_says_what_it_did(self) -> None:
        self.assertIn("skipped", self.ds("notify", "hi").stdout)


class SuiteCounts(unittest.TestCase):
    def test_runners(self) -> None:
        self.assertEqual(dev_state.suite_counts("....\n------\nRan 12 tests in 0.1s\n\nOK\n"), (12, 0))
        self.assertEqual(dev_state.suite_counts("Ran 10 tests in 1s\n\nFAILED (failures=2, errors=1)\n"), (7, 3))
        self.assertEqual(dev_state.suite_counts("==== 3 failed, 40 passed in 2.1s ===="), (40, 3))
        self.assertEqual(dev_state.suite_counts("Tests:       1 failed, 9 passed, 10 total"), (9, 1))
        self.assertIsNone(dev_state.suite_counts("nothing here"))


class BacklogFields(Base):
    def test_fields(self) -> None:
        out = json.loads(self.ds("backlog", "--json", "--fields", "queue,buffer").stdout)
        self.assertEqual(set(out), {"queue", "buffer"})
        self.ds("backlog", "--json", "--fields", "nope", expect=1)


if __name__ == "__main__":
    unittest.main()
