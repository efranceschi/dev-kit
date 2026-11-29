"""dev-kit 3.30: `next --batch` refills a rolling pool (never a file shared with a running task) and puts the task
with the longest chain waiting on it first. Run: python3 -I -m unittest discover -s tests -p test_rolling_pool.py"""
from __future__ import annotations

import json
import unittest

from test_worktree_isolation import Base


def task(n: int, files: str, deps: str = "") -> str:
    return (f"### T-{n:03d} Step {n}\n- status: todo\n- deps: {deps}\n- type: feature\n- acceptance:\n  - AC-{n}: step {n} works\n"
            f"- test_notes: unit\n- files: {files}\n\n")


# T-001 and T-002 are side work; T-003 starts a chain T-003 -> T-004 -> T-005
PLAN = ("# Implementation plan — shop\n\n## R1 — First\n\n## M1 — Core\nCore.\n\n" + task(1, "src/a.py") + task(2, "src/b.py")
        + task(3, "src/c.py") + task(4, "src/d.py", "T-003") + task(5, "src/e.py", "T-004") + task(6, "src/a.py"))


class TestRollingPool(Base):
    def setUp(self) -> None:
        super().setUp()
        (self.dev / "plan.md").write_text(PLAN, encoding="utf-8")
        self.ds("sync-plan")

    def batch(self, n: str) -> dict:
        return json.loads(self.ds("next", "--batch", n, "--json", expect=None).stdout)

    def test_critical_path_first(self) -> None:
        got = self.batch("2")
        self.assertEqual([t["task"] for t in got["tasks"]], ["T-003", "T-001"])
        self.assertEqual(got["tasks"][0]["critical_tail"], 3)
        self.assertEqual(self.ds("next").stdout.split()[0], "T-001")   # one at a time keeps the plan order

    def test_refill_never_shares_a_file_with_a_running_task(self) -> None:
        self.ds("start", "T-003", "--force")
        self.ds("start", "T-001", "--force")
        got = self.batch("3")
        self.assertEqual([t["task"] for t in got["tasks"]], ["T-002"])   # T-006 shares src/a.py with T-001
        self.assertEqual(sorted(got["running"]), ["T-001", "T-003"])
        self.ds("done", "T-001", "--force")
        self.assertIn("T-006", [t["task"] for t in self.batch("3")["tasks"]])


if __name__ == "__main__":
    unittest.main()
