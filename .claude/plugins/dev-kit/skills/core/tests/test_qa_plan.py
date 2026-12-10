"""dev-kit 3.29: `qa-plan`, `audit-brief`, `qa-baseline`, `hard-floor run` and `get` prepare a QA round with no
model work. Run: python3 -I -m unittest discover -s tests -p test_qa_plan.py"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from test_worktree_isolation import Base

HOOK = Path(__file__).resolve().parents[1] / "scripts" / "dev_agent_hook.py"

ARCH = """# Architecture

## 8. Commands
| Purpose | Command |
|---|---|
| test | `sh -c 'exit 0'` |
| lint | `true` |
| type-check | `n/a` |
"""


class QaBase(Base):
    def milestone_work(self, files: dict[str, str]) -> str:
        for rel, text in files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "T-001 work")
        sha = self.git("rev-parse", "HEAD")
        self.ds("start", "T-001")
        self.ds("done", "T-001", "--commit", sha, "--force")
        self.git("add", "-A")
        self.git("commit", "-qm", "state", "--allow-empty")
        return sha

    def plan(self, *extra: str) -> dict:
        return json.loads(self.ds("qa-plan", "M1", "--json", *extra).stdout)


class TestQaPlan(QaBase):
    def test_selects_the_auditors_from_the_changed_files_and_says_why(self) -> None:
        # M1 is the last gate of R1, which would add the release sweep (test_release_reuse.py): the table alone here
        self.ds("set", "autonomy.incremental.release_on_last_gate", "false")
        self.milestone_work({"src/a.py": "a = 2\n", "package.json": "{}\n", "src/App.tsx": "export const A = 1\n",
                             "db/schema.prisma": "model T { id Int }\n"})
        plan = self.plan()
        by = {r["agent"]: r for r in plan["auditors"]}
        for ag in ("code-reviewer", "security-auditor", "test-auditor", "spec-tracer", "ops-reviewer", "deps-auditor",
                   "data-reviewer", "a11y-auditor", "visual-reviewer", "copy-reviewer"):
            self.assertIn(ag, by)
        self.assertEqual([s["agent"] for s in plan["skipped"]], ["performance-auditor"])
        self.assertIn("src/a.py", by["code-reviewer"]["files_review"])
        self.assertNotIn("src/a.py", by["copy-reviewer"]["files_review"])   # only its dimension's files
        self.assertEqual(by["test-auditor"]["start"], "after_baseline")
        self.assertEqual(by["code-reviewer"]["start"], "now")
        self.assertEqual(len({r["slot"] for r in plan["auditors"]}), len(plan["auditors"]))
        self.assertTrue((self.dev / "qa" / "M1" / "plans" / "audit-code.json").exists())   # for qa-close
        self.assertTrue((self.dev / "qa" / "M1" / "plan-round-1.json").exists())
        only = self.plan("--only", "code,deps")
        self.assertEqual([r["agent"] for r in only["auditors"]], ["code-reviewer", "deps-auditor"])

    def test_audit_brief_is_the_auditor_prompt(self) -> None:
        self.milestone_work({"src/a.py": "a = 2\n"})
        plan = self.plan()
        out = self.ds("audit-brief", "M1", "code").stdout
        slot = next(r["slot"] for r in plan["auditors"] if r["agent"] == "code-reviewer")
        self.assertIn(f"Slot: {slot}", out)
        self.assertIn("Scope: M1", out)
        self.assertIn("Output file: .dev/qa/M1/raw/code-reviewer.json", out)
        self.assertIn("  - src/a.py", out)
        self.assertIn("checklists/code-review.md", out)
        self.assertIn("Audited commit: " + plan["audited_commit"], out)
        self.ds("audit-brief", "M1", "copy-reviewer", expect=1)   # skipped: not in the plan

    def test_round_two_carries_what_has_nothing_new(self) -> None:
        self.milestone_work({"src/a.py": "a = 2\n", "src/App.tsx": "export const A = 1\n"})
        self.plan()
        raw = self.dev / "qa" / "M1" / "raw"
        (raw / "copy-reviewer.json").write_text(json.dumps({"auditor": "copy-reviewer", "verdict": "pass", "findings": []}), encoding="utf-8")
        (self.dev / "qa" / "M1" / "findings-round-1.json").write_text(json.dumps({"findings": [
            {"id": "F-001", "severity": "high", "title": "Bad", "file": "src/a.py", "dimension": "code", "auditor": "code-reviewer"}]}),
            encoding="utf-8")
        (self.root / "src" / "a.py").write_text("a = 3\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "fix")
        plan = self.plan("--round", "2")
        by = {r["agent"]: r for r in plan["auditors"]}
        self.assertEqual(by["copy-reviewer"]["action"], "carry")
        self.assertTrue(json.loads((raw / "copy-reviewer.json").read_text(encoding="utf-8"))["carried"])
        self.assertEqual(by["code-reviewer"]["action"], "spawn")
        out = self.ds("audit-brief", "M1", "code-reviewer").stdout
        self.assertIn("F-001 (high) Bad", out)
        self.ds("audit-brief", "M1", "copy-reviewer", expect=3)   # carried: not spawned


class TestBaselineAndFloor(QaBase):
    def test_baseline_needs_a_recorded_suite_then_runs_the_checks(self) -> None:
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.milestone_work({"src/a.py": "a = 2\n"})
        out = self.ds("qa-baseline", "M1", expect=3).stdout
        self.assertIn("job start M1-suite", out)
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "pytest")
        self.ds("qa-baseline", "M1")
        base = json.loads((self.dev / "qa" / "M1" / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(base["suite"]["status"], "pass")
        self.assertEqual(base["lint"]["status"], "pass")
        self.assertEqual(base["typecheck"]["status"], "n/a")
        # the event reaches telemetry even with an "n/a" check (the board shows it), logged as the token "na"
        evs = [json.loads(x) for x in (self.dev / "telemetry.jsonl").read_text(encoding="utf-8").splitlines()]
        ev = [e for e in evs if e["event"] == "qa_baseline"][-1]
        self.assertEqual((ev["scope"], ev["suite"], ev["lint"], ev["typecheck"]), ("M1", "pass", "pass", "na"))
        out = self.ds("hard-floor", "run", "M1").stdout
        self.assertIn("M1 hard floor: pass", out)
        floor = json.loads((self.dev / "qa" / "M1" / "hard-floor.json").read_text(encoding="utf-8"))
        self.assertEqual(floor["deps"]["status"], "n/a")
        self.assertEqual(floor["secrets"]["status"], "pass")

    def test_a_committed_key_fails_the_floor_with_a_fix_task(self) -> None:
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.milestone_work({"src/a.py": "KEY = 'AKIA" + "ABCDEFGHIJKLMNOP'\n"})
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "pytest")
        self.ds("qa-baseline", "M1")
        out = self.ds("hard-floor", "run", "M1").stdout
        self.assertIn("secrets: fail (critical)", out)
        self.assertIn("src/a.py:1", out)
        self.assertTrue(any(t.get("source") == "hard_floor:secrets" for t in self.state()["tasks"].values()))

    def test_floor_refuses_a_stale_baseline(self) -> None:
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.milestone_work({"src/a.py": "a = 2\n"})
        self.ds("tests", "record", "--kind", "all", "--passed", "1", "--failed", "0", "--command", "pytest")
        self.ds("qa-baseline", "M1")
        self.git("commit", "-qm", "later", "--allow-empty")
        self.assertIn("run `dev_state.py qa-baseline M1` again", self.ds("hard-floor", "run", "M1", expect=1).stderr)


class TestGet(Base):
    def test_prints_one_value_by_path(self) -> None:
        self.assertEqual(self.ds("get", "milestones.M1.title").stdout.strip(), "Core")
        self.assertEqual(json.loads(self.ds("get", "tasks.T-001.deps").stdout), [])
        self.ds("get", "milestones.M9.title", expect=3)
        self.assertEqual(json.loads(self.ds("get", "tasks.*.milestone", "--where", "milestone=M1").stdout),
                         {"T-001": "M1", "T-002": "M1"})
        self.assertEqual(json.loads(self.ds("get", "tasks.*.title", "--where", "milestone=M2").stdout), {})


class TestAdhoc(Base):
    def hook(self, cmd: str, agent: str = "") -> None:
        payload = {"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}, "agent_type": agent,
                   "session_id": "s1", "cwd": str(self.root)}
        subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps(payload), text=True, capture_output=True,
                       env={**self.env, "CLAUDE_PROJECT_DIR": str(self.root)}, check=True)

    def test_records_kinds_never_the_command_and_ranks_them(self) -> None:
        self.hook("git status")                                                         # not improvised: nothing
        self.hook("python3 -I dev_state.py status --json | python3 -c 'import json,sys; print(json.load(sys.stdin)[\"x\"])'")
        self.hook("cat <<'EOF' > /tmp/acme_secret.txt\nhello\nEOF", agent="test-auditor")
        lines = (self.dev / "run" / "adhoc.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertNotIn("acme_secret", "".join(lines))
        out = json.loads(self.ds("adhoc", "--json").stdout)
        self.assertEqual(out["scripts"], 2)
        self.assertEqual(out["kinds"]["kit-json"], 1)
        self.assertIn("dev_state.py get", out["hints"]["kit-json"])
        self.assertEqual(out["agents"], {"main": 1, "test-auditor": 1})


if __name__ == "__main__":
    unittest.main()
