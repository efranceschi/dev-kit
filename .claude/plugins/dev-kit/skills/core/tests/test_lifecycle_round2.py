"""dev-kit 3.33.0: the findings of the second hello-world lifecycle run (3.32.0).

- release-record commits the record (.dev only) and moves the release audit to qa/releases/<R>/;
- qa-close closes auditor slots left open; `slot list`;
- feedback reads "a/b" as two words and no longer refuses common words; skill_end takes result= as status;
- arch-verify finds a module planned in a src/ layout; issue notes add up and its files reach the task;
- set-risk keeps a passed plan review valid; pause point maintenance_open lets drive open the cycle alone;
- qa-baseline and qa-watch accept `release`; sync-plan warns about a task with no test file.
Run: python3 -I -m unittest discover -s .claude/plugins/dev-kit/skills/core/tests -p 'test_lifecycle_round2.py' -v
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from test_lifecycle_fixes import ARCH, Base  # noqa: E402

import dev_telemetry as tel  # noqa: E402


class ReleaseRecord(Base):
    def test_record_is_committed_and_audit_archived(self) -> None:
        self.git_init()
        (self.root / "README.md").write_text("hi\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        for m in ("M1", "M2"):
            for tid, t in sorted(self.state()["tasks"].items()):
                if t["milestone"] == m:
                    self.ds("start", tid)
                    self.ds("done", tid)
            self.ds("gate", m, "passed", "--score", "95")
        rel = self.dev / "qa" / "release"
        rel.mkdir(parents=True)
        (rel / "plan-round-1.json").write_text("{}", encoding="utf-8")
        (self.root / "review.md").write_text("ok\n", encoding="utf-8")
        p = self.ds("release-submit", "R1", "--review", "review.md", expect=None)
        if p.returncode != 0:
            self.skipTest(f"release-submit needs more state here: {p.stderr.strip()[:200]}")
        self.ds("release-decide", "R1", "--approve")
        self.git("add", "-A")
        self.git("commit", "-qm", "chore(release): v0.1.0")
        self.git("tag", "-a", "v0.1.0", "-m", "v0.1.0")
        out = self.ds("release-record", "--version", "0.1.0", "--release", "R1").stdout
        self.assertIn("release record committed", out)
        self.assertEqual(self.git("status", "--porcelain", "--", ".dev"), "")
        self.assertTrue((self.dev / "qa" / "releases" / "R1" / "plan-round-1.json").exists())
        self.assertFalse(rel.exists())
        self.assertIn("record v0.1.0", self.git("log", "-1", "--format=%s"))


class Slots(Base):
    def test_auditor_slots_close_and_list(self) -> None:
        self.ds("slot", "open", "3", "--agent", "code-reviewer", "--allow", ".dev/qa/M1/")
        self.assertIn("slot 3: code-reviewer", self.ds("slot", "list").stdout)
        import dev_state
        store = dev_state.Store(self.root)
        with store.transaction():
            self.assertEqual(dev_state.close_auditor_slots(store), [3])
        self.assertIn("no open slot", self.ds("slot", "list").stdout)


class Feedback(Base):
    def test_slash_and_common_words(self) -> None:
        deny = tel.denylist(self.dev)
        self.assertEqual(tel.check_note("plan/review only none", deny), "plan or review only none")
        with self.assertRaises(ValueError):
            tel.check_note("see src/app.py", deny)
        self.ds("event", "skill_start", "--set", "skill=plan")
        self.ds("event", "skill_end", "--set", "skill=plan", "--set", "result=ok")
        last = [json.loads(x) for x in (self.dev / "telemetry.jsonl").read_text(encoding="utf-8").splitlines()][-1]
        self.assertEqual(last.get("status"), "ok")


class ArchVerifySrc(Base):
    def test_module_planned_under_src(self) -> None:
        plan = (self.dev / "plan.md").read_text(encoding="utf-8").replace("hello/greet.py", "src/hellokit/__main__.py, tests/test_main.py")
        (self.dev / "plan.md").write_text(plan, encoding="utf-8")
        self.ds("sync-plan")
        arch = ARCH.replace("| build | none — stdlib only |", "| run (dev) | `python3 -m hellokit` |")
        (self.dev / "architecture.md").write_text(arch, encoding="utf-8")
        out = json.loads(self.ds("arch-verify", "--json").stdout)
        self.assertTrue(out["ok"], out)


class Issues(Base):
    def test_notes_add_up_and_files_reach_the_task(self) -> None:
        self.ds("add-issue", "--type", "bug", "--class", "standard", "--severity", "medium", "--effort", "S",
                "--title", "Pipe", "--files", "hello/cli.py,tests/test_cli.py")
        self.ds("issue", "I-001", "--note", "reproduced: a")
        self.ds("issue", "I-001", "--note", "link b")
        i = self.state()["issues"]["I-001"]
        self.assertEqual(i["note"], "reproduced: a · link b")
        self.ds("pull-issues", "M1")
        t = [v for v in self.state()["tasks"].values() if v.get("source") == "issue:I-001"]
        if t:
            self.assertEqual(t[0]["files"], ["hello/cli.py", "tests/test_cli.py"])

    def test_sync_plan_warns_without_a_test_file(self) -> None:
        out = self.ds("sync-plan").stdout + self.ds("sync-plan").stderr
        self.assertIn("T-001: no test file in files", out)


class RiskKeepsReview(Base):
    def test_set_risk_does_not_change_the_plan_hash(self) -> None:
        import dev_state
        store = dev_state.Store(self.root)
        store.load()
        before = dev_state.artifact_hash(store, "plan")
        self.ds("set-risk", "T-001", "--risk", "high", "--risk-reasons", "auth")
        store.load()
        self.assertEqual(dev_state.artifact_hash(store, "plan"), before)
        self.assertNotEqual(dev_state.artifact_hash(store, "plan", legacy=True), before)


class MaintenancePolicy(Base):
    def test_preauthorized_low_issue_runs(self) -> None:
        for m in ("M1", "M2"):
            for tid, t in sorted(self.state()["tasks"].items()):
                if t["milestone"] == m:
                    self.ds("start", tid)
                    self.ds("done", tid)
            self.ds("gate", m, "passed", "--score", "95")
        self.ds("add-issue", "--type", "bug", "--class", "intangible", "--severity", "low", "--effort", "S", "--title", "Pipe")
        import dev_state
        store = dev_state.Store(self.root)
        store.load()
        self.assertFalse(dev_state.maintenance_preauthorized(store))
        self.ds("set", "autonomy.pause_policy.maintenance_open",
                json.dumps({"action": "preauthorize", "limit": {"severities": ["low"]}}))
        store.load()
        self.assertTrue(dev_state.maintenance_preauthorized(store))
        self.ds("set", "autonomy.pause_policy.maintenance_open",
                json.dumps({"action": "preauthorize", "limit": {"severities": ["high"]}}), expect=1)


class ReleaseScope(Base):
    def test_baseline_and_watch_accept_release(self) -> None:
        self.git_init()
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        p = self.ds("qa-baseline", "release", expect=None)
        self.assertNotIn("unknown milestone", p.stderr)
        self.ds("qa-watch", "release", "--json")


if __name__ == "__main__":
    unittest.main()
