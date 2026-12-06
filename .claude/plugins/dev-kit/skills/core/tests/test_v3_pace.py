"""3.38.0: a milestone built ahead waits for its release before QA, integrates without .dev/ conflicts, keeps one
commit per task; autonomy.pace fast lightens milestone gates and document reviews, never the release or the tests."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_v3_flow import CORE, Base  # noqa: E402


class TestAheadMilestoneQA(Base):
    def setUp(self) -> None:
        super().setUp()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        (self.root / "CHANGELOG.md").write_text("# Changelog\n\n## 0.1.0 - unreleased\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")

    def build_ahead(self, tid: str, fname: str) -> str:
        self.ds("start", tid)
        wt = Path(self.ds("pipeline", "worktree", "dev-kit/R2").stdout.strip())
        (wt / "src").mkdir(exist_ok=True)
        (wt / fname).write_text(f"{tid}\n", encoding="utf-8")
        log = wt / ".dev" / "log.md"  # the branch carries a stale copy of .dev/, as land commits it
        log.write_text(log.read_text(encoding="utf-8") + f"- {tid} on the branch\n", encoding="utf-8")
        self.git("add", "-A", cwd=wt)
        self.git("commit", "-qm", f"[{tid}] feat: {fname}", cwd=wt)
        sha = self.git("rev-parse", "HEAD", cwd=wt)
        self.ds("done", tid, "--commit", sha)
        return sha

    def test_qa_waits_for_the_release_then_runs_on_the_integrated_code(self) -> None:
        self.close("M1", "M2")
        self.ds("release-submit", "R1")
        old = {t: self.build_ahead(t, f) for t, f in (("T-004", "src/pay.py"), ("T-005", "src/cart.py"))}
        self.git("add", "-A")
        self.git("commit", "-qm", "chore: state on main")
        # M3 is done but only on dev-kit/R2: no `qa M3` while R1 waits (it audited main and looped, 3.38.0)
        self.assertNotEqual(self.ds("status", "--next").stdout.strip(), "/dev-kit:qa M3")
        p = self.ds("qa-plan", "M3", expect=1)
        self.assertIn("waits for R1", p.stderr)
        self.ds("qa-baseline", "M3", expect=1)
        main_log = (self.dev / "log.md").read_text(encoding="utf-8")
        self.ds("release-decide", "R1", "--approve")
        self.ds("release-record", "--version", "1.0.0", "--release", "R1")  # integrates dev-kit/R2 by itself
        log = self.git("log", "--format=%s", "main")
        self.assertIn("[T-004] feat: src/pay.py", log)
        self.assertIn("[T-005] feat: src/cart.py", log)  # one commit per task (bisect)
        self.assertTrue((self.root / "src" / "pay.py").exists())
        self.assertNotIn("on the branch", (self.dev / "log.md").read_text(encoding="utf-8"))  # main's .dev/ wins
        self.assertTrue((self.dev / "log.md").read_text(encoding="utf-8").startswith(main_log[:40]))
        s = self.state()["tasks"]
        for t in ("T-004", "T-005"):
            self.assertTrue(s[t].get("integrated"))
            self.assertNotEqual(s[t]["commit"], old[t])  # the replayed commit
            self.git("merge-base", "--is-ancestor", s[t]["commit"], "main")
        self.assertEqual(json.loads(self.ds("qa-plan", "M3", "--json").stdout)["milestone"], "M3")

    def test_a_conflict_outside_dev_changes_nothing_and_asks(self) -> None:
        self.close("M1", "M2")
        self.ds("release-submit", "R1")
        self.ds("start", "T-004")
        wt = Path(self.ds("pipeline", "worktree", "dev-kit/R2").stdout.strip())
        (wt / "CHANGELOG.md").write_text("# Changelog\n\n## 0.2.0\n- pay\n\n## 0.1.0 - unreleased\n", encoding="utf-8")
        self.git("add", "-A", cwd=wt)
        self.git("commit", "-qm", "[T-004] docs: changelog", cwd=wt)
        self.ds("done", "T-004", "--commit", self.git("rev-parse", "HEAD", cwd=wt))
        (self.root / "CHANGELOG.md").write_text("# Changelog\n\n## 0.1.0 - 2026-12-06\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "chore(release): v1.0.0")
        head = self.git("rev-parse", "main")
        self.ds("release-decide", "R1", "--approve")
        self.ds("release-record", "--version", "1.0.0", "--release", "R1", "--no-commit")
        p = self.ds("pipeline", "integrate", "dev-kit/R2", expect=1)
        self.assertIn("CHANGELOG.md", p.stdout)
        self.assertEqual(self.git("rev-parse", "main"), head)
        self.assertFalse(self.state()["tasks"]["T-004"].get("integrated"))
        self.assertEqual(self.git("worktree", "list").count("integrate-"), 0)


class TestPaceFast(Base):
    def test_setting(self) -> None:
        self.assertEqual(self.state()["autonomy"]["pace"], "standard")
        self.ds("set", "autonomy.pace", "fast")
        self.assertEqual(self.state()["autonomy"]["pace"], "fast")
        self.ds("set", "autonomy.pace", "draft", expect=1)

    def plan(self, *extra: str) -> dict:
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.ds("start", "T-001")
        (self.root / "src").mkdir()
        (self.root / "src" / "catalog.py").write_text("x = 1\n", encoding="utf-8")
        (self.root / "requirements.txt").write_text("requests\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "[T-001] feat: catalog")
        self.ds("done", "T-001", "--commit", self.git("rev-parse", "HEAD"))
        return json.loads(self.ds("qa-plan", "M1", "--json", *extra).stdout)

    def test_fast_gate_runs_the_core_auditors_and_spec_tracer_on_sonnet(self) -> None:
        self.ds("set", "autonomy.pace", "fast")
        p = self.plan()
        agents = {r["agent"]: r for r in p["auditors"]}
        for a in ("code-reviewer", "security-auditor", "test-auditor", "spec-tracer"):
            self.assertIn(a, agents)
        for a in ("ops-reviewer", "deps-auditor"):
            self.assertNotIn(a, agents)
            self.assertIn({"agent": a, "why": "pace fast: the release audit covers it"}, p["skipped"])
        self.assertEqual((agents["spec-tracer"]["model"], agents["spec-tracer"]["effort"]), ("sonnet", "high"))

    def test_standard_and_full_keep_every_auditor(self) -> None:
        p = self.plan()
        agents = {r["agent"] for r in p["auditors"]}
        self.assertTrue({"ops-reviewer", "deps-auditor"} <= agents)
        self.ds("set", "autonomy.pace", "fast")
        p = json.loads(self.ds("qa-plan", "M1", "--json", "--full").stdout)
        self.assertIn("ops-reviewer", {r["agent"] for r in p["auditors"]})

    def test_skills_say_it(self) -> None:
        review = (CORE.parent / "review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("autonomy.pace", review)
        self.assertIn("autonomy.pace", (CORE.parent / "qa" / "SKILL.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
