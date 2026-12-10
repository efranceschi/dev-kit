"""3.41.0: the release reuses what the last milestone gate already verified on the same code. The suite, lint and
type-check are reused while only docs or .dev/ changed since their green run (and the toolchain is the same); the last
gate of a planned release runs the release sweep, which the release audit keeps while only docs change.
Run: python3 -I -m unittest discover -s tests -p test_release_reuse.py"""
from __future__ import annotations

import json
import unittest
from datetime import datetime, timedelta, timezone

from test_qa_plan import ARCH
from test_worktree_isolation import Base, task

PLAN2 = ("# Implementation plan — shop\n\n## R1 — First\n\n## M1 — Core\nCore.\n\n" + task(1, "src/a.py")
         + "## M2 — More\nMore.\n\n" + task(2, "src/b.py"))


class ReleaseReuse(Base):
    def setUp(self) -> None:
        super().setUp()
        (self.dev / "plan.md").write_text(PLAN2, encoding="utf-8")
        self.ds("sync-plan")
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        (self.dev / "prd.md").write_text("# PRD\n\nAC-1: works\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "plan")

    def build(self, tid: str, rel: str, text: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", f"{tid} work")
        sha = self.git("rev-parse", "HEAD")
        self.ds("start", tid)
        self.ds("done", tid, "--commit", sha, "--force")
        self.git("add", "-A")
        self.git("commit", "-qm", "state", "--allow-empty")

    def raw(self, m: str, agents: list[str]) -> None:
        d = self.dev / "qa" / m / "raw"
        d.mkdir(parents=True, exist_ok=True)
        for ag in agents:
            (d / f"{ag}.json").write_text(json.dumps({"auditor": ag, "verdict": "pass", "findings": []}), encoding="utf-8")

    def two_milestones_gated(self) -> dict:
        self.build("T-001", "src/a.py", "a = 2\n")
        self.ds("gate", "M1", "passed", "--score", "90")
        self.build("T-002", "src/b.py", "b = 1\n")
        plan = json.loads(self.ds("qa-plan", "M2", "--json").stdout)
        by = {r["agent"]: r for r in plan["auditors"]}
        self.raw("M2", list(by))
        self.ds("gate", "M2", "passed", "--score", "90")
        self.git("add", "-A")
        self.git("commit", "-qm", "gate M2")
        return plan

    def test_last_gate_runs_the_release_sweep(self) -> None:
        self.build("T-001", "src/a.py", "a = 2\n")
        m1 = json.loads(self.ds("qa-plan", "M1", "--json").stdout)
        self.assertNotIn("release_sweep", m1)   # M2 is still open: M1 is not the last gate of R1
        self.ds("gate", "M1", "passed", "--score", "90")
        self.build("T-002", "src/b.py", "b = 1\n")
        plan = json.loads(self.ds("qa-plan", "M2", "--json").stdout)
        self.assertEqual(plan["release_sweep"]["release"], "R1")
        by = {r["agent"]: r for r in plan["auditors"]}
        for ag in ("spec-tracer", "security-auditor", "ops-reviewer", "deps-auditor", "performance-auditor"):
            self.assertEqual(by[ag]["release_sweep"], "R1")
        self.assertNotIn("docs-reviewer", by)                      # docs are written after the gate
        self.assertNotIn("release_sweep", by["code-reviewer"])     # milestone auditors keep the milestone scope
        self.assertIn("src/a.py", by["security-auditor"]["files_review"])   # the whole release, M1 included
        self.assertNotIn("src/a.py", by["code-reviewer"]["files_review"])
        self.assertIn("also the release audit of R1", self.ds("audit-brief", "M2", "spec-tracer").stdout)

    def test_release_keeps_the_sweep_while_only_docs_changed(self) -> None:
        self.two_milestones_gated()
        (self.root / "README.md").write_text("# Shop\nUsage.\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "docs")
        rel = json.loads(self.ds("qa-plan", "release", "--json").stdout)
        act = {r["agent"]: r["action"] for r in rel["auditors"]}
        for ag in ("spec-tracer", "security-auditor", "ops-reviewer", "deps-auditor", "performance-auditor"):
            self.assertEqual(act[ag], "keep", ag)
        self.assertEqual(act["docs-reviewer"], "spawn")

    def test_code_or_ac_change_after_the_gate_means_the_full_sweep(self) -> None:
        self.two_milestones_gated()
        (self.dev / "prd.md").write_text("# PRD\n\nAC-1: works\nAC-2: new\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "replan")
        act = {r["agent"]: r["action"] for r in json.loads(self.ds("qa-plan", "release", "--json").stdout)["auditors"]}
        self.assertEqual(act["spec-tracer"], "spawn")          # the ACs it checks against changed
        self.assertEqual(act["security-auditor"], "keep")
        (self.root / "src" / "b.py").write_text("b = 2\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "code")
        act = {r["agent"]: r["action"] for r in json.loads(self.ds("qa-plan", "release", "--json").stdout)["auditors"]}
        self.assertTrue(all(v == "spawn" for v in act.values()), act)

    def test_an_old_deps_result_runs_again(self) -> None:
        self.two_milestones_gated()
        p = self.dev / "qa" / "M2" / "plan-round-1.json"
        plan = json.loads(p.read_text(encoding="utf-8"))
        plan["at"] = (datetime.now(timezone.utc) - timedelta(days=9)).isoformat()
        p.write_text(json.dumps(plan), encoding="utf-8")
        act = {r["agent"]: r["action"] for r in json.loads(self.ds("qa-plan", "release", "--json").stdout)["auditors"]}
        self.assertEqual(act["deps-auditor"], "spawn")
        self.assertEqual(act["security-auditor"], "keep")

    def test_switch_off(self) -> None:
        self.ds("set", "autonomy.incremental.release_on_last_gate", "false")
        self.ds("set", "autonomy.incremental.deps_reuse_days", "40", expect=1)
        self.build("T-001", "src/a.py", "a = 2\n")
        self.ds("gate", "M1", "passed", "--score", "90")
        self.build("T-002", "src/b.py", "b = 1\n")
        self.assertNotIn("release_sweep", json.loads(self.ds("qa-plan", "M2", "--json").stdout))


class ChecksReuse(Base):
    def setUp(self) -> None:
        super().setUp()
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "arch")

    def test_lint_and_suite_reused_after_a_docs_commit(self) -> None:
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "python3 -m pytest")
        rec = json.loads((self.dev / "run" / "test-runs.jsonl").read_text(encoding="utf-8").splitlines()[-1])
        self.assertTrue(rec["toolchain"])
        self.ds("qa-baseline", "M1")
        (self.root / "README.md").write_text("new docs\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "docs")
        self.ds("tests", "lookup", "--kind", "all")
        self.ds("qa-baseline", "M1")
        base = json.loads((self.dev / "qa" / "M1" / "baseline.json").read_text(encoding="utf-8"))
        self.assertTrue(base["lint"]["reused"])
        self.assertIn("reused_from", base["lint"])
        out = self.ds("release-check", "--json", expect=None).stdout
        self.assertIn("lint: a green run covers this commit", out)
        self.assertIn("full suite: a green run covers this commit", out)

    def test_another_toolchain_is_not_reused(self) -> None:
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "python3 -m pytest")
        path = self.dev / "run" / "test-runs.jsonl"
        rec = json.loads(path.read_text(encoding="utf-8").splitlines()[-1])
        rec["toolchain"] = "000000000000"
        path.write_text(json.dumps(rec) + "\n", encoding="utf-8")
        self.ds("tests", "lookup", "--kind", "all", expect=3)

    def test_code_change_runs_lint_again(self) -> None:
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "pytest")
        self.ds("qa-baseline", "M1")
        (self.root / "src" / "a.py").write_text("a = 5\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "code")
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "pytest")
        self.ds("qa-baseline", "M1")
        base = json.loads((self.dev / "qa" / "M1" / "baseline.json").read_text(encoding="utf-8"))
        self.assertNotIn("reused", base["lint"])


if __name__ == "__main__":
    unittest.main()
