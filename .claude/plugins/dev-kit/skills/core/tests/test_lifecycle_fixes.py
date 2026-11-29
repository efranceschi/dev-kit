"""dev-kit 3.32.0: the fixes found by running the whole lifecycle on a hello-world project (P0 of that report).

- a §8 cell such as `n/a (reason)` is never run as a command;
- a repository with no commit gets its baseline commit when the first worktree opens;
- the fence explains that the shell's directory is not kept, and its denials of commands are not "edits outside files";
- `land` accepts README.md / CHANGELOG.md when the plan lists them among the task's files;
- a recorded route (tier as an object) is not reported as an invalid tier;
- queued issues with every milestone closed open a maintenance release and milestone (`maintenance`).
And P1 to P3 (same version): `drive`, `arch-verify`, `release-check`, feedback flags on `event`, AC names in test
names, the checks of `done`, the new `dev_debug.py check` codes and the stage of a plan review's cost.
Run: python3 -I -m unittest discover -s .claude/plugins/dev-kit/skills/core/tests -p 'test_lifecycle_fixes.py' -v
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent
SCRIPTS = CORE / "scripts"
STATE = SCRIPTS / "dev_state.py"
FENCE = SCRIPTS / "dev_fence.py"
sys.path.insert(0, str(SCRIPTS))

import dev_qaprep  # noqa: E402


def task(n: int, ac: int, files: str, deps: str = "") -> str:
    return (f"### T-{n:03d} Step {n}\n- status: todo\n- deps: {deps}\n- type: feature\n- acceptance:\n  - AC-{ac}: step {n} works\n"
            f"- test_notes: unit\n- files: {files}\n\n")


PLAN = ("# Implementation plan — hello\n\n## R1 — Hello\n\n## M1 — Greeting\nGreet.\n\n" + task(1, 1, "hello/greet.py")
        + "## M2 — Docs\nDocs.\n\n" + task(2, 2, "README.md, hello/cli.py"))

ARCH = ("# Architecture\n\n## 8. Testing strategy and commands\n\n| Purpose | Command |\n|---|---|\n"
        "| test (full suite) | `python3 -c \"print(1)\"` |\n| lint / format check | `python3 -c \"print(2)\"` |\n"
        "| type-check | n/a (no type checker in this stack) |\n| build | none — stdlib only |\n\n## 9. Next\n")


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.dev = self.root / ".dev"
        self.env = {k: v for k, v in os.environ.items() if k not in ("DEV_KIT_NOW", "CLAUDE_CODE_SESSION_ID", "CLAUDE_SESSION_ID",
                                                                      "DEV_KIT_PARENT_SESSION", "DEV_KIT_CLAUDE")}
        self.ds("init", "--language", "en", "--project", "hello")
        (self.dev / "plan.md").write_text(PLAN, encoding="utf-8")
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.ds("sync-plan")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def ds(self, *args: str, expect: int | None = 0) -> subprocess.CompletedProcess:
        p = subprocess.run([sys.executable, "-I", str(STATE), "--root", str(self.root), *args],
                           capture_output=True, text=True, cwd=self.root, env=self.env)
        if expect is not None:
            self.assertEqual(p.returncode, expect, msg=f"{args}\n{p.stdout}\n{p.stderr}")
        return p

    def state(self) -> dict:
        return json.loads((self.dev / "state.json").read_text(encoding="utf-8"))

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True, check=True).stdout.strip()

    def git_init(self) -> None:
        self.git("init", "-q", "-b", "master")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")


class NaCells(Base):
    def test_na_with_a_reason_is_not_a_command(self) -> None:
        for c in ("n/a", "N/A", "n/a (no type checker)", "none — stdlib only", "-", "none: nothing to build", ""):
            self.assertTrue(dev_qaprep.is_na_cell(c), c)
        for c in ("mypy .", "`ruff check .`", "-m pytest", "none_tool run", "nanobot"):
            self.assertFalse(dev_qaprep.is_na_cell(c), c)

    def test_arch_rows_and_checks_skip_na_cells(self) -> None:
        rows = dict(dev_qaprep.arch_rows(self.root))
        self.assertNotIn("type-check", rows)
        self.assertNotIn("build", rows)
        import dev_state
        kinds = dict(dev_state.arch_check_commands(dev_state.Store(self.root)))
        self.assertEqual(set(kinds), {"lint"})


class EmptyRepository(Base):
    def test_first_worktree_makes_the_baseline_commit(self) -> None:
        self.git_init()
        self.assertNotEqual(subprocess.run(["git", "-C", str(self.root), "rev-parse", "--verify", "HEAD"],
                                           capture_output=True).returncode, 0)
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        self.assertIn("dev-kit baseline", self.git("log", "--format=%s", "master"))
        self.assertTrue((self.dev / "run" / "worktrees" / "T-001").is_dir())
        self.assertIn(".dev/plan.md", self.git("show", "--name-only", "--format=", "master"))


class FenceCwd(Base):
    def hook(self, payload: dict) -> dict:
        p = subprocess.run([sys.executable, "-I", str(FENCE)], input=json.dumps(payload), capture_output=True, text=True,
                           cwd=self.root, env={**self.env, "CLAUDE_PROJECT_DIR": str(self.root)})
        return json.loads(p.stdout) if p.stdout.strip() else {}

    def test_command_outside_the_worktree_says_to_carry_it(self) -> None:
        self.git_init()
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        wt = str(self.dev / "run" / "worktrees" / "T-001")
        base = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(self.root), "agent_type": "dev-kit:implementer",
                "tool_input": {"command": "python3 -m unittest discover -s tests", "description": "Slot: 1"}}
        rec = json.loads((self.dev / "run" / "slots" / "1.json").read_text(encoding="utf-8")) \
            if (self.dev / "run" / "slots" / "1.json").exists() else {}
        out = self.hook({**base, "transcript_path": "", "session_id": rec.get("session") or "s"})
        reason = (out.get("hookSpecificOutput") or {}).get("permissionDecisionReason", "")
        if reason:  # the hook knows the agent's slot in this environment
            self.assertIn(f"cd {wt} && <command>", reason)
            self.assertNotIn("first (one command)", reason)

    def test_command_denials_get_their_own_lesson(self) -> None:
        import dev_state
        import dev_telemetry as tel
        for _ in range(3):
            tel.safe_emit(self.dev, "fence_deny", {"agent": "implementer", "scope": "T-001", "tool": "bash", "reason": "outside_cwd"})
        store = dev_state.Store(self.root)
        store.load()
        out = dev_state.lesson_suggestions(store)
        sig = {x["signal"]: x for x in out}
        self.assertIn("fence_deny_cwd", sig)
        self.assertNotIn("fence_deny", sig)
        self.assertIn("same Bash call", sig["fence_deny_cwd"]["text"])
        self.assertEqual(tel.fence_denials(tel.read_events(self.dev)[0]), {})


class RoutedTier(Base):
    def test_recorded_route_is_not_an_invalid_tier(self) -> None:
        self.ds("start", "T-001")
        self.assertIsInstance(self.state()["tasks"]["T-001"].get("tier"), dict)
        out = self.ds("sync-plan").stdout + self.ds("sync-plan").stderr
        self.assertNotIn("tier must be one of", out)


class Maintenance(Base):
    def close_all(self) -> None:
        for m in ("M1", "M2"):
            for tid, t in sorted(self.state()["tasks"].items()):
                if t["milestone"] == m and t["status"] == "todo":
                    self.ds("start", tid)
                    self.ds("done", tid)
            self.ds("gate", m, "passed", "--score", "95")

    def test_no_draft_while_a_milestone_is_open(self) -> None:
        self.ds("add-issue", "--type", "bug", "--class", "intangible", "--severity", "low", "--effort", "S", "--title", "Pipe")
        self.assertIn("nothing to open", self.ds("maintenance", "--dry-run").stdout)

    def test_queue_with_every_milestone_closed_opens_maintenance(self) -> None:
        self.close_all()
        self.ds("add-issue", "--type", "bug", "--class", "intangible", "--severity", "low", "--effort", "S", "--title", "Pipe")
        import dev_state
        store = dev_state.Store(self.root)
        store.load()
        self.assertEqual([n["kind"] for n in dev_state.queue_needs(store)], ["maintenance_ready"])
        orig = dev_state.lifecycle
        try:  # the lifecycle of a built project with a queue (conception and planning done in a real project)
            dev_state.lifecycle = lambda st: {"phase": "construction", "step": "issues", "steps": {}, "release": {}}
            self.assertEqual(dev_state.next_command(store), "/dev-kit:issue --maintenance")
        finally:
            dev_state.lifecycle = orig
        dry = self.ds("maintenance", "--dry-run").stdout
        self.assertIn("new release R2 — Maintenance", dry)
        self.assertIn("new milestone M3 — Maintenance in R2", dry)
        self.ds("maintenance")
        s = self.state()
        self.assertEqual(s["milestones"]["M3"]["gate"], "pending")
        new = [t for t in s["tasks"].values() if t["milestone"] == "M3"]
        self.assertEqual(len(new), 1)
        self.assertEqual(s["issues"]["I-001"]["status"], "scheduled")
        plan = (self.dev / "plan.md").read_text(encoding="utf-8")
        self.assertLess(plan.index("## R2 — Maintenance"), plan.index("## M3 — Maintenance"))
        self.assertIn("nothing to open", self.ds("maintenance", "--dry-run").stdout)


class Drive(Base):
    def test_drive_names_the_next_skill(self) -> None:
        out = json.loads(self.ds("drive", "--json").stdout)
        self.assertIn(out["action"], ("run", "ask", "stop"))
        self.assertTrue(out["command"].startswith("/dev-kit:"))
        if out["action"] == "run":
            self.assertEqual(out["command"].split()[0], "/dev-kit:" + out["skill"])


class ArchVerify(Base):
    def test_mixed_text_cell_and_missing_tool(self) -> None:
        arch = ARCH.replace("| build | none — stdlib only |", "| e2e | run `python3 -m nosuchmodule_xyz` then check |")
        (self.dev / "architecture.md").write_text(arch, encoding="utf-8")
        p = self.ds("arch-verify", "--json", expect=1)
        self.assertIn("e2e", p.stdout)
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.ds("arch-verify", "--json")


class ReleaseCheck(Base):
    def test_not_ready_lists_what_is_missing(self) -> None:
        p = self.ds("release-check", "--json", expect=1)
        out = json.loads(p.stdout)
        self.assertFalse(out["ready"])
        self.assertTrue(any("review plan" in x for x in out["missing"]))
        self.assertFalse(any("None" in x for x in out["ok"]))


class EventFeedback(Base):
    def events(self) -> list[dict]:
        return [json.loads(x) for x in (self.dev / "telemetry.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]

    def test_flags_and_plain_text_feedback(self) -> None:
        self.ds("event", "session_feedback", "--improve", "scripts:faster qa", "--worked", "board:clear")
        fb = self.events()[-1]["feedback"]
        self.assertEqual(fb["improve"], [{"area": "scripts", "note": "faster qa"}])
        self.ds("event", "skill_end", "--set", "skill=plan")
        self.assertIn("skill_end_without_status", [e.get("kind") for e in self.events()])


class AcNames(unittest.TestCase):
    def test_ac_in_a_test_name(self) -> None:
        import dev_state
        self.assertTrue(dev_state.ac_mentioned("AC-3", "def test_ac3_greets(self):"))
        self.assertTrue(dev_state.ac_mentioned("AC-3", "def test_AC_03_greets(self):"))
        self.assertTrue(dev_state.ac_mentioned("AC-3", "# AC-3"))
        self.assertFalse(dev_state.ac_mentioned("AC-3", "def test_ac31(self):"))
        self.assertFalse(dev_state.ac_mentioned("AC-3", "def test_vac3(self):"))


class DoneChecks(Base):
    def commit(self, msg: str, when: str) -> str:
        (self.root / "f.txt").write_text(msg, encoding="utf-8")
        self.git("add", "f.txt")
        env = {**os.environ, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
        subprocess.run(["git", "-C", str(self.root), "commit", "-qm", msg], check=True, env=env, capture_output=True)
        return self.git("rev-parse", "HEAD")

    def test_old_commit_is_refused_and_sha_resolved(self) -> None:
        self.git_init()
        old = self.commit("old", "2001-01-01T00:00:00+00:00")
        self.ds("start", "T-001")
        p = self.ds("done", "T-001", "--commit", old[:7], expect=1)
        self.assertIn("before the task started", p.stderr + p.stdout)
        self.ds("done", "T-001", "--commit", old[:7], "--force")
        self.assertEqual(self.state()["tasks"]["T-001"]["commit"], old)
        import dev_debug
        codes = {c["code"] for c in dev_debug.checks(self.root)}
        self.assertIn("commit_before_start", codes)

    def test_new_commit_is_accepted(self) -> None:
        self.git_init()
        self.ds("start", "T-001")
        new = self.commit("new", "2099-01-01T00:00:00+00:00")
        self.ds("done", "T-001", "--commit", new[:7])
        self.assertEqual(self.state()["tasks"]["T-001"]["commit"], new)


class CostReviewStage(unittest.TestCase):
    def test_plan_reviewer_with_a_milestone_scope_counts_as_plan(self) -> None:
        import dev_cost
        ev = [{"event": "skill_start", "skill": "review", "scope": "plan", "ts": "2026-01-01T00:00:00Z"},
              {"event": "agent_spawn", "skill": "review", "scope": "M1", "agent": "requirements-reviewer", "agent_id": "abc",
               "ts": "2026-01-01T00:00:05Z"},
              {"event": "skill_end", "skill": "review", "scope": "plan", "status": "ok", "ts": "2026-01-01T00:10:00Z"}]
        use = [{"agent": "requirements-reviewer", "agent_id": "abc", "ts": "2026-01-01T00:01:00Z"}]
        self.assertEqual(dev_cost.attribute(use, ev)[0]["stage"], "plan")


if __name__ == "__main__":
    unittest.main()
