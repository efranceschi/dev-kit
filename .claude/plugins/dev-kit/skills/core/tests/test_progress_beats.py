"""dev-kit 3.39: long work says where it is (progress beats) and whoever waits tells moving from stuck.

Eduardo asked that long subtasks and background jobs send some message, preferably the stage, percent or step, as a
keep-alive for the main process. Jobs read `dev-kit progress:` lines (and pytest's `[ NN%]`) from their log and their
supervisor refreshes the job file; agents beat on every tool call (a TodoWrite gives their step) and report stages
with `progress report`; `progress show` lists everything long with its last sign of life and exits 4 on a stall.
Run: python3 -I -m unittest .claude/plugins/dev-kit/skills/core/tests/test_progress_beats.py -v
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent
SCRIPTS = CORE / "scripts"
STATE = SCRIPTS / "dev_state.py"
sys.path.insert(0, str(SCRIPTS))

import dev_board  # noqa: E402
import dev_fence  # noqa: E402
import dev_state as ds  # noqa: E402


def iso(sec_ago: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=sec_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


class TestParse(unittest.TestCase):
    def test_marker_parts(self) -> None:
        self.assertEqual(ds.parse_progress("40% build step 2/5"), {"pct": 40, "step": [2, 5], "stage": "build"})
        self.assertEqual(ds.parse_progress("tests"), {"stage": "tests"})
        self.assertEqual(ds.parse_progress("3/7"), {"step": [3, 7]})
        self.assertEqual(ds.progress_text({"pct": 40, "step": [2, 5], "stage": "build"}), "40% · step 2/5 · build")

    def test_log_latest_marker_and_pytest_percent(self) -> None:
        log = "dev-kit progress: 10% unit step 1/3\nsomething\ntests/a.py ....   [ 20%]\ntests/b.py ..   [ 55%]\n"
        p = ds.progress_from_log(log)
        self.assertEqual((p["pct"], p["step"], p["stage"]), (55, [1, 3], "unit"))
        self.assertEqual(p["last_line"], "tests/b.py ..   [ 55%]")
        # a later marker wins over an earlier pytest percent; colours and carriage returns are ignored
        p = ds.progress_from_log("x [ 90%]\n\x1b[32mdev-kit progress: e2e step 3/3\x1b[0m\rdone\n")
        self.assertEqual((p.get("pct"), p["stage"], p["last_line"]), (None, "e2e", "done"))
        self.assertEqual(ds.progress_from_log("plain output only\n"), {"last_line": "plain output only"})


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.dev = self.root / ".dev"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("DEV_KIT_")}
        subprocess.run(["git", "-C", str(self.root), "init", "-q", "-b", "main"], check=True)
        self.ds("init", "--language", "en", "--project", "shop")

    def tearDown(self) -> None:
        for p in (self.dev / "run" / "jobs").glob("*.json") if (self.dev / "run" / "jobs").is_dir() else []:
            rec = json.loads(p.read_text(encoding="utf-8"))
            for k in ("pid", "supervisor"):
                if rec.get(k) and rec.get("state") == "running":
                    try:
                        os.killpg(int(rec[k]), signal.SIGKILL)
                    except OSError:
                        pass
        self.tmp.cleanup()

    def ds(self, *args: str, expect: int | None = 0, env: dict | None = None) -> subprocess.CompletedProcess:
        p = subprocess.run([sys.executable, "-I", str(STATE), "--root", str(self.root), *args], capture_output=True, text=True,
                           env={**self.env, **(env or {})}, timeout=120)
        if expect is not None:
            self.assertEqual(p.returncode, expect, p.stdout + p.stderr)
        return p

    def store(self) -> ds.Store:
        st = ds.Store(self.root)
        st.load()
        return st


class TestJobProgress(Base):
    def test_job_reports_its_stage_and_wait_prints_it(self) -> None:
        cmd = (f'echo "dev-kit progress: 50% build step 1/2"; sleep 1; '
               f'{sys.executable} -I {STATE} --root {self.root} progress report --stage "final check" --step 2/2; sleep 7')
        self.ds("job", "start", "suite", "--cmd", cmd)
        deadline = time.time() + 20
        j = {}
        while time.time() < deadline:
            j = json.loads(self.ds("job", "status", "suite", "--json").stdout)
            if (j.get("progress") or {}).get("stage") == "final check":
                break
            time.sleep(0.5)
        self.assertEqual(j["progress"]["stage"], "final check", j)
        self.assertEqual(j["progress"]["step"], [2, 2])
        self.assertIsNotNone(j.get("beat_ts"))
        line = self.ds("job", "wait", "suite", "--max", "0", expect=3).stdout
        self.assertIn("step 2/2 · final check", line)
        shown = self.ds("progress", "show").stdout
        self.assertIn("job suite: moving", shown)
        self.assertIn("final check", shown)
        self.ds("job", "wait", "suite", "--max", "30")

    def test_lost_when_the_keep_alive_stops_where_pids_cannot_be_checked(self) -> None:
        st = self.store()
        rec = {"name": "x", "state": "running", "started_ts": time.time() - 900, "supervisor": os.getpid(),
               "beat_ts": time.time() - ds.JOB_BEAT_LOST_S - 5, "timeout_s": 5400, "stall_s": 1800, "log": ".dev/tmp/jobs/x.log"}
        ds._job_write(st, rec)
        real = ds._proc_start
        try:
            ds._proc_start = lambda pid: None  # macOS: no /proc
            self.assertEqual(ds.job_view(st, rec)["state"], "lost")
            rec["beat_ts"] = time.time()
            self.assertEqual(ds.job_view(st, rec)["state"], "running")
        finally:
            ds._proc_start = real


class TestAgentsAndShow(Base):
    def bind(self, aid: str, agent: str, scope: str, started_ago: float, beat_ago: float | None) -> None:
        run = self.dev / "run"
        run.mkdir(parents=True, exist_ok=True)
        slots = json.loads((run / "agent-slots.json").read_text()) if (run / "agent-slots.json").exists() else {}
        slots[aid] = {"slot": 1, "agent": agent, "scope": scope, "at": iso(started_ago)}
        (run / "agent-slots.json").write_text(json.dumps(slots))
        if beat_ago is not None:
            beats = json.loads((run / "agent-beats.json").read_text()) if (run / "agent-beats.json").exists() else {}
            beats[aid] = {"agent": agent, "scope": scope, "tool": "Bash", "what": "npm test", "last": iso(beat_ago)}
            (run / "agent-beats.json").write_text(json.dumps(beats))

    def test_stalled_agent_exits_4_and_a_report_revives_it(self) -> None:
        self.bind("a1", "implementer", "T-001", 600, 400)
        env = {"DEV_KIT_STALL_S": "60"}
        out = self.ds("progress", "show", "--json", expect=4, env=env).stdout
        row = json.loads(out)["work"][0]
        self.assertEqual((row["kind"], row["name"], row["scope"], row["status"]), ("agent", "implementer", "T-001", "stalled"))
        self.assertEqual(row["last"], "Bash npm test")
        self.ds("progress", "report", "--agent", "implementer", "--scope", "T-001", "--stage", "tests first", "--step", "3/6")
        row = json.loads(self.ds("progress", "show", "--json", env=env).stdout)["work"][0]
        self.assertEqual((row["status"], row["progress"]), ("moving", {"stage": "tests first", "step": [3, 6]}))
        # an agent that ended is not listed
        (self.dev / "run" / "agents.jsonl").write_text(json.dumps({"event": "agent_stop", "agent_id": "a1"}) + "\n")
        self.assertEqual(json.loads(self.ds("progress", "show", "--json", env=env).stdout)["work"], [])

    def test_bare_keep_alive_keeps_the_stage(self) -> None:
        self.ds("progress", "report", "--agent", "implementer", "--scope", "T-002", "--stage", "lint", "--pct", "70")
        self.ds("progress", "report", "--agent", "implementer", "--scope", "T-002")
        rec = ds.progress_read(self.store(), "agent", "implementer", "T-002")
        self.assertEqual((rec["stage"], rec["pct"], rec["reports"]), ("lint", 70, 2))
        self.ds("progress", "report", expect=1)  # no target
        self.ds("progress", "report", "--agent", "implementer", "--step", "9", expect=1)

    def test_scope_filter_keeps_the_milestone_and_its_tasks(self) -> None:
        self.bind("a1", "implementer", "T-001", 30, 10)
        self.bind("a2", "security-auditor", "M9", 30, 10)
        st = self.store()
        self.assertEqual({r["scope"] for r in ds.live_work(st)}, {"T-001", "M9"})
        self.assertEqual({r["scope"] for r in ds.live_work(st, "M9")}, {"M9"})

    def test_fence_beats_every_kit_agent_and_reads_its_todo_list(self) -> None:
        self.bind("a1", "implementer", "T-001", 30, None)
        payload = {"hook_event_name": "PreToolUse", "agent_id": "a1", "agent_type": "dev-kit:implementer", "tool_name": "TodoWrite",
                   "tool_input": {"todos": [{"content": "Write tests", "status": "completed", "activeForm": "Writing tests"},
                                            {"content": "Implement", "status": "in_progress", "activeForm": "Implementing"},
                                            {"content": "Self-check", "status": "pending", "activeForm": "Checking"}]}}
        self.assertIsNone(dev_fence.decide(payload, self.root))
        beat = json.loads((self.dev / "run" / "agent-beats.json").read_text())["a1"]
        self.assertEqual({k: beat["todo"][k] for k in ("done", "total", "stage")}, {"done": 1, "total": 3, "stage": "Implementing"})
        # a later tool call keeps the step
        dev_fence.decide({**payload, "tool_name": "Read", "tool_input": {"file_path": str(self.root / "a.py")}}, self.root)
        beat = json.loads((self.dev / "run" / "agent-beats.json").read_text())["a1"]
        self.assertEqual((beat["tool"], beat["todo"]["done"]), ("Read", 1))
        row = ds.live_work(self.store())[0]
        self.assertEqual(row["progress"], {"step": [1, 3], "stage": "Implementing"})

    def test_board_carries_job_progress_and_work(self) -> None:
        self.bind("a1", "implementer", "T-001", 30, 5)
        st = self.store()
        rec = {"name": "suite", "state": "running", "started_ts": time.time() - 30, "supervisor": os.getpid(),
               "supervisor_start": ds._proc_start(os.getpid()), "beat_ts": time.time(), "timeout_s": 5400, "stall_s": 1800,
               "log": ".dev/tmp/jobs/suite.log", "progress": {"pct": 30, "stage": "unit", "ts": time.time()}}
        ds._job_write(st, rec)
        jobs = dev_board.jobs_data(st)
        self.assertEqual(jobs[0]["progress"], {"pct": 30, "stage": "unit"})
        work = dev_board.work_data(st)
        self.assertEqual([(w["kind"], w["scope"]) for w in work], [("agent", "T-001")])
        (self.dev / "run" / "jobs" / "suite.json").unlink()


if __name__ == "__main__":
    unittest.main()
