"""dev-kit 3.40.0+: fixes from a long unattended autopilot run (stale index locks, land dropping .dev/ changes, done
recording another task's commit, challenge ids, the axe result path). Run: python3 -I -m unittest discover -s tests -p test_long_run_fixes.py"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from test_qa_close import TestQaClose
from test_worktree_isolation import Base

ARCH = """# Architecture

## 8. Commands
| Purpose | Command |
|---|---|
| lint | `true` |
"""


class TestIntegrationWithoutLoss(Base):
    def setUp(self) -> None:
        super().setUp()
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        (self.dev / "decisions.md").write_text("# Decisions\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "arch")

    def delegate(self) -> Path:
        self.ds("start", "T-001")
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        wt = Path(self.slot(1)["worktree"])
        (wt / "src" / "a.py").write_text("a = 2  # AC-1\n", encoding="utf-8")
        return wt

    def gitdir(self, wt: Path) -> Path:
        return Path(self.git("rev-parse", "--absolute-git-dir", cwd=wt))

    def test_a_failing_git_add_stops_apply_instead_of_nothing_to_apply(self) -> None:
        wt = self.delegate()
        (self.gitdir(wt) / "index.lock").write_text("busy", encoding="utf-8")      # a live holder: not stale
        p = self.ds("slot", "apply", "1", expect=1, env={"DEV_KIT_GIT_RUNNING": "0"})
        self.assertIn("git add failed", p.stderr)
        self.assertNotIn("nothing to apply", p.stdout)

    def test_a_stale_lock_is_reported_and_removed_by_git_unlock(self) -> None:
        wt = self.delegate()
        lock = self.dev.parent / ".git" / "index.lock"
        lock.write_bytes(b"")
        old = time.time() - 60
        os.utime(lock, (old, old))
        env = {"DEV_KIT_GIT_RUNNING": "0"}
        self.assertIn("stale git lock", self.ds("slot", "apply", "1", expect=1, env=env).stderr)
        self.assertTrue(lock.exists())
        busy = self.ds("git-unlock", env={"DEV_KIT_GIT_RUNNING": "1"}).stdout       # a git runs: never touched
        self.assertIn("kept", busy)
        self.assertTrue(lock.exists())
        self.assertIn("removed (stale)", self.ds("git-unlock", env=env).stdout)
        self.assertFalse(lock.exists())
        self.assertIn("applied", self.ds("slot", "apply", "1", env=env).stdout)
        self.assertTrue(wt.exists())

    def test_land_carries_the_task_evidence_and_holds_other_dev_changes(self) -> None:
        wt = self.delegate()
        (wt / ".dev" / "qa" / "T-001").mkdir(parents=True)
        (wt / ".dev" / "qa" / "T-001" / "compare.md").write_text("before/after\n", encoding="utf-8")
        (wt / ".dev" / "decisions.md").write_text("# Decisions\n\n## ADR-001 Use X\n", encoding="utf-8")
        (wt / ".dev" / "log.md").write_text("stale copy\n", encoding="utf-8")                # the kit's own: never applied
        out = self.ds("land", "T-001", "--summary", "step one", expect=10).stdout
        self.assertIn(".dev/decisions.md", out)
        self.assertNotIn("log.md", out)
        self.assertEqual((self.dev / "qa" / "T-001" / "compare.md").read_text(encoding="utf-8"), "before/after\n")
        self.assertNotIn("ADR-001", (self.dev / "decisions.md").read_text(encoding="utf-8"))
        self.assertEqual(self.state()["tasks"]["T-001"]["status"], "in_progress")
        p = self.ds("slot", "close", "1", "--remove", expect=1)                                # never removed while pending
        self.assertIn("not applied", p.stderr)
        self.assertTrue(wt.exists())
        out = self.ds("land", "T-001", "--summary", "step one", "--dev", "apply").stdout
        self.assertIn("T-001: done", out)
        self.assertIn("ADR-001", (self.dev / "decisions.md").read_text(encoding="utf-8"))
        self.assertFalse(wt.exists())
        shown = self.git("show", "--name-only", "--format=", "HEAD")
        self.assertIn(".dev/qa/T-001/compare.md", shown)
        self.assertIn(".dev/decisions.md", shown)

    def test_land_can_discard_the_other_dev_changes(self) -> None:
        wt = self.delegate()
        (wt / ".dev" / "decisions.md").write_text("# Decisions\n\nscratch\n", encoding="utf-8")
        self.ds("land", "T-001", expect=10)
        self.assertIn("T-001: done", self.ds("land", "T-001", "--dev", "discard").stdout)
        self.assertNotIn("scratch", (self.dev / "decisions.md").read_text(encoding="utf-8"))

    def test_done_refuses_another_tasks_commit(self) -> None:
        self.ds("start", "T-001")
        (self.root / "other.py").write_text("x = 1\n", encoding="utf-8")
        self.git("add", "other.py")
        self.git("commit", "-qm", "[T-002] feat: other work")
        p = self.ds("done", "T-001", "--commit", self.git("rev-parse", "--short", "HEAD"), expect=1)
        self.assertIn("names T-002, not T-001", p.stderr)
        (self.root / "src" / "a.py").write_text("a = 3\n", encoding="utf-8")
        self.git("add", "src/a.py")
        self.git("commit", "-qm", "[T-001] feat: step one")
        self.ds("done", "T-001", "--commit", self.git("rev-parse", "HEAD"))


class TestChallengeIds(TestQaClose):
    def test_a_bare_auditor_id_goes_to_that_auditors_finding(self) -> None:
        self.round_one()
        self.put("test-auditor", {"auditor": "test-auditor", "verdict": "fail", "findings": [
            {"id": "F-001", "severity": "high", "title": "No test for logout", "file": "src/auth/session.ts", "line": 2}]})
        ch = self.qa / "challenges" / "test-auditor-F-001.json"
        ch.parent.mkdir(parents=True)
        ch.write_text(json.dumps({"finding": "F-001", "verdict": "agree", "challenger": "code-reviewer", "model": "sonnet",
                                  "evidence": "src/auth/session.ts:2 has no test"}), encoding="utf-8")
        self.run_state("challenge", "record", "M1", "--from", str(ch))
        rec = json.loads((self.qa / "challenges.json").read_text(encoding="utf-8"))
        self.assertIn("test-auditor:F-001", rec)
        self.assertEqual(rec["test-auditor:F-001"]["title"], "No test for logout")

    def test_a_title_that_does_not_match_is_refused(self) -> None:
        self.round_one()
        ch = self.qa / "challenges" / "x.json"
        ch.parent.mkdir(parents=True)
        ch.write_text(json.dumps({"finding": "code-reviewer:F-001", "title": "Something else", "verdict": "agree",
                                  "challenger": "test-auditor", "model": "sonnet", "evidence": "validate('') returns true"}),
                      encoding="utf-8")
        p = self.run_state("challenge", "record", "M1", "--from", str(ch), expect=1)
        self.assertIn("Empty password accepted", p.stderr)


# ------------------------------------------------------------------ 3.41.0: long exit checks
import subprocess  # noqa: E402
import sys  # noqa: E402

from test_qa_plan import QaBase  # noqa: E402

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import dev_qaprep  # noqa: E402
import dev_state  # noqa: E402

ARCH_SMOKE = """# Architecture

## 8. Commands
| Purpose | Command |
|---|---|
| test | `sh -c 'exit 0'` |
| lint | `true` |
| smoke | `sh -c 'test "$DEV_KIT_SMOKE_PHASE" = post_deploy'` |
"""


class TestRunSoft(Base):
    def test_a_timed_out_command_gets_sigterm_so_its_trap_removes_the_lock(self) -> None:
        lock = self.root / "integ.lock"
        cmd = f"mkdir {lock}; trap 'rmdir {lock}; exit 143' TERM; while :; do sleep 0.2; done"
        dev_qaprep.GRACE_S = 5
        res = dev_qaprep.run(cmd, self.root, 1.5, log=self.root / "out.log")
        self.assertEqual(res["status"], "timeout")
        self.assertIn("SIGTERM", res["tail"])
        self.assertFalse(lock.exists())                         # the trap ran
        self.assertTrue((self.root / "out.log").exists())

    def test_the_whole_output_is_kept_and_the_tail_is_longer(self) -> None:
        res = dev_qaprep.run("for i in $(seq 1 200); do echo line$i; done; exit 3", self.root, 30, log=self.root / "x.log")
        self.assertEqual((res["status"], res["exit"]), ("fail", 3))
        self.assertIn("line200", res["tail"])
        self.assertIn("line150", res["tail"])
        self.assertIn("line1\n", (self.root / "x.log").read_text(encoding="utf-8"))

    def test_exit_check_options_parse(self) -> None:
        ec = dev_state.parse_exit_check("cmd: make integ [timeout: 4h] [paths: src/billing/, tests/integ]; e2e: a.spec; "
                                        "cmd: [ -f x ] && echo ok; timeout: 90m")
        self.assertEqual(ec["cmd"], ["make integ", "[ -f x ] && echo ok"])
        self.assertEqual(ec["opts"]["cmd:0"], {"timeout": "4h", "paths": ["src/billing/", "tests/integ"]})
        self.assertEqual(ec["timeout"], "90m")
        self.assertEqual(dev_state.duration_s("4h"), 14400)
        with self.assertRaises(ValueError):
            dev_state.parse_exit_check("cmd: x [timeout: soon]")


class TestLongBaseline(QaBase):
    def setUp(self) -> None:
        super().setUp()
        plan = (self.dev / "plan.md").read_text(encoding="utf-8").replace(
            "## M1 — Core\nCore.\n", "## M1 — Core\nCore.\n- exit_check: cmd: sh -c 'sleep 20' [timeout: 1s]; cmd: echo integ-ok; acs: AC-1\n")
        (self.dev / "plan.md").write_text(plan, encoding="utf-8")
        self.ds("sync-plan")
        (self.dev / "architecture.md").write_text(ARCH_SMOKE, encoding="utf-8")

    def test_per_command_limits_progress_lines_and_full_logs(self) -> None:
        self.milestone_work({"src/a.py": "a = 2\n"})
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "pytest")
        out = self.ds("qa-baseline", "M1").stdout
        self.assertIn("dev-kit progress: baseline step 1/4 lint started", out)
        self.assertIn("exit_check cmd 1 ended: timeout", out)
        self.assertIn("step 3/4 exit_check cmd 2 ended: pass", out)
        base = json.loads((self.dev / "qa" / "M1" / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual([r["status"] for r in base["exit_check"]["cmd"]], ["timeout", "pass"])
        self.assertLess(base["exit_check"]["cmd"][0]["duration_s"], 15)
        log = self.root / base["exit_check"]["cmd"][1]["log"]
        self.assertEqual(log.relative_to(self.root).as_posix(), ".dev/qa/M1/baseline/3.log")
        self.assertIn("integ-ok", log.read_text(encoding="utf-8"))
        # before the milestone's deploy the smoke failure is a medium note, not a high that holds the env auditors
        self.assertEqual(base["data_smoke"]["phase"], "pre_deploy")
        self.assertNotIn("environment_auditors", base)
        raw = json.loads((self.dev / "qa" / "M1" / "raw" / "data-smoke.json").read_text(encoding="utf-8"))
        self.assertEqual((raw["findings"][0]["id"], raw["findings"][0]["severity"]), ("F-900", "medium"))
        self.ds("deploy", "staging", "--sha", self.git("rev-parse", "HEAD"), "--milestone", "M1", "--status", "ok")
        self.git("add", "-A")
        self.git("commit", "-qm", "deploy record", "--allow-empty")
        self.ds("qa-baseline", "M1")
        base = json.loads((self.dev / "qa" / "M1" / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual((base["data_smoke"]["phase"], base["data_smoke"]["status"]), ("post_deploy", "pass"))

    def test_watchdog_takes_day_long_limits(self) -> None:
        self.ds("set", "autonomy.quality.watchdog", '{"job_timeout_min": 600, "check_timeout_min": 300}')
        self.ds("set", "autonomy.quality.watchdog", '{"job_timeout_min": 2000}', expect=1)


class TestPendingExitCheck(TestQaClose):
    def test_a_pending_exit_check_asks_to_resume_spec_tracer(self) -> None:
        self.round_one()
        self.put("spec-tracer", {"auditor": "spec-tracer", "verdict": "pass", "findings": [], "exit_check": {
            "result": "pending", "checks": [{"check": "cmd: make integ", "result": "pending", "detail": "baseline on an older commit"}]}})
        out = self.close("--no-challenges", expect=5)
        self.assertEqual(out["resume"]["auditor"], "spec-tracer")
        self.assertNotIn("fix_tasks", out)


class TestFlakyAndLocks(Base):
    def test_flaky_tests_record_green_and_open_one_issue_each(self) -> None:
        out = self.ds("tests", "record", "--kind", "all", "--passed", "10", "--failed", "0", "--command", "pytest",
                      "--flaky", "tests/test_a.py::test_wait").stdout
        self.assertIn("flaky tests/test_a.py::test_wait: I-", out)
        again = self.ds("tests", "record", "--kind", "all", "--passed", "10", "--failed", "0", "--command", "pytest",
                        "--flaky", "tests/test_a.py::test_wait").stdout
        self.assertIn("already I-", again)
        iss = [v for v in self.state()["issues"].values() if v["title"].startswith("Flaky test")]
        self.assertEqual(len(iss), 1)
        self.assertEqual(iss[0]["origin"], "verify")
        self.ds("tests", "record", "--kind", "all", "--passed", "8", "--failed", "2", "--flaky", "x", expect=1)

    def test_lock_records_its_holder_and_heals_a_dead_one(self) -> None:
        dead = subprocess.Popen(["sh", "-c", "exit 0"])
        dead.wait()
        self.ds("lock", "acquire", "warehouse", "--pid", str(dead.pid))
        self.assertIn("its process is gone", self.ds("lock", "status").stdout)
        self.assertIn("previous holder gone", self.ds("lock", "acquire", "warehouse", "--pid", str(os.getpid())).stdout)
        held = self.ds("lock", "acquire", "warehouse", "--pid", "1", expect=3).stdout   # a live holder keeps it
        self.assertIn(f"held by pid-{os.getpid()}", held)
        self.ds("lock", "release", "warehouse", "--holder", f"pid-{os.getpid()}")
        p = self.ds("lock", "run", "warehouse", "--cmd", "test -f .dev/run/locks/warehouse.json && exit 7", expect=7)
        self.assertEqual(p.returncode, 7)
        self.assertIn("no locks held", self.ds("lock", "status").stdout)

    def test_a_lost_job_is_not_a_failure_and_says_how_to_rerun(self) -> None:
        jobs = self.dev / "run" / "jobs"
        jobs.mkdir(parents=True, exist_ok=True)
        (self.dev / "tmp" / "jobs").mkdir(parents=True, exist_ok=True)
        (self.dev / "tmp" / "jobs" / "integ.log").write_text("half\n", encoding="utf-8")
        (jobs / "integ.json").write_text(json.dumps({"name": "integ", "command": "make integ", "state": "running",
                                                     "supervisor": 999999, "pid": 999998, "started_ts": time.time() - 100,
                                                     "started_at": "x", "timeout_s": 14400, "log": ".dev/tmp/jobs/integ.log"}),
                                         encoding="utf-8")
        out = self.ds("job", "wait", "integ", "--max", "0", expect=4).stdout
        self.assertIn("lost, not failed", out)
        self.assertIn("job start integ --cmd 'make integ' --timeout-min 240", out)


# ------------------------------------------------------------------ 3.41.0: fences, worktree environment, entry point
class TestFenceAndWorktree(Base):
    def test_widen_grows_the_fence_in_place(self) -> None:
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.ds("start", "T-001")
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        wt = Path(self.slot(1)["worktree"])
        (wt / "src" / "a.py").write_text("a = 2\n", encoding="utf-8")
        (wt / "src" / "routes.py").write_text("ROUTES = ['a']\n", encoding="utf-8")
        out = self.ds("slot", "check", "1", expect=1).stdout
        self.assertIn("slot widen 1 --files src/routes.py", out)
        self.ds("slot", "widen", "1", "--files", "src/routes.py", "--reason", "lazy route")
        self.assertIn("all inside the fence", self.ds("slot", "check", "1").stdout)
        self.assertTrue(wt.exists())
        self.assertEqual(self.slot(1)["widened"][0]["files"], ["src/routes.py"])

    def test_land_widens_with_the_operators_yes(self) -> None:
        (self.dev / "architecture.md").write_text(ARCH, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "arch")
        self.ds("start", "T-001")
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        wt = Path(self.slot(1)["worktree"])
        (wt / "src" / "a.py").write_text("a = 2  # T-001\n", encoding="utf-8")
        (wt / "src" / "routes.py").write_text("ROUTES = ['a']\n", encoding="utf-8")
        self.assertIn("--widen", self.ds("land", "T-001", expect=1).stdout)
        out = self.ds("land", "T-001", "--widen").stdout
        self.assertIn("fence widened by src/routes.py", out)
        self.assertIn("T-001: done", out)
        self.assertTrue((self.root / "src" / "routes.py").exists())

    def test_fence_extra_is_in_every_slot(self) -> None:
        self.ds("set", "autonomy.git", '{"base_branch": null, "fence_extra": ["src/registry.py"], "worktree_links": []}')
        self.ds("start", "T-001")
        self.ds("slot", "open", "1", "--task", "T-001")
        self.assertIn("src/registry.py", self.slot(1)["allow"])
        self.ds("set", "autonomy.git", '{"fence_extra": ["/etc/passwd"]}', expect=1)

    def test_subproject_deps_and_env_files_are_linked_and_ignored(self) -> None:
        (self.root / "app" / "node_modules" / ".tmp").mkdir(parents=True)
        (self.root / "app" / ".env").write_text("DATABRICKS_WAREHOUSE_ID=x\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("node_modules/\n.env\n", encoding="utf-8")   # the slash rule misses a symlink
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore")
        self.ds("start", "T-001")
        out = self.ds("slot", "open", "1", "--task", "T-001", "--worktree").stdout
        wt = Path(self.slot(1)["worktree"])
        self.assertIn("app/node_modules linked", out)
        self.assertIn("app/.env linked", out)
        self.assertTrue((wt / "app" / "node_modules").is_symlink())
        self.assertEqual(self.git("status", "--porcelain", cwd=wt), "")                   # nothing to commit
        self.assertIn("Worktree environment: app/node_modules linked", self.ds("brief", "T-001").stdout)
        build_info = self.root / "app" / "node_modules" / ".tmp" / "tsconfig.app.tsbuildinfo"
        build_info.write_text("{}", encoding="utf-8")                                     # tsc -b through the link
        self.ds("slot", "close", "1", "--remove")
        self.assertFalse(build_info.exists())
        self.assertTrue((self.root / "app" / "node_modules").is_dir())

    def test_the_entry_point_follows_the_kit(self) -> None:
        shim = self.dev / "bin" / "dev"
        self.assertTrue(os.access(shim, os.X_OK))
        self.assertEqual(self.git("check-ignore", ".dev/bin/dev"), ".dev/bin/dev")
        p = subprocess.run([str(shim), "state", "status", "--short"], capture_output=True, text=True, cwd=self.root)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("[dev-kit]", p.stdout)
        text = shim.read_text(encoding="utf-8").replace(str(SCRIPTS), "/gone/3.36.0/skills/core/scripts")
        shim.write_text(text, encoding="utf-8")
        p = subprocess.run([str(shim)], capture_output=True, text=True, cwd=self.root, env={**os.environ, "HOME": str(self.root)})
        self.assertEqual(p.stdout.strip(), "/gone/3.36.0/skills/core/scripts")              # nothing newer installed
        self.ds("status", "--short")
        self.assertIn(str(SCRIPTS), shim.read_text(encoding="utf-8"))                     # the next run rewrites it

    def test_kill_0_is_safe(self) -> None:
        import dev_perms
        self.assertTrue(dev_perms.is_safe("kill -0 1234"))
        self.assertFalse(dev_perms.is_safe("kill -9 1234"))


# ------------------------------------------------------------------ 3.41.0: incremental exit checks
class TestIncrementalExitCheck(QaBase):
    def setUp(self) -> None:
        super().setUp()
        plan = (self.dev / "plan.md").read_text(encoding="utf-8").replace(
            "## M1 — Core\nCore.\n", "## M1 — Core\nCore.\n- exit_check: cmd: sh -c 'echo run >> integ-count' [paths: src/a.py]; "
                                     "cmd: echo always; acs: AC-1\n")
        (self.dev / "plan.md").write_text(plan, encoding="utf-8")
        self.ds("sync-plan")
        (self.dev / "architecture.md").write_text(ARCH.replace("| lint | `true` |", "| lint | `true` |"), encoding="utf-8")
        (self.root / ".gitignore").write_text("integ-count\n", encoding="utf-8")

    def runs(self) -> int:
        p = self.root / "integ-count"
        return len(p.read_text(encoding="utf-8").splitlines()) if p.exists() else 0

    def baseline(self, *extra: str) -> dict:
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "0", "--command", "pytest")
        self.ds("qa-baseline", "M1", *extra)
        return json.loads((self.dev / "qa" / "M1" / "baseline.json").read_text(encoding="utf-8"))

    def test_a_green_command_is_reused_while_its_paths_are_unchanged(self) -> None:
        self.milestone_work({"src/a.py": "a = 2\n", "src/ui.tsx": "x\n"})
        self.baseline()
        self.assertEqual(self.runs(), 1)
        (self.root / "src" / "ui.tsx").write_text("y\n", encoding="utf-8")                # a UI-only fix round
        self.git("add", "-A")
        self.git("commit", "-qm", "ui fix")
        base = self.baseline()
        self.assertEqual(self.runs(), 1)
        self.assertTrue(base["exit_check"]["cmd"][0]["reused"])
        self.assertNotIn("reused", base["exit_check"]["cmd"][1])                          # no paths: always runs
        self.baseline("--full")
        self.assertEqual(self.runs(), 2)
        (self.root / "src" / "a.py").write_text("a = 3\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "integration code")
        self.baseline()
        self.assertEqual(self.runs(), 3)


# ------------------------------------------------------------------ 3.41.0: issues and document reviews
class TestIssuesAndReviews(Base):
    def issue(self, *args: str) -> str:
        return self.ds("add-issue", *args).stdout.strip().splitlines()[0]

    def test_a_reminder_is_never_pulled_and_shows_when_due(self) -> None:
        iid = self.issue("--type", "reminder", "--class", "intangible", "--title", "Renew the cert", "--remind-on", "2026-01-01")
        self.ds("add-issue", "--type", "reminder", "--class", "intangible", "--title", "x", expect=1)   # needs a date
        out = self.ds("pull-issues", "M1").stdout
        self.assertNotIn(iid, out)
        self.assertEqual(self.state()["issues"][iid]["status"], "open")
        self.assertIn(f"reminder {iid} is due", self.ds("status").stdout)
        self.ds("issue", iid, "--schedule", "M1", expect=1)

    def test_natural_origins_are_taken(self) -> None:
        a = self.issue("--type", "bug", "--class", "standard", "--severity", "medium", "--title", "A", "--origin", "Manual")
        b = self.issue("--type", "bug", "--class", "standard", "--severity", "medium", "--title", "B", "--origin", "sales call")
        st = self.state()["issues"]
        self.assertEqual(st[a]["origin"], "user")
        self.assertEqual((st[b]["origin"], st[b]["origin_text"]), ("user", "sales call"))

    def test_schedule_from_the_cli_and_park_a_scheduled_issue(self) -> None:
        iid = self.issue("--type", "bug", "--class", "standard", "--severity", "medium", "--title", "Wrong total")
        out = self.ds("issue", iid, "--schedule", "M1", "--force-buffer").stdout
        self.assertIn("scheduled", out)
        st = self.state()
        tid = st["issues"][iid]["tasks"][0]
        self.assertEqual((st["issues"][iid]["scheduled_in"], st["tasks"][tid]["milestone"]), ("M1", "M1"))
        self.ds("issue", iid, "--status", "parked")
        st = self.state()
        self.assertEqual(st["issues"][iid]["status"], "parked")
        self.assertEqual(st["tasks"][tid]["status"], "dropped")
        self.assertNotIn(iid, self.ds("pull-issues", "M1").stdout)

    def test_review_rounds_follow_the_folders_and_record_sections_and_the_sha(self) -> None:
        (self.dev / "prd.md").write_text("# PRD\n\n## Goals\nShip.\n\n## Users\nShoppers.\n", encoding="utf-8")
        raw = self.dev / "reviews" / "prd" / "raw" / "round-3"
        raw.mkdir(parents=True)
        self.ds("review", "prd", "fail", "--score", "60", "--count-run")
        r = self.state()["reviews"]["prd"]
        self.assertEqual(r["rounds"], 3)
        self.assertEqual(r["reviewed_sha"], self.git("rev-parse", "HEAD"))
        import hashlib
        self.assertEqual(r["files_sha256"][".dev/prd.md"], hashlib.sha256((self.dev / "prd.md").read_bytes()).hexdigest())
        plan = json.loads(self.ds("ledger", "sections", "--target", "prd", "--json").stdout)
        self.assertEqual([x["why"] for x in plan["review"]], ["spot check"])               # recorded by review --count-run
        self.assertNotIn("no_records", plan)
