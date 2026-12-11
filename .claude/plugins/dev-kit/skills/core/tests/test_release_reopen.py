"""3.42.0: an approved release (deploying prod) takes a new candidate when a commit changed something outside .dev/
since its submission: release-submit reopens the approval and keeps the earlier one in the history.
Run: python3 -I -m unittest discover -s tests -p test_release_reopen.py"""
from __future__ import annotations

import json
import unittest

import test_release_reuse as rr
from test_worktree_isolation import Base


class ReleaseReopen(Base):
    def setUp(self) -> None:
        super().setUp()
        (self.dev / "plan.md").write_text(rr.PLAN2, encoding="utf-8")
        self.ds("sync-plan")
        (self.dev / "architecture.md").write_text(rr.ARCH, encoding="utf-8")
        (self.dev / "prd.md").write_text("# PRD\n\nAC-1: works\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "plan")

    build = rr.ReleaseReuse.build
    raw = rr.ReleaseReuse.raw
    two_milestones_gated = rr.ReleaseReuse.two_milestones_gated

    def approved(self) -> None:
        self.two_milestones_gated()
        self.ds("release-submit", "R1")
        self.ds("release-decide", "R1", "--approve")

    def status(self) -> dict:
        return json.loads(self.ds("get", "lifecycle.release").stdout)

    def test_nothing_changed_keeps_the_approval(self) -> None:
        self.approved()
        (self.dev / "note.md").write_text("x\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "dev only")
        self.assertEqual(self.status()["changed_since_submit"], [])
        p = self.ds("release-submit", "R1", expect=None)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("approved candidate stands", p.stderr + p.stdout)
        self.assertEqual(self.status()["status"], "deploying_prod")

    def test_a_new_commit_reopens_the_approval(self) -> None:
        self.approved()
        (self.root / "src" / "a.py").write_text("a = 3\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "post-approval fix")
        self.assertEqual(len(self.status()["changed_since_submit"]), 1)
        p = self.ds("release-decide", "R1", "--reject", "--feedback", "x", expect=None)
        self.assertIn("release-submit R1", p.stderr + p.stdout)
        self.ds("release-submit", "R1")
        st = self.status()
        self.assertEqual(st["status"], "awaiting_approval")
        self.assertNotIn("changed_since_submit", st)
        hist = json.loads(self.ds("get", "release_state.R1.history").stdout)
        self.assertEqual([h["event"] for h in hist], ["submitted", "approved", "reopened", "submitted"])
        self.assertIn("post-approval fix", hist[2]["commits"][0])
        self.assertTrue(hist[2]["approved_at"])
        self.ds("release-decide", "R1", "--approve")
        self.assertEqual(self.status()["status"], "deploying_prod")
        self.assertEqual(self.status()["changed_since_submit"], [])

    def test_older_submission_without_sha_uses_its_time(self) -> None:
        self.approved()
        st = json.loads((self.dev / "state.json").read_text(encoding="utf-8"))
        st["release_state"]["R1"].pop("submitted_sha")
        st["release_state"]["R1"]["submitted_at"] = "2000-01-01T00:00:00Z"
        (self.dev / "state.json").write_text(json.dumps(st), encoding="utf-8")
        self.assertTrue(self.status()["changed_since_submit"])


if __name__ == "__main__":
    unittest.main()
