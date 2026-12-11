#!/usr/bin/env python3
"""dev_state.py - single source of truth for dev-kit project state (.dev/state.json).

Standard library only. Run with: python3 -I dev_state.py <subcommand> [...]

Subcommands
  init          create .dev/ and state.json (idempotent; updates given fields)
  sync-plan     read .dev/plan.md and add/update milestones and tasks (never touches status); first makes its ids
                canonical and unique (a numbering restarted per release is renumbered), conventions §3
  ids ACTION    check [--json]: ids that break §3 (what sync-plan would renumber) | fix: sync-plan | next KIND [--count N]:
                the next free milestone, release, task or issue ids, without taking them
  strings       user-facing strings added since a commit (--since SHA [--worktree]), for the copy review
  contrast      WCAG contrast of the colour token pairs in ui-spec.md (--pairs fg/bg,… or automatic)
  lock          acquire | release | status | run NAME: one holder at a time for an exclusive resource (--holder --ttl
                --wait; --pid P: the holder's process, a dead one's lock is taken over; run --cmd: hold it for one command)
  brief T       base prompt of an implementer for task T (languages, commands, verification rule, history, tier, route,
                the finding a fix task closes, and the conventions sections an implementer needs: §3, §6)
  conventions N [N ...]  print only these sections of shared/conventions.md (an agent reads what it needs, not 105 KB)
  tier T        risk tier of a task (rule from objective signals and the plan's risk fields) and its model/effort
                route (dev_router.py); --json
  set-risk T    set the risk fields of a task in plan.md and state (--risk --complexity --uncertainty --opportunity
                --risk-reasons --tier --tier-reason); plan --annotate-risk uses it on tasks already planned
  risk-profile M  risk profile of a milestone for the QA gate: max tier, high-risk tasks, seams, auditor models (--json)
  risk-report M   predicted tier against what happened (findings, rounds, time, tokens) per task and per tier;
                writes .dev/qa/M/risk-report.md (--all: every milestone; --json)
  next          print the next task to work on (fix tasks first, deps satisfied, gate respected); --batch N: tasks
                that can run in parallel (no common files, one serialising file at most)
  start T       mark task in_progress (--resume: take over an earlier attempt's worktree or dev-kit/T-nnn, §17)
  done T        mark task done (optionally --commit SHA)
  block T       mark task blocked (--reason; --blocked-by I-nnn pauses it until the replan of that scope change)
  forecast [--json]   probable (P50) and late (P85) finish and cost to finish per open milestone and release,
                from the last 3 measured milestones (after 2), conventions §13
  pipeline ACTION   status [--json] | worktree BRANCH | integrate BRANCH: work ahead of a release waiting for
                approval or a milestone in QA, on dev-kit/R<n> or dev-kit/M<n> (autonomy.pipeline), conventions §19
  round run SKILL M   one QA round or a milestone's implementation in a headless child session (claude -p),
                prints a JSON summary [--permission-mode MODE --timeout MIN], conventions §17
  fact ACTION   add --text --evidence --origin [--files --acs --sha] | stale K-nnn --by --evidence | list [--files
                --acs --all --json]: verified facts in .dev/facts.md (secrets and personal data refused), conventions §2
  lesson ACTION add AGENT "<text>" | rm AGENT N | show AGENT | list | suggest | dismiss AGENT SIGNAL: lessons of
                method per role in .dev/lessons/ (at most 8 each), conventions §13
  challenger M F   who challenges a critical/high finding: another role, or another model family (--json)
  challenge record M --from FILE  a challenger's verdict (agree | dispute | refine, with evidence), conventions §7
  slot ACTION N open --task T-nnn [--allow PATH] [--worktree] | close [--remove] | show | check [--since SHA] |
                apply [--dev apply|discard] | widen --files P,...: the file fence of an agent slot (dev_fence.py enforces it as a hook; check fails an integration
                that touched a file outside); --worktree creates the task's worktree from the work branch, apply brings
                its changes into the main checkout, conventions §17
  reconcile [--milestone M] [--since ISO] [--adopt T-nnn] [--json]   after a round or a session that stopped: close
                the slots left open, block the tasks left in_progress (Previous attempt in the ledger), remove clean
                worktrees; with --since, a todo task committed since then is done and one left changed is moved to its
                worktree and blocked; --adopt moves a task's changes from the main checkout into its worktree, §17
  affected      pending tasks whose acceptance cites changed ACs (--acs AC-4,AC-7 [--json]), conventions §15
  unblock T     blocked -> todo
  drop T        drop a task removed by a replan (--reason); it no longer counts for milestones or release
  task-decide T unblock|skip|drop|run [--note]: Needs-you decision on a blocked task or a hotfix
  flag list|set release_R<n> on|off [--rollback]: release flags (autonomy.release_flags, §21)
  prod-check    run the production health check once (--due: only when its interval passed); a failure opens an
                expedite issue (one per check) and a Needs-you item
  qa-decide M continue|accept|replan [--rounds N] [--note]: QA rounds used up
  add-task      create a task in state and plan.md
  land T        integrate a delegated task with no model: slot apply, shared-file check, lint, type-check, affected
                tests (--test), facts of the report, commit in autonomy.commit_style, done, worktree removed
  selfcheck T   the task's ACs that no test names (implementer step 4b), from its worktree or the checkout
  qa-plan M     plan a QA round with no model: auditors that run and why (and the skipped ones), model/effort,
                spawn/keep/carry, files to review (ledger plans saved for qa-close), slots; writes plan-round-<n>.json
  audit-brief M AGENT  the prompt of one auditor of the planned round (files, baseline, facts, previous findings)
  qa-baseline M the round's shared baseline: suite (recorded run), lint, type-check, exit_check runs (a command whose
                [paths: …] did not change since its green run is reused; --full runs all), data smoke
  adhoc         the improvised scripts the hook recorded (kinds and tool names only), ranked, with their replacement
  get PATH…     one value of `status --json` by dotted path (milestones.M2.exit_check), never a piped script
  qa-challenges M --auditor A  the challenges a delivered auditor owes (start them before the round closes)
  qa-close M --round N  close a QA round with no model: check, score, consolidate, cleanup, facts, ledger, legacy
                issues, challenges owed, fix tasks (and the mediums a minimum needs), report tables (qa §3-§4)
  fix-tasks     one fix task per blocking finding of a findings file (--from --milestone; idempotent)
  add-question  append a non-blocking question to open-questions.md (--options a|b --recommended a: the board
                shows them with the question)
  answer-question Q  move an open question to Resolved with its answer (--answer --ref)
  move-task T M move a task not started to another open milestone (--before T2), in plan.md and state
  new-milestone M TITLE  add the next milestone (M<last+1>) to plan.md and state; milestones are never inserted
  reorder M T…  new order of tasks not started inside a milestone (the order `next` follows)
  arch-verify   check architecture.md §8 before relying on it: one command per cell (or n/a), its program and python
                module installed, the scripts it runs existing or planned; runs nothing (--json)
  drive         the autopilot loop's next move (--json): run a skill with its arguments, ask the user, or stop, and why
  release-check the release checklist steps that need no model (gates, reviews, usability and docs, clean tree, a green
                full run on this commit, fragments merged): exit 0 ready for the audit, 1 missing (--json)
  maintenance   queued issues and every milestone closed: add release R<n> "Maintenance" with one milestone holding
                them (--dry-run shows it; only with the user's yes)
  plan-apply    apply plan edits given as JSON (--ops or --ops-file): all its changes or none
                (--dry-run shows them)
  gate M        set milestone gate: passed | pending | skipped (passed needs --score >= cut-off, the hard floor,
                a green CI when required and, with an exit_check, `exit: pass` in scores.json; conventions §7)
  hard-floor M  record the round's deterministic checks (--from JSON): each failure becomes a hard_floor:<check> fix task;
                `hard-floor run M` runs them itself (baseline, dependency auditor, secret scan) and records them
  ci ACTION M   check | record (--sha --status success|failure|pending|none [--url]) | status: CI as the gate's verdict
  debt ACTION   status [--json] | decide promote|accept|cooldown: deferred debt above the cap
  artifact mark NAME  record that an artifact (brief|prd|architecture|ux|ui|plan|all) is up to date with its upstream
  stale         artifacts whose upstream changed since they were marked, and passed reviews now out of date
  ledger        work ledger (conventions §18): plan | record (files of an audit dimension), sections |
                record-sections (document review), put | check | get KEY, drop --prefix; reuse only unchanged ok work
  tests         record | lookup: test results per commit (.dev/run/test-runs.jsonl) so a green suite is not re-run
                on unchanged code (--kind unit|integration|e2e|all, --paths); lookup exits 3 when nothing is reusable
  xref          cross-document checks: ACs without tasks, unknown ACs, unspecified screens, unknown ADRs and deps
  review NAME   record a review (prd|design|plan|docs...): pass | fail | pending (pass needs --score >= cut-off);
                a passed prd or plan review opens its checkpoint
  checkpoint ACTION TARGET  status | confirm | adjust --feedback | summary --text, for prd or plan, conventions §19
  event TYPE    append an allowlisted event to .dev/telemetry.jsonl (--set k=v, --json)
  feedback      brief feedback about the dev-kit (--worked/--failed/--improve area:note)
  telemetry     summary | report | export [--all | --since D] [--json] [--out FILE] [--events]: session log, per-stage grades, export
  job ACTION    start NAME --cmd "<command>" [--timeout-min N] | wait NAME [--max S] | status | log | stop | ack: a
                long command under a supervisor that records its exit code and stops it at its limit (never ps|grep), §17
  git-unlock    remove the main checkout's and the task worktrees' stale index.lock (empty, no git running)
  progress ACTION report [--stage S] [--pct N] [--step I/N] [--note T] [--agent A --scope ID] [--job NAME] | show
                [--scope ID] [--wait S] [--json]: progress beats of long work (stage, percent, step) and stalls, §17
  cleanup       kill agents' leftover processes recorded in .dev/run/*.pids (only inside this project)
  tmp clean     [PATH ...] [--older-than-min N]: delete scratch inside .dev/tmp/ or .dev/preview/ (never a raw rm), §17
  add-issue     register a bug / improvement / change / reminder (--remind-on DATE, never pulled) in the queue (--type
                --class --title --origin ...), conventions §15
  issue I       show or update an issue (--status, parked from any open state, --class --link T --duplicate-of I --note,
                --schedule M: into an open milestone now)
  pull-issues M fill the milestone's issue buffer from the queue (never creates milestones)
  cooldown M    after M's gate: small issues into the next milestone (lane cooldown), if enabled
  backlog       everything pending: issues, tasks, questions, deferred findings, deploys (--json)
  tip CTX       one contextual tip (tips each show at most twice); tips [--reset] lists them all
  deploy [ENV]  record a deploy (--sha --status ok|failed|rolled_back [--milestone M] [--migration REV])
  preview M     record the local deploy of a milestone (--url --sha [--pid]) or --stopped
  release-submit R  freeze a planned release for the user's approval (--review PATH): awaiting approval; from
                    deploying prod, reopens the approval when a commit changed something outside .dev/ since then
  release-decide R  the user's decision: --approve, or --reject --feedback ITEM… (a fixes milestone in the release)
  release-record  record a release (--version [--tag] --release R after its approval, or --hotfix T): its
                milestones are no longer waiting for a release (writes .dev/releases/R/flow.json); the phase (conception, planning, construction, stable) is always derived
  set KEY VAL   set language | project | stack.<field> | autonomy.<field>[.<sub>] (nested keys merge;
                autonomy.level applies its preset; incl. autonomy.pause_policy.<point>)
  status        human (--short) or --json view; --next prints only the next command; --quiet-if-missing for hooks
  notify TEXT   queue a desktop notification shown at the end of the turn (only with autonomy.ui.notify on)

Exit codes: 0 ok · 1 usage/invalid transition · 2 state not found · 3 nothing to do (next)
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script dir; dev_telemetry lives next to us
import dev_ids as dids  # noqa: E402
import dev_telemetry as tel  # noqa: E402
import dev_ledger as led  # noqa: E402
import dev_risk as risk  # noqa: E402
import dev_router as router  # noqa: E402
import dev_qaprep as qaprep  # noqa: E402
import dev_score as score_mod  # noqa: E402

STATE_VERSION = 2  # 2 = 3.0: planned releases always, a managed .dev/.gitignore (migrate_state)
# Project lifecycle (conventions.md §19): derived from the artifacts, reviews, milestones, issues and releases,
# never set by hand. Conception and planning run once at the start and again for every scope change; construction
# runs the milestone cycle and the next release; stable = nothing open, everything built is released.
PHASES = ["conception", "planning", "construction", "stable"]
CONCEPTION_STEPS = ["interview", "prd", "architecture", "ux", "ui"]
PLANNING_STEPS = ["plan"]
STEP_ARTIFACT = {"interview": "brief", "prd": "prd", "architecture": "architecture", "ux": "ux", "ui": "ui", "plan": "plan"}
STEP_REVIEW = {"prd": "prd", "ui": "design", "plan": "plan"}  # the design review covers ux and ui
# phase names of kit versions before 1.30 (a straight line); state.json files still holding one are migrated on load
LEGACY_PHASES = ["init", "interview", "prd", "architecture", "ux", "ui", "plan",
                 "implement", "qa", "usability", "docs", "done"]
TASK_TYPES = {"feature", "fix", "chore", "test", "docs"}
TASK_STATUSES = {"todo", "in_progress", "done", "blocked", "dropped"}
FINISHED = ("done", "dropped")  # a dropped task (replan) no longer holds a milestone or the release
GATES = {"passed", "pending", "skipped"}
BROWNFIELD_MODES = ("feature", "maintenance", "import")
DEFAULT_COMMIT_STYLE = "[{task}] {type}: {summary}"  # used when autonomy.commit_style is absent (conventions §5)

DEFAULT_AUTONOMY = {
    "level": "high",
    "decide_alone": [
        "library_choice", "file_structure", "naming", "test_strategy", "ui_details",
        "minor_scope_tradeoffs", "dev_tooling", "data_model_details",
    ],
    "always_ask": [
        "paid_services", "delete_data", "public_exposure", "scope_change_major",
        "security_model_change", "credentials", "model_escalation",
    ],
    "max_fix_rounds_per_gate": 3,
    # Rounds of a document review (prd, design, plan, docs) before rounds_exhausted applies (conventions.md §9).
    "max_review_rounds": 3,
    # Model/effort ladder for agents (conventions.md §9). mode: ask (confirm before each escalation) |
    # preapproved (escalate within the approved ladder without asking) | off (never escalate).
    # tiers: optional per-agent tier overrides, e.g. {"copy-reviewer": "balanced"}.
    # risk_tiers: per-task tier from the risk rule (dev_risk.py): apply | suggest (shown, agent base used) | off.
    # risk_weights: per-project weight overrides of the rule's signals, e.g. {"schema": 3}.
    # router: model/effort router that learns from the project's runs (dev_router.py): mode apply | suggest | off,
    # balance balanced | speed | cost | quality (or {"cost": 1, "time": 1, "quality": 2}), optional budget per milestone,
    # auto_tune apply | suggest | off (a context that escalation keeps solving starts higher), max_offset 1 | 2.
    "model_policy": {"mode": "ask", "tiers": {}, "risk_tiers": "apply", "risk_weights": {},
                     "router": {"mode": "apply", "balance": "balanced", "budget_usd_per_milestone": None,
                                "auto_tune": "apply", "max_offset": 1}},
    # What to do at each pause point (conventions.md §10). Default: ask, i.e. the supervised behaviour.
    "pause_policy": {},
    # Presence step (§10): supervised | assisted | milestone | unattended, plus the user's exceptions per point.
    # pause_policy and model_policy.mode are materialized from it (apply_presence).
    "presence": {"step": "supervised", "overrides": {}},
    "on_park": "stop_when_idle",
    "notify_on_park": False,
    # Local deploy at the end of each approved milestone (conventions.md §11).
    "local_deploy": {"mode": "off", "port": None, "notify": False},
    # Issues (conventions.md §15): share of each milestone reserved for queued issues, optional cool-down.
    "issue_buffer_pct": 20,
    "cooldown": {"enabled": False, "max_tasks": 5},
    # Issue queue throughput (conventions.md §15): above `limit` open issues, or above `limit_pct_remaining`% of the
    # plan's remaining tasks, Needs you offers a milestone of the queue; an issue left unscheduled for
    # `aging_milestones` closed milestones asks for a decision; every milestone keeps at least `buffer_floor` slots.
    "queue": {"limit": 15, "limit_pct_remaining": 50, "aging_milestones": 3, "buffer_floor": 1},
    # Milestone size (conventions.md §4): planned tasks + buffer slots + cool-down; outside the range sync-plan warns
    # unless the milestone states a `size_reason:`.
    "milestone_size": {"min": 5, "max": 12},
    # work does not stop while a person decides (§19): one release ahead of the one waiting for approval, and the
    # independent tasks of the next milestone while the current one is in QA, each on its own branch
    "pipeline": {"releases_ahead": 1, "milestone_overlap": True},
    # the branch the project builds on (conventions.md §17): implementers' worktrees start from it and the pipeline
    # integrates into it; null = the branch checked out in the main checkout (not necessarily main)
    "git": {"base_branch": None},
    # feature flags per planned release (conventions.md §21): off by default; when on, every release R<n> has the
    # flag release_R<n>, its feature tasks wrap the new behaviour in it, approved milestones go to production with the
    # flag off (production.when per_milestone_flagged), and approving the release turns it on. provider = how the
    # project switches a flag (env var, config file, a flag service), recorded by architecture
    "release_flags": {"enabled": False, "provider": None},
    # CI as the source of truth for the gate's deterministic signals (conventions.md §7): provider auto (GitHub when
    # .github/workflows exists, GitLab when .gitlab-ci.yml exists) | github | gitlab | none; required = the gate needs
    # a green run on the round's commit; timeout_min = wait before the ci_timeout pause.
    "ci": {"provider": "auto", "required": True, "timeout_min": 30},
    # Contextual tips (shared/tips.json): on (each tip at most twice) | off | always.
    "tips": "on",
    # Claude Code interface (conventions.md §15): offered = start already asked once; spinner_tips and statusline are
    # written to the project's .claude/settings.local.json by dev_ui.py; title = session title and one-line banner at
    # session start (hook); notify = desktop notification at the end of the turn for gates, blocks and autopilot.
    "ui": {"offered": False, "spinner_tips": False, "statusline": False, "title": True, "notify": False},
    # Cheap checks at the end of each task (conventions.md §7): ui = copy and static a11y agents on tasks that touch
    # UI files (copy on sonnet, a11y on haiku) | all = also on other tasks with user-facing strings | off = implementer self-check only.
    "task_checks": "ui",
    # Incremental work (conventions.md §18): reuse verified units whose inputs did not change. spot_check_pct of the
    # reused units is re-verified each round; full_on_last_gate turns the cache off for the last milestone gate.
    # release_on_last_gate: the last gate of a planned release also runs the release sweep, which the release audit
    # keeps while only docs change before it; deps_reuse_days: how old a kept deps-auditor result may be (3.41.0).
    "incremental": {"enabled": True, "spot_check_pct": 10, "full_on_last_gate": False, "release_on_last_gate": True,
                    "deps_reuse_days": 7},
    # When implement runs the full suite (conventions.md §18): per_task = after every merged task | per_batch = after
    # each parallel batch, every batch_size tasks, at the end of a run and when the milestone's tasks are done |
    # per_milestone = only when the milestone's tasks are done. Every merge still runs lint, type-check and the task's
    # affected tests; a red full suite is bisected to the task that broke it (dev_state.py verify bisect).
    "verify": {"full_suite": "per_batch", "batch_size": 4},
    # Production deploy (conventions.md §12). when: per_milestone | on_release | manual | none.
    "production": {"when": "none", "method": None, "host": None, "targets": [], "smoke": [], "prerequisites": []},
    "task_time_budget_min": 30,
    "commit_per_task": True,
    "may_install_deps": True,
    "may_run_servers": True,
    "may_push": False,
    "quality": {
        "min_overall": 85,
        "min_dimension": 70,
        "dimension_min": {"security": 90, "tests": 80, "spec": 85, "a11y": 80},
        "review_min_overall": 80,
        "low_cap": 10,
        "weights": {
            "code": 15, "security": 15, "tests": 15, "spec": 15, "ux": 8, "a11y": 8,
            "visual": 6, "copy": 3, "performance": 6, "data": 4, "operations": 3,
            "dependencies": 2, "docs": 5, "design": 10, "requirements": 10,
        },
        # Deterministic floor of every gate (conventions.md §7): tests, lint, typecheck, deps, secrets, a11y.
        "hard_floor": {"enabled": True},
        # Deferred findings still open across milestones, past which a gate close asks the user (Needs you).
        "deferred_cap": {"total": 20, "medium": 10},
        # How long one auditor may work before the fence makes it write its result, and how long a QA round may go
        # without any tool call before it counts as stalled (qa-watch, round run; conventions.md §17).
        # job_*: the time limit of a long command run with `job start`, and how long its output may stay silent before
        # it shows in Needs you.
        "watchdog": {"auditor_budget_min": 30, "stall_min": 20, "job_timeout_min": 90, "job_stall_min": 30},
    },
}

# Level presets (shared/interview/autonomy-policy.md). `set autonomy.level` applies them; the interview may
# then override single fields. Quality numbers only ever go up through a preset.
LEVEL_PRESETS = {
    "high": {"decide_alone": DEFAULT_AUTONOMY["decide_alone"], "always_ask": DEFAULT_AUTONOMY["always_ask"], "quality": {}},
    "balanced": {
        "decide_alone": ["library_choice", "file_structure", "naming", "test_strategy", "dev_tooling"],
        "always_ask": DEFAULT_AUTONOMY["always_ask"] + ["ui_details", "data_model_details", "minor_scope_tradeoffs"],
        "quality": {},
    },
    "cautious": {
        "decide_alone": ["naming", "file_structure"],
        "always_ask": DEFAULT_AUTONOMY["always_ask"] + ["library_choice", "test_strategy", "ui_details",
                                                       "data_model_details", "minor_scope_tradeoffs", "dev_tooling"],
        "quality": {"min_overall": 90, "review_min_overall": 85, "min_dimension": 75,
                    "dimension_min": {"security": 95, "tests": 85, "spec": 90, "a11y": 85}},
    },
    "unattended": {"decide_alone": DEFAULT_AUTONOMY["decide_alone"], "always_ask": DEFAULT_AUTONOMY["always_ask"], "quality": {}},
}
LEVELS = tuple(LEVEL_PRESETS)
BOOL_FIELDS = ("commit_per_task", "may_install_deps", "may_run_servers", "may_push", "notify_on_park")
INT_FIELDS = {"max_fix_rounds_per_gate": (1, 10), "max_review_rounds": (1, 10), "task_time_budget_min": (5, 480)}

MODEL_POLICY_MODES = ("ask", "preapproved", "off")
MODEL_TIERS = ("speed", "balanced", "quality")


ROUTE_MODES = ("apply", "suggest", "off")
BALANCES = ("balanced", "speed", "cost", "quality")


def check_model_policy(mp: object) -> None:
    if not isinstance(mp, dict):
        fail("autonomy.model_policy must be an object like {\"mode\": \"ask\", \"tiers\": {}}")
    extra = set(mp) - {"mode", "tiers", "risk_tiers", "risk_weights", "router"}
    if extra:
        fail(f"autonomy.model_policy has unknown keys: {', '.join(sorted(extra))}")
    if mp.get("mode", "ask") not in MODEL_POLICY_MODES:
        fail(f"autonomy.model_policy.mode must be one of {', '.join(MODEL_POLICY_MODES)}")
    tiers = mp.get("tiers", {})
    if not isinstance(tiers, dict) or any(v not in MODEL_TIERS for v in tiers.values()):
        fail(f"autonomy.model_policy.tiers must map agent names to one of {', '.join(MODEL_TIERS)}")
    if mp.get("risk_tiers", "apply") not in ROUTE_MODES:
        fail(f"autonomy.model_policy.risk_tiers must be one of {', '.join(ROUTE_MODES)}")
    rw = mp.get("risk_weights", {})
    if not isinstance(rw, dict) or any(k not in risk.RISK_WEIGHTS for k in rw) or \
            any(not isinstance(v, int) or isinstance(v, bool) or not -5 <= v <= 6 for v in rw.values()):
        fail(f"autonomy.model_policy.risk_weights must map signals ({', '.join(risk.RISK_WEIGHTS)}) to integers from -5 to 6")
    for k in risk.FLOOR_SIGNALS:
        if k in rw and rw[k] < 1:
            fail(f"autonomy.model_policy.risk_weights.{k} is a floor signal and must stay at 1 or more")
    r = mp.get("router", {})
    if not isinstance(r, dict) or set(r) - {"mode", "balance", "budget_usd_per_milestone", "auto_tune", "max_offset"}:
        fail("autonomy.model_policy.router must be an object with mode, balance, budget_usd_per_milestone, auto_tune, max_offset")
    if r.get("auto_tune", "apply") not in ROUTE_MODES:
        fail(f"autonomy.model_policy.router.auto_tune must be one of {', '.join(ROUTE_MODES)}")
    if r.get("max_offset", 1) not in (1, 2) or isinstance(r.get("max_offset", 1), bool):
        fail("autonomy.model_policy.router.max_offset must be 1 or 2")
    if r.get("mode", "apply") not in ROUTE_MODES:
        fail(f"autonomy.model_policy.router.mode must be one of {', '.join(ROUTE_MODES)}")
    b = r.get("balance", "balanced")
    if not (b in BALANCES or (isinstance(b, dict) and set(b) <= {"cost", "time", "quality"} and
                              all(isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 10 for v in b.values()))):
        fail(f"autonomy.model_policy.router.balance must be one of {', '.join(BALANCES)} or {{cost, time, quality}} numbers 0-10")
    bud = r.get("budget_usd_per_milestone")
    if bud is not None and (not isinstance(bud, (int, float)) or isinstance(bud, bool) or bud <= 0):
        fail("autonomy.model_policy.router.budget_usd_per_milestone must be a positive number or null")


# Pause points and the actions each one accepts. The floors live here, not only in the interview:
# scope changes and missing credentials can never be decided alone, production data is never deleted.
PAUSE_ACTIONS = {
    "paid_services": ("ask", "preauthorize", "park"),
    "delete_data": ("ask", "preauthorize", "park"),
    "public_exposure": ("ask", "preauthorize", "park"),
    "scope_change_major": ("ask", "park"),
    "security_model_change": ("ask", "auto_recommend", "park"),
    "credentials": ("ask", "park"),
    "rounds_exhausted": ("ask", "auto_recommend", "park"),
    "dirty_tree": ("ask", "auto_recommend"),
    "blocked_env": ("ask", "park"),
    "production_deploy": ("ask", "preauthorize", "park"),
    "ci_timeout": ("ask", "park"),
    "maintenance_open": ("ask", "preauthorize", "park"),
}
LIMIT_KEYS = {"paid_services": "max_monthly", "delete_data": "environments", "public_exposure": "targets",
              "production_deploy": "targets", "maintenance_open": "severities"}
PROD_NAMES = {"prod", "production", "prd", "live"}
ON_PARK = ("stop_when_idle", "stop_first")
TASK_CHECKS = ("ui", "all", "off")
FULL_SUITE_MODES = ("per_task", "per_batch", "per_milestone")
UNATTENDED_PAUSE_POLICY = {
    "paid_services": {"action": "park"},
    "delete_data": {"action": "preauthorize", "limit": {"environments": ["dev", "test"]}},
    "public_exposure": {"action": "park"},
    "scope_change_major": {"action": "park"},
    "security_model_change": {"action": "auto_recommend"},
    "credentials": {"action": "park"},
    "rounds_exhausted": {"action": "auto_recommend"},
    "dirty_tree": {"action": "auto_recommend"},
    "blocked_env": {"action": "park"},
    "production_deploy": {"action": "park"},
    "ci_timeout": {"action": "park"},
    "maintenance_open": {"action": "park"},
}

# Presence (conventions.md §10): how much of a run the user follows, separate from the level (which decides the
# technical choices made alone). Each step fills every pause point and the model escalation mode; the user's own
# exceptions (`presence.overrides`) always win over the step. pause_policy stays the materialized result, so every
# reader, an older kit included, sees the same action per point. `milestone` parks product and external decisions
# (an older kit parks them too) and autopilot asks the parked questions together at the end of each milestone.
PRESENCE_STEPS = ("supervised", "assisted", "milestone", "unattended")
PRESENCE_OPERATIONAL = {
    "dirty_tree": {"action": "auto_recommend"}, "rounds_exhausted": {"action": "auto_recommend"},
    "ci_timeout": {"action": "park"}, "blocked_env": {"action": "park"},
}
PRESENCE_PRESETS = {
    "supervised": ({p: {"action": "ask"} for p in PAUSE_ACTIONS}, "ask"),
    "assisted": ({**{p: {"action": "ask"} for p in PAUSE_ACTIONS}, **PRESENCE_OPERATIONAL}, "preapproved"),
    "milestone": ({**{p: {"action": "park"} for p in PAUSE_ACTIONS if "park" in PAUSE_ACTIONS[p]},
                   **PRESENCE_OPERATIONAL}, "preapproved"),
    "unattended": (UNATTENDED_PAUSE_POLICY, "preapproved"),
}
PRESENCE_NOTICE_DAYS = 7  # the migration notice shows in status and Needs you for a week, or until a step is chosen


def presence_base(state: dict, step: str) -> tuple[dict, str]:
    """The pause policy and model mode a step gives, before the user's exceptions. An existing project keeps
    dirty_tree at ask (the tree may hold the user's own work, conventions §16)."""
    pp, mode = PRESENCE_PRESETS[step]
    pp = _copy(pp)
    if state.get("brownfield"):
        pp["dirty_tree"] = {"action": "ask"}
    return pp, mode


def apply_presence(state: dict, step: str | None = None, overrides: dict | None = None) -> None:
    """Materialize autonomy.pause_policy and model_policy.mode from the presence step and its exceptions."""
    auto = state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
    pr = auto.get("presence") if isinstance(auto.get("presence"), dict) else {}
    step = step or pr.get("step") or "supervised"
    if step not in PRESENCE_STEPS:
        fail(f"autonomy.presence must be {' | '.join(PRESENCE_STEPS)}")
    ov = dict(pr.get("overrides") or {}) if overrides is None else dict(overrides)
    pp, mode = presence_base(state, step)
    for k, v in ov.items():
        if k != "model_escalation":
            pp[k] = _copy(v)
    auto["pause_policy"] = pp
    auto["model_policy"] = {**(auto.get("model_policy") or {"tiers": {}}), "mode": ov.get("model_escalation", mode)}
    auto["presence"] = {**pr, "step": step, "overrides": ov}


def set_presence_overrides(state: dict, patch: dict) -> None:
    """Record the user's own exceptions (a pause point's rule, or model_escalation) over the step. A rule equal to
    the step's own value, or the value "default", removes the exception."""
    auto = state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
    pr = auto.get("presence") if isinstance(auto.get("presence"), dict) else {}
    step = pr.get("step") or "supervised"
    base, mode = presence_base(state, step)
    ov = dict(pr.get("overrides") or {})
    for k, v in patch.items():
        own = mode if k == "model_escalation" else base.get(k)
        if v in ("default", {"action": "default"}) or v == own:
            ov.pop(k, None)
        else:
            ov[k] = v
    apply_presence(state, step, ov)


def migrate_presence(s: dict) -> bool:
    """A state from before presence steps (3.17): derive the step and the exceptions so that every pause point and the
    model mode keep exactly the action they had. `unattended` was a level; it becomes level high + step unattended.
    Returns True when it migrated (in memory; the next command that saves writes it)."""
    auto = s.get("autonomy")
    if not isinstance(auto, dict) or isinstance(auto.get("presence"), dict):
        return False
    level = auto.get("level")
    old_pp = auto.get("pause_policy") if isinstance(auto.get("pause_policy"), dict) else {}
    old_mode = (auto.get("model_policy") or {}).get("mode", "ask")
    step = "unattended" if level == "unattended" else "supervised"
    base, mode = presence_base(s, step)
    ov = {}
    for point in PAUSE_ACTIONS:
        had = old_pp.get(point) if isinstance(old_pp.get(point), dict) else {"action": "ask"}
        if had != base.get(point):
            ov[point] = _copy(had)
    if old_mode != mode:
        ov["model_escalation"] = old_mode
    if level == "unattended":
        auto["level"] = "high"
    auto["presence"] = {"step": step, "overrides": {}, "migrated": {"from_level": level, "at": now(), "notice": True}}
    apply_presence(s, step, ov)
    s["needs_presence_adr"] = True
    return True


def presence_notice(state: dict) -> str | None:
    """The one-time line shown after the migration (status, Needs you), for a week or until a step is chosen."""
    pr = ((state.get("autonomy") or {}).get("presence") or {})
    mig = pr.get("migrated") or {}
    if not mig.get("notice"):
        return None
    try:
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(str(mig.get("at")).replace("Z", "+00:00"))).days
    except ValueError:
        age = 0
    if age >= PRESENCE_NOTICE_DAYS:
        return None
    return (f"New: presence steps (supervised, assisted, milestone, unattended). This project is at {pr.get('step')}, "
            f"which behaves as before (was level {mig.get('from_level') or '?'}). Change it with /dev-kit:settings")


def presence_line(state: dict) -> str:
    pr = ((state.get("autonomy") or {}).get("presence") or {})
    ov = pr.get("overrides") or {}
    return (f"Presence: {pr.get('step') or 'supervised'}"
            + (" · exceptions: " + ", ".join(f"{k} {v.get('action') if isinstance(v, dict) else v}" for k, v in sorted(ov.items()))
               if ov else ""))


LOCAL_DEPLOY_MODES = ("off", "keep_running", "smoke")
PRODUCTION_WHEN = ("none", "per_milestone", "per_milestone_flagged", "on_release", "manual")
HEALTH_DEFAULTS = {"command": None, "url": None, "interval_min": 15}


def check_production(pr: object) -> None:
    if not isinstance(pr, dict) or pr.get("when", "none") not in PRODUCTION_WHEN:
        fail(f"autonomy.production.when must be one of {', '.join(PRODUCTION_WHEN)}")
    for k in ("targets", "smoke", "prerequisites"):
        if not isinstance(pr.get(k, []), list):
            fail(f"autonomy.production.{k} must be a list")
    if pr.get("when", "none") != "none" and not pr.get("method"):
        fail("autonomy.production needs a method (install script, systemd, compose, paas...) when deploys are enabled")
    hc = pr.get("health")
    if hc is not None:
        if (not isinstance(hc, dict) or set(hc) - set(HEALTH_DEFAULTS)
                or not all(isinstance(hc.get(k), (str, type(None))) for k in ("command", "url"))
                or (hc.get("url") and not re.match(r"^https?://", hc["url"]))
                or not isinstance(hc.get("interval_min", 15), int) or isinstance(hc.get("interval_min", 15), bool)
                or not 1 <= hc.get("interval_min", 15) <= 1440):
            fail('autonomy.production.health must be {"command": "<shell command>" | null, "url": "https://..." | null, '
                 '"interval_min": 1-1440}')


def check_commit_style(cs: object) -> None:
    if not isinstance(cs, str) or "{summary}" not in cs:
        fail('autonomy.commit_style must be a template containing {summary}, e.g. "{type}: {summary}" or "[{task}] {type}: {summary}"')
    try:
        cs.format(task="T-001", type="feat", summary="x")
    except (KeyError, IndexError, ValueError):
        fail("autonomy.commit_style may only use the placeholders {task}, {type} and {summary}")


def check_local_deploy(ld: object) -> None:
    if not isinstance(ld, dict) or ld.get("mode", "off") not in LOCAL_DEPLOY_MODES:
        fail(f"autonomy.local_deploy.mode must be one of {', '.join(LOCAL_DEPLOY_MODES)}")
    port = ld.get("port")
    if port is not None and (not isinstance(port, int) or not 1024 <= port <= 65535):
        fail("autonomy.local_deploy.port must be an integer between 1024 and 65535 (or null)")


def check_pause_policy(pp: object) -> None:
    if not isinstance(pp, dict):
        fail("autonomy.pause_policy must be an object {\"<point>\": {\"action\": ...}}")
    for point, rule in pp.items():
        if point not in PAUSE_ACTIONS:
            fail(f"unknown pause point {point}; one of {', '.join(PAUSE_ACTIONS)}")
        if not isinstance(rule, dict) or rule.get("action") not in PAUSE_ACTIONS[point]:
            fail(f"pause_policy.{point}.action must be one of {', '.join(PAUSE_ACTIONS[point])}")
        if rule["action"] == "preauthorize":
            key = LIMIT_KEYS[point]
            limit = rule.get("limit") or {}
            if not isinstance(limit, dict) or not limit.get(key):
                fail(f"pause_policy.{point} preauthorize needs limit.{key}")
            if point == "paid_services":
                v = limit[key]
                if not (v == "unlimited" or (isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0)):
                    fail('pause_policy.paid_services limit.max_monthly must be a positive amount or "unlimited" '
                         '(an explicit choice: no monthly cap, still recorded as an ADR per service)')
            if point == "delete_data" and any(str(e).lower() in PROD_NAMES for e in limit[key]):
                fail("pause_policy.delete_data can never be preauthorized for production")
            if point == "maintenance_open" and (not isinstance(limit[key], list)
                                                or any(x not in ("low", "medium") for x in limit[key])):
                fail('pause_policy.maintenance_open limit.severities is a list of "low" and "medium" (a high or '
                     'critical issue goes through the hotfix lane, never a cycle opened alone)')


def pause_action(state: dict, point: str) -> str:
    return state.get("autonomy", {}).get("pause_policy", {}).get(point, {}).get("action", "ask")


def _copy(x):
    return json.loads(json.dumps(x))


def merge_quality(q: dict, patch: dict) -> dict:
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(q.get(k), dict):
            q[k].update(v)
        else:
            q[k] = v
    return q


def apply_level(state: dict, level: str) -> None:
    """Apply a level preset (the technical choices made alone). `unattended` is kept as an alias: level high plus the
    presence step unattended. The presence step and its exceptions are left as they are (conventions §10)."""
    if level not in LEVEL_PRESETS:
        fail(f"autonomy.level must be {' | '.join(LEVELS)}")
    auto = state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
    preset = LEVEL_PRESETS[level]
    auto["level"] = level
    auto["decide_alone"] = list(preset["decide_alone"])
    auto["always_ask"] = list(preset["always_ask"])
    if state.get("brownfield") and "dev_tooling" in auto["decide_alone"]:
        auto["decide_alone"].remove("dev_tooling")  # new runners, linters, formatters: always ask (§16)
        auto["always_ask"].append("dev_tooling")
    if preset["quality"]:
        q = auto.setdefault("quality", _copy(DEFAULT_AUTONOMY["quality"]))
        for k, v in preset["quality"].items():  # a preset never lowers a bar the user raised
            if isinstance(v, dict):
                cur = q.setdefault(k, {})
                for dk, dv in v.items():
                    cur[dk] = max(dv, cur.get(dk, 0))
            else:
                q[k] = max(v, q.get(k, 0))
    if level == "unattended":  # before 3.17 a level; now level high + presence step unattended (§10)
        auto["level"] = "high"
        apply_presence(state, "unattended")
    elif state.get("brownfield") or isinstance(auto.get("presence"), dict):
        apply_presence(state)


def check_autonomy_field(field: str, val: object) -> object:
    """Validate one top-level autonomy field (shared by init --autonomy-json and set). Returns the value to store."""
    if field in BOOL_FIELDS:
        if isinstance(val, str) and val.lower() in ("true", "yes", "on", "false", "no", "off"):
            val = val.lower() in ("true", "yes", "on")
        if not isinstance(val, bool):
            fail(f"autonomy.{field} must be true or false")
    elif field in INT_FIELDS:
        lo, hi = INT_FIELDS[field]
        if isinstance(val, str) and val.isdigit():
            val = int(val)
        if not isinstance(val, int) or isinstance(val, bool) or not lo <= val <= hi:
            fail(f"autonomy.{field} must be an integer between {lo} and {hi}")
    elif field == "issue_buffer_pct":
        if isinstance(val, str) and val.isdigit():
            val = int(val)
        if not isinstance(val, int) or isinstance(val, bool) or not 0 <= val <= 50:
            fail("autonomy.issue_buffer_pct must be an integer between 0 and 50")
    elif field == "tips":
        if val not in TIPS_MODES:
            fail(f"autonomy.tips must be one of {', '.join(TIPS_MODES)}")
    elif field == "on_park":
        if val not in ON_PARK:
            fail(f"autonomy.on_park must be one of {', '.join(ON_PARK)}")
    elif field == "incremental":
        if not isinstance(val, dict) or set(val) - {"enabled", "spot_check_pct", "full_on_last_gate", "release_on_last_gate", "deps_reuse_days"}:
            fail("autonomy.incremental must be an object with enabled, spot_check_pct, full_on_last_gate, release_on_last_gate, deps_reuse_days")
        if "deps_reuse_days" in val and (not isinstance(val["deps_reuse_days"], int) or isinstance(val["deps_reuse_days"], bool)
                                         or not 0 <= val["deps_reuse_days"] <= 30):
            fail("autonomy.incremental.deps_reuse_days must be a whole number of days between 0 and 30")
        if "spot_check_pct" in val and (not isinstance(val["spot_check_pct"], (int, float)) or isinstance(val["spot_check_pct"], bool)
                                        or not 0 <= val["spot_check_pct"] <= 100):
            fail("autonomy.incremental.spot_check_pct must be a number between 0 and 100")
        for k in ("enabled", "full_on_last_gate", "release_on_last_gate"):
            if k in val and not isinstance(val[k], bool):
                fail(f"autonomy.incremental.{k} must be true or false")
    elif field == "task_checks":
        if val not in TASK_CHECKS:
            fail(f"autonomy.task_checks must be one of {', '.join(TASK_CHECKS)}")
    elif field == "commit_style":
        check_commit_style(val)
    elif field == "model_policy":
        check_model_policy(val)
    elif field == "local_deploy":
        check_local_deploy(val)
    elif field == "queue":
        check_queue(val)
    elif field == "milestone_size":
        if (not isinstance(val, dict) or set(val) - {"min", "max"}
                or not all(isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 200 for v in val.values())
                or val.get("min", 5) > val.get("max", 12)):
            fail("autonomy.milestone_size must be {\"min\": 5, \"max\": 12} (integers, min <= max)")
    elif field == "pipeline":
        if (not isinstance(val, dict) or set(val) - {"releases_ahead", "milestone_overlap"}
                or not isinstance(val.get("releases_ahead", 1), int) or isinstance(val.get("releases_ahead", 1), bool)
                or not 0 <= val.get("releases_ahead", 1) <= 3 or not isinstance(val.get("milestone_overlap", True), bool)):
            fail('autonomy.pipeline must be {"releases_ahead": 0-3, "milestone_overlap": true | false}')
    elif field == "verify":
        if (not isinstance(val, dict) or set(val) - {"full_suite", "batch_size"}
                or val.get("full_suite", "per_batch") not in FULL_SUITE_MODES
                or not isinstance(val.get("batch_size", 4), int) or isinstance(val.get("batch_size", 4), bool)
                or not 1 <= val.get("batch_size", 4) <= 50):
            fail('autonomy.verify must be {"full_suite": "per_task" | "per_batch" | "per_milestone", "batch_size": 1-50}')
    elif field == "git":
        br = val.get("base_branch") if isinstance(val, dict) else None
        lists = [val.get(k, []) for k in ("fence_extra", "worktree_links")] if isinstance(val, dict) else []
        if (not isinstance(val, dict) or set(val) - {"base_branch", "fence_extra", "worktree_links"} or not isinstance(br, (str, type(None)))
                or (br is not None and not re.fullmatch(r"[A-Za-z0-9._/-]{1,100}", br))
                or not all(isinstance(x, list) and len(x) <= 50 and all(isinstance(p, str) and p.strip() and not p.startswith("/")
                                                                       and ".." not in Path(p).parts for p in x) for x in lists)):
            fail('autonomy.git must be {"base_branch": "<branch>" | null, "fence_extra": ["<path every implementer may edit>"], '
                 '"worktree_links": ["<git-ignored path linked into each task worktree>"]} (relative paths; null = the branch '
                 'of the main checkout)')
    elif field == "release_flags":
        if (not isinstance(val, dict) or set(val) - {"enabled", "provider"} or not isinstance(val.get("enabled", False), bool)
                or not isinstance(val.get("provider"), (str, type(None)))):
            fail('autonomy.release_flags must be {"enabled": true | false, "provider": "<how a flag is switched>"}')
        if val.get("enabled") and not (val.get("provider") or "").strip():
            fail("autonomy.release_flags needs a provider when enabled (env var, config file, flag service...): "
                 "/dev-kit:architecture records it")
    elif field == "ci":
        if (not isinstance(val, dict) or set(val) - {"provider", "required", "timeout_min"}
                or val.get("provider", "auto") not in CI_PROVIDERS or not isinstance(val.get("required", True), bool)
                or not isinstance(val.get("timeout_min", 30), int) or not 1 <= val.get("timeout_min", 30) <= 600):
            fail(f"autonomy.ci must be {{\"provider\": {' | '.join(CI_PROVIDERS)}, \"required\": true, \"timeout_min\": 30}}")
    elif field == "cooldown":
        if not isinstance(val, dict) or not isinstance(val.get("enabled", False), bool) or not isinstance(val.get("max_tasks", 5), int):
            fail('autonomy.cooldown must be on | off or {"enabled": true, "max_tasks": 5}')
    elif field in ("decide_alone", "always_ask"):
        if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
            fail(f"autonomy.{field} must be a list of decision categories")
    elif field == "quality":
        if not isinstance(val, dict):
            fail("autonomy.quality must be an object")
        hf = val.get("hard_floor", {})
        if not isinstance(hf, dict) or set(hf) - {"enabled"} or not isinstance(hf.get("enabled", True), bool):
            fail('autonomy.quality.hard_floor must be {"enabled": true}')
        dc = val.get("deferred_cap", {})
        if (not isinstance(dc, dict) or set(dc) - {"total", "medium"}
                or not all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 1000 for v in dc.values())):
            fail('autonomy.quality.deferred_cap must be {"total": 20, "medium": 10} (0 turns a cap off)')
        wd = val.get("watchdog", {})
        # long limits (a 4-5 h integration exit check) up to a day: job_timeout_min and check_timeout_min (3.41.0)
        span = {"job_timeout_min": (5, 1440), "check_timeout_min": (1, 1440)}
        if (not isinstance(wd, dict) or set(wd) - {"auditor_budget_min", "stall_min", "job_timeout_min", "job_stall_min", "check_timeout_min"}
                or not all(isinstance(v, int) and not isinstance(v, bool) and span.get(k, (5, 240))[0] <= v <= span.get(k, (5, 240))[1]
                           for k, v in wd.items())):
            fail('autonomy.quality.watchdog must be {"auditor_budget_min": 30, "stall_min": 20, "job_timeout_min": 90, '
                 '"job_stall_min": 30, "check_timeout_min": 10} (minutes, 5 to 240; job_timeout_min up to 1440, '
                 'check_timeout_min 1 to 1440)')
    elif field == "ui":
        if not isinstance(val, dict) or set(val) - set(UI_KEYS) or not all(isinstance(v, bool) for v in val.values()):
            fail(f"autonomy.ui must be an object with true/false values for {', '.join(UI_KEYS)}")
        val = {**DEFAULT_AUTONOMY["ui"], **val}
    return val


CI_PROVIDERS = ("auto", "github", "gitlab", "none")
QUEUE_LIMITS = {"limit": (1, 500), "limit_pct_remaining": (1, 1000), "aging_milestones": (1, 50), "buffer_floor": (0, 20)}


def check_queue(val: object) -> None:
    if not isinstance(val, dict) or set(val) - set(QUEUE_LIMITS):
        fail(f"autonomy.queue must be an object with {', '.join(QUEUE_LIMITS)}")
    for k, (lo, hi) in QUEUE_LIMITS.items():
        if k in val and (not isinstance(val[k], int) or isinstance(val[k], bool) or not lo <= val[k] <= hi):
            fail(f"autonomy.queue.{k} must be an integer between {lo} and {hi}")


def queue_cfg(state: dict) -> dict:
    return {**DEFAULT_AUTONOMY["queue"], **((state.get("autonomy") or {}).get("queue") or {})}


def check_policy_force(store: "Store", kind: str, name: str, scores: str | None) -> None:
    """A pass forced by policy (note 'policy:...') must respect the floors: rounds_exhausted is
    auto_recommend, no blocking finding is open and the security dimension met its minimum."""
    if pause_action(store.state, "rounds_exhausted") != "auto_recommend":
        fail("pause_policy.rounds_exhausted is not auto_recommend; a policy --force needs the user's decision")
    if scores:
        path = Path(scores)
    elif kind == "gate":
        path = store.dev / "qa" / name / "scores.json"
    else:
        path = store.dev / ("qa/ux" if name == "ux" else f"reviews/{name}") / "scores.json"
    if not path.is_absolute():
        path = store.root / path
    if not path.exists():
        fail(f"policy --force needs the dev_score.py result at {path} (or --scores)")
    res = json.loads(path.read_text(encoding="utf-8"))
    if res.get("blockers"):
        fail(f"policy --force refused: {len(res['blockers'])} critical/high finding(s) open")
    sec = res.get("dimensions", {}).get("security")
    if sec is not None and not sec.get("ok", False):
        fail("policy --force refused: the security dimension is below its minimum (never forced by policy)")


ISSUE_TYPES = ("bug", "improvement", "change", "reminder")  # reminder: never pulled into a milestone (3.41.0)
ISSUE_CLASSES = ("expedite", "current", "standard", "intangible", "change")
ISSUE_STATUSES = ("open", "scheduled", "in_progress", "done", "wontfix", "duplicate", "parked")  # parked: never pulled (§15)
ISSUE_SEVERITIES = ("critical", "high", "medium", "low")
ISSUE_ORIGINS = ("user", "qa", "usability", "deploy", "feedback", "review", "baseline", "verify")
# the words people type for an origin (3.41.0: `--origin manual` was refused)
ORIGIN_ALIASES = {"me": "user", "manual": "user", "human": "user", "owner": "user", "operator": "user", "dev": "user",
                  "developer": "user", "team": "user", "audit": "qa", "auditor": "qa", "gate": "qa", "test": "qa", "tests": "qa",
                  "ux": "usability", "usability-test": "usability", "prod": "deploy", "production": "deploy", "incident": "deploy",
                  "ops": "deploy", "monitoring": "deploy", "customer": "feedback", "client": "feedback", "support": "feedback",
                  "users": "feedback", "user-report": "feedback", "bug-report": "feedback", "pr": "review", "code-review": "review",
                  "legacy": "baseline", "onboarding": "baseline", "ci": "verify", "flaky": "verify", "suite": "verify"}


def issue_origin(raw: str | None) -> tuple[str, str | None]:
    """(origin, the words given when they were not an origin): any value is taken, a known word mapped, the rest
    recorded as `user` with the text kept."""
    v = re.sub(r"[\s_]+", "-", str(raw or "user").strip().lower())
    if v in ISSUE_ORIGINS:
        return v, None
    if v in ORIGIN_ALIASES:
        return ORIGIN_ALIASES[v], None
    return "user", str(raw).strip()[:80]


def pullable(i: dict) -> bool:
    """An issue the queue may pull into a milestone: open, and not a reminder (3.41.0: a date reminder came back as a
    task again and again)."""
    return i.get("status") == "open" and i.get("type") != "reminder"
LANES = ("hotfix", "cooldown")
CLASS_RANK = {"standard": 0, "intangible": 1}
SEV_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
TIPS_MODES = ("on", "off", "always")
UI_KEYS = ("offered", "spinner_tips", "statusline", "title", "notify")


MID = dids.MILESTONE  # M5, or M5.1 for the fixes milestone of a rejected release (§3)
MILESTONE_RE = re.compile(r"^##\s+(" + MID + r")\s*(?:[—–-]+\s*)?(.*?)\s*$")
RELEASE_RE = re.compile(r"^##\s+(" + dids.RELEASE + r")\s*(?:[—–-]+\s*)?(.*?)\s*$")  # a planned release groups the milestones below it (§4)
RELEASE_STATUSES = ("in_progress", "ready_for_review", "awaiting_approval", "deploying_prod", "released")
RELEASE_SIZE = (2, 5)  # milestones per release the planner aims for (§4 grouping rules)
TASK_RE = re.compile(r"^###\s+(" + dids.TASK + r")\s+(.*?)\s*$")
FIELD_RE = re.compile(r"^-\s+([a-z_]+):\s*(.*?)\s*$")
SUBITEM_RE = re.compile(r"^\s{2,}-\s+(.*?)\s*$")
# milestone fields, between the `## Mn` heading and its first task (conventions.md §4)
MS_FIELD_RE = re.compile(r"^\s*(?:[-*]\s+)?\**(exit_check|size_reason)\**\s*:\s*(.*?)\s*$")
EXIT_KINDS = ("e2e", "cmd", "acs")
# milestones that need no exit_check of their own: release fixes (M<k>.<i>) and maintenance/issue milestones
EXIT_EXEMPT_TITLE = re.compile(r"\b(maintenance|fixes|issues|cool-?down)\b", re.I)


EXIT_OPT_RE = re.compile(r"\s*\[(timeout|paths)\s*:\s*([^\]]*)\]\s*$", re.I)


def parse_exit_check(val: str) -> dict:
    """`e2e: checkout.spec; cmd: npm run smoke; acs: AC-1, AC-2` -> {"e2e": [...], "cmd": [...], "acs": [...]}.
    `acs: tasks` means the milestone inherits its tasks' ACs. A `cmd:` or `e2e:` may end with options,
    `[timeout: 4h]` (its time limit in qa-baseline) and `[paths: src/billing/, tests/integ/]` (what it exercises: a
    green run is reused while they are unchanged), kept in "opts" as {"cmd:0": {...}}; a `timeout: 3h` part sets the
    limit of every command of the milestone (3.41.0). Raises ValueError on an unknown kind or no check."""
    out: dict = {}
    for part in re.split(r";\s*(?=(?:e2e|cmd|acs|timeout)\s*:)", val.strip()):
        if not part.strip():
            continue
        k, sep, v = part.partition(":")
        k = k.strip().lower()
        if not sep or k not in EXIT_KINDS + ("timeout",) or not v.strip():
            raise ValueError(f"exit_check part {part.strip()!r} must be one of e2e: <test>, cmd: <command>, acs: AC-n, AC-m, timeout: 3h")
        if k == "timeout":
            if duration_s(v) is None:
                raise ValueError(f"exit_check timeout {v.strip()!r} must be minutes or a duration (90, 90m, 4h)")
            out["timeout"] = v.strip()
        elif k == "acs":
            out.setdefault("acs", []).extend(x.strip() for x in v.split(",") if x.strip())
        else:
            v, opts = v.strip(), {}
            while True:
                mo = EXIT_OPT_RE.search(v)
                if not mo:
                    break
                key, ov = mo.group(1).lower(), mo.group(2).strip()
                if key == "timeout" and duration_s(ov) is None:
                    raise ValueError(f"exit_check [timeout: {ov}] must be minutes or a duration (90, 90m, 4h)")
                opts[key] = [x.strip() for x in ov.split(",") if x.strip()] if key == "paths" else ov
                v = v[:mo.start()].rstrip()
            if not v:
                raise ValueError(f"exit_check part {part.strip()!r} has options but no {k}")
            out.setdefault(k, []).append(v)
            if opts:
                out.setdefault("opts", {})[f"{k}:{len(out[k]) - 1}"] = opts
    if not any(out.get(k) for k in EXIT_KINDS):
        raise ValueError("exit_check is empty")
    return out


def exit_exempt(m: str, title: str) -> bool:
    return "." in m or bool(EXIT_EXEMPT_TITLE.search(title or ""))


def explicit_exit(ms: dict) -> bool:
    """The milestone declares a check of its own (not only `acs: tasks`): the gate then needs `exit: pass`."""
    ec = ms.get("exit_check") or {}
    return bool(ec.get("e2e") or ec.get("cmd") or [a for a in ec.get("acs") or [] if a.lower() != "tasks"])


# --------------------------------------------------------------------------- helpers

mkey, mmajor = dids.mkey, dids.mmajor  # M5 < M5.1 < M5.2 < M6 (dev_ids.py)


def _clock() -> datetime:
    """The current time; DEV_KIT_NOW (ISO 8601) pins it so tests and replays produce byte-identical artifacts."""
    pinned = os.environ.get("DEV_KIT_NOW")
    if pinned:
        try:
            d = datetime.fromisoformat(pinned.replace("Z", "+00:00"))
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return datetime.now(timezone.utc)


def now() -> str:
    return _clock().replace(microsecond=0).isoformat()


def today() -> str:
    return _clock().strftime("%Y-%m-%d")


def atomic_write(path: Path, text: str) -> None:
    """Replace `path` with `text` so a reader (or a crash) sees the old or the new content, never a mix: a unique
    temp file in the same directory, flushed and fsynced, renamed over the target, then the directory fsynced."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _write_tmp(path, text)
    os.replace(tmp, path)
    _fsync_dir(path.parent)


def _write_tmp(path: Path, text: str) -> Path:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{os.urandom(4).hex()}.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    return tmp


def _fsync_dir(d: Path) -> None:
    try:
        fd = os.open(d, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass


LOCK_TIMEOUT = 30.0


def fail(msg: str, code: int = 1) -> "NoReturn":  # type: ignore[name-defined]
    print(f"dev_state: {msg}", file=sys.stderr)
    sys.exit(code)


def find_root(explicit: str | None) -> Path:
    """Project root: --root if given, else walk up from cwd looking for .dev/state.json, else cwd."""
    if explicit:
        return Path(explicit).resolve()
    cur = Path.cwd().resolve()
    for p in [cur, *cur.parents]:
        if (p / ".dev" / "state.json").exists():
            return p
    return cur


class Store:
    """Project state. Every change goes through `transaction()`: an exclusive lock, a fresh load, the command's
    edits to state and to the files it stages, then one commit (all files or none, state.json last), then the log
    and telemetry lines. A command that fails (`fail()`) commits nothing."""

    def __init__(self, root: Path):
        self.root = root
        self.dev = root / ".dev"
        self.path = self.dev / "state.json"
        self.state: dict = {}
        self._depth = 0
        self._lock_f = None
        self._staged: dict[Path, str] = {}
        self._pending: list[tuple[str, object]] = []
        self._state_dirty = False

    def exists(self) -> bool:
        return self.path.exists()

    # ---- transactions
    @property
    def in_txn(self) -> bool:
        return self._depth > 0

    @property
    def lock_path(self) -> Path:
        return self.dev / "run" / "state.lock"

    @property
    def journal_path(self) -> Path:
        return self.dev / "run" / "txn.json"

    @contextlib.contextmanager
    def lock(self, timeout: float = LOCK_TIMEOUT):
        """Exclusive project lock, reentrant inside one process; timeout 0 = try once and raise TimeoutError."""
        if self._depth > 0:
            self._depth += 1
            try:
                yield
            finally:
                self._depth -= 1
            return
        run = self.dev / "run"
        run.mkdir(parents=True, exist_ok=True)
        gi = run / ".gitignore"
        if not gi.exists():
            try:
                gi.write_text("*\n", encoding="utf-8")
            except OSError:
                pass
        f = open(self.lock_path, "a+")
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    f.close()
                    raise TimeoutError(f"another dev-kit command holds {self.lock_path} (waited {timeout:g}s)")
                time.sleep(0.05)
        self._lock_f = f
        self._depth = 1
        try:
            yield
        finally:
            self._depth = 0
            self._lock_f = None
            try:
                fcntl.flock(f, fcntl.LOCK_UN)
            finally:
                f.close()

    @contextlib.contextmanager
    def transaction(self, timeout: float = LOCK_TIMEOUT):
        """Lock, load the latest state, let the caller edit it, then commit; nested use joins the outer one."""
        if self._depth > 0:
            with self.lock():
                yield self
            return
        try:
            cm = self.lock(timeout)
            cm.__enter__()
        except TimeoutError as e:
            fail(str(e), 4)
        outer_exc: tuple = (None, None, None)
        try:
            self._staged, self._pending, self._state_dirty = {}, [], False
            self._recover()
            self.state = {}
            if self.exists():
                self._read_state()
            try:
                yield self
            except BaseException as e:  # noqa: BLE001 - decide below whether the command succeeded
                ok = isinstance(e, SystemExit) and not e.code
                if not ok:
                    outer_exc = (type(e), e, e.__traceback__)
                    self._staged, self._pending, self._state_dirty = {}, [], False
                    raise
            self._commit()
        finally:
            cm.__exit__(*outer_exc)

    def stage(self, path: Path, text: str) -> None:
        """Write `text` to `path` as part of the transaction (immediately when there is none)."""
        if self._depth > 0:
            self._staged[path] = text
        else:
            atomic_write(path, text)

    def read_text(self, path: Path) -> str:
        """A file's content as the transaction will leave it (staged text wins over the disk)."""
        if path in self._staged:
            return self._staged[path]
        return path.read_text(encoding="utf-8")

    def file_exists(self, path: Path) -> bool:
        return path in self._staged or path.exists()

    def _commit(self) -> None:
        if self._state_dirty:
            self._stamp_state()
            self._staged[self.path] = json.dumps(self.state, indent=2, ensure_ascii=False) + "\n"
        staged, pending = self._staged, self._pending
        self._staged, self._pending, self._state_dirty = {}, [], False
        if staged:
            order = [p for p in staged if p != self.path] + ([self.path] if self.path in staged else [])
            for p in order:
                p.parent.mkdir(parents=True, exist_ok=True)
            tmps = [(_write_tmp(p, staged[p]), p) for p in order]  # every file complete on disk before the first rename
            if self.path in staged and self.path.exists():
                try:
                    atomic_write(self.path.with_name("state.json.bak"), self.path.read_text(encoding="utf-8"))
                except OSError:
                    pass
            journal = {"files": [[str(t), str(p)] for t, p in tmps]}
            atomic_write(self.journal_path, json.dumps(journal))
            self._roll_forward(journal)
        for kind, payload in pending:  # side effects only once the change is committed
            if kind == "log":
                self._append_log(payload)  # type: ignore[arg-type]
            else:
                tel.safe_emit(self.dev, payload[0], payload[1])  # type: ignore[index]

    def _roll_forward(self, journal: dict) -> None:
        for t, p in journal.get("files", []):
            if os.path.exists(t):
                os.replace(t, p)
        for d in {os.path.dirname(p) for _, p in journal.get("files", [])}:
            _fsync_dir(Path(d))
        self.journal_path.unlink(missing_ok=True)

    def _recover(self) -> None:
        """A journal left by a killed command: finish its renames, so the files are all new or (never started) all old."""
        if self.journal_path.exists():
            try:
                self._roll_forward(json.loads(self.journal_path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                self.journal_path.unlink(missing_ok=True)

    def _read_state(self) -> None:
        try:
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            bak = self.path.with_name("state.json.bak")
            fail(f"state.json is corrupt: {e}" + (f" (the previous good copy is {bak})" if bak.exists() else ""), 1)
        migrate_legacy_phase(self)
        migrate_state(self)

    def load(self) -> dict:
        if self._depth > 0 and self.state:
            return self.state  # inside a transaction the in-memory state is the latest, staged edits included
        if not self.exists():
            fail(f"no state at {self.path}. Run `dev_state.py init` (or interview) first.", 2)
        if self._depth == 0 and self.journal_path.exists():
            try:
                with self.lock():
                    self._recover()
            except TimeoutError:
                pass  # the writer that owns the journal is still finishing: read what is there
        self._read_state()
        return self.state

    def _stamp_state(self) -> None:
        self.state["updated_at"] = now()
        kv = kit_version()
        if kv:
            self.state["kit_version"] = kv
        try:  # cached for the status line, the session banner and the board, which read state.json directly
            lc = lifecycle(self)
            self.state["phase"], self.state["step"], self.state["reopened"] = lc["phase"], lc["step"], lc["reopened"]
        except Exception:  # noqa: BLE001 - a derived label must never stop the state from being saved
            pass

    def save(self) -> None:
        """Mark the state to be written at commit. Outside a transaction it takes one: lock, write, done."""
        if self.state.pop("needs_presence_adr", None):
            record_presence_adr(self)
        if self._depth > 0:
            self._state_dirty = True
            return
        with self.lock():
            self._recover()
            self._staged, self._pending, self._state_dirty = {}, [], True
            self._commit()

    def _append_log(self, line: str) -> None:
        self.dev.mkdir(parents=True, exist_ok=True)
        with (self.dev / "log.md").open("a", encoding="utf-8") as f:
            f.write(f"- {now()} {line}\n")

    def event(self, event: str, **fields) -> None:
        if self._depth > 0:
            self._pending.append(("event", (event, fields)))
        else:
            tel.safe_emit(self.dev, event, fields)

    def log(self, line: str) -> None:
        if self._depth > 0:
            self._pending.append(("log", f"{line}"))
        else:
            self._append_log(line)

    # ---- derived
    def tasks(self) -> dict:
        return self.state.setdefault("tasks", {})

    def milestones(self) -> dict:
        return self.state.setdefault("milestones", {})

    def milestone_order(self) -> list[str]:
        """Plan order: by release when releases are planned (a release's fixes milestone stays inside it), then by number."""
        ms = self.milestones()
        rplan = self.state.get("release_plan") or []
        if not rplan:
            return sorted(ms.keys(), key=mkey)
        idx = {m: i for i, r in enumerate(rplan) for m in r.get("milestones") or []}
        return sorted(ms.keys(), key=lambda m: (idx.get(m, len(rplan)), mkey(m)))

    def task(self, tid: str) -> dict:
        t = self.tasks().get(tid)
        if t is None:
            fail(f"unknown task {tid}")
        return t

    def new_task_id(self) -> str:
        n = int(self.state.get("next_task_id", 1))
        existing = {int(t[2:]) for t in self.tasks()}
        while n in existing:
            n += 1
        self.state["next_task_id"] = n + 1
        return f"T-{n:03d}"

    def new_question_id(self) -> str:
        path = self.dev / "open-questions.md"
        used = re.findall(rf"\b{dids.QUESTION}\b", self.read_text(path)) if self.file_exists(path) else []
        qid, self.state["next_question_id"] = dids.next_seq("question", self.state.get("next_question_id", 1), used,
                                                            (self.state.get("ids") or {}).get("retired") or [])
        return qid

    def in_progress(self) -> list[str]:
        return [t for t, v in self.tasks().items() if v["status"] == "in_progress"]

    def milestone_done(self, m: str) -> bool:
        ts = gate_tasks(self, m)
        return bool(ts) and all(v["status"] == "done" for v in ts)

    def gate_open_for(self, m: str) -> tuple[bool, str]:
        """A milestone is workable if every previous milestone has gate passed/skipped (or has no tasks), and, with
        planned releases, every earlier release is released (no milestone of R2 starts while R1 waits, §19)."""
        rel = release_of(self, m)
        if rel:
            for r in self.state.get("release_plan") or []:
                if r["id"] == rel:
                    break
                st = release_status(self, r["id"])["status"]
                if st != "released":
                    return False, f"{m} is in {rel}; {r['id']} must be released first ({st.replace('_', ' ')})"
        for prev in self.milestone_order():
            if prev == m:
                return True, ""
            gate = self.milestones()[prev].get("gate", "pending")
            has_tasks = any(v["milestone"] == prev and v["status"] != "dropped" for v in self.tasks().values())
            if has_tasks and gate == "pending":
                return False, f"gate of {prev} is pending (run qa {prev} or `gate {prev} skipped`)"
        return True, ""

    def progress(self) -> dict:
        ts = self.tasks()
        by_status = {s: 0 for s in TASK_STATUSES}
        for v in ts.values():
            by_status[v["status"]] += 1
        return {"total": len(ts), **by_status}


# --------------------------------------------------------------------------- plan.md parsing

def parse_plan(text: str) -> tuple[dict, dict]:
    """Return (milestones, tasks) parsed from plan.md following shared/conventions.md section 4."""
    milestones: dict = {}
    tasks: dict = {}
    cur_m: str | None = None
    cur_t: str | None = None
    cur_field: str | None = None
    cur_r: str | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        r = RELEASE_RE.match(line)
        if r:
            cur_r, cur_m, cur_t, cur_field = r.group(1), None, None, None
            continue
        if line.startswith("# "):
            cur_r = None
        m = MILESTONE_RE.match(line)
        if m:
            cur_m, cur_t, cur_field = m.group(1), None, None
            milestones[cur_m] = {"title": m.group(2) or cur_m, "release": cur_r}
            continue
        if cur_m is not None and cur_t is None:
            mf = MS_FIELD_RE.match(line)
            if mf:
                if mf.group(1) == "exit_check":
                    try:
                        milestones[cur_m]["exit_check"] = parse_exit_check(mf.group(2))
                    except ValueError as e:
                        raise ValueError(f"{cur_m}: {e}") from None
                elif mf.group(2):
                    milestones[cur_m]["size_reason"] = mf.group(2)
                continue
        t = TASK_RE.match(line)
        if t:
            if cur_m is None:
                raise ValueError(f"task {t.group(1)} appears before any '## Mn' milestone heading")
            cur_t, cur_field = t.group(1), None
            tasks[cur_t] = {
                "title": t.group(2), "milestone": cur_m, "type": "feature", "deps": [],
                "acceptance": [], "test_notes": "", "files": [], "plan_status": "todo",
            }
            continue
        if line.startswith("## ") or line.startswith("# "):
            cur_m, cur_t, cur_field = None, None, None  # non-milestone heading ends context
            continue
        if cur_t is None:
            continue
        f = FIELD_RE.match(line)
        if f:
            key, val = f.group(1), f.group(2)
            cur_field = key
            task = tasks[cur_t]
            if key == "deps":
                task["deps"] = [d.strip() for d in re.split(r"[,\s]+", val) if d.strip()]
            elif key == "files":
                task["files"] = [d.strip() for d in val.split(",") if d.strip()]
            elif key == "acceptance":
                task["acceptance"] = [a.strip() for a in val.split(",") if a.strip()] if val else []
            elif key == "type":
                task["type"] = val.strip() or "feature"
            elif key == "status":
                task["plan_status"] = val.strip() or "todo"
            elif key == "test_notes":
                task["test_notes"] = val
            elif key == "contract":
                task["contract"] = val  # what this task provides to others (columns, routes, field names), §4
            elif key == "consumes":
                task["consumes"] = [d.strip() for d in re.split(r"[,\s]+", val) if d.strip()]
            elif key == "shared":
                task["shared"] = val.strip().lower() not in ("", "no", "false", "0")
            elif key == "flag":
                if val.strip():
                    task["flag"] = val.strip()  # the release flag that wraps the new behaviour (§21)
            elif key == "dep_reasons":
                if val.strip():
                    task["dep_reasons"] = val.strip()  # why each dependency is needed, `T-nnn=<text>; T-mmm=<text>`, §4
            elif key in ("risk", "complexity", "uncertainty", "tier"):
                if val.strip():
                    task[key] = val.strip().lower()
            elif key in ("risk_reasons", "tier_reason"):
                if val.strip():
                    task[key] = val.strip()
            elif key == "opportunity":
                ops = [o for o in risk.parse_opportunity(val) if o != "none"]
                if ops:
                    task["opportunity"] = ops
            elif key == "tags":
                tags = sorted({x.strip().lower() for x in val.split(",") if x.strip() and x.strip().lower() != "none"})
                if tags:
                    task["tags"] = tags  # optional labels; the router's auto-tune learns per tag too (§9 "Router")
            else:
                task.setdefault("extra", {})[key] = val
            continue
        s = SUBITEM_RE.match(raw)
        if s and cur_field == "contract":
            tasks[cur_t]["contract"] = "; ".join(x for x in (tasks[cur_t].get("contract") or "", s.group(1)) if x)
            continue
        if s and cur_field == "dep_reasons":
            tasks[cur_t]["dep_reasons"] = "; ".join(x for x in (tasks[cur_t].get("dep_reasons") or "", s.group(1)) if x)
            continue
        if s and cur_field == "risk_reasons":
            tasks[cur_t]["risk_reasons"] = "; ".join(x for x in (tasks[cur_t].get("risk_reasons") or "", s.group(1)) if x)
            continue
        if s and cur_field == "acceptance":
            tasks[cur_t]["acceptance"].append(s.group(1))
            continue
        if s and cur_field == "files":
            tasks[cur_t]["files"].append(s.group(1))
    return milestones, tasks


def parse_dep_reasons(text: str | None) -> dict[str, str]:
    """`T-001=why; T-002=why` -> {id: why}. Malformed parts are ignored."""
    out: dict[str, str] = {}
    for part in (text or "").split(";"):
        k, sep, v = part.partition("=")
        if sep and k.strip():
            out[k.strip()] = v.strip()
    return out


def _paths_overlap(a: str, b: str) -> bool:
    a, b = a.strip().lstrip("./").rstrip("/"), b.strip().lstrip("./").rstrip("/")
    return bool(a and b) and (a == b or a.startswith(b + "/") or b.startswith(a + "/"))


def unjustified_deps(tasks: dict) -> list[tuple[str, str]]:
    """(task, dep) for every dependency of a pending task with no contract, no common path, no `shared` and no reason."""
    out = []
    for tid, t in tasks.items():
        if t.get("status") not in ("todo", "blocked"):
            continue
        reasons = parse_dep_reasons(t.get("dep_reasons"))
        for d in t.get("deps") or []:
            a = tasks.get(d)
            if a is None or a.get("status") == "dropped":
                continue
            if d in (t.get("consumes") or []) or a.get("shared") or d in reasons:
                continue
            if any(_paths_overlap(x, y) for x in a.get("files") or [] for y in t.get("files") or []):
                continue
            out.append((tid, d))
    return out


def critical_paths(tasks: dict) -> dict[str, dict]:
    """Per milestone: task count and the longest dependency chain inside it."""
    live = {k: v for k, v in tasks.items() if v.get("status") != "dropped"}
    memo: dict[str, list[str]] = {}

    def chain(tid: str, seen: tuple = ()) -> list[str]:
        if tid in memo:
            return memo[tid]
        best: list[str] = []
        for d in live[tid].get("deps") or []:
            if d in live and d not in seen and live[d]["milestone"] == live[tid]["milestone"]:
                c = chain(d, seen + (tid,))
                if len(c) > len(best):
                    best = c
        memo[tid] = best + [tid]
        return memo[tid]

    out: dict[str, dict] = {}
    for tid, t in live.items():
        e = out.setdefault(t["milestone"], {"tasks": 0, "critical_path": 0, "chain": []})
        e["tasks"] += 1
        c = chain(tid)
        if len(c) > e["critical_path"]:
            e["critical_path"], e["chain"] = len(c), c
    return out


def maybe_false_deps(store: "Store", milestone: str | None, batch: list[str]) -> list[dict]:
    """Pending tasks that wait only on tasks in progress through dependencies that look unjustified."""
    ts = store.tasks()
    ms = {ts[t]["milestone"] for t in batch} | {v["milestone"] for v in ts.values() if v.get("status") == "in_progress"}
    if milestone:
        ms &= {milestone}
    bad: dict[str, set[str]] = {}
    for tid, d in unjustified_deps(ts):
        bad.setdefault(tid, set()).add(d)
    out = []
    for tid, v in ts.items():
        if v.get("status") != "todo" or v["milestone"] not in ms or v.get("lane") == "hotfix":
            continue
        unmet = [d for d in v["deps"] if ts.get(d, {}).get("status") != "done"]
        if unmet and all(ts.get(d, {}).get("status") == "in_progress" and d in bad.get(tid, ()) for d in unmet):
            out.append({"task": tid, "waits_on": unmet})
    return out


def task_block(tid: str, t: dict) -> str:
    lines = [f"### {tid} {t['title']}", f"- status: {t.get('status', 'todo')}",
             "- deps: " + ", ".join(t.get("deps", [])), f"- type: {t.get('type', 'feature')}"]
    acc = t.get("acceptance", [])
    if acc:
        lines.append("- acceptance:")
        lines += [f"  - {a}" for a in acc]
    else:
        lines.append("- acceptance:")
    lines.append(f"- test_notes: {t.get('test_notes', '')}")
    lines.append("- files: " + ", ".join(t.get("files", [])))
    if t.get("dep_reasons"):
        lines.append(f"- dep_reasons: {t['dep_reasons']}")
    if t.get("flag"):
        lines.append(f"- flag: {t['flag']}")
    if t.get("source"):
        lines.append(f"- source: {t['source']}")
    if t.get("lane"):
        lines.append(f"- lane: {t['lane']}")
    lines += risk_lines(t)
    return "\n".join(lines) + "\n"


def risk_lines(t: dict) -> list[str]:
    out = []
    for k in risk.RISK_FIELDS:
        v = t.get(k)
        if v in (None, "", []):
            continue
        out.append(f"- {k}: {', '.join(v) if isinstance(v, list) else v}")
    return out


def release_for_new_milestone(store: Store, milestone: str, title: str) -> tuple[str, str] | None:
    """A milestone created at the end of plan.md (an issue opening `M<n+1> — Maintenance`, §16) falls under the last
    release heading. It needs a new one when that release was submitted for approval (or approved, or released)
    or, for maintenance, already holds the most milestones a release groups (§4). Returns (id, title) to add, or None."""
    plan = store.state.get("release_plan") or []
    if not plan:
        return None
    last = plan[-1]
    st = release_status(store, last["id"])
    maint = bool(re.search(r"\bmaintenance\b", title or "", re.I))
    full = maint and len(last.get("milestones") or []) >= RELEASE_SIZE[1]
    if st["status"] in ("in_progress", "ready_for_review") and not full and last["id"] != "R0":
        last.setdefault("milestones", []).append(milestone)
        store.milestones()[milestone]["release"] = last["id"]
        return None
    n = max(int(r["id"][1:]) for r in plan) + 1
    rid, rtitle = f"R{n}", ("Maintenance" if maint else title or f"Release {n}")
    plan.append({"id": rid, "title": rtitle, "milestones": [milestone]})
    store.milestones()[milestone]["release"] = rid
    return rid, rtitle


def append_task_to_plan(store: Store, plan_path: Path, milestone: str, m_title: str, tid: str, t: dict) -> None:
    text = store.read_text(plan_path) if store.file_exists(plan_path) else "# Implementation plan\n"
    lines = text.splitlines()
    # locate milestone section
    start = None
    for i, line in enumerate(lines):
        mm = MILESTONE_RE.match(line)
        if mm and mm.group(1) == milestone:
            start = i
            break
    if start is None:
        if lines and lines[-1].strip():
            lines.append("")
        rel = release_for_new_milestone(store, milestone, m_title)
        if rel:
            lines += [f"## {rel[0]} — {rel[1]}", ""]
        lines += [f"## {milestone} — {m_title}", "", task_block(tid, t).rstrip("\n")]
    else:
        end = len(lines)
        for j in range(start + 1, len(lines)):
            if lines[j].startswith("## "):
                end = j
                break
        # strip trailing blanks inside the section, then insert
        while end > start + 1 and not lines[end - 1].strip():
            end -= 1
        insert = ["", *task_block(tid, t).rstrip("\n").splitlines(), ""]
        lines[end:end] = insert
    store.stage(plan_path, "\n".join(lines).rstrip("\n") + "\n")


# --------------------------------------------------------------------------- commands

MAINTENANCE_RULE = "Bash(python3 -I *dev_state.py* maintenance)"


def maintenance_permission(store: Store) -> None:
    """With pause point maintenance_open preauthorized, the project's .claude/settings.local.json allows the one
    command that opens the cycle: Claude Code's auto mode refused `dev_state.py maintenance` as destructive even
    though the policy allowed it (3.34.0, hello-world run 3). Only that allow rule is added, never removed."""
    if pause_action(store.state, "maintenance_open") != "preauthorize":
        return
    try:
        import dev_perms
        added = dev_perms.apply_rules(store.root, [MAINTENANCE_RULE])
    except (ImportError, OSError, ValueError) as e:
        print(f"note: could not allow the maintenance command in .claude/settings.local.json ({e}); add "
              f"{MAINTENANCE_RULE} to permissions.allow so an unattended run can open the cycle", file=sys.stderr)
        return
    if added:
        print(f"allowed {MAINTENANCE_RULE} in .claude/settings.local.json: an unattended run opens the maintenance cycle "
              "the policy preauthorizes (new Claude Code sessions use it)")


def _after(store: Store, fn) -> None:
    store.after_commit = [*getattr(store, "after_commit", []), fn]


def cmd_init(store: Store, a: argparse.Namespace) -> None:
    _after(store, lambda: maintenance_permission(store))
    store.dev.mkdir(parents=True, exist_ok=True)
    if store.exists() and not a.force:
        store.load()
        created = False
    else:
        store.state = {
            "version": STATE_VERSION, "project": None, "language": None, "phase": "conception", "step": "interview",
            "autonomy": json.loads(json.dumps(DEFAULT_AUTONOMY)), "stack": {}, "reviews": {}, "milestones": {}, "tasks": {},
            "next_task_id": 1, "next_question_id": 1, "created_at": now(), "updated_at": now(),
        }
        created = True
    if a.project:
        store.state["project"] = a.project
    if a.language:
        store.state["language"] = a.language
    if a.stack_json:
        try:
            store.state["stack"] = json.loads(a.stack_json)
        except json.JSONDecodeError as e:
            fail(f"--stack-json is not valid JSON: {e}")
    if a.brownfield_json:
        try:
            bf = json.loads(a.brownfield_json)
        except json.JSONDecodeError as e:
            fail(f"--brownfield-json is not valid JSON: {e}")
        if not isinstance(bf, dict):
            fail("--brownfield-json must be a JSON object, e.g. {\"baseline_ref\": \"dev-kit-baseline\"}")
        if "mode" in bf and bf["mode"] not in BROWNFIELD_MODES:
            fail(f"brownfield.mode must be one of {', '.join(BROWNFIELD_MODES)}")
        if "first_milestone" in bf and (not isinstance(bf["first_milestone"], int) or isinstance(bf["first_milestone"], bool)
                                        or bf["first_milestone"] < 1):
            fail("brownfield.first_milestone must be an integer >= 1 (the number of the first milestone, e.g. 1 for M1)")
        old = store.state.get("brownfield", {})
        store.state["brownfield"] = {**old, **bf}
        if old.get("mode") == "maintenance" and bf.get("mode") in ("feature", "import"):
            # leaving maintenance: the as-built n/a reviews no longer apply to the new PRD, design and plan
            for name, r in (store.state.get("reviews") or {}).items():
                if r.get("verdict") == "n/a":
                    r.update({"verdict": "pending", "note": f"reopened: mode {old['mode']} -> {bf['mode']}", "at": now()})
                    print(f"review {name}: n/a -> pending (mode changed to {bf['mode']})")
        store.state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
        apply_presence(store.state)  # an existing project keeps dirty_tree at ask unless the user said otherwise
    if a.autonomy_json:
        try:
            patch = json.loads(a.autonomy_json)
        except json.JSONDecodeError as e:
            fail(f"--autonomy-json is not valid JSON: {e}")
        if not isinstance(patch, dict):
            fail("--autonomy-json must be a JSON object")
        auto = store.state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
        q_patch = patch.pop("quality", None)
        if q_patch is not None:
            check_autonomy_field("quality", q_patch)
        level = patch.pop("level", None)
        if level is not None:
            apply_level(store.state, level)  # preset first; explicit fields below override it
        presence = patch.pop("presence", None)
        if presence is not None:
            pr = presence if isinstance(presence, dict) else {"step": presence}
            if not isinstance(pr, dict) or set(pr) - {"step", "overrides"} or not isinstance(pr.get("overrides", {}), dict):
                fail('autonomy.presence must be a step or {"step": "<step>", "overrides": {"<point>": {"action": ...}}}')
            ov = dict(pr.get("overrides") or {})
            mov = ov.get("model_escalation")
            if mov is not None and mov not in MODEL_POLICY_MODES:
                fail(f"presence.overrides.model_escalation must be one of {', '.join(MODEL_POLICY_MODES)}")
            check_pause_policy({k: v for k, v in ov.items() if k != "model_escalation"})
            apply_presence(store.state, pr.get("step") or (auto.get("presence") or {}).get("step"), ov)
        pp_patch = patch.pop("pause_policy", None)
        mp_mode = (patch.get("model_policy") or {}).get("mode") if isinstance(patch.get("model_policy"), dict) else None
        for f in list(patch):
            if f == "ui":
                check_autonomy_field(f, patch[f])
                patch[f] = {**DEFAULT_AUTONOMY["ui"], **auto.get("ui", {}), **patch[f]}
            elif f not in ("production", "local_deploy"):
                patch[f] = check_autonomy_field(f, patch[f])
        if "production" in patch:
            check_production({**DEFAULT_AUTONOMY["production"], **auto.get("production", {}), **patch["production"]})
            patch["production"] = {**DEFAULT_AUTONOMY["production"], **auto.get("production", {}), **patch["production"]}
        if "local_deploy" in patch:
            check_local_deploy(patch["local_deploy"])
            patch["local_deploy"] = {**DEFAULT_AUTONOMY["local_deploy"], **auto.get("local_deploy", {}), **patch["local_deploy"]}
        if "cooldown" in patch:
            patch["cooldown"] = {**DEFAULT_AUTONOMY["cooldown"], **auto.get("cooldown", {}), **patch["cooldown"]}
        auto.update(patch)
        if q_patch is not None:
            merge_quality(auto.setdefault("quality", _copy(DEFAULT_AUTONOMY["quality"])), q_patch)
        if pp_patch is not None:  # a pause point set by hand is the user's exception over the presence step
            check_pause_policy(pp_patch)
            set_presence_overrides(store.state, pp_patch)
        if mp_mode is not None:
            set_presence_overrides(store.state, {"model_escalation": mp_mode})
        apply_presence(store.state)
    store.save()
    stage_gitignore(store)
    oq = store.dev / "open-questions.md"
    if not oq.exists():
        store.stage(
            oq,
            "# Open questions\n\n> Non-blocking doubts raised while working autonomously. "
            "Resolve with `/dev-kit:interview --gaps`.\n\n## Open\n"
            "| id | date | raised by | question | assumption used | impact if wrong |\n"
            "|---|---|---|---|---|---|\n\n## Resolved\n| id | resolved on | answer | ADR / task |\n|---|---|---|---|\n",
        )
    store.log("init " + ("created" if created else "updated") + f" (phase={store.state.get('phase')}, language={store.state.get('language')})")
    print(f"state {'created' if created else 'updated'} at {store.path}")


def record_baseline(store: Store, tasks: dict) -> int:
    """Initial-plan snapshot for the board's graph: first write wins, a task already recorded is never changed."""
    path = store.dev / "plan-baseline.json"
    try:
        base = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(base, dict):
            base = {}
    except (OSError, json.JSONDecodeError):
        base = {}
    added = 0
    for tid, t in tasks.items():
        live = store.tasks().get(tid) or {}
        if live.get("type") == "fix" or live.get("source"):
            continue  # added during execution (QA fix, issue): not part of the initial plan
        if tid not in base:
            base[tid] = {"milestone": t["milestone"], "title": t["title"], "deps": list(t["deps"]),
                         "type": t["type"], "recorded_at": now()}
            added += 1
    if added:
        store.stage(path, json.dumps(base, indent=1, ensure_ascii=False) + "\n")
    return added


def plan_releases(text: str, milestones: dict) -> tuple[list[dict], list[str]]:
    """The planned releases of plan.md in order ({id, title, milestones}) and the grouping problems found."""
    out: list[dict] = []
    problems: list[str] = []
    for line in text.splitlines():
        r = RELEASE_RE.match(line.rstrip())
        if r:
            if any(x["id"] == r.group(1) for x in out):
                problems.append(f"release {r.group(1)} is declared twice")
                continue
            out.append({"id": r.group(1), "title": r.group(2) or r.group(1), "milestones": []})
    for m, info in milestones.items():
        rel = next((x for x in out if x["id"] == info.get("release")), None)
        if rel is not None:
            rel["milestones"].append(m)
    if out:
        loose = [m for m, info in milestones.items() if not info.get("release")]
        if loose:
            problems.append(f"milestones outside any release: {', '.join(loose)} (put them under a '## R<n>' heading)")
        for x in out:
            n = len(x["milestones"])
            if not n:
                problems.append(f"release {x['id']} has no milestone")
            elif n > RELEASE_SIZE[1] and x["id"] != "R0":
                problems.append(f"release {x['id']} has {n} milestones; aim for {RELEASE_SIZE[0]} to {RELEASE_SIZE[1]} so its review stays short")
    return out, problems


# ---------------------------------------------------------------- ids (conventions.md §3, dev_ids.py)

def milestone_has_history(store: Store, m: str) -> bool:
    """A milestone id with history (a gate run, a QA folder, a branch, work started) is never renamed."""
    ms = store.milestones().get(m)
    if ms is not None and (ms.get("gate", "pending") != "pending" or ms.get("qa_runs") or ms.get("frozen")):
        return True
    if any(v.get("milestone") == m and (v.get("status") != "todo" or v.get("started_at")) for v in store.tasks().values()):
        return True
    if (store.dev / "qa" / m).exists():
        return True
    return bool(_git(store, "rev-parse", "--verify", "--quiet", f"refs/heads/dev-kit/{m}"))


def task_has_history(store: Store, t: str) -> bool:
    v = store.tasks().get(t)
    return bool(v) and (v.get("status") != "todo" or bool(v.get("started_at") or v.get("commit")))


def release_has_history(store: Store, r: str) -> bool:
    return bool((store.state.get("release_state") or {}).get(r)) or any(
        x.get("release") == r for x in store.state.get("releases") or [])


def id_registry(store: Store) -> dict:
    """`ids` in state: `legacy` (non-canonical ids kept because they have history) and `retired` (old ids of renamed
    items, never given again)."""
    reg = store.state.setdefault("ids", {})
    reg.setdefault("legacy", [])
    reg.setdefault("retired", [])
    return reg


def _heading_title(rest: str) -> str:
    return re.sub(r"^\s*[—–:.)-]+\s*", "", rest or "").strip()


def plan_ids_fix(store: Store, text: str) -> tuple[str, list[str], list[str], list[str], list[str]]:
    """Make the ids of plan.md canonical and unique (conventions §3), in memory. Returns (text, changes, errors,
    warnings, legacy): a repeated `## M<n>` (numbering restarted per release), `## R<n>` or `### T-nnn` keeps its id
    once (where work started, else the first) and the others get the next free number; `M01`, `m1`, `Milestone 1`,
    `Release 2`, `T-1` become canonical; `## M1: Title` becomes `## M1 — Title`. An id with history is never renamed:
    a non-canonical one is kept as legacy, and a repeated one whose copies both started is an error to repair by hand."""
    st_ms, st_ts = store.milestones(), store.tasks()
    reg = (store.state.get("ids") or {})
    legacy_ok, retired = set(reg.get("legacy") or []), list(reg.get("retired") or [])
    first = int((store.state.get("brownfield") or {}).get("first_milestone") or 1)
    lines = text.split("\n")
    heads: list[dict] = []
    cur_r = cur_m = None
    for i, line in enumerate(lines):
        s = line.rstrip()
        r, m, t = RELEASE_RE.match(s), MILESTONE_RE.match(s), TASK_RE.match(s)
        if r:
            cur_r, cur_m = r.group(1), None
            heads.append({"kind": "release", "id": r.group(1), "title": r.group(2), "line": i, "parsed": True})
        elif m:
            cur_m = len(heads)
            heads.append({"kind": "milestone", "id": m.group(1), "title": m.group(2), "line": i, "parsed": True,
                          "release": cur_r, "tasks": []})
        elif t:
            heads.append({"kind": "task", "id": t.group(1), "title": t.group(2), "line": i, "parsed": True, "ms": cur_m})
            if cur_m is not None:
                heads[cur_m]["tasks"].append(t.group(1))
        elif s.startswith("## "):
            near = dids.NEAR_HEADING.match(s)
            if near and not (near.group("r") and near.group("sub")):
                kind = "milestone" if (near.group("m") or near.group("mword")) else "release"
                cand = dids.canonical(kind, s[3:near.end("sub") if near.group("sub") else near.end("n")].strip())
                if cand:
                    if kind == "release":
                        cur_r, cur_m = cand, None
                    else:
                        cur_m = len(heads)
                    heads.append({"kind": kind, "id": None, "cand": cand, "title": _heading_title(s[near.end():]),
                                  "line": i, "parsed": False, "release": cur_r, "tasks": []})
                    continue
            cur_m = None
            if s.startswith("# "):
                cur_r = None
        elif s.startswith("# "):
            cur_r = cur_m = None
    taken = {"milestone": set(st_ms) | set(retired), "release": set(), "task": set(st_ts) | set(retired)}
    taken["release"] |= {x["id"] for x in store.state.get("release_plan") or []} | set((store.state.get("release_state") or {}))
    taken["release"] |= {x.get("release") for x in store.state.get("releases") or [] if x.get("release")}
    for h in heads:
        if h["id"]:
            taken[h["kind"]].add(h["id"])

    def fresh(kind: str) -> str:
        if kind == "milestone":
            nid = dids.next_milestone(taken["milestone"], first=first)
        elif kind == "release":
            nid = dids.next_release(taken["release"])
        else:
            nid, _ = dids.next_seq("task", store.state.get("next_task_id", 1), taken["task"])
        taken[kind].add(nid)
        return nid

    history = {"milestone": lambda x: milestone_has_history(store, x), "release": lambda x: release_has_history(store, x),
               "task": lambda x: task_has_history(store, x)}
    changes, errors, warnings, legacy = [], [], [], []
    renames: dict[int, str] = {}   # index in heads -> new id
    whole: dict[str, str] = {}     # non-canonical id -> canonical, rewritten everywhere in the text
    for kind in ("release", "milestone", "task"):
        groups: dict[str, list[int]] = {}
        for k, h in enumerate(heads):
            if h["kind"] == kind and h["id"]:
                groups.setdefault(h["id"], []).append(k)
        for hid, idx in groups.items():
            if len(idx) > 1:
                if kind == "milestone":
                    started = [k for k in idx if any(task_has_history(store, t) for t in heads[k]["tasks"])]
                elif kind == "task" and history[kind](hid):
                    # the copy the state already holds is the one with the same title (and milestone, when known)
                    rec = st_ts.get(hid) or {}
                    started = [k for k in idx if heads[k]["title"] == rec.get("title")] or idx
                    if len(started) > 1:
                        ms_of = {k: heads[heads[k]["ms"]]["id"] if heads[k]["ms"] is not None else None for k in started}
                        started = [k for k in started if ms_of[k] == rec.get("milestone")] or started
                else:
                    started = idx if history[kind](hid) else []
                if len(started) > 1 or (kind == "release" and started):
                    errors.append(f"{hid} appears {len(idx)} times in plan.md and work already started under it; "
                                  "give the copies their own ids by hand (/dev-kit:debug shows the state)")
                    continue
                keep = started[0] if started else idx[0]
                for k in idx:
                    if k != keep:
                        renames[k] = fresh(kind)
            elif not dids.is_canonical(kind, hid):
                if hid in legacy_ok:
                    continue
                if history[kind](hid):
                    legacy.append(hid)
                    warnings.append(f"{hid} is not in the canonical form ({dids.canonical(kind, hid) or '?'}) but has history: "
                                    "kept as a legacy id")
                    continue
                c = dids.canonical(kind, hid)
                nid = c if c and c not in taken[kind] else fresh(kind)
                taken[kind].add(nid)
                renames[idx[0]] = nid
                whole[hid] = nid
    for k, h in enumerate(heads):
        if not h["parsed"]:
            nid = h["cand"] if h["cand"] not in taken[h["kind"]] else fresh(h["kind"])
            taken[h["kind"]].add(nid)
            renames[k] = nid
    if errors:
        return text, [], errors, warnings, legacy
    for k, h in enumerate(heads):
        line = lines[h["line"]]
        nid = renames.get(k)
        if h["kind"] == "task":
            if nid:
                lines[h["line"]] = f"### {nid} {h['title']}"
                changes.append(f"{h['id']} → {nid} ({h['title'][:40]})")
            continue
        title = _heading_title(h["title"])
        cosmetic = h["parsed"] and h["title"] != title
        if nid or cosmetic:
            lines[h["line"]] = f"## {nid or h['id']}" + (f" — {title}" if title else "")
            old = h["id"] or line[3:].strip()
            where = f" in {h['release']}" if h["kind"] == "milestone" and h.get("release") else ""
            changes.append(f"{old}{where} → {nid}" if nid else f"heading of {h['id']}: {line.strip()} → {lines[h['line']].strip()}")
    out = "\n".join(lines)
    for old, new in whole.items():
        out = re.sub(rf"(?<![\w.-]){re.escape(old)}(?![\w.-])", new, out)
    # milestones in plan order should go up (a release's fixes milestone M<k>.<i> sits after M<k>)
    seen: list[str] = []
    for line in out.split("\n"):
        m = MILESTONE_RE.match(line.rstrip())
        if m:
            seen.append(m.group(1))
    for a_, b_ in zip(seen, seen[1:]):
        if dids.mkey(b_) < dids.mkey(a_):
            warnings.append(f"{b_} comes after {a_} in plan.md; milestones are numbered in the order they run")
    return out, changes, errors, warnings, legacy


def apply_plan_ids(store: Store, plan_path: Path, text: str) -> tuple[str, list[str], list[str]]:
    """Run plan_ids_fix inside sync-plan: refuse on errors; otherwise keep a backup, write the fixed plan, retire the
    old ids, record an ADR and make review plan stale. Returns (text, notices, warnings)."""
    fixed, changes, errors, warnings, legacy = plan_ids_fix(store, text)
    if errors:
        fail("ids: " + "; ".join(errors))
    reg = id_registry(store) if (changes or legacy) else None
    if legacy:
        reg["legacy"] = sorted(set(reg["legacy"]) | set(legacy), key=lambda x: (dids.number(x), x))
    if not changes:
        return text, [], warnings
    try:
        bdir = store.dev / "backup"
        bdir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        (bdir / f"plan-ids-{stamp}.md").write_text(text, encoding="utf-8")
    except OSError:
        pass
    for c in changes:
        old = c.split(" ", 1)[0]
        if (dids.is_id("milestone", old) or dids.is_id("task", old)) and old not in reg["retired"] and " → " in c \
                and not old.startswith("heading"):
            if old not in fixed.split():  # a repeated id keeps one copy: only an id gone from the plan retires
                reg["retired"].append(old)
                if dids.is_id("milestone", old) and not milestone_has_history(store, old):
                    store.milestones().pop(old, None)
                elif dids.is_id("task", old) and not task_has_history(store, old):
                    store.tasks().pop(old, None)
    store.stage(plan_path, fixed)
    adr = append_adr(store, "Plan ids made canonical and unique", [
        "- context: ids are global and continuous, never restarted per release, never reused (conventions.md §3).",
        "- decision: " + "; ".join(changes) + ".",
        f"- consequences: review plan is stale until the new numbering is reviewed; the plan before it is in .dev/backup/."])
    revs = store.state.setdefault("reviews", {})
    if (revs.get("plan") or {}).get("verdict") == "pass":
        revs["plan"]["stale_reason"] = "plan ids renumbered by sync-plan"
    store.event("ids", transition="fix", count=len(changes))
    store.log(f"ids fixed ({adr}): " + "; ".join(changes))
    return fixed, [f"ids renumbered ({adr}): " + "; ".join(changes),
                   "review the new numbering with /dev-kit:review plan (now stale)"], warnings


def state_id_problems(store: Store) -> list[str]:
    """Ids in state that break the rules (conventions §3): non-canonical and not legacy, counters behind the ids."""
    out = []
    legacy = set((store.state.get("ids") or {}).get("legacy") or [])
    for kind, rows in (("milestone", store.milestones()), ("task", store.tasks()), ("issue", issues(store))):
        for k in rows:
            if not dids.is_canonical(kind, k) and k not in legacy:
                out.append(f"{k}: not a canonical {kind} id ({dids.canonical(kind, k) or 'no canonical form'})")
    for kind, key, rows in (("task", "next_task_id", store.tasks()), ("issue", "next_issue_id", issues(store))):
        top = max([dids.number(x) for x in rows if dids.is_id(kind, x)] + [0])
        if rows and int(store.state.get(key, 1)) <= top:
            out.append(f"{key} is {store.state.get(key, 1)} but {dids.fmt(kind, top)} exists (the next id skips it)")
    return out


def next_ids(store: Store, kind: str, count: int) -> list[str]:
    """The next free ids of a kind, without taking them (plan writes them; sync-plan records them)."""
    reg = store.state.get("ids") or {}
    retired = reg.get("retired") or []
    plan = store.dev / "plan.md"
    text = store.read_text(plan) if store.file_exists(plan) else ""
    pm, pt = (parse_plan(text) if text else ({}, {}))
    out: list[str] = []
    if kind == "milestone":
        used = set(store.milestones()) | set(pm)
        first = int((store.state.get("brownfield") or {}).get("first_milestone") or 1)
        for _ in range(count):
            out.append(dids.next_milestone(used | set(out), retired, first))
    elif kind == "release":
        used = {x["id"] for x in store.state.get("release_plan") or []} | set(store.state.get("release_state") or {})
        used |= {r.group(1) for r in (RELEASE_RE.match(ln) for ln in text.splitlines()) if r}
        for _ in range(count):
            out.append(dids.next_release(used | set(out), retired))
    else:
        used = {"task": set(store.tasks()) | set(pt), "issue": set(issues(store))}[kind]
        key = {"task": "next_task_id", "issue": "next_issue_id"}[kind]
        n = store.state.get(key, 1)
        for _ in range(count):
            nid, n = dids.next_seq(kind, n, used | set(out), retired)
            out.append(nid)
    return out


def cmd_ids(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if a.action == "next":
        if a.kind not in ("milestone", "release", "task", "issue"):
            fail("ids next takes milestone, release, task or issue")
        print("\n".join(next_ids(store, a.kind, max(1, int(a.count or 1)))))
        return
    if a.action == "fix":
        return cmd_sync_plan(store, argparse.Namespace(plan=None))
    plan = store.dev / "plan.md"
    text = store.read_text(plan) if store.file_exists(plan) else ""
    _, changes, errors, warnings, legacy = plan_ids_fix(store, text) if text else ("", [], [], [], [])
    state_p = state_id_problems(store)
    rep = {"ok": not errors and not changes and not state_p, "errors": errors, "would_change": changes,
           "warnings": warnings, "state": state_p, "legacy": sorted(set((store.state.get("ids") or {}).get("legacy") or []) | set(legacy)),
           "retired": (store.state.get("ids") or {}).get("retired") or []}
    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        for e in errors:
            print(f"error: {e}")
        for c in changes:
            print(f"sync-plan will renumber: {c}")
        for w in warnings + state_p:
            print(f"warning: {w}")
        if rep["ok"]:
            print("ids ok")
    if errors:
        sys.exit(1)


def sync_plan_text(store: Store, text: str) -> tuple[dict, tuple[int, int, int], list[str]]:
    """Bring state in line with plan.md text, in memory: milestones and tasks added or updated (never status), each
    task's position in the plan as `seq` (the order `next` follows within a milestone). Returns the parsed tasks,
    the counts (milestones added, tasks added, tasks updated) and the problems found. Raises ValueError."""
    milestones, tasks = parse_plan(text)
    rplan, rel_problems = plan_releases(text, milestones)
    added_m = added_t = updated_t = 0
    # exit_check (§4): required on a new milestone of a plan that already uses it (a 3.0 plan); a milestone without
    # one in an older plan only warns, and its gate does not ask for `exit: pass` until it is annotated
    v3 = bool(store.state.get("exit_checks")) or any(i.get("exit_check") for i in milestones.values())
    exit_problems = []
    released = {x for r in store.state.get("releases") or [] for x in r.get("milestones") or []}
    turning_on = v3 and not store.state.get("exit_checks")
    lacking = []
    for m, info in milestones.items():
        if info.get("exit_check") or exit_exempt(m, info["title"]):
            continue
        if m in released or (store.milestones().get(m) or {}).get("gate") in ("passed", "skipped"):
            continue  # closed: nothing left to check
        if v3 and m not in store.milestones():
            raise ValueError(f"{m} has no exit_check: add `exit_check: e2e: <test>; cmd: <command>; acs: AC-n` "
                             "below its goal (conventions.md §4)")
        lacking.append(m)
        exit_problems.append(f"{m}: no exit_check; its gate checks only the tasks (/dev-kit:plan --annotate-exit proposes one)")
    if turning_on and lacking:
        exit_problems.insert(0, f"exit checks are now on for the whole project: every gate also needs the hard floor recorded, "
                                f"and these open milestones have no exit_check: {', '.join(lacking)} (annotate them all with "
                                "/dev-kit:plan --annotate-exit)")
    if v3:
        store.state["exit_checks"] = True
    for m, info in milestones.items():
        if m not in store.milestones():
            store.milestones()[m] = {"title": info["title"], "gate": "pending", "qa_runs": 0}
            added_m += 1
        else:
            store.milestones()[m]["title"] = info["title"]
        for k in ("exit_check", "size_reason"):
            if info.get(k):
                store.milestones()[m][k] = info[k]
            else:
                store.milestones()[m].pop(k, None)
        if info.get("release"):
            store.milestones()[m]["release"] = info["release"]
        else:
            store.milestones()[m].pop("release", None)
    if rplan:
        store.state["release_plan"] = rplan
    else:
        store.state.pop("release_plan", None)
    max_id = int(store.state.get("next_task_id", 1)) - 1
    for seq, (tid, t) in enumerate(tasks.items(), 1):
        t["seq"] = seq
        max_id = max(max_id, int(tid[2:]))
        if tid in store.tasks():
            cur = store.tasks()[tid]
            for k in ("title", "milestone", "type", "deps", "acceptance", "test_notes", "files", "seq"):
                cur[k] = t[k]
            for k in ("contract", "consumes", "shared", "dep_reasons", "flag", "tags") + risk.RISK_FIELDS:
                if k in t:
                    cur[k] = t[k]
                elif k == "tier" and isinstance(cur.get("tier"), dict):
                    continue  # the tier recorded at start (with its first attempt), not a plan override
                else:
                    cur.pop(k, None)
            updated_t += 1
        else:
            store.tasks()[tid] = {
                "title": t["title"], "milestone": t["milestone"], "type": t["type"],
                "status": "todo", "deps": t["deps"], "acceptance": t["acceptance"],
                "test_notes": t["test_notes"], "files": t["files"], "commit": None,
                "blocked_reason": None, "source": None, "started_at": None, "done_at": None, "seq": t["seq"],
                **{k: t[k] for k in ("contract", "consumes", "shared", "dep_reasons", "flag", "tags") + risk.RISK_FIELDS if k in t},
            }
            added_t += 1
    store.state["next_task_id"] = max_id + 1
    # validate deps and types
    problems = []
    for tid, t in store.tasks().items():
        if t["type"] not in TASK_TYPES:
            problems.append(f"{tid}: unknown type '{t['type']}'")
        for d in t["deps"]:
            if d not in store.tasks():
                problems.append(f"{tid}: dependency {d} does not exist")
        for d in t.get("consumes") or []:
            if d not in store.tasks():
                problems.append(f"{tid}: consumes {d}, which does not exist")
            elif d not in t["deps"]:
                problems.append(f"{tid}: consumes {d} but does not depend on it (add it to deps)")
        for d in parse_dep_reasons(t.get("dep_reasons")):
            if d not in t["deps"]:
                problems.append(f"{tid}: dep_reasons explains {d}, which is not in deps")
        if t["milestone"] not in store.milestones():
            problems.append(f"{tid}: milestone {t['milestone']} not declared")
        problems += risk.check_risk_fields(tid, t)
        fs = [str(f) for f in t.get("files") or []]
        import dev_fence  # noqa: PLC0415 - only for its test-path pattern
        if fs and t.get("acceptance") and t.get("status") == "todo" and t.get("type") in ("feature", "fix") \
                and not any(dev_fence.TEST_PATH.search(f) for f in fs):
            problems.append(f"{tid}: no test file in files: list the test that proves its ACs (e.g. tests/test_x.py); the "
                            "fence lets the implementer write only listed tests and tests named after a listed file")
    problems += flag_problems(store)
    return tasks, (added_m, added_t, updated_t), rel_problems + exit_problems + problems + size_problems(store, milestones)


def milestone_size_cfg(state: dict) -> dict:
    return {**DEFAULT_AUTONOMY["milestone_size"], **((state.get("autonomy") or {}).get("milestone_size") or {})}


def milestone_load(store: Store, m: str) -> dict:
    """Size of a milestone as §4 counts it: planned tasks + the buffer slots it reserves + the cool-down tasks."""
    planned = sum(1 for v in store.tasks().values() if v["milestone"] == m and v.get("status") != "dropped"
                  and not str(v.get("source") or "").startswith(("issue:", "qa/", "hard_floor:")))
    buf = buffer_info(store, m)["capacity"] if planned else 0
    cd = {**DEFAULT_AUTONOMY["cooldown"], **(store.state.get("autonomy", {}).get("cooldown") or {})}
    cool = int(cd.get("max_tasks") or 0) if cd.get("enabled") and m != (store.milestone_order() or [None])[0] else 0
    return {"planned": planned, "buffer": buf, "cooldown": cool, "total": planned + buf + cool}


def size_problems(store: Store, milestones: dict) -> list[str]:
    """Milestones outside autonomy.milestone_size with no `size_reason:` (a warning, never a refusal)."""
    cfg = milestone_size_cfg(store.state)
    out = []
    for m, info in milestones.items():
        if info.get("size_reason") or exit_exempt(m, info["title"]):
            continue
        ld = milestone_load(store, m)
        if ld["planned"] and not cfg["min"] <= ld["total"] <= cfg["max"]:
            parts = f"{ld['planned']} planned + {ld['buffer']} buffer" + (f" + {ld['cooldown']} cool-down" if ld["cooldown"] else "")
            out.append(f"{m}: size {ld['total']} ({parts}) is outside {cfg['min']}-{cfg['max']}; split or merge it, "
                       "or add `size_reason: <why>` below its heading")
    return out


def cmd_sync_plan(store: Store, a: argparse.Namespace) -> None:
    store.load()
    plan_path = Path(a.plan) if a.plan else store.dev / "plan.md"
    if not plan_path.exists():
        fail(f"plan not found: {plan_path}")
    text = plan_path.read_text(encoding="utf-8")
    text, id_notices, id_warnings = apply_plan_ids(store, plan_path, text)
    mig = migrate_releases(store, text)
    notices: list[str] = []
    legacy = bool(store.state.get("needs_release_migration") or store.state.get("releases")
                  or any(v.get("status") != "todo" for v in store.tasks().values()))
    if mig and not legacy:
        text, groups = mig
        store.stage(plan_path, text)
        notices.append("plan.md had no `## R<n>`: every milestone now belongs to a planned release (" + " · ".join(groups)
                       + "); /dev-kit:plan groups them")
    elif mig:
        text, groups = mig
        store.stage(plan_path, text)
        adr = append_adr(store, "Migration to planned releases", [
            "- context: dev-kit 3.0 has one model: every milestone belongs to a planned release, and every release waits for the "
            "user's approval before production (conventions.md §19).",
            "- decision: " + "; ".join(groups) + ".",
            "- consequences: review plan is stale until the grouping is reviewed; the next passed plan review opens the "
            "Confirm plan checkpoint, and no milestone that has not started begins until it is confirmed."])
        revs = store.state.setdefault("reviews", {})
        if (revs.get("plan") or {}).get("verdict") == "pass":
            revs["plan"]["stale_reason"] = "planned releases added by the 3.0 migration"
        store.state.pop("needs_release_migration", None)
        notices.append(f"migrated to planned releases ({adr}): " + " · ".join(groups))
        notices.append("review the grouping with /dev-kit:review plan (now stale); when it passes, Confirm plan holds every "
                       "milestone not started yet until you confirm it (the review's question)")
        store.event("migration", transition="releases")
    if store.state.pop("needs_gitignore", None) and stage_gitignore(store):
        notices.append("updated .dev/.gitignore: machine-local files are ignored (your own rules were kept)")
        tracked = _git(store, "ls-files", "--", ".dev/telemetry.jsonl", ".dev/tips-seen.json", ".dev/costs") or ""
        if tracked:
            notices.append("still tracked by git, now ignored: " + ", ".join(tracked.split()) + " (`git rm --cached` them to stop versioning)")
    try:
        tasks, (added_m, added_t, updated_t), problems = sync_plan_text(store, text)
    except ValueError as e:
        fail(str(e))
    problems = id_warnings + problems
    made = ensure_flags(store)
    if made:
        notices.append("release flags created (off): " + ", ".join(made))
    for name, f in sorted((store.state.get("flags") or {}).items()):
        if f.get("cleanup_task") == "pending":
            f.pop("cleanup_task")
            tid = flag_cleanup_task(store, f["release"])
            if tid:
                notices.append(f"{tid}: Remove flag {name} (its release is out)")
    store.save()
    record_baseline(store, tasks)
    store.log(f"sync-plan +{added_m} milestones, +{added_t} tasks, ~{updated_t} updated")
    print(f"synced: {added_m} new milestones, {added_t} new tasks, {updated_t} updated")
    for x in notices:
        print(f"migration: {x}")
    for x in id_notices:
        print(f"ids: {x}")
    if problems:
        print("warnings:\n  " + "\n  ".join(problems))


def plan_order(ts: dict, tid: str) -> tuple[int, int]:
    """Position of a task in plan.md (seq, set by sync-plan), then its id: a task added after the last sync sits
    at the end of its milestone section, and so comes after the synced ones."""
    seq = ts[tid].get("seq")
    return (seq if isinstance(seq, int) else 10 ** 6, int(tid[2:]))


def pick_next(store: Store, milestone: str | None) -> tuple[str | None, str]:
    ts = store.tasks()
    if not ts:
        return None, "no tasks; run plan then sync-plan"
    if all(v["status"] in FINISHED for v in ts.values()):
        return None, "all tasks done"
    order = store.milestone_order()
    if milestone:
        if milestone not in store.milestones():
            return None, f"unknown milestone {milestone}"
        order = [milestone]
    # hotfix lane: expedite work runs first and ignores pending gates (conventions.md §15)
    hot = [t for t, v in ts.items() if v.get("lane") == "hotfix" and v["status"] == "todo"
           and v["milestone"] in order and all(ts.get(d, {}).get("status") == "done" for d in v["deps"])]
    if hot:
        return sorted(hot, key=lambda t: int(t[2:]))[0], ""
    for m in order:
        pending = {t: v for t, v in ts.items() if v["milestone"] == m and v["status"] not in FINISHED}
        if not pending:
            continue
        ok, why = store.gate_open_for(m)
        ahead = None
        if not ok:
            ahead = ahead_branch(store, m)
            if not ahead:
                return None, why
        if checkpoint_pending(store, "plan") and not any(v["milestone"] == m and v["status"] in ("done", "in_progress") for v in ts.values()):
            return None, f"{m} waits for the plan's confirmation (Needs you › Confirm plan, §19)"
        ready = [
            t for t, v in pending.items()
            if v["status"] == "todo" and all(ts.get(d, {}).get("status") == "done" for d in v["deps"])
            and (not ahead or ahead_ok(store, t, ahead))
        ]
        if ahead and not ready:
            return None, why + f" (nothing of {m} can run ahead on {ahead['branch']})"
        if not ready:
            blocked = [t for t, v in pending.items() if v["status"] == "blocked"]
            inprog = [t for t, v in pending.items() if v["status"] == "in_progress"]
            if inprog:
                return None, f"task {inprog[0]} is in_progress in {m}; finish it (done/block) first"
            if blocked:
                return None, f"only blocked tasks remain in {m}: {', '.join(blocked)}"
            return None, f"no ready task in {m} (unsatisfied dependencies)"
        ready.sort(key=lambda t: (0 if ts[t].get("lane") == "cooldown" else 1, 0 if ts[t]["type"] == "fix" else 1, plan_order(ts, t)))
        return ready[0], ""
    return None, "nothing to do"


# Files that make tasks run one at a time (implement --parallel): registries, barrels, migration heads, manifests.
SERIAL_FILES = re.compile(r"(^|/)(package(-lock)?\.json|pnpm-lock\.yaml|yarn\.lock|requirements[^/]*\.txt|pyproject\.toml|"
                          r"poetry\.lock|uv\.lock|Cargo\.(toml|lock)|go\.(mod|sum)|Gemfile(\.lock)?|__init__\.py|"
                          r"index\.(t|j)sx?|routes?\.(t|j)sx?|urls\.py|CHANGELOG\.md|README\.md)$|(^|/)(migrations?|alembic)/")


def critical_tail(tasks: dict) -> dict[str, int]:
    """For each unfinished task, the length of the longest chain of unfinished tasks that waits on it (itself
    included): the task that unblocks the longest chain goes first, so a milestone's critical path never waits
    for side work (implement --parallel)."""
    live = {k: v for k, v in tasks.items() if v.get("status") not in FINISHED}
    dependents: dict[str, list[str]] = {}
    for k, v in live.items():
        for d in v.get("deps") or []:
            if d in live:
                dependents.setdefault(d, []).append(k)
    memo: dict[str, int] = {}

    def tail(t: str, seen: frozenset) -> int:
        if t in memo:
            return memo[t]
        best = max((tail(c, seen | {t}) for c in dependents.get(t, []) if c not in seen), default=0)
        memo[t] = best + 1
        return memo[t]

    return {k: tail(k, frozenset()) for k in live}


def _is_serial(t: dict) -> bool:
    fs = t.get("files") or []
    return (not fs) or bool(t.get("shared")) or any(SERIAL_FILES.search(f) for f in fs)


def pick_batch(store: Store, milestone: str | None, n: int) -> tuple[list[str], str]:
    """Up to n ready tasks that can run in parallel: no shared files between them or with a task already running
    (a rolling pool refills free slots while others run), at most one that touches a serialising file (SERIAL_FILES,
    or `shared` in the plan) or lists no files, counting the running ones, hotfixes alone. Among the ready ones: the
    cool-down lane, then fix tasks, then the task with the longest chain waiting on it (critical path first), then
    plan order."""
    first, why = pick_next(store, milestone)
    if first is None:
        return [], why
    ts = store.tasks()
    t0 = ts[first]
    m = t0["milestone"]
    running = [k for k, v in ts.items() if v.get("status") == "in_progress"]
    files = {f for k in running for f in ts[k].get("files") or []}
    serial_used = any(_is_serial(ts[k]) for k in running)
    if t0.get("lane") == "hotfix":
        return ([first], "") if not running else ([], f"hotfix {first} runs alone: wait for {', '.join(running)} to land")
    ahead = ahead_branch(store, m) if not store.gate_open_for(m)[0] else None
    ready = [t for t, v in ts.items() if v["milestone"] == m and v["status"] == "todo" and v.get("lane") != "hotfix"
             and all(ts.get(d, {}).get("status") == "done" for d in v["deps"]) and (not ahead or ahead_ok(store, t, ahead))]
    tail = critical_tail(ts)
    ready.sort(key=lambda t: (0 if ts[t].get("lane") == "cooldown" else 1, 0 if ts[t]["type"] == "fix" else 1, -tail.get(t, 1),
                              plan_order(ts, t)))
    if n <= 1 and not running:
        return ready[:1], ""
    chosen = []
    for t in ready:
        fs = set(ts[t].get("files") or [])
        serial = _is_serial(ts[t])
        if fs & files or (serial and serial_used):
            continue
        chosen.append(t)
        files |= fs
        serial_used = serial_used or serial
        if len(chosen) >= n:
            break
    if not chosen:
        return [], f"the ready tasks share files with the running ones ({', '.join(running)}): wait for one to land"
    return chosen, ""


PARALLEL_MIN, PARALLEL_MAX, PARALLEL_DEFAULT = 1, 6, 3  # implementers at once (`next --batch auto` = the default)


def cmd_next(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if getattr(a, "batch", None) is not None:
        if a.batch == "auto":
            a.batch = PARALLEL_DEFAULT
        else:
            try:
                a.batch = int(a.batch)
            except ValueError:
                fail("--batch takes a number or auto")
            if a.batch < 1:
                fail("--batch must be 1 or more")
        batch, why = pick_batch(store, a.milestone, a.batch)
        maybe = maybe_false_deps(store, a.milestone, batch) if len(batch) < a.batch else []
        hint = [f"maybe false dependency: {m['task']} waits only on {', '.join(m['waits_on'])} (in progress); review it before waiting" for m in maybe]
        if not batch:
            if a.json:
                print(json.dumps({"tasks": [], "reason": why, **({"maybe_false_deps": maybe} if maybe else {})}))
            else:
                print(f"no task available: {why}")
                print("\n".join(hint))
            sys.exit(3)
        if a.json:
            m0 = store.tasks()[batch[0]]["milestone"]
            ah = None if store.gate_open_for(m0)[0] else ahead_branch(store, m0)
            tail = critical_tail(store.tasks())
            running = [k for k, v in store.tasks().items() if v.get("status") == "in_progress"]
            print(json.dumps({"tasks": [{"task": t, **store.tasks()[t], "critical_tail": tail.get(t, 1)} for t in batch],
                              "batch_size": a.batch, "running": running, **({"maybe_false_deps": maybe} if maybe else {}),
                              **({"branch": ah["branch"], "ahead_of": ah["waits_for"]} if ah else {})}, ensure_ascii=False))
        else:
            for t in batch:
                v = store.tasks()[t]
                print(f"{t} [{v['milestone']}] ({v['type']}) {v['title']}" + (f" · files: {', '.join(v['files'])}" if v["files"] else ""))
            if hint:
                print("\n".join(hint))
        return
    tid, why = pick_next(store, a.milestone)
    if tid is None:
        if a.json:
            print(json.dumps({"task": None, "reason": why}))
        else:
            print(f"no task available: {why}")
        sys.exit(3)
    t = store.tasks()[tid]
    ah = None if store.gate_open_for(t["milestone"])[0] else ahead_branch(store, t["milestone"])
    if a.json:
        print(json.dumps({"task": tid, **t, **({"branch": ah["branch"], "ahead_of": ah["waits_for"]} if ah else {})}, ensure_ascii=False))
    else:
        print(f"{tid} [{t['milestone']}] ({t['type']}) {t['title']}" + (f" · ahead on {ah['branch']}" if ah else ""))
        if t["acceptance"]:
            print("  acceptance: " + " | ".join(t["acceptance"]))
        if t["test_notes"]:
            print("  test_notes: " + t["test_notes"])
        if t["files"]:
            print("  files: " + ", ".join(t["files"]))


def cmd_start(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if getattr(a, "resume", False):
        resume_task(store, a.task, a.force)
        return
    start_task(store, a.task, a.force)


def start_task(store: Store, tid: str, force: bool, keep_started: bool = False, via: str | None = None) -> dict | None:
    """in_progress, with the task's tier and route recorded. `keep_started` keeps the first start of a task resumed
    from an earlier attempt (its execution time counts from there); `via` names the command that started it."""
    a = argparse.Namespace(task=tid, force=force)
    t = store.task(a.task)
    if t["status"] in FINISHED:
        fail(f"{a.task} is already {t['status']}")
    if t["status"] == "in_progress":
        print(f"{a.task} already in_progress")
        return None
    others = [x for x in store.in_progress() if x != a.task]
    if others and not a.force:
        fail(f"{others[0]} is already in_progress; finish it or use --force for parallel work")
    unmet = [d for d in t["deps"] if store.tasks().get(d, {}).get("status") != "done"]
    if unmet and not a.force:
        fail(f"{a.task} has unmet dependencies: {', '.join(unmet)}")
    ok, why = store.gate_open_for(t["milestone"])
    ahead = None if ok or t.get("lane") == "hotfix" else ahead_branch(store, t["milestone"])
    if ahead and not ahead_ok(store, a.task, ahead):
        ahead = None
    if not ok and not ahead and not a.force and t.get("lane") != "hotfix":
        fail(f"cannot start {a.task}: {why}")
    if (checkpoint_pending(store, "plan") and t.get("lane") != "hotfix" and not any(
            v["milestone"] == t["milestone"] and v["status"] in ("done", "in_progress") for v in store.tasks().values())):
        fail(f"cannot start {a.task}: {t['milestone']} waits for the plan's confirmation (Needs you › Confirm plan, §19)")
    r = safe_route(store, a.task)
    t["status"] = "in_progress"
    issue_sync(store, t)
    t["started_at"] = (t.get("started_at") if keep_started else None) or now()
    t["blocked_reason"] = None
    if ahead:
        t["branch"] = ahead["branch"]
        t["ahead_of"] = ahead["waits_for"]
    if r:
        prev = t.get("tier") if isinstance(t.get("tier"), dict) else None
        failed_before = int(t.get("returns", 0) or 0) + int(t.get("blocked_count", 0) or 0) > 0
        first = None
        if prev and failed_before and prev.get("context"):
            # a retry: keep where the first attempt ran, so the router learns which arm that context really needed
            first = prev.get("first") or {k: prev.get(k) for k in ("context", "arm", "rule_arm", "rule", "at", "reason_code")}
            first.setdefault("returns_at", int(t.get("returns", 0) or 0))
        t["tier"] = {"rule": r["tier"], "score": r["score"], "source": r["source"], "rule_arm": r["arm"],
                     "arm": r["final_arm"], "routed": r["final_arm"] != r["arm"], "context": r["route"]["context"],
                     "signals": sorted({s["signal"] for s in r["reasons"]}), "at": now(),
                     "reason_code": r["route"].get("reason_code")}
        if (r["route"].get("tune") or {}).get("key"):
            t["tier"]["tune"] = r["route"]["tune"]["key"]
        if first:
            t["tier"]["first"] = first
    store.save()
    store.log(f"start {a.task} {t['title']}" + (f" tier={r['tier']} arm={r['final_arm']}" if r else "") + (f" (by {via})" if via else ""))
    store.event("task", task=a.task, transition="start", type=t.get("type"), milestone=t.get("milestone"), parallel=bool(a.force and others),
                tier=risk.tier_token(r["tier"]) if r else None, risk_score=r["score"] if r else None)
    if r:
        store.event("route", context=tel_ctx(r["route"]["context"]), rule_tier=risk.tier_token(r["tier"]),
                    arm=r["final_arm"].replace("/", "."), reason_code=r["route"]["reason_code"], explore=bool(r["route"]["explore"]))
    print(f"{a.task} in_progress: {t['title']}" + (f" · {r['final_model']} / {r['final_effort']} ({r['tier']})" if r else "")
          + (f" · started by {via}" if via else ""))
    if ahead:
        print(f"  ahead of {ahead['waits_for']}: work on branch {ahead['branch']} in its own worktree "
              f"(`pipeline worktree {ahead['branch']}`), never on the main branch; it is integrated when {ahead['waits_for']} "
              + ("is released" if ahead["kind"] == "release" else "passes its gate") + " (§19)")
    return r


def safe_route(store: Store, tid: str) -> dict | None:
    """Rule tier + router route of a task; a failure in the router never blocks a state transition."""
    try:
        return router.route_task(store, tid)
    except Exception as e:  # noqa: BLE001
        print(f"note: router unavailable ({type(e).__name__}); the agent's base model applies", file=sys.stderr)
        return None


def safe_observe(store: Store, tid: str, outcome: str) -> None:
    """Fast feedback loop of the router (dev_router.py observe); never blocks a state transition."""
    if risk.model_policy(store.state)["router"].get("mode") == "off":
        return
    try:
        r = router.observe(store, tid, outcome)
        if r.get("bump") and outcome != "done":
            print(f"router: {r['context']} failed twice in a row; one tier up for the rest of {r['bump']['milestone']}")
    except Exception as e:  # noqa: BLE001
        print(f"note: router observe skipped ({type(e).__name__})", file=sys.stderr)


def tel_ctx(ctx: str) -> str:
    return ctx.replace("+", "-plus")[:40]


_EV_CACHE: dict = {}


def _events_quiet(store: Store) -> list[dict]:
    """The session log's events, read once per command; [] when it cannot be read (logging never blocks work)."""
    key = str(store.dev)
    if key not in _EV_CACHE:
        try:
            _EV_CACHE[key] = tel.read_events(store.dev)[0]
        except (OSError, ValueError):
            _EV_CACHE[key] = []
    return _EV_CACHE[key]


def commit_mismatch(store: Store, t: dict, tid: str, sha: str) -> str | None:
    """Why `sha` is not this task's commit: another task already recorded it, or its message names other tasks and
    not this one, and it touches none of this task's files (3.40.0: a commit that failed on an index lock left HEAD on
    another task, whose SHA `done --commit $(git rev-parse HEAD)` recorded). An untagged commit is accepted."""
    msg = _git(store, "show", "-s", "--format=%B", sha) or ""
    if re.search(rf"(?<![\w-]){re.escape(tid)}(?![\w-])", msg, re.I):
        return None
    other_done = next((k for k, v in store.tasks().items() if k != tid and str(v.get("commit") or "") == sha), None)
    if other_done:
        return f"commit {sha[:7]} is already recorded as {other_done}'s and its message does not name {tid}"
    named = sorted(set(re.findall(rf"\b{dids.TASK}\b", msg)) - {tid})
    if not named:
        return None
    files = {str(f).strip().lstrip("./").rstrip("/") for f in t.get("files") or [] if str(f).strip()}
    touched = [x for x in (_git(store, "show", "--name-only", "--format=", sha) or "").splitlines() if x.strip()]
    if files and any(x == f or x.startswith(f + "/") for x in touched for f in files):
        return None
    return f"commit {sha[:7]} is not {tid}'s: its message names {', '.join(named)}, not {tid}, and it touches none of {tid}'s files"


def cmd_done(store: Store, a: argparse.Namespace) -> None:
    store.load()
    t = store.task(a.task)
    if t["status"] == "done":
        if a.commit and a.force and a.commit != t.get("commit"):
            old = t.get("commit")
            t["commit"] = a.commit
            store.save()
            store.log(f"done {a.task} commit corrected {old or '-'} -> {a.commit}")
            print(f"{a.task} already done · commit corrected to {a.commit[:12]}")
        else:
            print(f"{a.task} already done" + (" (pass --force with --commit to correct the recorded SHA)" if a.commit else ""))
        return
    if t["status"] == "dropped":
        fail(f"{a.task} was dropped; add a new task instead")
    if t["status"] != "in_progress" and not a.force:
        fail(f"{a.task} is {t['status']}, not in_progress: run `start {a.task}` first (`start {a.task} --resume` takes over an "
             "earlier attempt). --force only corrects the record of work already committed")
    notes = []
    if a.commit:  # the full SHA, and a commit made after the task started (3.32.0)
        full = _git(store, "rev-parse", "--verify", "-q", f"{a.commit}^{{commit}}")
        if full:
            a.commit = full
            when = _git(store, "show", "-s", "--format=%cI", full)
            try:
                made = datetime.fromisoformat(str(when))
                began = datetime.fromisoformat(str(t.get("started_at")).replace("Z", "+00:00")) if t.get("started_at") else None
            except ValueError:
                made = began = None
            if made and began and made < began and not a.force:
                fail(f"{a.task}: commit {full[:7]} was made at {when}, before the task started ({t['started_at']}): the work "
                     "was not done under this start. Start the task before the work, or pass --force to record work already "
                     "committed (say why in the log)")
            why = commit_mismatch(store, t, a.task, full)
            if why and not a.force:
                fail(f"{a.task}: {why}. A failed commit leaves HEAD on another task's work: commit this task first, or pass "
                     "--force when this commit really is its work (say why in the log)")
    if t.get("started_at") and not any(e.get("event") == "agent_spawn" and e.get("scope") == a.task
                                       and "implementer" in str(e.get("agent") or "") for e in _events_quiet(store)) \
            and _events_quiet(store) and any(e.get("event") == "agent_spawn" for e in _events_quiet(store)):
        notes.append(f"note: no implementer was recorded for {a.task}: every task goes to an implementer subagent "
                     "(conventions.md §17); the orchestrator does not build it itself")
        store.event("telemetry_gap", kind="task_without_implementer", scope=a.task)
    t["status"] = "done"
    t["done_at"] = now()
    if a.commit:
        t["commit"] = a.commit
    issue_sync(store, t)
    store.save()
    if t.get("scope_after_freeze") and t.get("files"):
        drop_ledger_files(store, t["files"])
    rs = t.get("resumed_from") or {}
    if rs.get("worktree"):
        why = remove_worktree(store, Path(rs["worktree"]), rs.get("branch"), rs.get("applied"), rs.get("base_sha"))
        print(f"note: the earlier attempt's worktree {rs['worktree']} was kept ({why})" if why
              else f"earlier attempt's worktree {rs['worktree']} and branch {rs.get('branch')} removed")
    store.log(f"done {a.task} commit={a.commit or '-'}")
    store.event("task", task=a.task, transition="done", type=t.get("type"), milestone=t.get("milestone"))
    safe_observe(store, a.task, "done")
    for n_ in notes:
        print(n_)
    m = t["milestone"]
    msg = f"{a.task} done"
    if t.get("lane") == "hotfix":
        msg += f" · hotfix: run qa --scope {a.task}, then release --hotfix (it deploys)"
    elif store.milestone_done(m):
        msg += f" · milestone {m} complete -> run qa {m}"
    print(msg)


def cmd_block(store: Store, a: argparse.Namespace) -> None:
    store.load()
    t = store.task(a.task)
    if t["status"] in FINISHED:
        fail(f"{a.task} is {t['status']}; cannot block")
    if a.blocked_by:
        if a.blocked_by not in (store.state.get("issues") or {}):
            fail(f"unknown issue {a.blocked_by}")
        t["blocked_by"] = a.blocked_by  # paused until the replan of that scope change (§15)
    if not a.reason:
        if not a.blocked_by:
            fail("block needs --reason")
        a.reason = f"waiting for the replan of {a.blocked_by}"
    t["status"] = "blocked"
    t["blocked_reason"] = a.reason
    t["blocked_count"] = int(t.get("blocked_count", 0) or 0) + 1
    store.save()
    store.log(f"block {a.task}: {a.reason}")
    store.event("task", task=a.task, transition="block", type=t.get("type"), milestone=t.get("milestone"))
    safe_observe(store, a.task, "blocked")
    print(f"{a.task} blocked: {a.reason}")
    queue_notice(store, f"dev-kit · {a.task} blocked · {next_command(store)}")


def gate_tasks(store: "Store", m: str) -> list[dict]:
    """Tasks that count for a milestone's completion: not dropped, and in a frozen milestone not paused by a scope
    change (blocked_by an issue) until the replan decides (§15)."""
    fz = frozen(store, m)
    return [v for v in store.tasks().values() if v["milestone"] == m and v["status"] != "dropped"
            and not (fz and v["status"] == "blocked" and v.get("blocked_by"))]


def affected_tasks(store: Store, acs: list[str]) -> list[dict]:
    """Pending tasks whose acceptance cites one of these ACs: what a scope change reaches now (§15)."""
    want = {x.strip().upper() for x in acs if x.strip()}
    out = []
    for tid, v in sorted(store.tasks().items(), key=lambda kv: int(kv[0][2:])):
        if v["status"] not in ("todo", "in_progress", "blocked"):
            continue
        cited = set(re.findall(rf"\b{dids.AC}\b", " ".join(map(str, v.get("acceptance") or [])) + " " + str(v.get("title") or ""), re.I))
        hit = sorted({c.upper() for c in cited} & want, key=lambda c: int(c.split("-")[1]))
        if hit:
            out.append({"task": tid, "title": v["title"], "status": v["status"], "milestone": v["milestone"], "acs": hit,
                        "frozen": frozen(store, v["milestone"])})
    return out


def cmd_affected(store: Store, a: argparse.Namespace) -> None:
    store.load()
    acs = [x for x in re.split(r"[,\s]+", a.acs or "") if x]
    if not acs or not all(re.fullmatch(dids.AC, x, re.I) for x in acs):
        fail("--acs needs AC ids, e.g. AC-4,AC-7")
    rows = affected_tasks(store, acs)
    if a.json:
        print(json.dumps(rows, indent=2))
        return
    if not rows:
        print("no pending task cites " + ", ".join(acs))
        return
    for r in rows:
        print(f"{r['task']} {r['status']} {r['milestone']}{' (frozen)' if r['frozen'] else ''} · {', '.join(r['acs'])} · {r['title']}")
    print(f"{len(rows)} task(s): pause them until the replan (recommended: `block T-nnn --blocked-by I-nnn`) or continue")


# ---------------------------------------------------------------- challenge of blocking findings (conventions.md §7)
# A different role that covers the finding's dimension; None = the same role on a model of another family.
CHALLENGER_FOR = {"code": "test-auditor", "security": "code-reviewer", "tests": "code-reviewer", "spec": "test-auditor",
                  "performance": "code-reviewer", "data": "code-reviewer", "operations": "code-reviewer",
                  "dependencies": "security-auditor", "a11y": "visual-reviewer", "visual": "a11y-auditor",
                  "ux": "a11y-auditor", "copy": "usability-auditor", "docs": None, "design": None, "requirements": None}
OTHER_FAMILY = {"opus": "sonnet", "sonnet": "opus", "haiku": "sonnet", "fable": "opus"}
CHALLENGE_VERDICTS = ("agree", "dispute", "refine")


def _family(model: object) -> str:
    m = str(model or "").lower()
    return next((f for f in OTHER_FAMILY if f in m), m or "inherit")


def finding_of(store: Store, m: str, fid: str) -> dict:
    if ":" in fid:  # `<auditor>:F-nnn`: a finding of one delivered raw file, challenged before the round closes
        agent, _, rid = fid.partition(":")
        p = store.dev / "qa" / m / "raw" / f"{agent}.json"
        try:
            data, _ = score_mod.read_result(p)
            data, _, errors = score_mod.normalize(data, p)
        except (OSError, ValueError, json.JSONDecodeError) as e:
            fail(f"cannot read {p}: {e}")
        if errors or not isinstance(data, dict):
            fail(f"{p} is not a valid auditor result yet: {'; '.join(errors)[:300]}")
        f = next((x for x in data.get("findings") or [] if isinstance(x, dict) and str(x.get("id")) == rid), None)
        if f is None:
            fail(f"{rid} is not in {p}")
        return {**f, "id": fid, "original_id": rid, "auditor": agent, "dimension": score_mod.AUDITOR_DIMENSION.get(agent)}
    path = store.dev / "qa" / m / "findings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fail(f"no consolidated findings at {path} (run dev_score.py consolidate first)")
    items = (data.get("findings") or []) + (data.get("disputed") or []) if isinstance(data, dict) else data
    f = next((x for x in items if isinstance(x, dict) and x.get("id") == fid), None)
    if f is None:
        fail(f"{fid} is not in {path}")
    return f


def author_model(store: Store, m: str, auditor: str) -> str:
    """The model the auditor ran on this round: the session log's agent_spawn, else its frontmatter."""
    try:
        for e in reversed(tel.read_events(store.dev)[0]):
            if e["event"] == "agent_spawn" and e.get("agent") == auditor and e.get("scope") == m and e.get("model"):
                return str(e["model"])
    except (OSError, ValueError):
        pass
    import dev_agent_hook
    return dev_agent_hook.agent_meta(auditor).get("model") or "inherit"


def pick_challenger(store: Store, m: str, f: dict) -> dict:
    import dev_agent_hook
    auditor = str(f.get("auditor") or "")
    amodel = author_model(store, m, auditor)
    role = CHALLENGER_FOR.get(str(f.get("dimension") or ""))
    if role and role != auditor:
        meta = dev_agent_hook.agent_meta(role)
        return {"agent": role, "model": meta.get("model") or "inherit", "effort": meta.get("effort") or "high",
                "why": f"another role covering {f.get('dimension')}"}
    model = OTHER_FAMILY.get(_family(amodel), "opus" if _family(amodel) != "opus" else "sonnet")
    return {"agent": auditor, "model": model, "effort": "high", "why": f"same role on another model family ({amodel} -> {model})"}


def cmd_challenger(store: Store, a: argparse.Namespace) -> None:
    """Who challenges a critical/high finding (§7): never the author's agent+model."""
    store.load()
    f = finding_of(store, a.milestone, a.finding)
    ch = pick_challenger(store, a.milestone, f)
    out = {"finding": a.finding, "dimension": f.get("dimension"), "severity": f.get("severity"),
           "author": {"agent": f.get("auditor"), "model": author_model(store, a.milestone, str(f.get("auditor") or ""))},
           "challenger": ch, "output": f".dev/qa/{a.milestone}/challenges/{a.finding}.json"}
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{a.finding} ({f.get('severity')} {f.get('dimension')}, by {f.get('auditor')}): challenge with {ch['agent']} on "
              f"{ch['model']} / {ch['effort']} ({ch['why']}) · Output file: {out['output']}")


def cmd_qa_challenges(store: Store, a: argparse.Namespace) -> None:
    """The challenges one delivered auditor owes, so its challengers start while the other auditors still work
    (qa §2): its new blocking findings that are not legacy, not a finding still open from the previous round and not
    challenged yet, each with its challenger (`challenger`'s rule) and output file. The challenge names the finding
    `<auditor>:F-nnn`; `challenge record` takes that name and qa-close matches it to the consolidated id."""
    store.load()
    m, ag = a.milestone, a.auditor
    if m not in store.milestones():
        fail(f"unknown milestone {m}")
    qa = store.dev / "qa" / m
    p = qa / "raw" / f"{ag}.json"
    try:
        data, _ = score_mod.read_result(p)
        data, _, errors = score_mod.normalize(data, p)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        fail(f"cannot read {p}: {e}")
    if errors or not isinstance(data, dict):
        print(f"{ag}: no valid result yet ({'; '.join(errors)[:200]}); qa-close reports it")
        sys.exit(2)
    block_on = set(quality_cfg(store).get("block_on", ["critical", "high"]))
    try:
        done_c = json.loads(challenges_path(store, m).read_text(encoding="utf-8")) if challenges_path(store, m).exists() else {}
    except (OSError, json.JSONDecodeError):
        done_c = {}
    seen = {(c.get("auditor"), str(c.get("original_id"))) for c in done_c.values() if isinstance(c, dict)}
    seen_keys = {score_mod.dedupe_key(c) for c in done_c.values() if isinstance(c, dict)}
    prev = []
    n = a.round or int(store.milestones()[m].get("qa_runs") or 0) + 1
    pf = qa / f"findings-round-{n - 1}.json"
    if n > 1 and pf.exists():
        with contextlib.suppress(OSError, ValueError, json.JSONDecodeError):
            prev = [score_mod.dedupe_key(x) for x in score_mod.load_previous(pf)]
    # a slot no auditor of the round holds, so the fence, the hooks and the board tell a challenger from the auditor
    # of the same role that may still be running
    taken = [int(r["slot"]) for r in (json.loads(qa_plan_path(store, m, n).read_text(encoding="utf-8")).get("auditors") or [])
             if str(r.get("slot") or "").isdigit()] if qa_plan_path(store, m, n).exists() else []
    sd = store.dev / "run" / "slots"
    taken += [int(x.stem) for x in sd.glob("*.json") if x.stem.isdigit()] if sd.is_dir() else []
    next_slot = max(taken, default=0) + 1
    owed = []
    for f in data.get("findings") or []:
        if not isinstance(f, dict) or f.get("legacy") or f.get("out_of_scope") or str(f.get("severity")) not in block_on:
            continue
        key = {**f, "dimension": score_mod.AUDITOR_DIMENSION.get(ag)}
        if (ag, str(f.get("id"))) in seen or score_mod.dedupe_key(key) in seen_keys or score_mod.dedupe_key(key) in prev:
            continue
        ref = f"{ag}:{f.get('id')}"
        full = finding_of(store, m, ref)
        owed.append({"finding": ref, "severity": f.get("severity"), "title": f.get("title"), "file": f.get("file"),
                     "line": f.get("line"), "challenger": pick_challenger(store, m, full), "slot": next_slot,
                     "output": f".dev/qa/{m}/challenges/{ag}-{f.get('id')}.json"})
        next_slot += 1
    if a.json:
        print(json.dumps({"auditor": ag, "owed": owed}, indent=2, ensure_ascii=False))
        return
    if not owed:
        print(f"{ag}: no challenge owed")
        return
    for o in owed:
        ch = o["challenger"]
        print(f"{o['finding']} ({o['severity']}) {o['title']}: challenge with {ch['agent']} on {ch['model']} / {ch['effort']} "
              f"({ch['why']}) · Slot: {o['slot']} · Output file: {o['output']} · its `finding` is {o['finding']} and its "
              f"`title` {json.dumps(o['title'], ensure_ascii=False)} (challenge record checks both)")


def files_fp(store: Store, files: list[str]) -> str:
    h = hashlib.sha256()
    for f in sorted(set(files)):
        p = store.root / f
        h.update(f.encode() + b"\0")
        try:
            h.update(p.read_bytes())
        except OSError:
            h.update(b"<missing>")
    return h.hexdigest()[:16]


def challenges_path(store: Store, m: str) -> Path:
    return store.dev / "qa" / m / "challenges.json"


def cmd_challenge(store: Store, a: argparse.Namespace) -> None:
    """Record a challenger's answer (§7): {"finding": "F-003", "verdict": "agree|dispute|refine", "evidence": "<command and
    output, or file:line>", "refined": {"severity": "medium"}, "challenger": "<agent>", "model": "<model>"}. Stored in
    .dev/qa/<M>/challenges.json with a fingerprint of the cited files; dev_score.py --challenges applies it while
    those files are unchanged. A disputed critical security finding keeps blocking and asks the user."""
    store.load()
    if a.milestone not in store.milestones() and a.milestone != "release":
        fail(f"unknown milestone {a.milestone}")
    try:
        raw = json.loads(Path(a.from_file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(f"cannot read the challenge: {e}")
    if not isinstance(raw, dict):
        fail("the challenge must be a JSON object")
    fid = str(raw.get("finding") or "")
    # a challenge written to the file `qa-challenges` named (`<auditor>-F-nnn.json`) with the bare auditor-local id
    # used to be recorded on the consolidated finding of that number, another one (3.40.0)
    named = re.fullmatch(rf"(.+)-({dids.FINDING})\.json", Path(a.from_file).name)
    if ":" not in fid and named and named.group(2).upper() == fid.upper() \
            and (store.dev / "qa" / a.milestone / "raw" / f"{named.group(1)}.json").exists():
        fid = f"{named.group(1)}:{fid}"
    if ":" not in fid and raw.get("auditor") and str(raw.get("auditor")) != str(raw.get("challenger") or ""):
        fid = f"{raw['auditor']}:{fid}"
    f = finding_of(store, a.milestone, fid)
    def _norm(x: object) -> str:
        return re.sub(r"\W+", " ", str(x or "")).strip().lower()
    for key in ("title", "file"):
        if raw.get(key) and f.get(key) and _norm(raw[key]) != _norm(f[key]):
            fail(f"the challenge names {fid} with {key} {str(raw[key])[:120]!r}, but {fid} is {str(f[key])[:120]!r}: "
                 "write the `finding` qa-challenges printed (`<auditor>:F-nnn`, or the consolidated id), not the auditor's own number")
    verdict = raw.get("verdict")
    if verdict not in CHALLENGE_VERDICTS:
        fail(f"verdict must be one of {', '.join(CHALLENGE_VERDICTS)}")
    evidence = str(raw.get("evidence") or "").strip()
    if len(evidence) < 8:
        fail("evidence is required: the command and a summary of its output, or file:line")
    refined = raw.get("refined") if isinstance(raw.get("refined"), dict) else {}
    if verdict == "refine" and str(refined.get("severity") or "") not in ("critical", "high", "medium", "low"):
        fail("refine needs refined.severity (critical, high, medium or low)")
    agent, model = str(raw.get("challenger") or ""), str(raw.get("model") or "")
    amodel = author_model(store, a.milestone, str(f.get("auditor") or ""))
    if not agent:
        fail("challenger is required (the agent that answered)")
    if agent == f.get("auditor") and _family(model) == _family(amodel):
        fail(f"the challenger cannot be the author's own agent and model ({agent} on {amodel}); use `challenger {a.milestone} {fid}`")
    files = [x for x in ([f.get("file")] + list(f.get("files") or [])) if x]
    rec = {"finding": fid, "original_id": f.get("original_id") or fid, "auditor": f.get("auditor"), "dimension": f.get("dimension"),
           "severity": f.get("severity"), "title": f.get("title"), "file": f.get("file"), "line": f.get("line"),
           "verdict": verdict, "evidence": evidence[:2000], "refined": refined or None, "challenger": agent, "model": model or None,
           "author_evidence": str(f.get("evidence") or "")[:2000] or None, "files": files, "files_fp": files_fp(store, files), "at": now()}
    qid = None
    if verdict == "dispute" and f.get("dimension") == "security" and f.get("severity") == "critical":
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            cmd_add_question(store, argparse.Namespace(
                text=f"Disputed security finding {fid} ({f.get('title')}): keep the block? Challenger's evidence: {evidence[:300]}",
                skill="qa", assumption="keep blocking (recommended)", impact="a real critical security flaw would ship",
                options="keep blocking|release it", recommended="keep blocking"))
        qid = buf.getvalue().strip()
        rec["question"] = qid
    path = challenges_path(store, a.milestone)
    try:
        allc = json.loads(store.read_text(path)) if store.file_exists(path) else {}
    except (OSError, json.JSONDecodeError):
        allc = {}
    allc[fid] = rec
    store.stage(path, json.dumps(allc, indent=2, ensure_ascii=False) + "\n")
    store.save()
    store.event("challenge", scope=a.milestone, finding=fid, auditor=tel.scope_token(f.get("auditor") or "-"),
                challenger=tel.scope_token(agent), model=tel.scope_token(model) if model else None, verdict=verdict,
                dimension=f.get("dimension"), severity=f.get("severity"))
    store.log(f"challenge {a.milestone} {fid}: {verdict} by {agent}")
    effect = {"agree": "stays blocking (fix task)", "refine": f"rewritten as {refined.get('severity')}",
              "dispute": "not scored and no fix task; listed under Contested (counts toward the debt cap)"}[verdict]
    if qid:
        effect = f"still blocking: a disputed critical security finding is the user's decision ({qid} in Needs you)"
    print(f"{a.milestone} {fid}: {verdict} · {effect}")


# ---------------------------------------------------------------- delivery forecast (conventions.md §13)
FORECAST_MIN = 2  # measured milestones needed before a forecast is shown


def _pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    if not xs:
        return 0.0
    k = (len(xs) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def measured_flows(store: Store, last: int = 3) -> list[dict]:
    """flow.json of the last closed milestones with a measured cycle (pre-3.0 ones have none)."""
    out = []
    for m in store.milestone_order():
        f = _flow_doc(store, m)
        if f and f.get("tasks") and f.get("cycle_time_s"):
            out.append(f)
    return out[-last:]


def _flow_doc(store: Store, m: str) -> dict | None:
    try:
        f = json.loads((store.dev / "qa" / m / "flow.json").read_text(encoding="utf-8"))
        return f if isinstance(f, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def forecast(store: Store) -> dict:
    """Probable finish (P50) and a late finish (P85) per open milestone and per release not released, with the cost to
    finish: pace = cycle time per task of the last 3 measured milestones, plus the mean wait for a person (it is a
    calendar forecast). Needs FORECAST_MIN measured milestones."""
    flows = measured_flows(store)
    if len(flows) < FORECAST_MIN:
        return {"available": False, "measured": len(flows), "reason": f"forecast available after {FORECAST_MIN} measured milestones"}
    cyc = [f["cycle_time_s"] / f["tasks"] for f in flows]
    work = [float(f.get("working_time_s") or 0) / f["tasks"] for f in flows]
    wait = [float(f.get("human_wait_s") or 0) for f in flows]
    cost = [float(f["cost_per_task"]) for f in flows if f.get("cost_per_task") is not None]
    pace = {"p50": statistics_median(cyc), "p85": _pct(cyc, 0.85)}
    wait_m = sum(wait) / len(wait)
    cpt = {"p50": statistics_median(cost), "p85": _pct(cost, 0.85)} if cost else None
    start = datetime.now(timezone.utc)
    if os.environ.get("DEV_KIT_NOW"):
        start = datetime.fromisoformat(now().replace("Z", "+00:00"))
    ts = store.tasks()
    ms_rows, clock = [], {"p50": 0.0, "p85": 0.0}
    for m in store.milestone_order():
        mm = store.milestones()[m]
        live = [v for v in ts.values() if v["milestone"] == m and v["status"] != "dropped"]
        if not live or mm.get("gate") in ("passed", "skipped"):
            continue
        left = sum(1 for v in live if v["status"] not in FINISHED)
        for k in clock:  # milestones run one after the other: each one starts where the previous ends
            clock[k] += left * pace[k] + wait_m
        ms_rows.append({"milestone": m, "release": release_of(store, m), "tasks_left": left,
                        **{f"finish_{k}": (start + timedelta(seconds=clock[k])).strftime("%Y-%m-%dT%H:%M:%SZ") for k in clock},
                        **({f"cost_{k}_usd": round(left * cpt[k], 2) for k in cpt} if cpt else {})})
    rel_rows = []
    for r in release_plan_status(store):
        if r["status"] == "released":
            continue
        mine = [x for x in ms_rows if x["release"] == r["id"]]
        if not mine:
            continue
        rel_rows.append({"release": r["id"], "tasks_left": sum(x["tasks_left"] for x in mine),
                         "finish_p50": mine[-1]["finish_p50"], "finish_p85": mine[-1]["finish_p85"],
                         **({"cost_p50_usd": round(sum(x.get("cost_p50_usd", 0) for x in mine), 2),
                             "cost_p85_usd": round(sum(x.get("cost_p85_usd", 0) for x in mine), 2)} if cpt else {})})
    return {"available": True, "measured": len(flows), "basis": [f["milestone"] for f in flows],
            "pace_s_per_task": {k: round(v) for k, v in pace.items()},
            "work_s_per_task": round(statistics_median(work)), "wait_s_per_milestone": round(wait_m),
            "cost_per_task_usd": {k: round(v, 4) for k, v in cpt.items()} if cpt else None,
            "milestones": ms_rows, "releases": rel_rows}


def statistics_median(xs: list[float]) -> float:
    return _pct(xs, 0.5)


def forecast_line(fc: dict) -> str:
    if not fc.get("available"):
        return f"Forecast: {fc['reason']}"
    parts = []
    for r in fc["releases"][:2]:
        cost = f" · ~US$ {r['cost_p50_usd']:.0f}–{r['cost_p85_usd']:.0f} to finish" if "cost_p50_usd" in r else ""
        parts.append(f"{r['release']} probable {r['finish_p50'][:10]}, by {r['finish_p85'][:10]}{cost}")
    if not parts and fc["milestones"]:
        x = fc["milestones"][0]
        parts.append(f"{x['milestone']} probable {x['finish_p50'][:10]}, by {x['finish_p85'][:10]}")
    return "Forecast: " + (" · ".join(parts) if parts else "nothing open")


def cmd_forecast(store: Store, a: argparse.Namespace) -> None:
    store.load()
    fc = forecast(store)
    print(json.dumps(fc, indent=2) if a.json else forecast_line(fc))


# ---------------------------------------------------------------- pipeline: work ahead while a person decides (§19)
def _flow_field(store: Store, m: str, key: str) -> object:
    try:
        return json.loads((store.dev / "qa" / m / "flow.json").read_text(encoding="utf-8")).get(key)
    except (OSError, json.JSONDecodeError, AttributeError):
        return None


def record_wait(store: Store, kind: str, since: object, scope: object) -> None:
    """How long something waited for a person in Needs you (§19, `human_wait_s`): a question, a permission, a
    checkpoint, a release approval. Logged once, when the answer arrives; flow.json and feedback sum it."""
    try:
        secs = _secs_between(str(since), now()) if since else None
    except Exception:  # noqa: BLE001
        secs = None
    if secs is None or secs < 0:
        return
    store.event("human_wait", kind=kind, scope=tel.scope_token(scope or "-"), duration_s=round(secs))


def human_wait(events: list[dict], scopes: set) -> int | None:
    xs = [float(e.get("duration_s") or 0) for e in events if e["event"] == "human_wait" and e.get("scope") in scopes]
    return round(sum(xs)) if xs else 0


def pipeline_cfg(store: Store) -> dict:
    return {**DEFAULT_AUTONOMY["pipeline"], **((store.state.get("autonomy") or {}).get("pipeline") or {})}


def ahead_branch(store: Store, m: str) -> dict | None:
    """Whether milestone m may run ahead, and on which branch: {kind, branch, waits_for}. A release ahead: every
    earlier release not released is waiting for approval (or approved and deploying), at most `releases_ahead` of
    them, and m's own milestones before it are closed. A milestone ahead: the milestone right before m is frozen for
    QA (its tasks are done), `milestone_overlap` is on, and everything before that one is closed."""
    cfg = pipeline_cfg(store)
    rel = release_of(store, m)
    plan = store.state.get("release_plan") or []
    ms, ts = store.milestones(), store.tasks()

    def closed(x: str) -> bool:
        return ms[x].get("gate") in ("passed", "skipped") or not any(v["milestone"] == x and v["status"] != "dropped" for v in ts.values())

    order = store.milestone_order()
    before = order[:order.index(m)] if m in order else []
    if rel:
        waiting = []
        for r in plan:
            if r["id"] == rel:
                break
            st = release_status(store, r["id"])["status"]
            if st == "released":
                continue
            if st not in ("awaiting_approval", "deploying_prod"):
                waiting = None
                break
            waiting.append(r["id"])
        if waiting:
            if len(waiting) > int(cfg["releases_ahead"]):
                return None
            own = [x for x in before if release_of(store, x) == rel]
            if all(closed(x) for x in own):
                return {"kind": "release", "branch": f"dev-kit/{rel}", "waits_for": waiting[-1]}
            return None
        if waiting is None:
            return None
    if not cfg["milestone_overlap"] or not before:
        return None
    prev = before[-1]
    if not frozen(store, prev) or closed(prev) or not all(closed(x) for x in before[:-1]):
        return None
    if release_of(store, prev) != rel:
        return None  # across releases only the release rule applies
    return {"kind": "milestone", "branch": f"dev-kit/{m}", "waits_for": prev}


def ahead_ok(store: Store, tid: str, ahead: dict) -> bool:
    """A task may run ahead of a milestone in QA only if it shares nothing with it: no dependency on its tasks, no file
    it touched, not `shared`, and not sent back by one of its fixes. Ahead of a release every task of the
    milestone may run (it is on its own branch until the release ships)."""
    t = store.tasks()[tid]
    if t.get("redo_after") and (store.milestones().get(t["redo_after"]) or {}).get("gate") not in ("passed", "skipped"):
        return False
    if ahead["kind"] == "release":
        return True
    prev = ahead["waits_for"]
    theirs = {k: v for k, v in store.tasks().items() if v["milestone"] == prev and v["status"] != "dropped"}
    if t.get("shared") or any(d in theirs for d in t.get("deps") or []):
        return False
    mine = [f.strip("/") for f in t.get("files") or [] if f.strip()]
    if not mine:
        return False
    used = [f.strip("/") for v in theirs.values() for f in v.get("files") or [] if f.strip()]
    return not any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for x in mine for y in used)


def ahead_tasks(store: Store, branch: str | None = None) -> dict:
    return {k: v for k, v in store.tasks().items() if v.get("branch") and (branch is None or v["branch"] == branch)}


def awaiting_integration(store: Store, m: str) -> dict | None:
    """A milestone built ahead whose branch is not on the main branch yet: {branch, waits_for, ready}. Its code is only
    on that branch, so its QA cannot run on the main checkout (3.38.0: qa M2 audited main without M2's code and the
    autopilot looped on it). ready = what the branch waited for is released (R) or gated (M), so it can integrate."""
    own = [v for v in store.tasks().values() if v["milestone"] == m and v.get("branch") and not v.get("integrated")
           and v["status"] != "dropped"]
    if not own:
        return None
    br = sorted({v["branch"] for v in own})[0]
    waits = sorted({v.get("ahead_of") for v in own if v.get("ahead_of")})
    if br.split("/", 1)[-1].startswith("R"):
        ready = all(release_status(store, r)["status"] == "released" for r in waits)
    else:
        ready = all((store.milestones().get(x) or {}).get("gate") in ("passed", "skipped") for x in waits)
    return {"branch": br, "waits_for": waits, "ready": ready}


def integrate_for_qa(store: Store, m: str) -> str | None:
    """Before a milestone's QA: integrate the branch it was built ahead on, when it may be. Returns why QA cannot run
    yet (it waits for a release or a gate, or the rebase conflicts), or None when the code is on the main checkout."""
    aw = awaiting_integration(store, m)
    if not aw:
        return None
    if not aw["ready"]:
        return (f"{m} was built ahead on {aw['branch']}, which waits for {', '.join(aw['waits_for'])}: its QA runs after "
                f"that ({'the release integrates it' if aw['branch'].split('/', 1)[-1].startswith('R') else 'its gate integrates it'})")
    out, err = _sub(store, cmd_pipeline, argparse.Namespace(action="integrate", branch=aw["branch"], json=False))
    store.load()
    if err or awaiting_integration(store, m):
        store.exit_code = 0
        return f"{aw['branch']} could not be integrated before the QA of {m}: {(err or out).strip()[:300]}"
    print(out.strip(), file=sys.stderr)  # stdout stays the command's own output (--json)
    return None


def send_back_ahead(store: Store, m: str, files: list[str], why: str) -> list[str]:
    """A fix in milestone m that touches a file of a task run ahead of it: that task goes back to todo (its work stays on
    the branch to reuse) and is redone after m's gate (§19)."""
    fs = [f.strip("/") for f in files if f and f.strip()]
    out = []
    for tid, v in ahead_tasks(store).items():
        if v.get("ahead_of") != m or v["status"] not in ("done", "in_progress"):
            continue
        mine = [f.strip("/") for f in v.get("files") or [] if f.strip()]
        if any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for x in mine for y in fs):
            v.update(status="todo", redo_after=m, blocked_reason=None, done_at=None)
            v["redo_note"] = f"{why}: redo after the gate of {m}; the earlier work is on {v['branch']}"
            out.append(tid)
            store.event("task", task=tid, transition="reopen", type=v.get("type"), milestone=v.get("milestone"))
    return out


def pause_ahead(store: Store, rid: str) -> list[str]:
    """A rejected release: the work of later releases started ahead stops until it is submitted again (§19)."""
    out = []
    for tid, v in ahead_tasks(store).items():
        if v.get("ahead_of") == rid and v["status"] == "in_progress":
            v.update(status="blocked", blocked_reason=f"pipeline: {rid} was rejected; this resumes when it is submitted again",
                     pipeline_paused=rid)
            out.append(tid)
    return out


def resume_ahead(store: Store, rid: str) -> list[str]:
    out = []
    for tid, v in store.tasks().items():
        if v.get("pipeline_paused") == rid and v["status"] == "blocked":
            v.update(status="in_progress", blocked_reason=None)
            v.pop("pipeline_paused", None)
            out.append(tid)
    return out


def main_branch(store: Store) -> str:
    for b in ("main", "master"):
        if _git(store, "rev-parse", "--verify", "--quiet", f"refs/heads/{b}") is not None:
            return b
    return _git(store, "rev-parse", "--abbrev-ref", "HEAD") or "main"


def work_branch(store: Store) -> str:
    """The branch the project builds on (§17): autonomy.git.base_branch, else the branch checked out in the main
    checkout, else main/master. Worktrees start from it and the pipeline integrates into it, so a project that works
    on another branch than main never gets a worktree of main."""
    br = (((store.state.get("autonomy") or {}).get("git") or {}).get("base_branch") or "").strip()
    if br:
        return br
    # symbolic-ref also names the branch of a repository with no commit yet (rev-parse prints HEAD there)
    cur = _git(store, "symbolic-ref", "--quiet", "--short", "HEAD") or _git(store, "rev-parse", "--abbrev-ref", "HEAD")
    if cur and cur != "HEAD" and not re.fullmatch(r"dev-kit/.+", cur):
        return cur
    return main_branch(store)


def baseline_commit(store: Store, branch: str) -> str | None:
    """A repository with no commit yet (git init, then conception and planning) cannot give a task a worktree. The first
    worktree makes the baseline commit itself (3.32.0): only the kit's own artifacts (.dev/, which ignores its run
    files, and docs/diagrams/), on the branch checked out, never the user's other files. Returns the new sha or None."""
    if _git(store, "rev-parse", "--verify", "--quiet", "HEAD^{commit}") is not None:
        return None
    cur = _git(store, "symbolic-ref", "--quiet", "--short", "HEAD")
    if cur != branch:
        return None
    paths = [p for p in (".dev", "docs/diagrams") if (store.root / p).exists()]
    if not paths or _gitc(store.root, "add", "--", *paths, timeout=60).returncode != 0:
        return None
    r = _gitc(store.root, "commit", "-m", "chore: dev-kit baseline (conception and planning artifacts)", timeout=60)
    if r.returncode != 0:
        return None
    sha = _git(store, "rev-parse", "HEAD")
    store.log(f"baseline commit {str(sha)[:7]} on {branch}: the repository had no commit, worktrees need one")
    return sha


def replay_on_main(store: Store, br: str, main: str, wt: Path) -> tuple[subprocess.CompletedProcess, dict]:
    """Rebase a branch built ahead on the main branch, one commit at a time, keeping each task's own commit (bisect needs
    them) and never its .dev/ files: the main checkout's state is the one record and a branch's .dev/ only a stale copy
    of it, which used to conflict on every integration or, worse, overwrite the state (3.38.0). Works in the branch's
    worktree, or in a scratch one, so the main checkout (dirty .dev/ files included) is untouched until the fast-forward.
    Returns (result, {old sha: new sha}); on a conflict outside .dev/ nothing is changed."""
    def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    base = _git(store, "merge-base", main, br)
    commits = (_git(store, "rev-list", "--reverse", "--no-merges", f"{base}..{br}") or "").split() if base else []
    old_head = _git(store, "rev-parse", br)
    _git(store, "worktree", "prune")
    scratch = None
    if wt.exists() and git(wt, "rev-parse", "--git-dir").returncode == 0:
        work = wt
        r = git(work, "checkout", "-q", "--detach", main)
    else:
        scratch = work = store.dev / "run" / "worktrees" / f"integrate-{br.replace('/', '-')}"
        if scratch.exists():
            shutil.rmtree(scratch, ignore_errors=True)
            _git(store, "worktree", "prune")
        r = git(store.root, "worktree", "add", "-q", "--detach", str(scratch), main)
    if r.returncode != 0:
        return r, {}
    shas: dict = {}
    fail_r = None
    for c in commits:
        r = git(work, "cherry-pick", "--no-commit", c)
        unmerged = [ln[3:].strip() for ln in git(work, "status", "--porcelain").stdout.splitlines() if ln[:2] in UNMERGED]
        if r.returncode != 0 and any(not f.startswith(".dev/") for f in unmerged):
            fail_r = subprocess.CompletedProcess([], 1, "", f"{c[:7]} conflicts on "
                                                 + ", ".join(f for f in unmerged if not f.startswith(".dev/")))
            break
        git(work, "reset", "-q", "HEAD", "--", ".dev")  # drop the branch's copy of .dev/, conflicts included
        git(work, "checkout", "HEAD", "--", ".dev")
        git(work, "clean", "-fdq", "--", ".dev")
        git(work, "cherry-pick", "--quit")
        if not git(work, "diff", "--cached", "--name-only").stdout.strip():
            shas[c] = git(work, "rev-parse", "HEAD").stdout.strip()  # only .dev/ changes: nothing to keep
            continue
        cr = git(work, "commit", "-q", "--no-verify", "-C", c)
        if cr.returncode != 0:
            fail_r = cr
            break
        shas[c] = git(work, "rev-parse", "HEAD").stdout.strip()
    if fail_r is not None:
        git(work, "cherry-pick", "--abort")
        git(work, "reset", "-q", "--hard")
        if scratch is not None:
            git(store.root, "worktree", "remove", "--force", str(scratch))
        else:
            git(work, "checkout", "-q", br)
        return fail_r, {}
    new_head = git(work, "rev-parse", "HEAD").stdout.strip()
    if scratch is not None:
        git(store.root, "worktree", "remove", "--force", str(scratch))
        r = git(store.root, "branch", "-f", br, new_head)
    else:
        r = git(work, "checkout", "-q", "-B", br, new_head)
    if r.returncode != 0:
        _git(store, "branch", "-f", br, old_head or br)
        return r, {}
    return subprocess.CompletedProcess([], 0, "", ""), shas


UNMERGED = ("UU", "AA", "DU", "UD", "AU", "UA", "DD")


def cmd_pipeline(store: Store, a: argparse.Namespace) -> None:
    """status [--json] | worktree BRANCH (create or show the worktree of a branch ahead) | integrate BRANCH (rebase it on
    the main branch once what it waited for is released or gated, then fast-forward the main branch to it)."""
    store.load()
    if a.action == "status":
        rows = []
        for m in store.milestone_order():
            if store.gate_open_for(m)[0]:
                continue
            ah = ahead_branch(store, m)
            if ah:
                rows.append({"milestone": m, **ah, "tasks": sorted(k for k, v in store.tasks().items() if v["milestone"] == m
                                                                    and v["status"] == "todo" and ahead_ok(store, k, ah))})
        branches = sorted({v["branch"] for v in ahead_tasks(store).values()})
        out = {"config": pipeline_cfg(store), "work_branch": work_branch(store), "ahead": rows, "branches": branches,
               "paused": sorted(k for k, v in store.tasks().items() if v.get("pipeline_paused")),
               "redo": sorted(k for k, v in store.tasks().items() if v.get("redo_after") and v["status"] == "todo")}
        if a.json:
            print(json.dumps(out, indent=2))
        else:
            for r in rows:
                print(f"{r['milestone']} can run ahead of {r['waits_for']} on {r['branch']}: {', '.join(r['tasks']) or 'no task yet'}")
            if not rows:
                print("nothing can run ahead now")
            for b in branches:
                print(f"branch {b}: {', '.join(sorted(k for k, v in ahead_tasks(store, b).items()))}")
        return
    br = a.branch or ""
    if not re.fullmatch(rf"dev-kit/({dids.RELEASE}|{dids.MILESTONE})", br):
        fail("the branch is dev-kit/R<n> or dev-kit/M<n>")
    target = br.split("/", 1)[1]
    wt = store.dev / "run" / "worktrees" / br.replace("/", "-")
    main = work_branch(store)
    if a.action == "worktree":
        if wt.exists():
            print(str(wt))
            return
        exists = _git(store, "rev-parse", "--verify", "--quiet", f"refs/heads/{br}") is not None
        args = ["worktree", "add", str(wt), br] if exists else ["worktree", "add", "-b", br, str(wt), main]
        if _git(store, *args) is None:
            fail(f"git worktree add failed for {br}")
        print(str(wt))
        return
    # integrate
    if target.startswith("R"):
        waits = sorted({v.get("ahead_of") for v in ahead_tasks(store, br).values() if v.get("ahead_of")})
        open_ = [r for r in waits if release_status(store, r)["status"] != "released"]
        if open_:
            fail(f"{br} waits for {', '.join(open_)} to be released")
    else:
        prev = sorted({v.get("ahead_of") for v in ahead_tasks(store, br).values() if v.get("ahead_of")})
        open_ = [m for m in prev if store.milestones()[m].get("gate") not in ("passed", "skipped")]
        if open_:
            fail(f"{br} waits for the gate of {', '.join(open_)}")
    if _git(store, "rev-parse", "--verify", "--quiet", f"refs/heads/{br}") is None:
        fail(f"no branch {br}")
    old_base = _git(store, "merge-base", main, br)
    r, shas = replay_on_main(store, br, main, wt)
    if r.returncode != 0:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            cmd_add_question(store, argparse.Namespace(
                text=f"Rebasing {br} on {main} conflicts: resolve it by hand, or redo its tasks on {main}?", skill="implement",
                assumption="redo its tasks on the main branch", impact="the work ahead may be lost if redone",
                options="resolve by hand|redo the tasks", recommended="resolve by hand"))
        tel.safe_emit(store.dev, "error", {"code": "merge_conflict"})
        print(f"conflict rebasing {br} on {main} ({(r.stderr or '').strip()[:200]}): {buf.getvalue().strip()} in Needs you; nothing was changed")
        store.event("pipeline", transition="conflict")
        store.exit_code = 1
        return
    new_base = _git(store, "rev-parse", main)
    changed = (_git(store, "diff", "--name-only", f"{old_base}..{new_base}") or "").split() if old_base else []
    dropped = drop_ledger_files(store, changed) if changed else 0
    # milestones of the branch already gated: re-run QA on the delta only (§18), since their base moved
    requal = []
    if changed:
        for mm in sorted({v["milestone"] for v in ahead_tasks(store, br).values()}, key=mkey):
            if store.milestones()[mm].get("gate") == "passed":
                store.milestones()[mm].update(gate="pending", requalify=f"{br} rebased on {main}")
                requal.append(mm)
    cur = _git(store, "rev-parse", "--abbrev-ref", "HEAD")
    if cur == main:
        ff = subprocess.run(["git", "-C", str(store.root), "merge", "--ff-only", "-q", br], capture_output=True, text=True)
        merged = ff.returncode == 0
    else:
        merged = False
    for v in ahead_tasks(store, br).values():
        v["integrated"] = now()
        if v.get("commit") in shas:  # the task's commit was replayed on the main branch: record the new sha
            v["commit"] = shas[v["commit"]]
    store.save()
    store.log(f"pipeline integrate {br} on {main}" + (f": {len(changed)} files changed below it" if changed else ""))
    store.event("pipeline", transition="integrate", requalify=len(requal))
    print(f"{br} rebased on {main}" + (f" and {main} fast-forwarded to it" if merged else f"; merge it into {main} (fast-forward)")
          + (f" · ledger: {dropped} unit(s) invalidated" if dropped else "")
          + (f" · re-run qa on the delta: {', '.join(requal)}" if requal else ""))


# ---------------------------------------------------------------- rounds in a child session (conventions.md §17)
ROUND_SKILLS = ("qa", "implement")
PERMISSION_MODES = ("default", "acceptEdits", "plan", "auto", "bypassPermissions", "dontAsk")


def round_snapshot(store: Store, scope: str) -> dict:
    ts = store.tasks()
    return {"done": {t for t, v in ts.items() if v["status"] == "done"}, "tasks": set(ts),
            "qa_runs": int((store.milestones().get(scope) or {}).get("qa_runs", 0))}


def round_summary(store: Store, skill: str, scope: str, before: dict, rc: int, dur: float, log: Path) -> dict:
    """What the parent session reads instead of the child's reports: counts, ids and paths only."""
    store.state = {}
    store.load()
    ms = store.milestones().get(scope) or {}
    ts = store.tasks()
    new = sorted(set(ts) - before["tasks"], key=lambda t: int(t[2:]))
    fixes = [t for t in new if ts[t].get("type") == "fix"]
    done = sorted({t for t, v in ts.items() if v["status"] == "done"} - before["done"], key=lambda t: int(t[2:]))
    sc_path = store.dev / "qa" / scope / "scores.json"
    sc = {}
    if skill == "qa":
        try:
            sc = json.loads(sc_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            sc = {}
    try:
        deferred = len(json.loads((store.dev / "qa" / scope / "findings.json").read_text(encoding="utf-8")).get("deferred") or [])
    except (OSError, json.JSONDecodeError, AttributeError):
        deferred = None
    gate = ms.get("gate")
    if rc != 0:
        verdict = "error"
    elif skill == "qa":
        verdict = "pass" if gate == "passed" else ("fail" if int(ms.get("qa_runs", 0)) > before["qa_runs"] or sc else "unknown")
    else:
        left = [t for t, v in ts.items() if v["milestone"] == scope and v["status"] not in FINISHED]
        verdict = "done" if not left else ("blocked" if any(ts[t]["status"] == "blocked" for t in left) else "partial")
    cost = None
    try:
        cost = (json.loads((store.dev / "costs" / "summary.json").read_text(encoding="utf-8")).get("total") or {}).get("usd")
    except (OSError, json.JSONDecodeError, AttributeError):
        pass
    report = store.dev / "qa" / scope / "report.md"
    return {"skill": skill, "scope": scope, "verdict": verdict, "exit_code": rc, "score": ms.get("score") if skill == "qa" else None,
            "fix_tasks": fixes, "tasks_done": done, "deferred": deferred, "gate": gate, "cost": cost,
            "duration_s": round(dur, 1), "report": str(report.relative_to(store.root)) if report.exists() else None,
            "log": str(log.relative_to(store.root)), "next": next_command(store)}


def headless_allowed_tools(store: Store, kit: Path | None = None) -> list[str]:
    """What a headless session of the kit may run without asking (§17): the kit's own scripts, the git commands of
    the orchestrator, `cd`, the project's commands of architecture.md §8 (tests, lint, type-check) and the safe set
    of audits (dev_perms.safe_rules). Everything else still goes to Needs you."""
    kit = kit or Path(__file__).resolve().parents[3]
    out = [f"Bash(python3 -I *{kit}/skills/*core/scripts/dev_*.py*)", "Bash(cd *)"]
    for verb in ("status", "diff", "log", "show", "rev-parse", "add", "commit", "check-ignore", "ls-files"):
        out += [f"Bash(git {verb}*)", f"Bash(git -C * {verb}*)"]
    try:
        arch = (store.dev / "architecture.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        arch = ""
    for _, cmd in _section_rows(arch, r"^## 8\b.*$"):
        c = qaprep.cell_command(cmd)
        if not qaprep.is_na_cell(cmd) and not re.search(r"[;&|<>`$()]", c) and len(c) <= 200:
            out.append(f"Bash({c}*)")
    import dev_perms  # the kit's safe set for audits: read-only inspection and timed scratch measurements
    out += dev_perms.safe_rules()
    return list(dict.fromkeys(out))


AUDITOR_AGENTS = ("a11y-auditor", "code-reviewer", "copy-reviewer", "data-reviewer", "deps-auditor", "design-reviewer",
                  "docs-reviewer", "ops-reviewer", "performance-auditor", "requirements-reviewer", "security-auditor",
                  "spec-tracer", "test-auditor", "usability-auditor", "visual-reviewer")


def _iso_age(iso: object, ref: float | None = None) -> float | None:
    try:
        t = datetime.strptime(str(iso), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None
    return max(0.0, (ref or time.time()) - t)


def watchdog(store: Store) -> dict:
    wd = quality_cfg(store).get("watchdog") or {}
    out = {"auditor_budget_min": int(wd.get("auditor_budget_min", 30)), "stall_min": int(wd.get("stall_min", 20))}
    with contextlib.suppress(ValueError):
        if os.environ.get("DEV_KIT_STALL_S"):
            out["stall_s"] = max(1.0, float(os.environ["DEV_KIT_STALL_S"]))
    out.setdefault("stall_s", out["stall_min"] * 60.0)
    return out


def qa_auditors(store: Store, scope: str, since: float | None = None) -> list[dict]:
    """The auditors of a milestone's current QA round and where each one is (conventions.md §17): `delivered` (its
    raw file was written after it started, or it ended), `working` (a tool call within stall_min), `stalled`
    (silent for longer, or past its time budget plus stall_min). From the hooks' records: agent-slots.json (start),
    agent-beats.json (last tool call), agents.jsonl (end). Only the latest start of each auditor counts."""
    run = store.dev / "run"
    slots = _read_json(run / "agent-slots.json")
    beats = _read_json(run / "agent-beats.json")
    ended = set()
    with contextlib.suppress(OSError):
        for line in (run / "agents.jsonl").read_text(encoding="utf-8").splitlines():
            with contextlib.suppress(json.JSONDecodeError):
                r = json.loads(line)
                if r.get("event") == "agent_stop" and r.get("agent_id"):
                    ended.add(str(r["agent_id"]).lower())
    wd = watchdog(store)
    ref = time.time()
    floor = since if since is not None else ref - 12 * 3600
    latest: dict[str, tuple[str, dict]] = {}
    for aid, b in slots.items():
        if not isinstance(b, dict) or b.get("scope") != scope or b.get("agent") not in AUDITOR_AGENTS:
            continue
        age = _iso_age(b.get("at"), ref)
        if age is None or ref - age < floor:
            continue
        cur = latest.get(b["agent"])
        if not cur or str(b.get("at")) >= str(cur[1].get("at")):
            latest[b["agent"]] = (aid, b)
    raw = store.dev / "qa" / scope / "raw"
    out = []
    for agent, (aid, b) in sorted(latest.items()):
        started = ref - (_iso_age(b.get("at"), ref) or 0.0)
        files = [f for f in raw.glob(f"{agent}*.json") if f.stat().st_mtime >= started - 1] if raw.is_dir() else []
        bt = beats.get(aid) if isinstance(beats.get(aid), dict) else {}
        idle = _iso_age(bt.get("last") or b.get("at"), ref) or 0.0
        elapsed = ref - started
        if files or aid.lower() in ended:
            status = "delivered" if files else "ended_without_result"
        elif idle > wd["stall_s"] or elapsed > wd["auditor_budget_min"] * 60 + wd["stall_s"]:
            status = "stalled"
        else:
            status = "working"
        todo = bt.get("todo") if isinstance(bt.get("todo"), dict) else {}
        rep = progress_read(store, "agent", agent, scope)
        prog = ({"step": [int(todo.get("done") or 0), int(todo["total"])], **({"stage": todo["stage"]} if todo.get("stage") else {})}
                if todo.get("total") else {})
        if rep and float(rep.get("ts") or 0) >= started - 1:
            prog = {**prog, **_report_fields(rep)}
            idle = min(idle, ref - float(rep["ts"]))
            if status == "stalled" and idle <= wd["stall_s"] and elapsed <= wd["auditor_budget_min"] * 60 + wd["stall_s"]:
                status = "working"
        out.append({"agent": agent, "agent_id": aid, "status": status, "elapsed_s": round(elapsed), "idle_s": round(idle),
                    "last": (bt.get("tool") or None), "progress": progress_text(prog) or None,
                    "output": str(files[0].relative_to(store.root)) if files else None})
    return out


def settle_auditor(store: Store, scope: str, agent: str, why: str) -> Path:
    """Write the result of an auditor that did not finish as incomplete: its dimension is not judged this round,
    the gate cannot pass, no fix task comes from it, and the next round re-runs only it (`dev_score.py select`)."""
    raw = store.dev / "qa" / scope / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    p = raw / f"{agent}.json"
    sha = ""
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        sha = subprocess.run(["git", "-C", str(store.root), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
    atomic_write(p, json.dumps({"auditor": agent, "scope": scope, "sha": sha, "incomplete": why[:160],
                                "summary": f"{agent} did not finish: {why}"[:200], "findings": [], "verdict": "fail"}, indent=2) + "\n")
    return p


def cmd_qa_watch(store: Store, a: argparse.Namespace) -> None:
    """qa-watch M [--wait S] [--settle] [--json]: where each auditor of the round is (delivered, working, stalled),
    waiting up to S seconds (at most 540) while any is still working and none stalled. --settle writes the result of
    each stalled one, and of one that ended without a file, as incomplete (conventions.md §17)."""
    store.load()
    if a.milestone not in store.milestones() and a.milestone != "release":
        fail(f"unknown milestone {a.milestone} (or `release` for the release audit)")
    since = None
    if a.since:
        since = time.time() - (_iso_age(a.since) or 0.0)
    deadline = time.monotonic() + max(0, min(540, a.wait or 0))
    while True:
        rows = qa_auditors(store, a.milestone, since)
        working = [r for r in rows if r["status"] == "working"]
        stuck = [r for r in rows if r["status"] in ("stalled", "ended_without_result")]
        if not working or stuck or time.monotonic() >= deadline:
            break
        time.sleep(min(10.0, max(0.2, deadline - time.monotonic())))
    settled = []
    if a.settle:
        wd = watchdog(store)
        for r in stuck:
            why = ("ended without writing its result" if r["status"] == "ended_without_result"
                   else f"no tool call for {round(r['idle_s'] / 60)} min" if r["idle_s"] > wd["stall_s"]
                   else f"past its {wd['auditor_budget_min']} min budget")
            settled.append(str(settle_auditor(store, a.milestone, r["agent"], why).relative_to(store.root)))
            store.event("auditor_stalled", scope=a.milestone, agent=r["agent"], idle_s=r["idle_s"])
    out = {"milestone": a.milestone, "auditors": rows, "working": len(working), "stalled": [r["agent"] for r in stuck],
           "settled": settled}
    if a.json:
        print(json.dumps(out, indent=2))
        return
    for r in rows:
        print(f"{r['agent']}: {r['status']} · {round(r['elapsed_s'] / 60)} min · last call {round(r['idle_s'] / 60)} min ago"
              + (f" · {r['progress']}" if r.get("progress") and r["status"] != "delivered" else "")
              + (f" · {r['output']}" if r["output"] else ""))
    if stuck:
        print(f"stalled: {', '.join(out['stalled'])}" + (f" · settled as incomplete: {', '.join(settled)}" if settled else
                                                          " · stop them and run qa-watch again with --settle"))


def cmd_round(store: Store, a: argparse.Namespace) -> None:
    """run SKILL SCOPE: one QA round or one milestone's implementation in a headless child session of Claude Code
    (`claude -p "/dev-kit:<skill> <scope> --round-child" --plugin-dir <kit>`), with a clean context, the same project
    directory and permission mode, and the kit's own commands allowed (headless_allowed_tools); it waits and prints a
    JSON summary for the parent, which never reads the child's reports (conventions.md §17). The child logs into the
    parent's telemetry session (`parent_session`). Whatever way it ends, `reconcile` then makes the state true (slots closed, tasks left in progress
    blocked with their attempt in the ledger)."""
    store.load()
    if a.skill not in ROUND_SKILLS:
        fail(f"round run takes {' or '.join(ROUND_SKILLS)}")
    if a.scope not in store.milestones():
        fail(f"unknown milestone {a.scope}")
    if a.permission_mode and a.permission_mode not in PERMISSION_MODES:
        fail(f"--permission-mode must be one of {', '.join(PERMISSION_MODES)}")
    exe = os.environ.get("DEV_KIT_CLAUDE") or shutil.which("claude")
    if not exe:
        fail("`claude` is not on PATH: run the round in this session instead (plan B, conventions.md §17)", 3)
    mk = _read_json(round_marker(store))
    if mk and _pid_alive(mk.get("pid")):
        fail(f"a round is already running ({mk.get('skill')} {mk.get('scope')}, pid {mk.get('pid')})")
    kit = Path(__file__).resolve().parents[3]
    run = store.dev / "run" / "rounds"
    run.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    rid = f"{a.skill}-{a.scope}-{stamp}"
    log = run / f"{rid}.log"
    prompt = f"/dev-kit:{a.skill} {a.scope} --round-child"
    cmd = [exe, "-p", prompt, "--plugin-dir", str(kit), "--output-format", "json"]
    mode = a.permission_mode or os.environ.get("DEV_KIT_PERMISSION_MODE")
    if mode:
        cmd += ["--permission-mode", mode]
    cmd += ["--allowedTools", *headless_allowed_tools(store, kit)]
    env = {**os.environ, "DEV_KIT_PARENT_SESSION": tel.session_id(store.dev), "DEV_KIT_ROUND_CHILD": "1",
           "DEV_KIT_ROUND_ID": rid, "CLAUDE_PROJECT_DIR": str(store.root)}
    before = round_snapshot(store, a.scope)
    started = now()
    t0 = time.monotonic()
    stalled: dict = {}
    try:
        with log.open("w", encoding="utf-8") as fh:
            proc = subprocess.Popen(cmd, cwd=store.root, env=env, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
            atomic_write(round_marker(store), json.dumps({"pid": os.getpid(), "child": proc.pid, "skill": a.skill,
                                                          "scope": a.scope, "round": rid, "started": started}) + "\n")
            deadline = t0 + a.timeout * 60 if a.timeout else None
            stall_s = watchdog(store)["stall_s"]
            rc = None
            while rc is None:
                try:
                    rc = proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    # heartbeat: the round's last tool call (orchestrator or agent); none for stall_min = stalled
                    act = _read_json(store.dev / "run" / "round-activity.json")
                    beat = time.time() - (_iso_age(act.get("at")) or 0.0) if act.get("round") == rid else None
                    last = max(beat or 0.0, time.time() - (time.monotonic() - t0))
                    if time.time() - last > stall_s:
                        stalled = {"idle_s": round(time.time() - last), "what": act.get("what") if beat else None,
                                   "agent": act.get("agent") if beat else None}
                    if stalled or (deadline and time.monotonic() > deadline):
                        with contextlib.suppress(OSError):
                            os.killpg(proc.pid, signal.SIGTERM)
                        try:
                            proc.wait(timeout=30)
                        except subprocess.TimeoutExpired:
                            with contextlib.suppress(OSError):
                                os.killpg(proc.pid, signal.SIGKILL)
                            proc.wait()
                        rc = 126 if stalled else 124
    except OSError as e:
        round_marker(store).unlink(missing_ok=True)
        fail(f"cannot start the child session: {e}", 3)
    round_marker(store).unlink(missing_ok=True)
    why = (f"round {rid} stalled: no tool call for {round(stalled['idle_s'] / 60)} min"
           + (f" (last: {stalled.get('agent') or 'orchestrator'} {str(stalled.get('what') or '')[:60]})" if stalled.get("what") else "")
           if stalled else
           f"round {rid} ended with exit code {rc}" if rc else f"round {rid} ended with the task unfinished")
    with store.transaction():
        rec = reconcile(store, a.scope, started, why)
    out = round_summary(store, a.skill, a.scope, before, rc, time.monotonic() - t0, log)
    out["reconciled"] = rec
    if a.skill == "qa":  # what the next round reuses and what it re-runs (dev_score.py select --raw-dir)
        rows = qa_auditors(store, a.scope, time.time() - (time.monotonic() - t0) - 5)
        out["auditors"] = {"delivered": [r["agent"] for r in rows if r["status"] == "delivered"],
                           "undelivered": [r["agent"] for r in rows if r["status"] != "delivered"]}
        if stalled:
            for ag in out["auditors"]["undelivered"]:
                settle_auditor(store, a.scope, ag, why[:160])
    if stalled:
        out["stalled"] = stalled
        out["verdict"] = "stalled"
    tel.safe_emit(store.dev, "round_run", {"skill": a.skill, "scope": a.scope, "outcome": "ok" if rc == 0 else "failed",
                                           "verdict": out["verdict"], "score": out["score"], "fix_tasks": len(out["fix_tasks"]),
                                           "tasks_done": len(out["tasks_done"]), "exit_code": rc, "duration_s": out["duration_s"],
                                           "reconciled": len(rec["tasks_blocked"])})
    print(json.dumps(out, indent=2))
    if rc != 0:
        raise SystemExit(1)


# ---------------------------------------------------------------- verified facts (.dev/facts.md, conventions.md §2)
# Same high-signal patterns as checklists/security-secrets.md, plus personal data (e-mail, CPF, card-like numbers).
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"), re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    re.compile(r"sk_live_[0-9a-zA-Z]{10,}"), re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), re.compile(r"ghp_[A-Za-z0-9]{36}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\."),
    re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*[\"']?[^\s\"']{8,}"),
]
PII_PATTERNS = [re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), re.compile(r"\b(?:\d[ -]?){13,19}\b")]


def sensitive(text: str) -> str | None:
    for rx in SECRET_PATTERNS:
        if rx.search(text):
            return "a secret (security-secrets.md patterns)"
    for rx in PII_PATTERNS:
        if rx.search(text):
            return "personal data"
    return None


def facts(store: Store) -> dict:
    return store.state.setdefault("facts", {})


def write_facts_md(store: Store) -> None:
    out = ["# Verified facts", "", "> Generated by `dev_state.py fact` (conventions.md §2); never edit by hand. One fact per line, with "
           "its evidence and the commit it was verified on. A fact proven wrong is struck through, never deleted.", ""]
    for k, f in sorted(facts(store).items(), key=lambda kv: int(kv[0][2:])):
        tags = (f" [files: {', '.join(f['files'])}]" if f.get("files") else "") + (f" [acs: {', '.join(f['acs'])}]" if f.get("acs") else "")
        line = f"{k} {f['text']} — evidence: {f['evidence']} @{f.get('sha') or '-'} — {f['date']}, {f['origin']}{tags}"
        st = f.get("stale")
        out.append(f"- ~~{line}~~ → contradicted by {st['by']} ({st['evidence']}, {st['date']})" if st else f"- {line}")
    store.stage(store.dev / "facts.md", "\n".join(out) + "\n")


def facts_for(store: Store, files: list[str], acs: list[str], limit: int = 10) -> list[tuple[str, dict]]:
    """Live facts whose files or ACs cross these (a folder tag covers what is under it), newest first."""
    want_acs = {x.upper() for a in acs for x in re.findall(rf"\b{dids.AC}\b", str(a), re.I)}
    fs = [f.strip().strip("/") for f in files if f.strip()]
    hits = []
    for k, f in (store.state.get("facts") or {}).items():
        if f.get("stale"):
            continue
        ff = [x.strip("/") for x in f.get("files") or []]
        if any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for x in ff for y in fs) or (set(f.get("acs") or []) & want_acs):
            hits.append((k, f))
    return sorted(hits, key=lambda kv: (kv[1].get("at") or "", int(kv[0][2:])), reverse=True)[:limit]


def cmd_fact(store: Store, a: argparse.Namespace) -> None:
    """add --text --evidence [--files] [--acs] --origin [--sha] | stale K-nnn --by --evidence | list [--files] [--acs] [--all] [--json]."""
    store.load()
    split = lambda v: [x.strip() for x in re.split(r"[,\s]+", v or "") if x.strip()]  # noqa: E731
    if a.action == "add":
        text, ev = (a.text or "").strip(), (a.evidence or "").strip()
        if not text:
            fail("fact add needs --text")
        if not ev:
            fail("a fact needs --evidence: file:line or the command that shows it")
        why = sensitive(text + " " + ev)
        if why:
            fail(f"refused: the fact or its evidence contains {why}; write the fact without it")
        if not a.origin or not re.fullmatch(rf"({dids.TASK}|{dids.FINDING}|{dids.SCOPED_FINDING}|{dids.ISSUE}|qa/{dids.MILESTONE}(?: {dids.RELEASE})?|{dids.MILESTONE}|release|user)", a.origin):
            fail("--origin is T-nnn, F-nnn, I-nnn, qa/<M> R<n>, release or user")
        n = int(store.state.get("next_fact_id", 1))
        store.state["next_fact_id"] = n + 1
        fid = f"K-{n:03d}"
        acs = [x.upper() for x in split(a.acs)]
        if any(not dids.is_id("ac", x) for x in acs):
            fail("--acs takes AC ids")
        facts(store)[fid] = {"text": text.replace("\n", " ")[:400], "evidence": ev.replace("\n", " ")[:300],
                             "sha": (a.sha or _git(store, "rev-parse", "--short", "HEAD") or "")[:12] or None, "date": today(),
                             "at": now(), "origin": a.origin, "files": split(a.files), "acs": acs}
        write_facts_md(store)
        store.save()
        store.event("fact", transition="add", origin={"T": "task", "F": "finding", "I": "issue", "q": "qa", "M": "milestone"}.get(a.origin[0], a.origin))
        print(fid)
        return
    if a.action == "stale":
        if not a.id or a.id not in facts(store):
            fail(f"unknown fact {a.id}")
        if not a.by or not (a.evidence or "").strip():
            fail("fact stale needs --by <origin> and --evidence")
        if sensitive(a.evidence):
            fail("refused: the evidence contains a secret or personal data")
        facts(store)[a.id]["stale"] = {"by": a.by, "evidence": a.evidence.strip()[:300], "date": today(), "at": now()}
        write_facts_md(store)
        store.save()
        store.event("fact", transition="stale")
        print(f"{a.id} struck through: contradicted by {a.by}")
        return
    rows = facts_for(store, split(a.files), split(a.acs), limit=10 ** 6) if (a.files or a.acs) else \
        sorted(facts(store).items(), key=lambda kv: int(kv[0][2:]))
    if not a.all:
        rows = [(k, f) for k, f in rows if not f.get("stale")]
    if a.json:
        print(json.dumps([{"id": k, **f} for k, f in rows], indent=2, ensure_ascii=False))
        return
    for k, f in rows:
        print(f"{k}{' (stale)' if f.get('stale') else ''} {f['text']} — {f['evidence']} @{f.get('sha') or '-'}")


# ---------------------------------------------------------------- lessons of method per role (conventions.md §13)
LESSON_MAX = 8
AGENT_NAME = re.compile(r"^[a-z][a-z0-9-]{1,40}$")


def lessons_path(store: Store, agent: str) -> Path:
    return store.dev / "lessons" / f"{agent}.md"


def lesson_lines(store: Store, agent: str) -> list[str]:
    p = lessons_path(store, agent)
    try:
        text = store.read_text(p) if store.file_exists(p) else ""
    except OSError:
        return []
    return [ln[2:].strip() for ln in text.splitlines() if ln.startswith("- ")]


def kit_agent_names() -> set[str]:
    d = Path(__file__).resolve().parents[3] / "agents"
    return {p.stem for p in d.glob("*.md")}


def write_lessons(store: Store, agent: str, lines: list[str]) -> None:
    body = [f"# Lessons for {agent}", "", "> Method only, never project facts (those go to .dev/facts.md). Added with the user's "
            f"confirmation by `dev_state.py lesson add`; at most {LESSON_MAX}. The kit adds them to every prompt of this agent.", ""]
    store.stage(lessons_path(store, agent), "\n".join(body + [f"- {x}" for x in lines]) + "\n")


def lesson_suggestions(store: Store) -> list[dict]:
    """Method failures the session log shows per agent (conventions.md §13): a dispute rate above 40% in two or more
    milestones, fixes that did not hold, fence denials, repeated escalations. Each cites its evidence."""
    try:
        events = tel.read_events(store.dev)[0]
    except (OSError, ValueError):
        return []
    have = {a: lesson_lines(store, a) for a in kit_agent_names()}
    dismissed = set(store.state.get("lessons_dismissed") or [])
    out = []
    rates = tel.dispute_rates(events)
    for aud, r in sorted(rates.items()):
        hot = [sc for sc, x in r["by_scope"].items() if x["challenged"] and x["disputed"] / x["challenged"] > 0.4]
        if len(hot) >= 2:
            out.append({"agent": aud, "signal": "dispute_rate", "text": "Reproduce the failure (a test run or file:line evidence) "
                        "before reporting a high or critical finding; report a suspicion as medium with confidence low.",
                        "evidence": f"{r['disputed']}/{r['challenged']} findings disputed; above 40% in {', '.join(sorted(hot))}"})
    # fence denials by kind (3.32.0): edits outside the task's files, commands run outside the worktree (the shell's
    # directory is not kept between an agent's Bash calls), forbidden git commands. Each kind has its own lesson.
    deny: dict[tuple[str, str], int] = {}
    for e in events:
        if e["event"] == "fence_deny":
            r, tool = str(e.get("reason") or ""), str(e.get("tool") or "")
            kind = ("cwd" if r == "outside_cwd" or (r == "outside_worktree" and tool == "bash")
                    else "files" if r in ("outside_files", "outside_worktree") else "git" if r.startswith("git") else "other")
            key = (e.get("agent") or "implementer", kind)
            deny[key] = deny.get(key, 0) + 1
    lesson = {"files": ("Read the task's files: list first; when the change needs another file, stop and report the dependency "
                        "instead of editing around the fence.", "edits outside the task's files denied"),
              "cwd": ("Run each command that must happen in your worktree with the worktree in the same Bash call (`cd <worktree> "
                      "&& <command>` or `git -C <worktree>`): the shell's directory is not kept between calls.",
                      "commands outside the worktree denied"),
              "git": ("Never run git commands that change branches, history or other worktrees: commit in your worktree and let "
                      "the orchestrator integrate.", "forbidden git commands denied")}
    for (ag, kind), n in sorted(deny.items()):
        if n >= 3 and kind in lesson:
            out.append({"agent": ag, "signal": "fence_deny" if kind == "files" else f"fence_deny_{kind}", "text": lesson[kind][0],
                        "evidence": f"{n} {lesson[kind][1]}"})
    reopened = sum(1 for e in events if e["event"] == "task" and e.get("transition") == "reopen")
    if reopened >= 2:
        out.append({"agent": "implementer", "signal": "fix_not_held", "text": "Before reporting a fix done, re-run the auditor's "
                    "reproduction or the test that showed the finding, not only the unit tests you wrote.",
                    "evidence": f"{reopened} fix tasks reopened because the finding was still open"})
    esc: dict[str, int] = {}
    for e in events:
        if e["event"] == "escalation" and e.get("agent"):
            esc[e["agent"]] = esc.get(e["agent"], 0) + 1
    for ag, n in sorted(esc.items()):
        if n >= 3:
            out.append({"agent": ag, "signal": "escalations", "text": "Read the whole scope list and the previous findings before "
                        "judging; say what you could not verify instead of guessing.", "evidence": f"{n} model escalations"})
    return [x for x in out if x["text"] not in have.get(x["agent"], []) and f"{x['agent']}:{x['signal']}" not in dismissed]


def cmd_lesson(store: Store, a: argparse.Namespace) -> None:
    """add AGENT "<text>" (the user's confirmation) | rm AGENT N | show AGENT (the block skills add to its prompt) |
    list [--json] | suggest [--json] | dismiss AGENT SIGNAL."""
    store.load()
    if a.action in ("add", "rm", "show", "dismiss") and (not a.agent or not AGENT_NAME.match(a.agent)):
        fail("give the agent's name (e.g. code-reviewer)")
    if a.action == "add":
        text = " ".join(a.rest).strip()
        if not text:
            fail('lesson add needs the text: lesson add <agent> "<method lesson>"')
        if a.agent not in kit_agent_names():
            fail(f"unknown agent {a.agent}")
        if sensitive(text):
            fail("refused: a lesson is method only; it contains a secret or personal data")
        cur = lesson_lines(store, a.agent)
        if len(cur) >= LESSON_MAX:
            fail(f"{a.agent} already has {LESSON_MAX} lessons: consolidate them first (merge similar ones with `lesson rm` and one "
                 "`lesson add`), /dev-kit:feedback proposes the consolidation")
        write_lessons(store, a.agent, cur + [text.replace("\n", " ")[:300]])
        store.event("lesson", agent=a.agent, transition="add")
        store.log(f"lesson add {a.agent}")
        print(f"{a.agent}: lesson {len(cur) + 1} of {LESSON_MAX} added")
        return
    if a.action == "rm":
        cur = lesson_lines(store, a.agent)
        try:
            i = int(a.rest[0]) - 1
            assert 0 <= i < len(cur)
        except (IndexError, ValueError, AssertionError):
            fail(f"lesson rm {a.agent} <n>, n from 1 to {len(cur)}")
        cur.pop(i)
        write_lessons(store, a.agent, cur)
        store.event("lesson", agent=a.agent, transition="rm")
        print(f"{a.agent}: {len(cur)} lesson(s) left")
        return
    if a.action == "dismiss":
        sig = (a.rest or [""])[0]
        store.state.setdefault("lessons_dismissed", []).append(f"{a.agent}:{sig}")
        store.save()
        print(f"{a.agent}: suggestion {sig} dismissed")
        return
    if a.action == "show":
        ls = lesson_lines(store, a.agent)
        if ls:
            print(f"Lessons for this role in this project (.dev/lessons/{a.agent}.md):\n" + "\n".join(f"  - {x}" for x in ls))
        return
    if a.action == "suggest":
        sug = lesson_suggestions(store)
        if a.json:
            print(json.dumps(sug, indent=2))
        else:
            for x in sug:
                print(f"{x['agent']} ({x['signal']}): {x['text']} · evidence: {x['evidence']}")
        return
    allx = {ag: lesson_lines(store, ag) for ag in sorted(kit_agent_names())}
    allx = {k: v for k, v in allx.items() if v}
    if a.json:
        print(json.dumps(allx, indent=2))
    else:
        for ag, ls in allx.items():
            print(f"{ag}: " + " | ".join(ls))


# ---------------------------------------------------------------- slots and the file fence (conventions.md §17)

def slot_path(store: Store, n: int) -> Path:
    return store.dev / "run" / "slots" / f"{n}.json"


def close_auditor_slots(store: Store) -> list[int]:
    """Slots opened for auditors (no task) stay open after their round unless something closes them (3.33.0: the
    hello-world gate left five). qa-close closes them; an auditor needs no open slot (its `Slot:` binds the watchdog)."""
    closed = []
    folder = store.dev / "run" / "slots"
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        rec = _read_json(f)
        if rec and not rec.get("closed_at") and not rec.get("task") and rec.get("agent") in AUDITOR_AGENTS:
            rec["closed_at"] = now()
            store.stage(f, json.dumps(rec, indent=2) + "\n")
            if f.stem.isdigit():
                closed.append(int(f.stem))
    if closed:
        store.log(f"auditor slots closed: {', '.join(map(str, closed))}")
    return closed


def git_env() -> dict:
    """The environment of the kit's git calls: no optional lock (a `git status` that refreshes the index would take
    .git/index.lock, and a parallel land or commit then fails on it; 3.40.0)."""
    return {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}


def run_soft(argv: list[str], cwd: str | None = None, timeout: float | None = None,
             env: dict | None = None) -> subprocess.CompletedProcess:
    """subprocess.run(capture_output, text) whose timeout ends the command with SIGTERM first, then SIGKILL 10 s
    later: git removes its index.lock on SIGTERM and a shell runs its traps, where subprocess.run's SIGKILL left a
    stale lock behind (3.40.0). Raises subprocess.TimeoutExpired after the command is gone, as subprocess.run does."""
    proc = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError):
            os.killpg(proc.pid, signal.SIGTERM)
        try:
            out, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, signal.SIGKILL)
            out, err = proc.communicate()
        raise subprocess.TimeoutExpired(argv, timeout or 0, output=out, stderr=err)
    return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def _gitc(cwd: Path, *args: str, timeout: int = 120) -> subprocess.CompletedProcess:
    try:
        return run_soft(["git", "-C", str(cwd), *args], timeout=timeout, env=git_env())
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", f"git {args[0] if args else ''} passed {timeout}s")
    except (OSError, subprocess.SubprocessError) as e:
        return subprocess.CompletedProcess(args, 1, "", str(e))


STALE_LOCK_S = 10  # an empty index.lock this old with no git process running has no holder


def _git_running() -> bool | None:
    """Whether any git process runs on this machine (None: cannot tell). DEV_KIT_GIT_RUNNING=0|1 pins it (tests)."""
    if os.environ.get("DEV_KIT_GIT_RUNNING") in ("0", "1"):
        return os.environ["DEV_KIT_GIT_RUNNING"] == "1"
    proc = Path("/proc")
    if proc.is_dir():
        for d in proc.iterdir():
            if d.name.isdigit():
                with contextlib.suppress(OSError):
                    if (d / "comm").read_text(encoding="utf-8").strip() in ("git", "git-remote-http", "git-remote-https"):
                        return True
        return False
    try:
        out = subprocess.run(["ps", "-A", "-o", "comm="], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return any(Path(x.strip()).name == "git" for x in out.splitlines())


def index_locks(store: Store, *dirs: Path) -> list[Path]:
    """The index.lock files of the main checkout and of the given worktrees that exist now."""
    out = []
    for d in (store.root, *dirs):
        gd = (_gitc(d, "rev-parse", "--absolute-git-dir", timeout=30).stdout or "").strip() if d.exists() else ""
        if gd and (Path(gd) / "index.lock").exists():
            out.append(Path(gd) / "index.lock")
    return out


def stale_index_locks(store: Store, *dirs: Path) -> list[Path]:
    """Empty index.lock files older than STALE_LOCK_S while no git process runs: a git killed mid-write left them,
    and every later add or commit fails on them (3.40.0)."""
    locks = []
    for p in index_locks(store, *dirs):
        with contextlib.suppress(OSError):
            st = p.stat()
            if st.st_size == 0 and time.time() - st.st_mtime >= STALE_LOCK_S:
                locks.append(p)
    return locks if locks and _git_running() is False else []


def stale_lock_stop(store: Store, *dirs: Path) -> str | None:
    locks = stale_index_locks(store, *dirs)
    if not locks:
        return None
    return (f"stale git lock: {', '.join(map(str, locks))} (empty, no git process running); a git killed mid-write left it "
            "and every add or commit fails on it. Remove it with `dev_state.py git-unlock`, then run this again")


def cmd_git_unlock(store: Store, a: argparse.Namespace) -> None:
    """Remove the stale index.lock files of the main checkout and of the kit's task worktrees: empty, older than
    STALE_LOCK_S, and no git process running. A lock with content or a running git is never touched."""
    wts = sorted((store.dev / "run" / "worktrees").glob("*")) if (store.dev / "run" / "worktrees").is_dir() else []
    every = index_locks(store, *wts)
    stale = stale_index_locks(store, *wts)
    for p in stale:
        with contextlib.suppress(OSError):
            p.unlink()
    for p in every:
        print(f"{p}: {'removed (stale)' if p in stale else 'kept (not empty, recent, or git is running)'}")
    if stale:
        store.log(f"git-unlock removed {len(stale)} stale index.lock")
        store.event("git_unlock", removed=len(stale))
    if not every:
        print("no index.lock")


def task_target_dir(store: Store, t: dict) -> Path:
    """Where a task is integrated: the main checkout, or the worktree of its pipeline branch (§19)."""
    br = t.get("branch")
    if br:
        wt = store.dev / "run" / "worktrees" / br.replace("/", "-")
        return wt if wt.exists() else store.root
    return store.root


def check_base(store: Store, base: str, t: dict) -> str | None:
    """Why a worktree base is wrong for this project, or None. The base must hold what the main checkout holds:
    the kit's tracked state and the task's files that already exist (a base without them is another branch)."""
    if _gitc(store.root, "ls-files", "--error-unmatch", ".dev/state.json", timeout=30).returncode == 0 \
            and _gitc(store.root, "cat-file", "-e", f"{base}:.dev/state.json", timeout=30).returncode != 0:
        return f"{base} has no .dev/state.json, which the main checkout tracks"
    head_files = [f for f in t.get("files") or [] if f and not f.endswith("/")
                  and _gitc(store.root, "cat-file", "-e", f"HEAD:{f}", timeout=30).returncode == 0]
    missing = [f for f in head_files if _gitc(store.root, "cat-file", "-e", f"{base}:{f}", timeout=30).returncode != 0]
    if missing:
        return f"{base} lacks the task's files that exist on HEAD: {', '.join(missing[:5])}"
    return None


DEP_DIRS = ("node_modules", ".venv")
MANIFEST_RE = re.compile(r"(^|/)(package(-lock)?\.json|pnpm-lock\.yaml|yarn\.lock|requirements[^/]*\.txt|pyproject\.toml|"
                         r"poetry\.lock|uv\.lock|Pipfile(\.lock)?)$")


def git_cfg(store: Store) -> dict:
    return ((store.state.get("autonomy") or {}).get("git") or {}) if isinstance(store.state.get("autonomy"), dict) else {}


def dep_dirs(root: Path) -> list[str]:
    """The installed dependency folders of the Project root and of its subprojects one or two levels down
    (`app/node_modules`, `services/api/.venv`), so a monorepo's worktree gets them too (3.41.0)."""
    out = [d for d in DEP_DIRS if (root / d).is_dir()]
    skip = set(DEP_DIRS) | {".git", ".dev", "dist", "build", ".claude"}
    for lvl1 in sorted(p for p in root.iterdir() if p.is_dir() and p.name not in skip and not p.name.startswith(".")) if root.is_dir() else []:
        for sub in [lvl1] + sorted(q for q in lvl1.iterdir() if q.is_dir() and q.name not in skip and not q.name.startswith(".")):
            for d in DEP_DIRS:
                if (sub / d).is_dir() and not (sub / d).is_symlink():
                    out.append(str((sub / d).relative_to(root)))
    return out[:20]


ENV_FILES = (".env", ".env.local", ".env.test")


def _ignore_link(wt: Path, rel: str) -> bool:
    """Make git ignore a link named `rel` in the worktree: a `node_modules/` rule (trailing slash) matches a folder,
    never a symlink, so the link went unignored and was removed (3.41.0). The pattern goes to the repository's
    info/exclude (shared by every worktree, never committed)."""
    if _gitc(wt, "check-ignore", "-q", "--no-index", rel, timeout=30).returncode == 0:
        return True
    common = (_gitc(wt, "rev-parse", "--git-common-dir", timeout=30).stdout or "").strip()
    if not common:
        return False
    ex = (wt / common if not Path(common).is_absolute() else Path(common)) / "info" / "exclude"
    try:
        ex.parent.mkdir(parents=True, exist_ok=True)
        cur = ex.read_text(encoding="utf-8") if ex.exists() else ""
        line = f"/{rel}"
        if line not in cur.splitlines():
            ex.write_text(cur + ("" if cur.endswith("\n") or not cur else "\n")
                          + "# dev-kit: links into task worktrees\n" * ("dev-kit: links" not in cur) + line + "\n", encoding="utf-8")
    except OSError:
        return False
    return _gitc(wt, "check-ignore", "-q", "--no-index", rel, timeout=30).returncode == 0


def link_worktree_deps(store: Store, wt: Path, t: dict) -> list[str]:
    """What the implementer did by hand in its step 3a: link the Project root's installed dependencies (node_modules,
    .venv, also in subprojects such as app/node_modules), its git-ignored env files (.env, app/.env) and the paths of
    autonomy.git.worktree_links into a new worktree, so it runs the tests without installing; never dependencies for a
    task that changes a manifest or a lockfile (it installs into its own worktree). A link is made ignored through
    info/exclude when the project's rule does not match a symlink; one git would still commit is removed again."""
    out = []
    manifest = any(MANIFEST_RE.search(str(f)) for f in t.get("files") or [])
    if manifest:
        out.append("not linked: the task changes a manifest or lockfile (install into this worktree, never through a link)")
    deps = [] if manifest else dep_dirs(store.root)
    envs = [str(p.relative_to(store.root)) for name in ENV_FILES for p in [store.root / name, *sorted(store.root.glob(f"*/{name}"))]
            if p.is_file() and not p.is_symlink()]
    extra = [x.strip().strip("/") for x in git_cfg(store).get("worktree_links") or [] if (store.root / x.strip().strip("/")).exists()]
    for d in dict.fromkeys(deps + envs + extra):
        src, dst = store.root / d, wt / d
        if not src.exists() or dst.exists() or dst.is_symlink():
            continue
        if d in envs and _gitc(store.root, "check-ignore", "-q", d, timeout=30).returncode != 0:
            continue  # a committed env file is already in the worktree's checkout
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.symlink_to(src, target_is_directory=src.is_dir())
        except OSError as e:
            out.append(f"{d}: not linked ({e})")
            continue
        if not _ignore_link(wt, d):
            dst.unlink()
            out.append(f"{d}: not linked: git would commit a link named {d} (add `{d}` to .gitignore)")
            continue
        out.append(f"{d} linked from the Project root")
    if any(Path(d).name == ".venv" for d in deps) and (store.root / "src").is_dir() and (store.root / "pyproject.toml").exists():
        out.append(f"python: the shared .venv's editable install points to the main checkout: run tests with PYTHONPATH={wt / 'src'}")
    if any(Path(d).name == "node_modules" for d in deps):
        out.append("typescript: `tsc -b` writes its tsbuildinfo into the shared node_modules/.tmp; pass --tsBuildInfoFile under "
                   "the worktree (the worktree's removal deletes what it wrote there)")
    return out


def task_acs(t: dict) -> list[str]:
    return sorted({m.group(0).upper() for x in t.get("acceptance") or [] for m in re.finditer(rf"\b{dids.AC}\b", str(x))},
                  key=lambda x: int(re.sub(r"\D", "", x) or 0))


TEST_PATH_RE = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|[._-](test|spec)s?\.[a-z0-9]+$|(^|/)test_[^/]+$|_test\.[a-z0-9]+$", re.I)


TEST_BODY_RE = re.compile(r"\bdef test|\bit\(|\btest\(|\bdescribe\(|\bassert|\bexpect\(|#\[test\]|\bfunc Test|@Test\b")


def ac_mentioned(ac: str, text: str) -> bool:
    """A test names an AC as AC-3, AC_3 or ac3 / ac_3 / ac03 inside a name (test_ac3_greets): the forms implementers
    write, so a test named that way needs no extra comment to pass selfcheck (3.32.0)."""
    m = re.fullmatch(r"(?i)AC-?(\d+)", ac.strip())
    if not m:
        return bool(re.search(rf"\b{re.escape(ac)}\b", text, re.I))
    return bool(re.search(rf"(?i)(?<![A-Za-z0-9])ac[-_]?0*{int(m.group(1))}(?![0-9])", text))


def cmd_selfcheck(store: Store, a: argparse.Namespace) -> None:
    """The task's ACs that no test names (implementer step 4b, conventions.md §3: a test names its AC id in its name or
    a comment), searched in the task's worktree (or --cwd, else the checkout) by git's tracked and new files. Exit 1
    when one is missing."""
    store.load()
    t = store.task(a.task)
    acs = task_acs(t)
    cwd = Path(a.cwd) if a.cwd else None
    if cwd is None:
        wts = [r for r in open_slots(store).values() if r.get("task") == a.task and r.get("worktree")]
        cwd = Path(wts[0]["worktree"]) if wts else store.root
    r = _gitc(cwd, "ls-files", "-z", "--cached", "--others", "--exclude-standard", timeout=60)
    files = [x for x in (r.stdout or "").split("\0") if x and TEST_PATH_RE.search(x)]
    found: dict[str, list[str]] = {ac: [] for ac in acs}
    for rel in files:
        try:
            text = (cwd / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not TEST_BODY_RE.search(text):  # a file with no test or assertion names nothing (3.32.0)
            continue
        for ac in acs:
            if ac_mentioned(ac, text):
                found[ac].append(rel)
    missing = [ac for ac, v in found.items() if not v]
    res = {"task": a.task, "acs": acs, "in_tests": {k: v[:5] for k, v in found.items() if v}, "missing": missing, "searched": len(files)}
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"selfcheck {a.task}: {len(acs) - len(missing)} of {len(acs)} AC(s) named in a test ({len(files)} test file(s) searched)"
              + "".join(f"\n  missing {ac}: name it in a test (its name or a comment)" for ac in missing))
    if missing:
        sys.exit(1)


def open_worktree(store: Store, tid: str, t: dict) -> dict:
    """The task's own worktree (.dev/run/worktrees/T-nnn on dev-kit/T-nnn), created by the kit from the work branch
    (or the task's pipeline branch), never left to the agent tool. A branch left by an earlier attempt is reused."""
    wt = store.dev / "run" / "worktrees" / tid
    br = f"dev-kit/{tid}"
    base_ref = t.get("branch") or work_branch(store)
    if t.get("branch") and _gitc(store.root, "rev-parse", "--verify", "--quiet", f"refs/heads/{base_ref}", timeout=30).returncode != 0:
        fail(f"{tid} belongs on {base_ref}, which does not exist yet: run `pipeline worktree {base_ref}` first")
    base_sha = (_gitc(store.root, "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}", timeout=30).stdout or "").strip()
    if not base_sha and not t.get("branch") and baseline_commit(store, base_ref):
        base_sha = (_gitc(store.root, "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}", timeout=30).stdout or "").strip()
    if not base_sha:
        fail(f"cannot resolve the work branch {base_ref} (set autonomy.git.base_branch, or check it out and commit once)")
    exists = _gitc(store.root, "rev-parse", "--verify", "--quiet", f"refs/heads/{br}", timeout=30).returncode == 0
    reused = foreign = False
    other = branch_worktree(store, br) if exists and not wt.exists() else None
    if other:
        # an earlier attempt made elsewhere (Claude Code's own isolation before 3.5.0: .claude/worktrees/T-nnn):
        # `git worktree add` would refuse the branch, so the kit works in that worktree instead
        why = check_base(store, br, t)
        if why:
            fail(f"refusing the worktree of {tid} at {other}: {why}")
        wt, foreign = other, True
    if wt.exists():
        reused = True
    else:
        why = check_base(store, base_sha, t)
        if why:
            fail(f"refusing the worktree of {tid}: {why}")
        wt.parent.mkdir(parents=True, exist_ok=True)
        r = _gitc(store.root, "worktree", "add", str(wt), br) if exists else _gitc(store.root, "worktree", "add", "-b", br, str(wt), base_sha)
        if r.returncode != 0:
            fail(f"git worktree add failed for {tid}: {r.stderr.strip()[:300]}")
        reused = exists
    if reused:
        mb = (_gitc(store.root, "merge-base", base_sha, br, timeout=30).stdout or "").strip()
        base_sha = mb or base_sha
    top = (_gitc(wt, "rev-parse", "--show-toplevel", timeout=30).stdout or "").strip()
    if not top or os.path.realpath(top) != os.path.realpath(wt):
        fail(f"{wt} is not a worktree of its own (git says {top or 'nothing'})")
    return {"worktree": str(wt), "branch": br, "base_ref": base_ref, "base_sha": base_sha, "reused": reused, "foreign": foreign}


def branch_worktree(store: Store, br: str) -> Path | None:
    """The worktree (other than the main checkout) that has `br` checked out, wherever it is."""
    path = None
    for line in (_gitc(store.root, "worktree", "list", "--porcelain", timeout=30).stdout or "").splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):]
        elif line.strip() == f"branch refs/heads/{br}" and path and os.path.realpath(path) != os.path.realpath(store.root):
            return Path(path)
    return None


def previous_work(store: Store, tid: str) -> dict | None:
    """Where an earlier attempt of a task left its work: the kit's worktree, another worktree on dev-kit/T-nnn, or
    that branch alone. None when there is none."""
    br = f"dev-kit/{tid}"
    wt = store.dev / "run" / "worktrees" / tid
    if wt.exists():
        return {"worktree": str(wt), "branch": br}
    other = branch_worktree(store, br)
    if other:
        return {"worktree": str(other), "branch": br}
    if _gitc(store.root, "rev-parse", "--verify", "--quiet", f"refs/heads/{br}", timeout=30).returncode == 0:
        return {"worktree": None, "branch": br}
    return None


def begin_task(store: Store, tid: str, via: str) -> None:
    """A command that brings a task's work into play (slot open, slot apply, reconcile --adopt) records its start
    when nobody did: the state never shows `todo` for a task being worked on. A blocked task must be unblocked
    first (its block is a decision); a finished one is refused."""
    t = store.task(tid)
    if t["status"] == "in_progress":
        return
    if t["status"] in FINISHED:
        fail(f"{tid} is {t['status']}: {via} refused")
    if t["status"] == "blocked":
        fail(f"{tid} is blocked ({t.get('blocked_reason') or '-'}): unblock it first (Needs you or `unblock {tid}`), then {via}")
    start_task(store, tid, True, keep_started=True, via=via)


def resume_task(store: Store, tid: str, force: bool) -> None:
    """`start T-nnn --resume`: take over the work an earlier attempt left (§17). The task goes in_progress keeping its
    first start, and the work stays in its worktree: every task is delegated to an implementer (implement step 2), and
    `slot open N --task T-nnn --worktree` reuses that worktree for it. Never apply a worktree by hand (git apply,
    checkout --, cp)."""
    t = store.task(tid)
    if t["status"] in FINISHED:
        fail(f"{tid} is already {t['status']}")
    prev = previous_work(store, tid)
    start_task(store, tid, force, keep_started=True, via="start --resume")
    if not prev:
        print(f"{tid}: no earlier attempt found (no worktree or branch dev-kit/{tid}): start from the brief")
        return
    print(f"{tid}: earlier attempt on {prev['branch']}" + (f" in {prev['worktree']}" if prev["worktree"] else "")
          + f"; `slot open N --task {tid} --worktree` reuses it for the implementer, and `slot apply N` brings it in")


def slot_outside(rec: dict, cwd: Path, since: str) -> tuple[list[str], list[str]]:
    import dev_fence
    diff = _gitc(cwd, "diff", "--name-only", since, timeout=60)
    new = _gitc(cwd, "ls-files", "--others", "--exclude-standard", timeout=60)
    if diff.returncode != 0:
        fail(f"git diff {since} failed: {diff.stderr.strip()}")
    changed = sorted({x for x in (diff.stdout + "\n" + new.stdout).splitlines() if x.strip()})
    return changed, [f for f in changed if not f.startswith(".dev/") and not dev_fence.allowed(rec, f)]


def worktree_patch(wt: Path, base: str) -> str:
    """The worktree's changes since its base (committed or not, new files included, .dev/ left out). A failing
    `git add` (a stale index.lock) stops here: an empty patch would read as "nothing to apply" (3.40.0)."""
    r = _gitc(wt, "add", "-A", "--", ".", ":(exclude).dev")
    if r.returncode != 0:
        fail(f"git add failed in {wt}: {(r.stderr or r.stdout).strip()[:300]}"
             + (" (run `dev_state.py git-unlock`, then again)" if "index.lock" in (r.stderr or "") else ""))
    d = _gitc(wt, "diff", "--cached", "--binary", base, "--", ".", ":(exclude).dev")
    if d.returncode != 0:
        fail(f"git diff failed in {wt}: {(d.stderr or d.stdout).strip()[:300]}")
    return d.stdout


# .dev/ files the kit itself writes in the main checkout: a worktree's copy is stale, never applied (3.40.0)
DEV_KIT_OWNED = re.compile(r"^\.dev/(state\.json(\.bak)?|log\.md|open-questions\.md|run/|tmp/|preview/|backup/|costs/|"
                           r"telemetry|tips-seen\.json)")


def worktree_dev_changes(wt: Path, base: str) -> dict[str, str]:
    """The .dev/ files a task's worktree changed since its base ({path: blob sha, or "deleted"}), the kit's own
    files left out. land used to drop them all, and the worktree's removal lost them (3.40.0)."""
    if not (wt / ".dev").exists():
        return {}
    r = _gitc(wt, "add", "-A", "--", ".dev")
    if r.returncode != 0:
        fail(f"git add failed in {wt}: {(r.stderr or r.stdout).strip()[:300]}")
    out = {}
    for ln in (_gitc(wt, "diff", "--cached", "--raw", "--no-abbrev", "--no-renames", base, "--", ".dev").stdout or "").splitlines():
        meta, _, path = ln.partition("\t")
        parts = meta.split()
        if len(parts) < 5 or not path or DEV_KIT_OWNED.match(path):
            continue
        out[path] = "deleted" if parts[4] == "D" else parts[3]
    return out


def dev_auto_paths(t: dict | None, task: str | None) -> list[str]:
    """The .dev/ paths a task's own changes are applied for without asking: its QA evidence (.dev/qa/T-nnn/) and the
    .dev/ files its plan lists."""
    out = [f".dev/qa/{task}/"] if task else []
    out += [str(f).strip().lstrip("./") if not str(f).startswith(".dev") else str(f).strip()
            for f in (t or {}).get("files") or [] if str(f).strip().startswith(".dev/")]
    return out


def _covered(path: str, prefixes: list[str]) -> bool:
    return any(path == p.rstrip("/") or (p.endswith("/") and path.startswith(p)) for p in prefixes)


def apply_dev_changes(store: Store, rec: dict, wt: Path, base: str, mode: str | None) -> tuple[list[str], list[str], list[str]]:
    """Carry a worktree's .dev/ changes to the main checkout (where .dev/ is the one record): the task's QA evidence
    and planned .dev/ files always, the rest only with mode "apply"; "discard" records them as dropped. Returns
    (applied, discarded, pending) and records each path's blob in the slot record, so the worktree is removed only
    when nothing is pending."""
    t = store.state.get("tasks", {}).get(rec.get("task")) if rec.get("task") else None
    auto = dev_auto_paths(t, rec.get("task"))
    done = dict(rec.get("dev_applied") or {})
    dropped = dict(rec.get("dev_discarded") or {})
    applied, discarded, pending, conflicts = [], [], [], []
    for path, blob in sorted(worktree_dev_changes(wt, base).items()):
        if done.get(path) == blob or dropped.get(path) == blob:
            continue
        if _covered(path, auto) or mode == "apply":
            dst = store.root / path
            try:
                if blob == "deleted":
                    dst.unlink(missing_ok=True)
                elif _covered(path, [f".dev/qa/{rec.get('task')}/"]) or not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(wt / path, dst)
                else:
                    # an edit to a shared .dev/ file (plan.md, decisions.md...): merged, so the main checkout's own
                    # later edits survive
                    pf = store.dev / "tmp" / f"dev-{rec.get('slot')}.patch"
                    pf.parent.mkdir(parents=True, exist_ok=True)
                    pf.write_text(_gitc(wt, "diff", "--cached", "--binary", base, "--", path).stdout, encoding="utf-8")
                    r = _gitc(store.root, "apply", "--3way", "--whitespace=nowarn", str(pf))
                    pf.unlink(missing_ok=True)
                    if r.returncode != 0:
                        conflicts.append(f"{path} ({(r.stderr or '').strip()[:160]})")
                        pending.append(path)
                        continue
            except OSError as e:
                conflicts.append(f"{path} ({e})")
                pending.append(path)
                continue
            done[path] = blob
            applied.append(path)
            _gitc(store.root, "add", "-A", "--", path, timeout=60)  # land commits it with the task
        elif mode == "discard":
            dropped[path] = blob
            discarded.append(path)
        else:
            pending.append(path)
    rec["dev_applied"], rec["dev_discarded"] = done, dropped
    rec["dev_pending"] = pending
    if conflicts:
        rec["dev_conflicts"] = conflicts
    else:
        rec.pop("dev_conflicts", None)
    return applied, discarded, pending


def dev_pending_text(rec: dict, n: object, task: str | None) -> str:
    ps = rec.get("dev_pending") or []
    if not ps:
        return ""
    conf = rec.get("dev_conflicts") or []
    how = (f"`land {task} --dev apply`" if task else f"`slot apply {n} --dev apply`") + " carries them to the main checkout, " \
        + (f"`land {task} --dev discard`" if task else f"`slot apply {n} --dev discard`") + " drops them"
    return (f"{len(ps)} .dev/ change(s) in the worktree not applied: {', '.join(ps)}"
            + (f"; conflicts: {'; '.join(conf)}" if conf else "") + f". {how}; the worktree is kept until then")


def clean_shared_build_info(wt: Path) -> list[str]:
    """Delete the tsbuildinfo files a worktree's `tsc -b` wrote into a shared node_modules/.tmp through its link
    (written after the worktree was made), so the main checkout's incremental build does not read them (3.41.0)."""
    gone = []
    try:
        since = wt.stat().st_mtime - 5
    except OSError:
        return gone
    for link in [p for p in wt.rglob("node_modules") if p.is_symlink()][:20]:
        tmp = link / ".tmp"
        for f in tmp.glob("*.tsbuildinfo") if tmp.is_dir() else []:
            with contextlib.suppress(OSError):
                if f.stat().st_mtime >= since:
                    f.unlink()
                    gone.append(str(f))
    return gone


def remove_worktree(store: Store, wt: Path, br: str | None, applied: str | None = None, base: str | None = None) -> str | None:
    """Remove a task worktree and its branch. Refused (returns why) when it holds changes that were not applied
    (`slot apply` records the hash of what it applied)."""
    if wt.exists():
        why = stale_lock_stop(store, wt)
        if why:
            return why
        clean_shared_build_info(wt)
        dirty = _gitc(wt, "status", "--porcelain", "--", ".", ":(exclude).dev", timeout=60).stdout.strip()
        if dirty and not (applied and base and hashlib.sha256(worktree_patch(wt, base).encode()).hexdigest() == applied):
            return f"{wt} has changes that were not applied (slot apply)"
        r = _gitc(store.root, "worktree", "remove", "--force", str(wt))
        if r.returncode != 0:
            return r.stderr.strip()[:200] or "git worktree remove failed"
    _gitc(store.root, "worktree", "prune", timeout=30)
    if br:
        _gitc(store.root, "branch", "-D", br, timeout=30)
    return None


def cmd_slot(store: Store, a: argparse.Namespace) -> None:
    """The fence of one agent slot. open N --task T-nnn [--allow PATH…] [--agent NAME] [--worktree]: the files the
    agent of slot N may edit (the task's `files:`, their tests, changelog.d/, docs/setup.d/ and the .dev/ paths given);
    dev_fence.py enforces it as a PreToolUse hook. With --worktree the kit creates the task's worktree from the work
    branch (§17) and the fence also denies edits outside it. close N [--remove] (--remove deletes the worktree and its
    branch once integrated). show N. check N [--since SHA] [--cwd DIR]: the files changed since SHA (committed or not;
    default the worktree's base) that fall outside the fence; exit 1 when there is one. apply N: check, then apply the
    worktree's changes to the main checkout (or the task's pipeline worktree) with git apply --3way."""
    store.load()
    if a.action == "list":
        folder = store.dev / "run" / "slots"
        rows = [r for r in (_read_json(f) for f in sorted(folder.glob("*.json"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0))
                if r] if folder.is_dir() else []
        rows = [r for r in rows if not r.get("closed_at")]
        if not rows:
            print("no open slot")
        for r in rows:
            print(f"slot {r.get('slot')}: {r.get('task') or r.get('agent') or '-'} since {r.get('opened_at')}"
                  + (f" in {r['worktree']}" if r.get("worktree") else ""))
        return
    if a.n is None:
        fail(f"slot {a.action} needs the slot number")
    path = slot_path(store, a.n)
    if a.action == "open":
        files: list[str] = []
        t = None
        if a.task:
            t = store.task(a.task)
            files = list(t.get("files") or [])
        allow = [x.strip() for x in a.allow or [] if x.strip()]
        if a.task:
            allow.append(f".dev/qa/{a.task}/")
            # the registries every task of the project touches (App.tsx routes, a mocks folder): never outside (3.41.0)
            allow += [x for x in git_cfg(store).get("fence_extra") or [] if x not in allow]
        if not files and not allow:
            fail("slot open needs --task (its files) or --allow")
        rec = {"slot": a.n, "task": a.task, "agent": a.agent, "files": files, "allow": allow, "opened_at": now()}
        wt = None
        if a.task:
            begin_task(store, a.task, "slot open")
        if a.worktree:
            if not a.task:
                fail("slot open --worktree needs --task")
            wt = open_worktree(store, a.task, t)
            rec.update({k: wt[k] for k in ("worktree", "branch", "base_ref", "base_sha")})
            wt["deps"] = link_worktree_deps(store, Path(wt["worktree"]), t)
            rec["env"] = wt["deps"]
        store.stage(path, json.dumps(rec, indent=2) + "\n")
        store.log(f"slot {a.n} open" + (f" for {a.task}" if a.task else "") + (f" in {wt['worktree']}" if wt else ""))
        print(f"slot {a.n}: fence on {', '.join(files + allow) or '-'}" + (" (+ their tests, changelog.d/, docs/setup.d/)" if files else ""))
        if wt:
            print(f"worktree: {wt['worktree']} on {wt['branch']} from {wt['base_ref']} {wt['base_sha'][:7]}"
                  + (" (earlier attempt kept)" if wt["reused"] else "") + (" (made outside the kit, reused)" if wt.get("foreign") else ""))
            for line in wt.get("deps") or []:
                print(f"dependencies: {line}")
        return
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fail(f"slot {a.n} is not open")
    if a.action == "widen":
        # the fence grows in place, the worktree and the work in it stay (3.41.0: it took slot close + open again)
        more = [x.strip().lstrip("./") for x in _csv(a.files) if x.strip()]
        if not more:
            fail("slot widen needs --files <path,...>")
        bad = [x for x in more if x.startswith("/") or ".." in Path(x).parts or x.startswith(".dev/state")]
        if bad:
            fail(f"slot widen: not a project path: {', '.join(bad)}")
        added = [x for x in more if x not in (rec.get("allow") or []) and x not in (rec.get("files") or [])]
        rec["allow"] = list(rec.get("allow") or []) + added
        rec.setdefault("widened", []).append({"files": added, "at": now(), "reason": (a.reason or "")[:200] or None})
        store.stage(path, json.dumps(rec, indent=2) + "\n")
        store.log(f"slot {a.n} widen +{', '.join(added) or '-'}" + (f" ({a.reason})" if a.reason else ""))
        store.event("fence_widen", scope=rec.get("task"), count=len(added))
        print(f"slot {a.n} ({rec.get('task') or '-'}): fence widened by {', '.join(added) or 'nothing new'}")
        return
    if a.action == "close":
        rec.setdefault("closed_at", now())
        if a.remove and rec.get("worktree") and Path(rec["worktree"]).exists() and rec.get("base_sha"):
            store.load()
            _, _, pending = apply_dev_changes(store, rec, Path(rec["worktree"]), rec["base_sha"], "check")
            if pending:
                store.stage(path, json.dumps(rec, indent=2) + "\n")
                fail(f"slot {a.n}: worktree not removed: {dev_pending_text(rec, a.n, rec.get('task'))}")
        if a.remove and rec.get("worktree"):
            why = remove_worktree(store, Path(rec["worktree"]), rec.get("branch"), rec.get("applied"), rec.get("base_sha"))
            if why:
                fail(f"slot {a.n}: worktree not removed ({why}); integrate or keep it, then close again")
            rec["removed_at"] = now()
        store.stage(path, json.dumps(rec, indent=2) + "\n")
        print(f"slot {a.n} closed" + (" · worktree and branch removed" if rec.get("removed_at") else ""))
        return
    if a.action == "show":
        print(json.dumps(rec, indent=2))
        return
    since = a.since or rec.get("base_sha")
    if not since:
        fail("slot check needs --since <sha>")
    cwd = Path(a.cwd) if a.cwd else Path(rec["worktree"]) if rec.get("worktree") else store.root
    changed, outside = slot_outside(rec, cwd, since)
    if outside:
        tel.safe_emit(store.dev, "fence_deny", {"agent": tel.scope_token(rec.get("agent") or "implementer"), "scope": rec.get("task"),
                                                "tool": "diff", "reason": "outside_files"})  # logged even though the command fails
        print(f"slot {a.n} ({rec.get('task') or '-'}): {len(outside)} file(s) outside the fence: {', '.join(outside)}")
        print("integration refused: revert them, or widen the fence when they belong to the task (the operator's yes): "
              f"`dev_state.py slot widen {a.n} --files {','.join(outside)}` (or `land {rec.get('task') or 'T-xxx'} --widen`)")
        raise SystemExit(1)
    if a.action == "check":
        print(f"slot {a.n} ({rec.get('task') or '-'}): {len(changed)} changed file(s), all inside the fence")
        return
    # apply
    if not rec.get("worktree"):
        fail(f"slot {a.n} has no worktree (open it with --worktree)")
    if rec.get("task"):
        begin_task(store, rec["task"], "slot apply")
    wt = Path(rec["worktree"])
    why = stale_lock_stop(store, wt)
    if why:
        fail(f"slot {a.n}: {why}")
    # the worktree's .dev/ changes first: the code may be applied already, its evidence still not (3.40.0)
    store.load()
    dev_applied, dev_dropped, _ = apply_dev_changes(store, rec, wt, since, getattr(a, "dev", None) or "check")
    store.stage(path, json.dumps(rec, indent=2) + "\n")
    for line in ([f"slot {a.n}: .dev/ applied: {', '.join(dev_applied)}"] if dev_applied else []) \
            + ([f"slot {a.n}: .dev/ discarded: {', '.join(dev_dropped)}"] if dev_dropped else []) \
            + ([f"slot {a.n}: {dev_pending_text(rec, a.n, rec.get('task'))}"] if rec.get("dev_pending") else []):
        print(line)
    patch = worktree_patch(wt, since)
    if not patch.strip():
        print(f"slot {a.n} ({rec.get('task') or '-'}): nothing to apply")
        return
    if rec.get("applied") == hashlib.sha256(patch.encode()).hexdigest():
        print(f"slot {a.n} ({rec.get('task') or '-'}): already applied")
        return
    target = task_target_dir(store, store.task(rec["task"])) if rec.get("task") else store.root
    tmp = store.dev / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    pf = tmp / f"slot-{a.n}.patch"
    pf.write_text(patch, encoding="utf-8")
    r = _gitc(target, "apply", "--3way", "--whitespace=nowarn", str(pf))
    if r.returncode != 0:
        store.event("error", code="merge_conflict", component="slot")
        print(f"slot {a.n} ({rec.get('task') or '-'}): the changes do not apply on {target}: {r.stderr.strip()[:400]}")
        print("integration refused: run this task again alone after the others (its worktree and branch are kept)")
        raise SystemExit(1)
    pf.unlink(missing_ok=True)
    rec["applied"] = hashlib.sha256(patch.encode()).hexdigest()
    rec["applied_at"] = now()
    store.stage(path, json.dumps(rec, indent=2) + "\n")
    print(f"slot {a.n} ({rec.get('task') or '-'}): {len(changed)} file(s) applied to {target} (staged); run the suite and commit")


# ---------------------------------------------------------------- reconciliation (conventions.md §17)
def _read_json(p: Path) -> dict:
    try:
        v = json.loads(p.read_text(encoding="utf-8"))
        return v if isinstance(v, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def round_marker(store: Store) -> Path:
    return store.dev / "run" / "round.json"


def _pid_alive(pid: object) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def open_slots(store: Store) -> dict[int, dict]:
    d = store.dev / "run" / "slots"
    out = {}
    for f in sorted(d.glob("*.json")) if d.exists() else []:
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if f.stem.isdigit() and not rec.get("closed_at"):
            out[int(f.stem)] = rec
    return out


def reconcile(store: Store, milestone: str | None = None, since: str | None = None, reason: str | None = None) -> dict:
    """Make the state true again after a round or a session that stopped (no model involved): every slot left open
    is closed; every task left in_progress that had a slot, or that started after `since`, is blocked with the
    reason and its attempt recorded in the ledger (Previous attempt: its branch); a clean worktree is removed,
    one with changes is kept. Called by `round run` after every round, and by `implement` before it starts."""
    ts = store.tasks()
    slots = open_slots(store)
    by_task = {r.get("task"): (n, r) for n, r in slots.items() if r.get("task")}
    why = reason or "the session that worked on it stopped before finishing"
    out = {"slots_closed": [], "tasks_blocked": [], "tasks_done": [], "worktrees_kept": [], "worktrees_removed": []}
    for n, rec in slots.items():
        if milestone and rec.get("task") and ts.get(rec["task"], {}).get("milestone") != milestone:
            continue
        rec["closed_at"] = now()
        rec["closed_by"] = "reconcile"
        store.stage(slot_path(store, n), json.dumps(rec, indent=2) + "\n")
        out["slots_closed"].append(n)
        wt = rec.get("worktree")
        if wt and Path(wt).exists():
            ahead = _gitc(Path(wt), "rev-list", "--count", f"{rec.get('base_sha')}..HEAD", timeout=30).stdout.strip() if rec.get("base_sha") else "0"
            dirty = _gitc(Path(wt), "status", "--porcelain", "--", ".", ":(exclude).dev", timeout=60).stdout.strip()
            if dirty or (ahead and ahead != "0"):
                out["worktrees_kept"].append(wt)
            elif not remove_worktree(store, Path(wt), rec.get("branch")):
                out["worktrees_removed"].append(wt)
    for tid, t in sorted(ts.items(), key=lambda kv: int(kv[0][2:])):
        if t["status"] != "in_progress" or (milestone and t["milestone"] != milestone):
            continue
        slot = by_task.get(tid)
        if not slot and not (since and (t.get("started_at") or "") >= since):
            continue
        rec = slot[1] if slot else {}
        ref = rec.get("branch") if rec.get("worktree") and rec["worktree"] in out["worktrees_kept"] else None
        note = why + (f"; partial work kept on {ref} ({rec['worktree']})" if ref else "")
        with contextlib.suppress(Exception):
            led.put(store.dev, f"task:{tid}", led.fingerprint(store.root, list(t.get("files") or [])), "failed", ref, note)
        t["status"] = "blocked"
        t["blocked_reason"] = f"reconciled: {why}"
        t["blocked_count"] = int(t.get("blocked_count", 0) or 0) + 1
        store.event("task", task=tid, transition="block", type=t.get("type"), milestone=t.get("milestone"))
        out["tasks_blocked"].append(tid)
    if since:
        unstarted(store, ts, milestone, since, why, out)
    if out["tasks_blocked"] or out["slots_closed"] or out["tasks_done"]:
        store.save()
        store.log(f"reconcile: blocked {', '.join(out['tasks_blocked']) or '-'}; closed slots {', '.join(map(str, out['slots_closed'])) or '-'}"
                  + (f"; done {', '.join(out['tasks_done'])} (committed without done)" if out["tasks_done"] else "") + f" ({why})")
        store.event("reconcile", blocked=len(out["tasks_blocked"]), slots=len(out["slots_closed"]), kept=len(out["worktrees_kept"]))
    return out


TASK_REF = r"(?:\[{tid}\]|^Refs:.*\b{tid}\b)"


def task_commit_since(store: Store, tid: str, since: str) -> str | None:
    """The newest commit on HEAD since `since` whose subject carries `[T-nnn]` or whose trailer says `Refs: T-nnn`."""
    raw = _gitc(store.root, "log", f"--since={since}", "--format=%H%x00%B%x01", "HEAD", timeout=60).stdout or ""
    rx = re.compile(TASK_REF.format(tid=re.escape(tid)), re.M)
    for chunk in raw.split("\x01"):
        sha, _, body = chunk.strip("\n").partition("\x00")
        if sha and rx.search(body):
            return sha.strip()
    return None


def unstarted(store: Store, ts: dict, milestone: str | None, since: str, why: str, out: dict) -> None:
    """Work a round did on a task it never started (§17): a `todo` task with a commit of its own since the round
    began is recorded as done with that commit; a `todo` task whose files (and only its files) were left changed in
    the main checkout gets them moved to its worktree and is blocked, its attempt in the ledger."""
    import dev_fence
    open_ts = {k: v for k, v in ts.items() if v["status"] not in FINISHED}
    dirty = [ln[3:] for ln in (_gitc(store.root, "status", "--porcelain", "--untracked-files=all", "--", ".", ":(exclude).dev",
                                     timeout=60).stdout or "").splitlines() if len(ln) > 3]
    for tid, t in sorted(ts.items(), key=lambda kv: int(kv[0][2:])):
        if t["status"] != "todo" or (milestone and t["milestone"] != milestone):
            continue
        sha = task_commit_since(store, tid, since)
        if sha:
            t["status"] = "done"
            t["done_at"] = now()
            t["commit"] = sha
            t["started_at"] = t.get("started_at") or since
            issue_sync(store, t)
            store.event("task", task=tid, transition="done", type=t.get("type"), milestone=t.get("milestone"))
            out["tasks_done"].append(tid)
            continue
        fence = {"files": list(t.get("files") or []), "allow": []}
        mine = [f for f in dirty if dev_fence.allowed(fence, f)]
        if not mine or any(dev_fence.allowed({"files": list(v.get("files") or []), "allow": []}, f)
                           for f in mine for k, v in open_ts.items() if k != tid):
            continue
        res = adopt(store, tid, start=False)
        ref = res.get("branch")
        note = f"{why}; worked on without `start`, its changes moved to {res.get('worktree') or '-'}"
        with contextlib.suppress(Exception):
            led.put(store.dev, f"task:{tid}", led.fingerprint(store.root, list(t.get("files") or [])), "failed", ref, note)
        t["status"] = "blocked"
        t["blocked_reason"] = f"reconciled: {note}"
        t["blocked_count"] = int(t.get("blocked_count", 0) or 0) + 1
        store.event("task", task=tid, transition="block", type=t.get("type"), milestone=t.get("milestone"))
        out["tasks_blocked"].append(tid)
        if res.get("worktree"):
            out["worktrees_kept"].append(res["worktree"])


def adopt(store: Store, tid: str, start: bool = True) -> dict:
    """Move a task's uncommitted changes from the main checkout into the task's worktree (created from the work
    branch when missing, or the one already on its branch). Only files inside the task's fence move; the others stay
    where they are and are listed. The task is started when nobody did (`start` False: reconcile, which blocks it)."""
    import dev_fence
    t = store.task(tid)
    if start:
        begin_task(store, tid, "reconcile --adopt")
    rec = {"task": tid, "files": list(t.get("files") or []), "allow": [f".dev/qa/{tid}/"]}
    st = _gitc(store.root, "status", "--porcelain", "-z", "--untracked-files=all", "--", ".", ":(exclude).dev", timeout=60).stdout
    entries = [e for e in st.split("\0") if e]
    changed: list[tuple[str, str]] = []
    skip_next = False
    for e in entries:
        if skip_next:
            skip_next = False
            continue
        code, f = e[:2], e[3:]
        if code[0] in "RC":
            skip_next = True  # the rename's source follows
        changed.append((code, f))
    mine = [(c, f) for c, f in changed if dev_fence.allowed(rec, f)]
    others = [f for c, f in changed if not dev_fence.allowed(rec, f)]
    if not mine:
        return {"task": tid, "moved": [], "left": others, "worktree": None}
    wt = open_worktree(store, tid, t)
    dst = Path(wt["worktree"])
    moved = []
    for code, f in mine:
        src = store.root / f
        if src.exists() or src.is_symlink():
            (dst / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst / f, follow_symlinks=False)
        else:
            (dst / f).unlink(missing_ok=True)
        moved.append(f)
    tracked = [f for c, f in mine if c != "??"]
    if tracked:
        _gitc(store.root, "restore", "--staged", "--worktree", "--source=HEAD", "--", *tracked)
    for c, f in mine:
        if c == "??":
            (store.root / f).unlink(missing_ok=True)
    store.log(f"reconcile --adopt {tid}: {len(moved)} file(s) moved to {wt['worktree']}")
    store.event("reconcile", adopted=len(moved))
    return {"task": tid, "moved": moved, "left": others, "worktree": wt["worktree"], "branch": wt["branch"]}


def cmd_reconcile(store: Store, a: argparse.Namespace) -> None:
    store.load()
    mk = _read_json(round_marker(store))
    if mk and _pid_alive(mk.get("pid")) and not a.force and mk.get("round") != os.environ.get("DEV_KIT_ROUND_ID"):
        fail(f"a round is running ({mk.get('skill')} {mk.get('scope')}, pid {mk.get('pid')}): it reconciles when it ends (--force to do it now)", 2)
    if a.adopt:
        res = adopt(store, a.adopt)
        if a.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"{a.adopt}: {len(res['moved'])} file(s) moved to {res['worktree'] or '-'}"
                  + (f" · left in the main checkout (not this task's): {', '.join(res['left'])}" if res["left"] else ""))
        return
    res = reconcile(store, a.milestone, a.since, a.reason)
    if a.json:
        print(json.dumps(res, indent=2))
        return
    if res["tasks_done"]:
        print(f"reconcile: {', '.join(res['tasks_done'])} done (committed by a run that never started them)")
    print(f"reconcile: {len(res['tasks_blocked'])} task(s) blocked ({', '.join(res['tasks_blocked']) or '-'}) · "
          f"{len(res['slots_closed'])} slot(s) closed · worktrees kept {len(res['worktrees_kept'])}, removed {len(res['worktrees_removed'])}")
    for w in res["worktrees_kept"]:
        print(f"  kept with changes: {w}")


def cmd_unblock(store: Store, a: argparse.Namespace) -> None:
    store.load()
    t = store.task(a.task)
    if t["status"] != "blocked":
        fail(f"{a.task} is {t['status']}, not blocked")
    t["status"] = "todo"
    t["blocked_reason"] = None
    t.pop("blocked_by", None)
    store.save()
    store.log(f"unblock {a.task}")
    store.event("task", task=a.task, transition="unblock", type=t.get("type"), milestone=t.get("milestone"))
    print(f"{a.task} todo")


def cmd_drop(store: Store, a: argparse.Namespace) -> None:
    """A task removed by a replan: kept for history, no longer counted by milestones, next or release."""
    store.load()
    t = store.task(a.task)
    if t["status"] == "done":
        fail(f"{a.task} is done; a delivered task is reverted by a new task, not dropped")
    if t["status"] == "dropped":
        print(f"{a.task} already dropped")
        return
    t["status"] = "dropped"
    t["blocked_reason"] = None
    t.pop("blocked_by", None)
    t["dropped_reason"] = a.reason
    t["dropped_at"] = now()
    issue_sync(store, t)
    store.save()
    store.log(f"drop {a.task}: {a.reason}")
    store.event("task", task=a.task, transition="drop", type=t.get("type"), milestone=t.get("milestone"))
    print(f"{a.task} dropped: {a.reason}")


# ---------------------------------------------------------------- scope freeze (conventions.md §15)
FREEZE_EXEMPT_SOURCES = ("qa/", "hard_floor:", "release:")  # QA fixes, hard-floor fixes, a rejected release's fixes


def frozen(store: Store, m: str) -> bool:
    return bool((store.milestones().get(m) or {}).get("frozen_at"))


def frozen_cost(m: str) -> str:
    return f"this item enters the next QA round of {m} and invalidates the audit of the files it touches."


def drop_ledger_files(store: Store, files: list[str]) -> int:
    """Invalidate every ledger unit about one of these files (§18): work added after the freeze is audited again."""
    try:
        recs = led.load(store.dev)
    except OSError:
        return 0
    want = {f.strip("/") for f in files if f}
    keys = [k for k, r in recs.items() if r.get("result") != "dropped" and any(k.endswith(":" + f) for f in want)]
    if keys:
        led.append(store.dev, [{"key": k, "fp": "", "result": "dropped", "at": now()} for k in keys])
    return len(keys)


def cmd_freeze(store: Store, a: argparse.Namespace) -> None:
    """Freeze the scope of a milestone when its first QA round begins (qa calls it). Idempotent: the first time
    wins, and a replan or a rejected gate never unfreezes it."""
    store.load()
    m = store.milestones().get(a.milestone)
    if m is None:
        fail(f"unknown milestone {a.milestone}")
    if m.get("frozen_at"):
        print(f"{a.milestone} frozen since {m['frozen_at']}")
        return
    m["frozen_at"] = now()
    store.save()
    store.log(f"freeze {a.milestone}: scope frozen for QA")
    store.event("scope", milestone=a.milestone, transition="freeze")
    print(f"{a.milestone} frozen: from now on only QA fixes, current and expedite issues (or a confirmed item) enter it")


def closed_count(store: Store) -> int:
    return sum(1 for v in store.milestones().values() if v.get("gate") in ("passed", "skipped"))


def cmd_add_task(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if a.type not in TASK_TYPES:
        fail(f"invalid type {a.type}; one of {', '.join(sorted(TASK_TYPES))}")
    deps = [d.strip() for d in (a.deps or "").split(",") if d.strip()]
    for d in deps:
        if d not in store.tasks():
            fail(f"dependency {d} does not exist")
    if a.milestone not in store.milestones():
        if not a.milestone_title:
            fail(f"milestone {a.milestone} does not exist; pass --milestone-title to create it")
        nxt = next_ids(store, "milestone", 1)[0]
        if a.milestone != nxt:
            fail(f"a new milestone takes the next free number: {nxt}, not {a.milestone} (ids are continuous, never "
                 "inserted, restarted or renumbered; conventions.md §3)")
        store.milestones()[a.milestone] = {"title": a.milestone_title, "gate": "pending", "qa_runs": 0}
    elif store.milestones()[a.milestone].get("gate") == "passed" and a.lane != "hotfix" and not a.force:
        nxt = next_ids(store, "milestone", 1)[0]
        later = [m for m in store.milestone_order() if mkey(m) > mkey(a.milestone)
                 and store.milestones()[m].get("gate", "pending") == "pending"]
        fail(f"gate of {a.milestone} already passed; add the task to {later[0] if later else nxt}"
             + ("" if later else f" (--milestone {nxt} --milestone-title \"...\")") + ", use --lane hotfix, or --force")
    issue = None
    if getattr(a, "issue", None):
        issue = store.state.get("issues", {}).get(a.issue)
        if issue is None:
            fail(f"unknown issue {a.issue}")
    after_freeze = False
    if frozen(store, a.milestone) and a.lane != "hotfix" and (issue or {}).get("class") not in ("current", "expedite") \
            and not str(a.source or "").startswith(FREEZE_EXEMPT_SOURCES):
        if not a.confirm_frozen:
            fail(f"{a.milestone} is frozen since its QA began (§15); only QA fixes, current and expedite issues enter it. "
                 f"To add this anyway pass --confirm-frozen: {frozen_cost(a.milestone)}")
        after_freeze = True
    if getattr(a, "lane", None):
        if a.lane not in LANES:
            fail(f"--lane must be one of {', '.join(LANES)}")
        if a.lane == "hotfix" and not a.force:
            open_hot = [x for x, v in store.tasks().items() if v.get("lane") == "hotfix" and v["status"] not in FINISHED]
            if open_hot:
                fail(f"hotfix {open_hot[0]} is still open (WIP 1); finish it first or use --force")
    tid = store.new_task_id()
    t = {
        "title": a.title, "milestone": a.milestone, "type": a.type, "status": "todo", "deps": deps,
        "acceptance": a.acceptance or [], "test_notes": a.test_notes or "",
        "files": [f.strip() for f in (a.files or "").split(",") if f.strip()] or list((issue or {}).get("files") or []),
        "commit": None, "blocked_reason": None, "source": (f"issue:{a.issue}" if issue is not None else a.source),
        "started_at": None, "done_at": None,
    }
    if getattr(a, "lane", None):
        t["lane"] = a.lane
    if after_freeze:
        t["scope_after_freeze"] = True
    t.update(risk_args(a))
    probs = risk.check_risk_fields(tid, t)
    if probs:
        fail("; ".join(probs))
    store.tasks()[tid] = t
    if a.type == "fix" and t["files"]:
        back = send_back_ahead(store, a.milestone, t["files"], f"{tid} fixes a file of it")
        if back:
            store.log(f"pipeline: {', '.join(back)} back to todo ({tid} in {a.milestone} touches their files)")
            print(f"note: {', '.join(back)} ran ahead and share files with {tid}: back to todo, redone after the gate of "
                  f"{a.milestone}", file=sys.stderr)
    if issue is not None:
        link_task(store, a.issue, tid, a.milestone)
    append_task_to_plan(store, store.dev / "plan.md", a.milestone, store.milestones()[a.milestone]["title"], tid, t)
    store.save()
    store.event("task", task=tid, transition="add", type=a.type, milestone=a.milestone)
    store.log(f"add-task {tid} [{a.milestone}] ({a.type}) {a.title} source={a.source or '-'}"
              + (" · confirmed after the freeze" if after_freeze else ""))
    if after_freeze:
        store.event("scope", milestone=a.milestone, task=tid, transition="after_freeze")
    print(tid)


QA_LABELS = {  # the report tables' labels; the board's catalogs (shared/board/i18n) translate them
    'score': 'Quality score',
    'dimension': 'Dimension',
    'score_col': 'Score',
    'min': 'Minimum',
    'auditors': 'Auditors',
    'blocking_col': 'Blocking',
    'overall': 'Overall',
    'cutoff': 'cut-off',
    'delta': 'Round {n}: closed {closed} · still open {still_open} · new {new_scored} · deferred {new_deferred}',
    'verification': 'Verification: {with_vb} of {prev} previous blocking findings carried verify_by; of those {closed} closed, {open} still open, {partial} partly fixed.',
    'reused': 'Reused work',
    'reused_line': '{d}: {review} reviewed ({spot} spot checks) · {reuse} reused (verified unchanged)',
    'carried': 'Carried (nothing new in their dimension): {x}',
    'blocking': 'Blocking findings (critical / high)',
    'nonblocking': 'Non-blocking findings (medium / low)',
    'contested': 'Contested',
    'deferred': 'Deferred findings',
    'legacy': 'Pre-existing (not scored)',
    'id': 'id',
    'severity': 'severity',
    'title': 'title',
    'where': 'file:line',
    'task': 'fix task',
    'action': 'action',
    'issue': 'issue',
    'challenger': 'challenger',
    'none': 'none',
    'fix': 'fix task {t}',
    'deferred_act': 'deferred',
    'verify': 'verify',
}


def qa_label(lang: str, key: str) -> str:
    """A label of the report tables in the project's language, from the board's catalog (English when it has none)."""
    text = QA_LABELS[key]
    lang = str(lang or "en")
    cat = Path(__file__).resolve().parents[1] / "shared" / "board" / "i18n" / f"{lang}.json"
    if not cat.exists() and "-" not in lang:
        found = sorted(cat.parent.glob(f"{lang}-*.json"))
        cat = found[0] if found else cat
    try:
        return json.loads(cat.read_text(encoding="utf-8")).get("strings", {}).get(text, text)
    except (OSError, json.JSONDecodeError):
        return text


EFFORT_ORDER = {"S": 0, "M": 1, "L": 2}


def _qa_cell(v: object) -> str:
    return str(v if v not in (None, "") else "-").replace("|", "\\|").replace("\n", " ")[:160]


def _where(f: dict) -> str:
    return f"{f.get('file') or '-'}" + (f":{f['line']}" if f.get("line") not in (None, "") else "")


def pick_mediums(scores: dict, findings: list[dict], quality_block: set) -> list[str]:
    """qa §4: a dimension below its minimum with no blocking finding gets fix tasks for its mediums, cheapest effort and
    largest penalty first (a medium costs 8 points, 4 at low confidence), until its projected score clears the minimum."""
    picked = []
    for d, v in sorted((scores.get("dimensions") or {}).items()):
        if v.get("ok", True) or v.get("incomplete"):
            continue
        mine = [f for f in findings if f.get("dimension") == d]
        if any(str(f.get("severity")) in quality_block for f in mine):
            continue
        meds = [f for f in mine if f.get("severity") == "medium"]
        meds.sort(key=lambda f: (EFFORT_ORDER.get(str(f.get("effort") or "M").upper()[:1], 1),
                                 str(f.get("confidence") or "high") == "low", str(f.get("id"))))
        projected = int(v.get("score", 0))
        for f in meds:
            if projected >= int(v.get("min", 0)):
                break
            picked.append(str(f["id"]))
            projected += 4 if str(f.get("confidence") or "high") == "low" else 8
    return picked


def qa_tables(lang: str, m: str, n: int, scores: dict, cons: dict, fix_map: dict, plans: list[dict],
              prev: list[dict] | None, legacy_issues: dict) -> str:
    """The deterministic part of report.md (qa §3.5): the tables, from scores.json, findings.json, the ledger plans and the
    fix tasks. The orchestrator writes only the opening, the decisions and the next step around them."""
    L = {k: qa_label(lang, k) for k in QA_LABELS}
    out = [f"## {L['score']}", "", f"| {L['dimension']} | {L['score_col']} | {L['min']} | {L['auditors']} | {L['blocking_col']} |",
           "|---|---|---|---|---|"]
    for d, v in sorted((scores.get("dimensions") or {}).items()):
        c = v.get("counts") or {}
        out.append(f"| {d} | {v.get('score')}{'' if v.get('ok', True) else ' ⚠'} | {v.get('min')} | {', '.join(v.get('auditors') or [])} | "
                   f"{int(c.get('critical', 0)) + int(c.get('high', 0))} |")
    out += ["", f"{L['overall']}: **{scores.get('overall')}** / {L['cutoff']} {scores.get('cutoff')} → **{str(scores.get('verdict')).upper()}**"]
    for r in scores.get("reasons") or []:
        out.append(f"- {r}")
    if scores.get("delta"):
        out += ["", L["delta"].format(n=n, **scores["delta"])]
    if prev is not None:
        prev_block = [f for f in prev if f.get("severity") in ("critical", "high")]
        with_vb = [f for f in prev_block if f.get("verify_by")]
        still = {str(f.get("id")): f for f in cons.get("findings") or [] if f.get("previous")}
        partial = sum(1 for f in with_vb if still.get(str(f.get("id")), {}).get("partial"))
        open_n = sum(1 for f in with_vb if str(f.get("id")) in still)
        out += ["", L["verification"].format(with_vb=len(with_vb), prev=len(prev_block), closed=len(with_vb) - open_n,
                                             open=open_n - partial, partial=partial)]
    if plans or cons.get("carried"):
        out += ["", f"## {L['reused']}", ""]
        out += [f"- {L['reused_line'].format(d=p['prefix'].split(':', 1)[-1], review=p['review'], spot=p['spot'], reuse=p['reuse'])}" for p in plans]
        if cons.get("carried"):
            out.append(f"- {L['carried'].format(x=', '.join(cons['carried']))}")
    block = [f for f in cons.get("findings") or [] if f.get("severity") in ("critical", "high")]
    rest = [f for f in cons.get("findings") or [] if f.get("severity") not in ("critical", "high")]
    out += ["", f"## {L['blocking']}", ""]
    if block:
        out += [f"| {L['id']} | {L['severity']} | {L['title']} | {L['where']} | {L['verify']} | {L['task']} |", "|---|---|---|---|---|---|"]
        out += [f"| {f['id']} | {f.get('severity')} | {_qa_cell(f.get('title'))} | {_qa_cell(_where(f))} | {_qa_cell(f.get('verify_by'))} | "
                f"{fix_map.get(str(f['id']), '-')} |" for f in block]
    else:
        out.append(L["none"])
    if rest:
        out += ["", f"## {L['nonblocking']}", "", f"| {L['id']} | {L['severity']} | {L['title']} | {L['where']} | {L['action']} |", "|---|---|---|---|---|"]
        out += [f"| {f['id']} | {f.get('severity')} | {_qa_cell(f.get('title'))} | {_qa_cell(_where(f))} | "
                f"{L['fix'].format(t=fix_map[str(f['id'])]) if str(f['id']) in fix_map else L['deferred_act']} |" for f in rest]
    if cons.get("disputed"):
        out += ["", f"## {L['contested']}", "", f"| {L['id']} | {L['severity']} | {L['title']} | {L['where']} | {L['challenger']} |", "|---|---|---|---|---|"]
        out += [f"| {f['id']} | {f.get('severity')} | {_qa_cell(f.get('title'))} | {_qa_cell(_where(f))} | {_qa_cell(f.get('challenger'))} |"
                for f in cons["disputed"]]
    if cons.get("deferred"):
        out += ["", f"## {L['deferred']}", "", f"| {L['id']} | {L['severity']} | {L['title']} | {L['where']} |", "|---|---|---|---|"]
        out += [f"| {f['id']} | {f.get('severity')} | {_qa_cell(f.get('title'))} | {_qa_cell(_where(f))} |" for f in cons["deferred"]]
    if scores.get("legacy"):
        out += ["", f"## {L['legacy']}", "", f"| {L['severity']} | {L['title']} | {L['where']} | {L['issue']} |", "|---|---|---|---|"]
        out += [f"| {f.get('severity')} | {_qa_cell(f.get('title'))} | {_qa_cell(_where(f))} | {legacy_issues.get(str(f.get('title')), '-')} |"
                for f in scores["legacy"]]
    return "\n".join(out) + "\n"


def _sub(store: Store, fn, ns: argparse.Namespace) -> tuple[str, str | None]:
    """Run another command of this script in-process: (its stdout, the failure message or None)."""
    with contextlib.redirect_stdout(io.StringIO()) as buf, contextlib.redirect_stderr(io.StringIO()) as err:
        try:
            fn(store, ns)
        except SystemExit as e:
            if e.code not in (0, None):
                return buf.getvalue(), (err.getvalue().strip() or str(e.code))
    return buf.getvalue(), None


def cmd_qa_close(store: Store, a: argparse.Namespace) -> None:
    """Close one QA round of a milestone with no model involved (qa §3 and §4): check --fix every raw result, score,
    consolidate, cleanup, record the auditors' facts (once each) and what each reviewed (the plans `ledger plan --save`
    kept), register legacy and out-of-scope findings as issues (once each), stop for the challenges still owed, create
    the fix tasks (blocking findings, plus the mediums that lift a dimension over its minimum) and write the report's
    tables. Idempotent: run it again after re-running an auditor or recording the challenges. Exit 0 pass, 1 fail,
    2 invalid results (fix them or pass --placeholder-invalid), 4 challenges owed, 5 an auditor must re-run (a spot
    check found something, or spec-tracer's exit_check is pending: `resume`)."""
    store.load()
    m, n = a.milestone, a.round
    fix_m = m  # the milestone that takes the fix tasks: the release's last milestone for the release audit (3.32.0)
    if m == "release":
        rel_ms = list((lifecycle(store).get("release") or {}).get("milestones") or [])
        if not rel_ms:
            fail("no release to close: no closed milestone since the last release")
        fix_m = rel_ms[-1]
    elif m not in store.milestones():
        fail(f"unknown milestone {m}")
    qa = store.dev / "qa" / m
    raw = qa / "raw"
    files = sorted(raw.glob("*.json")) if raw.is_dir() else []
    if not files:
        fail(f"no auditor results in {raw}")
    import dev_score as dsc  # noqa: E402 (lazy: only this command needs it)
    sc = [sys.executable, "-I", str(Path(__file__).resolve().with_name("dev_score.py"))]
    summary: dict = {"milestone": m, "round": n}

    def done(code: int) -> None:
        summary["exit"] = code
        print(json.dumps(summary, indent=2, ensure_ascii=False) if a.json else "\n".join(qa_close_lines(summary)))
        sys.exit(code)

    chk = subprocess.run(sc + ["check", "--fix", "--json", *map(str, files)], capture_output=True, text=True)
    try:
        rep = json.loads(chk.stdout or "[]")
    except json.JSONDecodeError:
        fail(f"dev_score check failed: {chk.stderr.strip()[:300]}")
    summary["warnings"] = [f"{Path(it['file']).name}: {w}" for it in rep for w in it.get("warnings") or []]
    invalid = [it for it in rep if it.get("errors")]
    if invalid and not a.placeholder_invalid:
        summary["invalid"] = [{"file": Path(it["file"]).name, "errors": it["errors"]} for it in invalid]
        done(2)
    for it in invalid:  # the agent was asked once and still failed: the gate must not pass silently
        p = Path(it["file"])
        aud = re.sub(r"-\d+$", "", p.stem)
        p.write_text(json.dumps({"auditor": aud, "verdict": "fail", "findings": [{
            "id": "F-000", "severity": "high", "category": "operations", "title": "auditor produced no parsable result",
            "evidence": "; ".join(it["errors"])[:300], "recommendation": f"re-run {aud}"}]}, indent=2) + "\n", encoding="utf-8")
        summary.setdefault("placeholders", []).append(p.name)
    prev_path = qa / f"findings-round-{n - 1}.json"
    prev_args = ["--previous", str(prev_path)] if n >= 2 and prev_path.exists() else []
    chal = challenges_path(store, m)
    chal_args = ["--challenges", str(chal)] if chal.exists() else []
    scr = subprocess.run(sc + ["score", "--scope", m, "--kind", "gate", "--root", str(store.root), "--round", str(n),
                               "--out", str(qa / "scores.json"), "--json", *prev_args, *chal_args, *map(str, files)],
                         capture_output=True, text=True, cwd=store.root)
    try:
        scores = json.loads(scr.stdout)
    except json.JSONDecodeError:
        fail(f"dev_score score failed: {(scr.stderr or scr.stdout).strip()[:300]}")
    con = subprocess.run(sc + ["consolidate", "--scope", m, "--round", str(n), "--out-dir", str(qa), "--root", str(store.root),
                               *prev_args, *chal_args, *map(str, files)], capture_output=True, text=True, cwd=store.root)
    if con.returncode != 0:
        fail(f"dev_score consolidate failed: {(con.stderr or con.stdout).strip()[:300]}")
    cons = json.loads((qa / "findings.json").read_text(encoding="utf-8"))
    summary.update({"verdict": scores.get("verdict"), "overall": scores.get("overall"), "cutoff": scores.get("cutoff"),
                    "reasons": scores.get("reasons") or [], "exit_check": (scores.get("exit") or {}).get("result")})
    if summary["exit_check"] == "pending":
        # spec-tracer could not judge the exit check: the baseline lagged the audited commit (a long exit check).
        # Nothing is scored as failed; the orchestrator runs qa-baseline, then resumes spec-tracer alone (3.41.0)
        summary["resume"] = {"auditor": "spec-tracer", "why": "exit_check pending",
                             "how": f"run `dev_state.py qa-baseline {m}` (as a job when its exit check is long) until baseline.json "
                                    "is on HEAD, then re-run spec-tracer alone and qa-close again"}
        done(5)
    _sub(store, cmd_cleanup, argparse.Namespace(dry_run=False))
    close_auditor_slots(store)
    # facts: each verified fact once (an identical text is already recorded)
    store.load()
    known = {str(f.get("text") or "").strip().lower() for f in facts(store).values()}
    added, refused = [], 0
    for p in files:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for fx in (data.get("facts") or [])[:5] if isinstance(data, dict) else []:
            text = str((fx or {}).get("text") or "").strip() if isinstance(fx, dict) else ""
            if not text or text.lower() in known:
                continue
            fl = fx.get("files") if isinstance(fx.get("files"), list) else []
            outp, err = _sub(store, cmd_fact, argparse.Namespace(action="add", id=None, text=text, evidence=str(fx.get("evidence") or ""),
                                                                files=",".join(map(str, fl)), acs=None, origin=f"qa/{m} R{n}",
                                                                sha=None, by=None, all=False, json=False))
            if err:
                refused += 1
            else:
                added.append(outp.strip())
                known.add(text.lower())
    summary["facts"] = {"added": added, "refused": refused}
    # ledger: what each auditor reviewed, from the plan `ledger plan --save` kept for its dimension
    store.load()
    plans, rerun = [], []
    for pp in sorted((qa / "plans").glob("*.json")) if (qa / "plans").is_dir() else []:
        try:
            plan = json.loads(pp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        prefix = str(plan.get("prefix") or "")
        dim = prefix.split(":", 1)[-1]
        mine = [p for p in files if dsc.AUDITOR_DIMENSION.get(re.sub(r"-\d+$", "", p.stem)) == dim]
        if not prefix.startswith("audit:") or not mine:
            continue
        units = {u: ins for u, ins in (plan.get("units") or {}).items()}
        hits = {_norm_rel(store, r["file"]) for r in _finding_refs(store, [str(p) for p in mine])}
        with_findings = {u for u, ins in units.items() if u in hits or hits & set(ins)}
        spot_hits = sorted(set(plan.get("spot") or []) & with_findings)
        if spot_hits:  # conventions.md §18 rule 4: the sample found something, so the reuse is not trusted this round
            led.drop(store.dev, f"{prefix}:")
            rerun.append({"dimension": dim, "auditors": sorted({re.sub(r"-\d+$", "", p.stem) for p in mine}), "spot": spot_hits})
            continue
        led.record(store.dev, store.root, prefix, units, plan.get("context") or [], plan.get("salt") or [], with_findings,
                   None, plan.get("shared") or [])
        plans.append({"prefix": prefix, "review": len(units), "spot": len(plan.get("spot") or []), "reuse": int(plan.get("reuse") or 0)})
    summary["ledger"] = plans
    if rerun:
        summary["rerun"] = rerun
        done(5)
    # legacy and out-of-scope findings become issues, once each (an open qa issue with the same title covers it)
    store.load()
    open_titles = {str(i.get("title")): iid for iid, i in issues(store).items()
                   if i.get("origin") == "qa" and i.get("status") not in ("done", "wontfix", "duplicate")}
    legacy_issues, alerts = {}, []
    for f in scores.get("legacy") or []:
        title = str(f.get("title") or "pre-existing finding")[:120]
        sev = str(f.get("severity") or "low")
        security = f.get("dimension") == "security" and sev in ("critical", "high")
        if security:
            alerts.append(f"{f.get('id')} {title} ({_where(f)}): pre-existing {sev} security problem; tell the user now")
        if title in open_titles:
            legacy_issues[title] = open_titles[title]
            continue
        kind = "improvement" if f.get("dimension") in ("docs", "copy", "visual", "design", "dependencies") and not security else "bug"
        ns = argparse.Namespace(type=kind, title=title, cls="standard" if security else "intangible", severity=sev, effort=None,
                                affects=str(f.get("file") or ""), origin="qa", acceptance=None,
                                note=f"{'out of scope' if f.get('reason') == 'out_of_scope' else 'legacy'}: qa/{m}/report.md",
                                force=False, force_class=None)
        outp, err = _sub(store, cmd_add_issue, ns)
        if err:
            ns.force_class = "pre-existing debt found by qa, not scored"
            outp, err = _sub(store, cmd_add_issue, ns)
        if not err:
            iid = outp.strip().splitlines()[0] if outp.strip() else "-"
            legacy_issues[title] = open_titles[title] = iid
    summary["legacy_issues"] = sorted(set(legacy_issues.values()))
    if alerts:
        summary["alerts"] = alerts
    # challenges owed: every new blocking finding is challenged before it becomes a fix task (conventions.md §7)
    store.load()
    q = quality_cfg(store)
    block_on = set(q.get("block_on", ["critical", "high"]))
    try:
        challenged = set(json.loads(chal.read_text(encoding="utf-8"))) if chal.exists() else set()
    except (OSError, json.JSONDecodeError):
        challenged = set()
    owed = [f["id"] for f in cons.get("findings") or [] if f.get("severity") in block_on and not f.get("previous")
            and f["id"] not in challenged and not f.get("challenged") and f["id"] != "F-000" and not a.no_challenges]
    if owed:
        summary["challenge"] = owed
        done(4)
    picked = pick_mediums(scores, cons.get("findings") or [], block_on)
    include = sorted(set(picked) | {x.strip() for x in (a.include or "").split(",") if x.strip()})
    outp, err = _sub(store, cmd_fix_tasks, argparse.Namespace(src_file=str(qa / "findings.json"), milestone=fix_m,
                                                             source=f"qa/{m}/report.md" if m != fix_m else None,
                                                             include=",".join(include) or None, dry_run=False, json=True))
    if err:
        fail(f"fix-tasks failed: {err}")
    fx = json.loads(outp.strip().splitlines()[-1]) if outp.strip() else {}
    summary["fix_tasks"] = {"created": fx.get("created", []), "reopened": fx.get("reopened", []), "blocked": fx.get("blocked", []),
                            "mediums_included": picked}
    store.load()
    src = f"qa/{m}/report.md#"
    fix_map = {}
    for tid, t in store.tasks().items():
        s = str(t.get("source") or "")
        if s.startswith(src) and t.get("status") != "dropped":
            fix_map[s[len(src):].split("-r")[0]] = tid
    prev = None
    if prev_args:
        try:
            prev = json.loads(prev_path.read_text(encoding="utf-8")).get("findings") or []
        except (OSError, json.JSONDecodeError):
            prev = []
    tables = qa_tables(store.state.get("language") or "en", m, n, scores, cons, fix_map, plans, prev, legacy_issues)
    (qa / "report-tables.md").write_text(tables, encoding="utf-8")
    summary["tables"] = str((qa / "report-tables.md").relative_to(store.root))
    summary["blocking"] = [f"{f['id']} {f.get('severity')} {f.get('title')}" for f in cons.get("findings") or [] if f.get("severity") in block_on]
    store.event("qa_close", scope=m, round=n, verdict=scores.get("verdict"), fix_tasks=len(fx.get("created", [])),
                mediums=len(picked) or None, facts=len(added) or None, legacy=len(summary["legacy_issues"]) or None)
    done(0 if scores.get("verdict") == "pass" else 1)


def qa_close_lines(s: dict) -> list[str]:
    out = [f"qa-close {s['milestone']} round {s['round']}: " + (f"{str(s.get('verdict')).upper()} {s.get('overall')}/{s.get('cutoff')}"
                                                              if s.get("verdict") else "stopped")]
    for it in s.get("invalid") or []:
        out.append(f"invalid {it['file']}: " + "; ".join(it["errors"]) + " (send it back to the auditor once, then run again; "
                   "--placeholder-invalid records a blocking placeholder)")
    for w in s.get("warnings") or []:
        out.append(f"warning {w}")
    for r in s.get("reasons") or []:
        out.append(f"  - {r}")
    for r in s.get("rerun") or []:
        out.append(f"rerun {', '.join(r['auditors'])}: a spot check found something in {', '.join(r['spot'][:5])}; its reuse was dropped, "
                   "re-run it on all its files this round, then qa-close again")
    if s.get("resume"):
        out.append(f"resume {s['resume']['auditor']} ({s['resume']['why']}): {s['resume']['how']}")
    if s.get("challenge"):
        out.append(f"challenge first: {', '.join(s['challenge'])} (DS challenger, then challenge record; then qa-close again)")
    for x in s.get("alerts") or []:
        out.append(f"ALERT {x}")
    if s.get("facts"):
        out.append(f"facts: {len(s['facts']['added'])} added" + (f", {s['facts']['refused']} refused" if s["facts"]["refused"] else ""))
    if s.get("legacy_issues"):
        out.append(f"legacy issues: {', '.join(s['legacy_issues'])}")
    ft = s.get("fix_tasks")
    if ft:
        out.append(f"fix tasks: created {', '.join(ft['created']) or 'none'}" + (f"; reopened {', '.join(ft['reopened'])}" if ft["reopened"] else "")
                   + (f"; blocked {', '.join(ft['blocked'])}" if ft["blocked"] else "")
                   + (f"; mediums included to clear a minimum: {', '.join(ft['mediums_included'])}" if ft["mediums_included"] else ""))
    if s.get("tables"):
        out.append(f"report tables: {s['tables']}")
    return out


COMMIT_TYPE = {"feature": "feat", "story": "feat", "bug": "fix", "hotfix": "fix", "documentation": "docs", "tests": "test"}


def arch_check_commands(store: Store) -> list[tuple[str, str]]:
    """Lint and type-check commands of architecture.md §8 (the first row of each kind), unquoted."""
    arch = (store.dev / "architecture.md").read_text(encoding="utf-8", errors="replace") if (store.dev / "architecture.md").exists() else ""
    found: dict[str, str] = {}
    for k, v in _section_rows(arch, r"^## 8\b.*$"):
        cmd = qaprep.cell_command(v)
        kind = "typecheck" if re.search(r"type", k, re.I) else ("lint" if re.search(r"lint", k, re.I) else None)
        if kind and kind not in found and not qaprep.is_na_cell(cmd):
            found[kind] = cmd
    return [(k, found[k]) for k in ("lint", "typecheck") if k in found]


def suite_hold(store: Store, t: dict) -> str | None:
    """Why a task may not land now: a full-suite job runs on the checkout (landing would change the code under it),
    or the newest full run on this branch is red (nothing lands on red but the fix of what broke it)."""
    busy = [str(j["name"]) for j in jobs_all(store) if j.get("state") == "running" and "suite" in str(j.get("name") or "")]
    if busy:
        return f"the full suite is running (job {', '.join(busy)}): land after `job wait` ends"
    if str(t.get("source") or "").startswith("verify:"):
        return None
    head = _git(store, "rev-parse", "HEAD")
    path = test_runs_path(store)
    if not head or not path.exists():
        return None
    for ln in reversed(path.read_text(encoding="utf-8").splitlines()):
        try:
            r = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if r.get("kind") != "all" or r.get("dirty") or not r.get("sha"):
            continue
        if r["sha"] != head and _git(store, "merge-base", "--is-ancestor", r["sha"], head) is None:
            continue
        if int(r.get("failed") or 0) > 0:
            return (f"the last full run ({str(r['sha'])[:7]}) is red with {r['failed']} failing: land the `verify:` fix task "
                    "first, then record a green run")
        return None
    return None


def cmd_land(store: Store, a: argparse.Namespace) -> None:
    """Integrate one implementer's task with no model work (implement steps 3, 3a and 6): slot close, slot apply
    (fence check, staged on the main checkout or the task's pipeline worktree), refuse edits to CHANGELOG.md and
    README.md, run lint and type-check from architecture.md §8 and the affected tests given with --test, record the
    report's facts, commit with autonomy.commit_style, `done` with the SHA, and remove the worktree. Run it again after
    fixing what stopped it: every step it already did is skipped. Exit 1 apply refused, 3 a check failed, 6 a shared
    file edited, 7 a check timed out (run it as a job), 8 the commit was refused (a hook, a stale index.lock), 9 held: the
    full suite is running on the checkout or the last full run is red (implement 6b; a `verify:` fix task lands on red),
    10 the worktree changed .dev/ files outside the task's own (`--dev apply` or `--dev discard`; 3.40.0)."""
    store.load()
    t = store.task(a.task)
    if t.get("status") == "done":
        fail(f"{a.task} is already done")
    hold = suite_hold(store, t)
    if hold:
        t["land_held"] = {"reason": hold[:200], "at": now()}  # the board shows the card as waiting to land
        store.save()
        print(f"land {a.task}: held, {hold}; the report waits, the other implementers keep working")
        sys.exit(9)
    if t.pop("land_held", None) is not None:
        store.save()
    slots = {}
    sd = store.dev / "run" / "slots"
    for f in sorted(sd.glob("*.json")) if sd.exists() else []:
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if f.stem.isdigit() and rec.get("task") == a.task and not rec.get("removed_at"):
            slots[int(f.stem)] = rec  # closed by an earlier run of land that stopped: still this task's
    n = a.slot if a.slot is not None else (min(slots) if slots else None)
    if n is None:
        fail(f"no open slot for {a.task}: land integrates a delegated task (slot open {a.task} --worktree)")
    steps: list[str] = []

    def stop(code: int, msg: str, detail: str = "") -> None:
        print("\n".join(steps + [msg] + ([detail] if detail else [])))
        sys.exit(code)

    out, err = _sub(store, cmd_slot, argparse.Namespace(action="close", n=n, remove=False, task=None, agent=None, allow=None,
                                                         since=None, cwd=None, worktree=False))
    out, err = _sub(store, cmd_slot, argparse.Namespace(action="apply", n=n, remove=False, task=None, agent=None, allow=None,
                                                         since=None, cwd=None, worktree=False, dev=getattr(a, "dev", None)))
    outside = re.search(r"file\(s\) outside the fence: (.+)", out or "")
    if err and outside and getattr(a, "widen", False):
        # the operator said yes: the files the task needed beyond its plan join the fence, then the apply runs again
        _sub(store, cmd_slot, argparse.Namespace(action="widen", n=n, files=outside.group(1).replace(", ", ","),
                                                 reason=f"land {a.task} --widen"))
        steps.append(f"slot {n}: fence widened by {outside.group(1)}")
        out, err = _sub(store, cmd_slot, argparse.Namespace(action="apply", n=n, remove=False, task=None, agent=None, allow=None,
                                                             since=None, cwd=None, worktree=False, dev=getattr(a, "dev", None)))
    if err:
        stop(1, f"land {a.task}: integration refused", (out.strip() + "\n" + err.strip()).strip())
    steps += [ln for ln in out.strip().splitlines()[:-1] if ".dev/" in ln and "not applied" not in ln]
    steps.append(out.strip().splitlines()[-1] if out.strip() else f"slot {n}: applied")
    srec = _read_json(slot_path(store, n))
    if srec.get("dev_pending"):
        # the worktree is removed at the end of land: what .dev/ holds would be lost with it (3.40.0)
        stop(10, f"land {a.task}: {dev_pending_text(srec, n, a.task)}")
    store.load()
    t = store.task(a.task)
    target = task_target_dir(store, t)
    staged = [x for x in (_gitc(target, "diff", "--cached", "--name-only").stdout or "").splitlines() if x.strip()]
    # a shared file the plan lists among the task's files is the task's own work (3.32.0): no --allow-shared needed
    planned = {str(f).strip().lstrip("./").rstrip("/") for f in t.get("files") or []}
    # a task built ahead (dev-kit/R<n>) never edits CHANGELOG.md: the release before it rewrites that file's top, so the
    # branch could not rebase (3.38.0); its entry goes in changelog.d/, which the next release assembles
    shared = [x for x in staged if x in ("CHANGELOG.md", "README.md")
              and (x not in planned or (x == "CHANGELOG.md" and str(t.get("branch") or "").startswith("dev-kit/R")))]
    if shared and not a.allow_shared:
        stop(6, f"land {a.task}: the task edited {', '.join(shared)}; its entry belongs in changelog.d/{a.task}.md "
                f"(setup notes in docs/setup.d/{a.task}.md). Move it in the worktree and run land again (--allow-shared when the task is about that file)")
    checks = [] if a.no_checks else arch_check_commands(store) + ([("tests", a.test)] if a.test else [])
    for kind, cmd in checks:
        try:
            r = subprocess.run(["sh", "-c", cmd], cwd=str(target), capture_output=True, text=True, timeout=a.timeout)
        except subprocess.TimeoutExpired:
            stop(7, f"land {a.task}: {kind} (`{cmd}`) passed {a.timeout}s: run it as a job (`dev_state.py job start`), then land --no-checks")
        if r.returncode != 0:
            tail = "\n".join(((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-40:])
            stop(3, f"land {a.task}: {kind} failed (`{cmd}`, exit {r.returncode}); fix it (in the worktree through the implementer, "
                    "or here for a small fix) and run land again", tail)
        steps.append(f"{kind}: ok")
    if a.report:
        try:
            rep = json.loads(Path(a.report).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            fail(f"cannot read --report: {e}")
        added = refused = 0
        for fx in (rep.get("facts") or [])[:5] if isinstance(rep, dict) else []:
            if not isinstance(fx, dict) or not fx.get("text"):
                continue
            _, ferr = _sub(store, cmd_fact, argparse.Namespace(action="add", id=None, text=str(fx["text"]), evidence=str(fx.get("evidence") or ""),
                                                              files=",".join(map(str, fx.get("files") or [])), acs=",".join(map(str, fx.get("acs") or [])) or None,
                                                              origin=a.task, sha=None, by=None, all=False, json=False))
            added, refused = added + (ferr is None), refused + (ferr is not None)
        for fc in (rep.get("facts_contradicted") or []) if isinstance(rep, dict) else []:
            if isinstance(fc, dict) and fc.get("id"):
                _sub(store, cmd_fact, argparse.Namespace(action="stale", id=str(fc["id"]), text=None, evidence=str(fc.get("evidence") or ""),
                                                        files=None, acs=None, origin=None, sha=None, by=a.task, all=False, json=False))
        steps.append(f"facts: {added} added" + (f", {refused} refused" if refused else ""))
    store.load()
    t = store.task(a.task)
    if bool(store.state.get("autonomy", {}).get("commit_per_task", True)):
        why = stale_lock_stop(store, target)
        if why:
            stop(8, f"land {a.task}: {why}")
        if target.resolve() == store.root.resolve():
            _gitc(target, "add", "-u", "--", ".dev")
        style = str(store.state.get("autonomy", {}).get("commit_style") or DEFAULT_COMMIT_STYLE)
        ctype = a.type or COMMIT_TYPE.get(str(t.get("type") or ""), str(t.get("type") or "chore"))
        subject = style.replace("{task}", a.task).replace("{type}", ctype).replace("{summary}", (a.summary or t["title"]).strip())
        msg = ["-m", subject]
        if a.body:
            msg += ["-m", a.body]
        if "{task}" not in style:
            msg += ["-m", f"Refs: {a.task}"]
        if not (_gitc(target, "diff", "--cached", "--name-only").stdout or "").strip():
            stop(1, f"land {a.task}: nothing staged to commit")
        r = _gitc(target, "commit", "-q", *msg, timeout=600)
        if r.returncode != 0:
            stop(8, f"land {a.task}: the commit was refused (a hook?); fix it and run land again", ((r.stdout or "") + (r.stderr or "")).strip()[-1500:])
        sha = (_gitc(target, "rev-parse", "HEAD").stdout or "").strip()
        steps.append(f"commit {sha[:7]} {subject}")
        _, derr = _sub(store, cmd_done, argparse.Namespace(task=a.task, commit=sha, force=False))
    else:
        _, derr = _sub(store, cmd_done, argparse.Namespace(task=a.task, commit=None, force=False))
    if derr:
        stop(1, f"land {a.task}: done refused: {derr}")
    steps.append(f"{a.task}: done")
    out, err = _sub(store, cmd_slot, argparse.Namespace(action="close", n=n, remove=True, task=None, agent=None, allow=None,
                                                         since=None, cwd=None, worktree=False))
    steps.append(out.strip() or (f"slot {n}: worktree kept ({err})" if err else f"slot {n} closed"))
    store.load()
    due, why = verify_due(verify_status(store), False)
    steps.append(("full suite due: " if due else "full suite not due: ") + why)
    print("\n".join(steps))


FINDING_BRIEF_KEYS = ("id", "severity", "file", "line", "evidence", "failure_scenario", "verify_by")


def finding_record(f: dict) -> dict:
    """What a fix task keeps of its finding, so the implementer starts from what the auditor already proved instead
    of investigating again (brief prints it): where, the evidence, the failing scenario and how to prove the fix."""
    out = {}
    for k in FINDING_BRIEF_KEYS:
        v = f.get(k)
        if v in (None, "", []):
            continue
        out[k] = v if isinstance(v, int) and not isinstance(v, bool) else str(v).strip()[:600]
    if not out.get("file") and isinstance(f.get("files"), list) and f["files"]:
        out["file"] = ", ".join(str(x) for x in f["files"][:5])
    return out


def cmd_fix_tasks(store: Store, a: argparse.Namespace) -> None:
    """Create one fix task per blocking finding of a consolidated findings file (qa §4), deterministically and
    idempotently: a finding that already has a task with the same source anchor is skipped.

    A finding still open from an earlier round (`previous`) whose fix task is done means the fix did not hold: the
    task is reopened the first time and blocked the second (`rounds_exhausted`: the same finding came back twice),
    so the card leaves Done and waits for a decision instead of disappearing. A new finding that reuses the id of an
    earlier, closed one gets a round-qualified anchor, so it is not mistaken for the old one."""
    store.load()
    path = Path(a.src_file)
    if not path.is_absolute():
        path = store.root / path
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(f"cannot read {path}: {e}")
    items = data.get("findings", []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        fail("findings file must be a list or {\"findings\": [...]}")
    if a.milestone not in store.milestones():
        fail(f"milestone {a.milestone} does not exist")
    block_on = set(quality_cfg(store).get("block_on", ["critical", "high"]))
    extra = {x.strip() for x in (a.include or "").split(",") if x.strip()}
    source = a.source or f"qa/{a.milestone}/report.md"
    existing = {str(t.get("source") or "") for t in store.tasks().values() if t.get("status") != "dropped"}
    by_anchor = {str(t.get("source") or ""): tid for tid, t in store.tasks().items() if t.get("status") != "dropped"}
    round_n = data.get("round") if isinstance(data, dict) and isinstance(data.get("round"), int) else \
        int(store.milestones()[a.milestone].get("qa_runs", 0)) + 1
    created, skipped, reopened, blocked = [], [], [], []
    for f in items:
        if not isinstance(f, dict) or f.get("legacy") or f.get("out_of_scope") or not f.get("id"):
            continue
        sev = str(f.get("severity", "")).lower()
        if sev not in block_on and f["id"] not in extra:
            continue
        anchor = f"{source}#{f['id']}"
        twins = {f"{source}#{x}" for x in f.get("same_as") or []}
        tid = by_anchor.get(anchor)
        if f.get("previous") and tid and store.tasks()[tid]["status"] == "done":
            # still open after its fix was done: the fix did not hold
            t = store.tasks()[tid]
            returns = int(t.get("returns", 0)) + 1
            if a.dry_run:
                (blocked if returns >= 2 else reopened).append(f"{tid}={f['id']}")
                continue
            t["returns"] = returns
            t.pop("done_at", None)
            t["finding"] = finding_record(f)  # the latest round's evidence: what is still wrong now
            if f.get("verify_by"):
                t["test_notes"] = f"verify: {str(f['verify_by']).strip()}"
            if returns >= 2:
                t["status"] = "blocked"
                t["blocked_reason"] = (f"{f['id']} is still open after {returns} fixes (rounds_exhausted): keep fixing, "
                                       f"accept with an ADR, or change the spec")
                blocked.append(f"{tid}={f['id']}")
                store.log(f"block {tid}: {t['blocked_reason']}")
                store.event("task", task=tid, transition="block", type=t.get("type"), milestone=t.get("milestone"))
            else:
                t["status"], t["blocked_reason"] = "todo", None
                reopened.append(f"{tid}={f['id']}")
                store.log(f"reopen {tid}: {f['id']} still open after the fix (round {round_n})")
                store.event("task", task=tid, transition="reopen", type=t.get("type"), milestone=t.get("milestone"))
            store.save()  # add_task below reloads the state from disk
            safe_observe(store, tid, "blocked" if returns >= 2 else "reopened")
            continue
        old_t = store.tasks()[tid] if tid else None
        if (old_t and not f.get("previous") and not twins & existing and old_t["status"] == "done"
                and old_t.get("qa_round", round_n - 1) != round_n):
            # a new finding that reuses the id of an earlier, closed one: its own task, under a round-qualified anchor
            anchor = f"{source}#{f['id']}-r{round_n}"
        if anchor in existing or twins & existing:
            skipped.append(f["id"])  # already has a task, or the same problem reported by another dimension has one
            continue
        cond = str(f.get("recommendation") or f.get("failure_scenario") or "the finding no longer reproduces").strip()
        acc = [f"{f['id']} resolved: {cond[:200]}"]
        if f.get("acceptance_ref"):
            acc.insert(0, f"{f['acceptance_ref']} met")
        files = f.get("file") or ""
        if isinstance(f.get("files"), list):
            files = ",".join(str(x) for x in f["files"])
        if a.dry_run:
            created.append(f["id"])
            continue
        verify_by = str(f.get("verify_by") or "").strip()
        notes = f"verify: {verify_by}" if verify_by else f"regression test for {f['id']}"
        ns = argparse.Namespace(type="fix", milestone=a.milestone, milestone_title=None, title=str(f.get("title") or f["id"])[:80],
                                deps=None, acceptance=acc, test_notes=notes, files=files,
                                source=anchor, issue=None, lane=None, force=False)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            cmd_add_task(store, ns)
        new_id = buf.getvalue().strip()
        if new_id in store.tasks():
            store.tasks()[new_id]["qa_round"] = round_n
            store.tasks()[new_id]["finding"] = finding_record(f)
            if sev in ISSUE_SEVERITIES:
                store.tasks()[new_id]["finding_severity"] = sev
            store.save()
        created.append(f"{new_id}={f['id']}")
        existing.add(anchor)
    if a.json:
        print(json.dumps({"created": created, "skipped": skipped, "reopened": reopened, "blocked": blocked, "dry_run": bool(a.dry_run)}))
    else:
        verb = "would create" if a.dry_run else "created"
        print(f"fix-tasks {a.milestone}: {verb} {len(created)}" + (f" ({', '.join(created)})" if created else "")
              + (f"; reopened (fix did not hold): {', '.join(reopened)}" if reopened else "")
              + (f"; blocked (came back twice, rounds_exhausted): {', '.join(blocked)}" if blocked else "")
              + (f"; already had a task: {', '.join(skipped)}" if skipped else ""))


def cmd_add_question(store: Store, a: argparse.Namespace) -> None:
    store.load()
    options = [o.strip().replace("|", "/") for o in (a.options or "").split("|") if o.strip()]
    if a.options is not None and not 2 <= len(options) <= 6:
        fail("--options takes 2 to 6 answers separated by |")
    if a.recommended is not None and a.recommended.strip() not in options:
        fail("--recommended must be one of --options")
    qid = store.new_question_id()
    path = store.dev / "open-questions.md"
    if not store.file_exists(path):
        store.stage(path, "# Open questions\n\n## Open\n| id | date | raised by | question | assumption used | impact if wrong |\n|---|---|---|---|---|---|\n\n## Resolved\n| id | resolved on | answer | ADR / task |\n|---|---|---|---|\n")
    text = store.read_text(path)
    row = f"| {qid} | {today()} | {a.skill or '-'} | {a.text.replace('|', '/')} | {(a.assumption or '-').replace('|', '/')} | {(a.impact or '-').replace('|', '/')} |"
    lines = text.splitlines()
    # insert after the last row of the Open table
    try:
        open_idx = next(i for i, l in enumerate(lines) if l.strip().lower() == "## open")
    except StopIteration:
        lines += ["", "## Open", "| id | date | raised by | question | assumption used | impact if wrong |", "|---|---|---|---|---|---|"]
        open_idx = len(lines) - 3
    j = open_idx + 1
    while j < len(lines) and (lines[j].startswith("|") or not lines[j].strip() and j + 1 < len(lines) and lines[j + 1].startswith("|")):
        j += 1
    lines.insert(j, row)
    store.stage(path, "\n".join(lines).rstrip("\n") + "\n")
    store.save()
    if options:  # the board shows them with the question (conventions §10)
        _write_json(question_sidecar(store, qid), store=store, obj={"id": qid, "options": options, "recommended": a.recommended,
                                                   "answered": False, "at": now()})
    task = getattr(a, "task", None)  # internal callers build their own Namespace without it
    if task:
        store.task(task)["question"] = qid  # a blocked task waiting on this answer: the board shows it inline
    store.state.setdefault("question_meta", {})[qid] = {"at": now(), "scope": current_milestone(store), **({"task": task} if task else {})}
    store.save()
    store.log(f"add-question {qid} ({a.skill or '-'}): {a.text}")
    print(qid)


def quality_cfg(store: Store) -> dict:
    q = json.loads(json.dumps(DEFAULT_AUTONOMY["quality"]))
    cur = store.state.get("autonomy", {}).get("quality", {})
    for k, v in cur.items():
        if isinstance(v, dict) and isinstance(q.get(k), dict):
            q[k].update(v)
        else:
            q[k] = v
    return q


# ---------------------------------------------------------------- hard floor, CI, exit check, debt (conventions.md §7)
HARD_FLOOR_CHECKS = ("tests", "lint", "typecheck", "deps", "secrets", "a11y")
FLOOR_STATUSES = ("pass", "fail", "n/a")
NEVER_FORCED = ("secrets",)  # with deps when the finding is critical


def hard_floor_on(store: Store) -> bool:
    return bool(quality_cfg(store).get("hard_floor", {}).get("enabled", True))


def cmd_hard_floor(store: Store, a: argparse.Namespace) -> None:
    """Record the deterministic checks of a round (§7): `{"tests": {"status": "pass"}, "deps": {"status": "fail",
    "severity": "high", "detail": "lodash CVE-…"}, "a11y": {"status": "n/a", "reason": "no UI"}}`. Each failure
    becomes one fix task with source hard_floor:<check> (one per check, reused while open)."""
    if a.milestone == "run":
        if not getattr(a, "run_milestone", None):
            fail("usage: hard-floor run M")
        return cmd_hard_floor_run(store, argparse.Namespace(milestone=a.run_milestone, timeout=a.timeout, no_cache=a.no_cache))
    if not a.from_file:
        fail("hard-floor M needs --from FILE (or use `hard-floor run M`)")
    store.load()
    ms = store.milestones().get(a.milestone)
    if ms is None:
        fail(f"unknown milestone {a.milestone}")
    try:
        raw = json.loads(Path(a.from_file).read_text(encoding="utf-8") if a.from_file != "-" else sys.stdin.read())
    except (OSError, json.JSONDecodeError) as e:
        fail(f"cannot read the hard floor results: {e}")
    checks = raw.get("checks", raw) if isinstance(raw, dict) else None
    if not isinstance(checks, dict) or not checks:
        fail(f"hard floor results must be an object of checks ({', '.join(HARD_FLOOR_CHECKS)})")
    out: dict = {}
    for name, c in checks.items():
        if name not in HARD_FLOOR_CHECKS:
            fail(f"unknown hard floor check {name!r}; one of {', '.join(HARD_FLOOR_CHECKS)}")
        c = {"status": c} if isinstance(c, str) else c
        if not isinstance(c, dict) or c.get("status") not in FLOOR_STATUSES:
            fail(f"{name}: status must be one of {', '.join(FLOOR_STATUSES)}")
        if c["status"] == "n/a" and not str(c.get("reason") or "").strip():
            fail(f"{name}: n/a needs a reason (the tool is missing, no UI…)")
        sev = str(c.get("severity") or "").lower() or None
        if sev and sev not in ("critical", "high", "medium", "low"):
            fail(f"{name}: severity must be critical, high, medium or low")
        out[name] = {k: v for k, v in {"status": c["status"], "severity": sev, "detail": str(c.get("detail") or "")[:300] or None,
                                       "reason": str(c.get("reason") or "")[:300] or None, "tool": c.get("tool")}.items() if v}
    created, reused = [], []
    for name, c in out.items():
        if c["status"] != "fail":
            continue
        src = f"hard_floor:{name}"
        tid = next((k for k, v in store.tasks().items() if v.get("milestone") == a.milestone and v.get("source") == src
                    and v.get("status") not in FINISHED), None)
        if tid:
            reused.append(tid)
            c["task"] = tid
            continue
        tid = store.new_task_id()
        t = {"title": f"Hard floor: {name} fails" + (f" ({c['detail'][:80]})" if c.get("detail") else ""), "milestone": a.milestone,
             "type": "fix", "status": "todo", "deps": [], "acceptance": [f"{name} passes in the round's deterministic checks"],
             "test_notes": f"re-run the {name} check; it must pass", "files": [], "commit": None, "blocked_reason": None,
             "source": src, "started_at": None, "done_at": None}
        store.tasks()[tid] = t
        append_task_to_plan(store, store.dev / "plan.md", a.milestone, ms["title"], tid, t)
        created.append(tid)
        c["task"] = tid
    ms["hard_floor"] = {"at": now(), "checks": out}
    store.save()
    fails = [n for n, c in out.items() if c["status"] == "fail"]
    store.log(f"hard-floor {a.milestone}: " + (", ".join(f"{n} fail" for n in fails) or "all pass"))
    store.event("hard_floor", scope=a.milestone, failed=len(fails), checks=len(out))
    for n, c in out.items():
        print(f"{n}: {c['status']}" + (f" ({c.get('severity')})" if c.get("severity") else "")
              + (f" · {c.get('reason') or c.get('detail')}" if c.get("reason") or c.get("detail") else "")
              + (f" -> {c['task']}" if c.get("task") else ""))
    for n in ("tests", "lint"):
        if out.get(n, {}).get("status") == "n/a":
            print(f"finding: no {n} in the project is a high finding (record it in the round, §7)")
    print(f"{a.milestone} hard floor: " + (f"{len(fails)} failing ({', '.join(fails)}); the gate cannot pass" if fails else "pass"))


def floor_problems(ms: dict) -> list[tuple[str, bool]]:
    """(problem, may be forced) for the recorded hard floor of a milestone."""
    out = []
    for n, c in ((ms.get("hard_floor") or {}).get("checks") or {}).items():
        if c.get("status") == "fail":
            hard = n in NEVER_FORCED or (n == "deps" and c.get("severity") == "critical")
            out.append((f"hard floor: {n} fails" + (f" ({c['severity']})" if c.get("severity") else "")
                        + (f" -> {c['task']}" if c.get("task") else ""), not hard))
    return out


# --------------------------------------------------------------------------- QA round preparation (qa §1-§2, no model work)

EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


def milestone_base(store: Store, m: str) -> str:
    """The commit before the milestone's first task commit; an existing project with no task committed yet uses its
    baseline_ref; otherwise the empty tree (everything is new)."""
    shas = [t["commit"] for t in store.tasks().values() if t.get("milestone") == m and t.get("commit")]
    order = (_git(store, "rev-list", "HEAD") or "").split()
    pos = {s: i for i, s in enumerate(order)}
    known = [s for s in shas if s in pos]
    if known:
        first = max(known, key=lambda s: pos[s])
        return _git(store, "rev-parse", "--verify", "-q", f"{first}^") or EMPTY_TREE
    ref = (store.state.get("brownfield") or {}).get("baseline_ref")
    return (_git(store, "rev-parse", "--verify", "-q", ref) if ref else None) or EMPTY_TREE


def changed_since(store: Store, base: str) -> list[str]:
    out = _git(store, "diff", "--name-only", base, "HEAD", "--", ".", ":(exclude).dev") or ""
    return [f for f in out.splitlines() if f.strip() and (store.root / f).exists()]


def tracked_files(store: Store) -> list[str]:
    return [f for f in (_git(store, "ls-files") or "").splitlines() if f.strip()]


def qa_plan_path(store: Store, m: str, n: int) -> Path:
    return store.dev / "qa" / m / f"plan-round-{n}.json"


def latest_qa_plan(store: Store, m: str, n: int | None) -> dict:
    qa = store.dev / "qa" / m
    if n is None:
        rounds = sorted((int(p.stem.rsplit("-", 1)[1]) for p in qa.glob("plan-round-*.json") if p.stem.rsplit("-", 1)[1].isdigit()))
        if not rounds:
            fail(f"no QA plan for {m}: run `dev_state.py qa-plan {m}` first")
        n = rounds[-1]
    try:
        return json.loads(qa_plan_path(store, m, n).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fail(f"no QA plan for {m} round {n}: run `dev_state.py qa-plan {m} --round {n}` first")
    return {}


def dimension_files(agent: str, changed: list[str]) -> list[str]:
    dim = score_mod.AUDITOR_DIMENSION.get(agent)
    if dim in score_mod.CODE_DIMENSIONS:
        return [c for c in changed if not score_mod.NON_CODE.search(c)]
    pat = score_mod.DIMENSION_FILES.get(dim)
    return [c for c in changed if pat and re.search(pat, c)]


DOC_ONLY_RE = re.compile(r"(^|/)(README|CHANGELOG|LICENSE|CONTRIBUTING|NOTICE)(\.[\w.]+)?$|^(docs|changelog\.d)/|\.(md|txt|rst)$", re.I)


def docs_review_current(store: Store) -> str | None:
    """Why the release audit can skip docs-reviewer: `review docs` passed after the last commit that changed a doc
    (README, CHANGELOG, docs/, *.md outside .dev/) and no doc is changed in the working tree. None otherwise."""
    r = (store.state.get("reviews") or {}).get("docs") or {}
    if r.get("verdict") != "pass" or not r.get("at"):
        return None
    files = [f for f in (_git(store, "ls-files", "--", ".", ":(exclude).dev") or "").split() if DOC_ONLY_RE.search(f)]
    if not files:
        return None
    if (_git(store, "status", "--porcelain", "--", *files) or "").strip():
        return None
    last = _git(store, "log", "-1", "--format=%cI", "--", *files)
    try:
        if not last or datetime.fromisoformat(last) > datetime.fromisoformat(str(r["at"]).replace("Z", "+00:00")):
            return None
    except ValueError:
        return None
    return f"review docs passed at {r['at']} ({r.get('score')}) on the docs as they are now"


def release_base_of(store: Store, mids: list[str]) -> str:
    """The commit before everything a release brings: the oldest base of its milestones."""
    order = (_git(store, "rev-list", "HEAD") or "").split()
    pos = {x: i for i, x in enumerate(order)}
    return max((milestone_base(store, x) for x in mids), key=lambda x: pos.get(x, len(order)))


def release_sweep_of(store: Store, m: str) -> tuple[str, list[str]] | None:
    """(release, its milestones) when the gate of `m` is the last gate of a planned release (every other milestone of it
    passed or skipped its gate, the release not shipped yet): that gate also runs the release sweep (3.41.0), and the
    release audit keeps its results while only docs change before it. Off with autonomy.incremental.release_on_last_gate."""
    inc = (store.state.get("autonomy") or {}).get("incremental") or {}
    if inc.get("release_on_last_gate") is False:
        return None
    rid = release_of(store, m)
    if not rid:
        return None
    if any(r.get("release") == rid for r in store.state.get("releases") or []):
        return None
    mids = next((list(r.get("milestones") or []) for r in store.state.get("release_plan") or [] if r.get("id") == rid), [])
    ms = store.milestones()
    if any((ms.get(x) or {}).get("gate") not in ("passed", "skipped") for x in mids if x != m and x in ms):
        return None
    return rid, [x for x in mids if x in ms]


REUSE_CONTEXT_SKIP = {".dev/plan.md"}  # tasks move in plan.md every day; the ACs a release must meet live in prd.md


def release_gate_reuse(store: Store, rel_ms: list[str], head: str) -> dict[str, tuple[str, str, list[str]]]:
    """The release audit reuses a gate only when it would read the very code the gate read ({agent: (raw file, why,
    docs changed since)}); docs-reviewer always runs, the docs being what changed. Two cases: the last gate of the
    release ran the release sweep (3.41.0: release auditors on every file the release brings, no cache), or the
    release holds one milestone (3.32.0). Either way the gate passed on a commit with every change since in docs only
    (README, CHANGELOG, docs/, *.md), and an auditor is kept only while its context (.dev/prd.md, architecture.md, the
    UI specs) is unchanged; deps-auditor only while its result is younger than autonomy.incremental.deps_reuse_days
    (default 7: advisories appear without any code change). Anything else: the full sweep."""
    if not rel_ms:
        return {}
    ms = store.milestones()
    src_m, gp, sweep = None, {}, False
    for m in reversed(rel_ms):
        try:
            p = latest_qa_plan(store, m, None) if list((store.dev / "qa" / m).glob("plan-round-*.json")) else {}
        except SystemExit:
            p = {}
        rs = p.get("release_sweep") or {}
        if rs and set(rs.get("milestones") or []) >= set(rel_ms):
            src_m, gp, sweep = m, p, True
            break
    if not sweep:
        if len(rel_ms) != 1:
            return {}
        src_m = rel_ms[0]
        try:
            gp = latest_qa_plan(store, src_m, None)
        except SystemExit:
            return {}
    if (ms.get(src_m) or {}).get("gate") != "passed":
        return {}
    since = gp.get("audited_commit")
    if not since or _git(store, "merge-base", "--is-ancestor", since, head) is None:
        return {}
    diff = (_git(store, "diff", "--name-only", since, head, "--", ".", ":(exclude).dev") or "").split()
    if any(not DOC_ONLY_RE.search(f) for f in diff):
        return {}
    inc = (store.state.get("autonomy") or {}).get("incremental") or {}
    try:
        age_d = (datetime.now(timezone.utc) - datetime.fromisoformat(str(gp.get("at")).replace("Z", "+00:00"))).total_seconds() / 86400
    except ValueError:
        age_d = 1e9
    rows = {r["agent"]: r for r in gp.get("auditors") or []}
    how = (f"the last gate of {gp['release_sweep'].get('release')} ({src_m}) ran the release sweep on {since[:7]}" if sweep
           else f"the gate of {src_m} audited the same code on {since[:7]}") + " (only docs changed since)"
    out = {}
    for ag in qaprep.RELEASE_AUDITORS:
        p = store.dev / "qa" / src_m / "raw" / f"{ag}.json"
        if ag == "docs-reviewer" or not p.exists():
            continue
        if sweep and not (rows.get(ag) or {}).get("release_sweep"):
            continue
        ctx = [c for c in qaprep.CONTEXT.get(ag, []) if c not in REUSE_CONTEXT_SKIP]
        if ctx and (_git(store, "diff", "--name-only", since, "--", *ctx) or "").strip():
            continue  # what it checks the code against changed (an AC, the architecture)
        if ag == "deps-auditor" and age_d > float(inc.get("deps_reuse_days", 7)):
            continue
        out[ag] = (str(p), how, diff)
    return out


def cmd_qa_plan(store: Store, a: argparse.Namespace) -> None:
    """Plan one QA round with no model work (qa §1.3-§1.4 and §2): the auditors that run and why (the selection
    table on the milestone's changed files), the ones skipped and why, each one's model and effort (risk profile and
    router), what each reviews (a ledger plan saved for qa-close), whether it is spawned, kept (delivered on this
    commit already) or carried (round 2 on: nothing new in its dimension; its raw file is marked carried here), its
    slot, output file and start (at once, or after the baseline). Writes .dev/qa/<M>/plan-round-<n>.json, which
    `audit-brief` turns into each auditor's prompt. Run it again to plan the round again."""
    store.load()
    m = a.milestone
    rel = m == "release"  # the release audit (release §4, 3.32.0): the full sweep of the next release
    rel_ms: list[str] = []
    if rel:
        rel_ms = list((lifecycle(store).get("release") or {}).get("milestones") or [])
        if not rel_ms:
            fail("no release to audit: no closed milestone since the last release")
        done_rounds = sorted(int(p.stem.rsplit("-", 1)[1]) for p in (store.dev / "qa" / "release").glob("plan-round-*.json")
                             if p.stem.rsplit("-", 1)[1].isdigit())
        last = done_rounds[-1] if done_rounds else 0
        try:  # planning again on the same commit is the same round; after fixes landed it is the next one
            same = last and json.loads(qa_plan_path(store, m, last).read_text(encoding="utf-8")).get("audited_commit") == _git(store, "rev-parse", "HEAD")
        except (OSError, json.JSONDecodeError):
            same = False
        ms: dict = {"qa_runs": last - 1 if same else last}
    else:
        ms = store.milestones().get(m)
        if ms is None:
            fail(f"unknown milestone {m}")
        why_not = integrate_for_qa(store, m)
        if why_not:
            fail(why_not)
        ms = store.milestones().get(m)
    n = a.round or int(ms.get("qa_runs") or 0) + 1
    head = _git(store, "rev-parse", "HEAD")
    if not head:
        fail("qa-plan needs a git repository with at least one commit")
    if rel:
        base = release_base_of(store, rel_ms)  # the oldest: everything the release brings
    else:
        base = milestone_base(store, m)
    changed = changed_since(store, base)
    tracked = tracked_files(store)
    bf = store.state.get("brownfield") or {}
    first_new = not bf and next(iter(store.milestones()), None) == m
    if rel:
        has_db = qaprep.has_db(store.root, tracked)
        sel = [{"agent": x, "why": "release audit"} for x in qaprep.RELEASE_AUDITORS if x != "data-reviewer" or has_db]
        skipped = [] if has_db else [{"agent": "data-reviewer", "why": "no database"}]
        dv = docs_review_current(store)
        if dv:  # `review docs` already read these very docs (3.33.0: they were reviewed twice on one commit)
            sel = [x for x in sel if x["agent"] != "docs-reviewer"]
            skipped.append({"agent": "docs-reviewer", "why": dv})
    else:
        try:
            sel, skipped = qaprep.select(changed, first_new=first_new, brownfield=bool(bf), has_db=qaprep.has_db(store.root, tracked),
                                         has_ui=qaprep.has_ui(store.root, tracked), perf_targets=qaprep.perf_targets(store.root),
                                         only=_csv(a.only) or None)
        except ValueError as e:
            fail(str(e))
    # the last gate of a planned release is also its release sweep (3.41.0): the release auditors read every file the
    # release brings with no cache, and `release` keeps their results while only docs change before it
    sweep = None if (rel or a.only) else release_sweep_of(store, m)
    sweep_agents: set[str] = set()
    rel_changed: list[str] = []
    if sweep:
        rel_changed = changed_since(store, release_base_of(store, sweep[1]))
        has_db = qaprep.has_db(store.root, tracked)
        have = {x["agent"] for x in sel}
        for ag in qaprep.RELEASE_AUDITORS:
            if ag == "docs-reviewer" or (ag == "data-reviewer" and not has_db):
                continue  # the docs are written after the gate; release §4 reviews them
            sweep_agents.add(ag)
            if ag not in have:
                sel.append({"agent": ag, "why": f"release sweep of {sweep[0]}"})
        skipped = [x for x in skipped if x["agent"] not in sweep_agents]
    qa = store.dev / "qa" / m
    raw = qa / "raw"
    (qa / "plans").mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    try:
        prof = risk.risk_profile(store, m)
    except Exception:  # noqa: BLE001 - a plan without risk data still runs every auditor on its base arm
        prof = {"high_risk_tasks": [], "seams": []}
    actions: dict[str, tuple[str, str]] = {}
    keep = {} if a.full else score_mod.delivered(raw, head)
    agents = [x["agent"] for x in sel]
    reuse_gate = release_gate_reuse(store, rel_ms, head) if rel and not a.full and n == 1 else {}
    for ag, (src, why, docs) in reuse_gate.items():
        if ag in agents and ag not in keep:
            try:
                text = Path(src).read_text(encoding="utf-8")
                data = json.loads(text)
                if isinstance(data, dict) and isinstance(data.get("findings"), list) and docs:
                    # a finding about a doc changed since the gate is not current (3.34.0: "README missing" was
                    # carried into the release report after the docs step wrote it); the docs audit judges them now
                    data["findings"] = [f for f in data["findings"] if not isinstance(f, dict)
                                        or str(f.get("file") or "").split(":")[0].lstrip("./") not in docs]
                    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
                atomic_write(raw / f"{ag}.json", text)
                actions[ag] = ("keep", why)
            except (OSError, json.JSONDecodeError):
                pass
    if n > 1 and not a.full and not rel:
        prev_findings = qa / f"findings-round-{n - 1}.json"
        prev_plan = qa_plan_path(store, m, n - 1)
        since = None
        try:
            since = json.loads(prev_plan.read_text(encoding="utf-8")).get("audited_commit")
        except (OSError, json.JSONDecodeError):
            pass
        try:
            previous = score_mod.load_previous(prev_findings) if prev_findings.exists() else []
        except (OSError, ValueError, json.JSONDecodeError):
            previous = []
        if since and prev_findings.exists():
            res = score_mod.select(agents, previous, changed_since(store, since), keep)
            actions.update({x["auditor"]: ("spawn", x["why"]) for x in res["rerun"]})
            actions.update({x["auditor"]: ("keep", x["why"]) for x in res["keep"]})
            actions.update({x: ("carry", "no open finding and nothing in its dimension changed") for x in res["carry"]})
    for x in agents:
        if x not in actions:
            actions[x] = ("keep", "already delivered on this commit") if x in keep else ("spawn", "first round" if n == 1 else "re-run")
    if sweep and n > 1:
        try:
            prev_rows = {r["agent"]: r for r in json.loads(qa_plan_path(store, m, n - 1).read_text(encoding="utf-8")).get("auditors") or []}
        except (OSError, json.JSONDecodeError):
            prev_rows = {}
        for x in sweep_agents & set(agents):
            if actions[x][0] != "spawn" and not (prev_rows.get(x) or {}).get("release_sweep"):
                actions[x] = ("spawn", f"release sweep of {sweep[0]}: its last result read only this milestone")
    rows, slot = [], 0
    inc = (store.state.get("autonomy") or {}).get("incremental") or {}
    last_gate = bool(inc.get("full_on_last_gate")) and list(store.milestones())[-1] == m
    for x in sel:
        ag = x["agent"]
        dim = score_mod.AUDITOR_DIMENSION[ag]
        act, why_act = actions[ag]
        try:
            r = router.route_audit(store, ag, m)
            model, effort = r["final_model"], r["final_effort"]
        except Exception:  # noqa: BLE001
            model, effort = risk.AGENT_BASE.get(ag, "sonnet/medium").split("/")
        row = {"agent": ag, "dimension": dim, "why": x["why"], "action": act, "action_why": why_act, "model": model,
               "effort": effort, "heavy": ag in qaprep.HEAVY, "start": "after_baseline" if ag in qaprep.ENVIRONMENT else "now",
               "output": f".dev/qa/{m}/raw/{ag}.json", "files_review": [], "reused": 0, "spot": 0}
        if act == "carry":
            p = raw / f"{ag}.json"
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict) and not data.get("carried"):
                    data["carried"] = True
                    atomic_write(p, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
            except (OSError, json.JSONDecodeError):
                row["action"], row["action_why"] = "spawn", "no previous result to carry"
        if ag in sweep_agents:
            row["release_sweep"] = sweep[0]
        if row["action"] == "spawn":
            slot += 1
            row["slot"] = slot
            files = dimension_files(ag, rel_changed if ag in sweep_agents else changed)
            if files:
                lst = qa / "plans" / f"files-{dim}.txt"
                atomic_write(lst, "\n".join(files) + "\n")
                ctx = qaprep.checklist_paths(ag) + [c for c in qaprep.CONTEXT.get(ag, []) if (store.root / c).exists()]
                ns = argparse.Namespace(action="plan", prefix=f"audit:{dim}", files=None, files_from=str(lst), context=",".join(ctx),
                                        salt=f"tier:{model}", shared=None, seed=f"{m}-r{n}", spot_pct=None, json=True,
                                        no_cache=bool(a.full or a.no_cache or last_gate or rel or ag in sweep_agents), findings_from=None,
                                        save=f".dev/qa/{m}/plans/audit-{dim}.json", key=None, ref=None, note=None, result=None, target=None)
                out, err = _sub(store, cmd_ledger, ns)
                if err:
                    fail(f"ledger plan for {ag}: {err}")
                res = json.loads(out)
                row["files_review"] = [r["unit"] for r in res["review"]]
                row["reused"], row["spot"] = len(res["reuse"]), len(res["spot"])
        rows.append(row)
    plan = {"milestone": m, "round": n, "audited_commit": head, "base": base, "changed": len(changed), "at": now(),
            **({"release_milestones": rel_ms} if rel else {}),
            **({"release_sweep": {"release": sweep[0], "milestones": sweep[1], "changed": len(rel_changed)}} if sweep else {}),
            "brownfield_ref": bf.get("baseline_ref"), "high_risk_tasks": prof.get("high_risk_tasks") or [],
            "seams": prof.get("seams") or [], "max_heavy": max(1, (os.cpu_count() or 1) // 3),
            "budget_min": watchdog(store)["auditor_budget_min"], "full": bool(a.full), "auditors": rows, "skipped": skipped}
    atomic_write(qa_plan_path(store, m, n), json.dumps(plan, indent=2, ensure_ascii=False) + "\n")
    store.event("qa_plan", scope=m, round=n, spawn=sum(1 for r in rows if r["action"] == "spawn"),
                keep=sum(1 for r in rows if r["action"] == "keep"), carry=sum(1 for r in rows if r["action"] == "carry"),
                skipped=len(skipped))
    if a.json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return
    print(f"{m} QA round {n} on {head[:7]} ({len(changed)} changed file(s) since {base[:7]}); heavy auditors at most {plan['max_heavy']} at a time")
    if sweep:
        print(f"  last gate of {sweep[0]}: {', '.join(sorted(sweep_agents))} also run the release sweep ({len(rel_changed)} file(s) "
              f"of {', '.join(sweep[1])}, no cache); the release audit keeps them while only docs change")
    for r in rows:
        print(f"  {r['action']:5} {r['agent']} ({r['why']}; {r['action_why']})"
              + (f" slot {r['slot']} · {r['model']}/{r['effort']} · {'after the baseline' if r['start'] == 'after_baseline' else 'at once'}"
                 f" · review {len(r['files_review'])}, reuse {r['reused']}" if r["action"] == "spawn" else ""))
    for s in skipped:
        print(f"  skip  {s['agent']} ({s['why']})")
    print(f"prompts: dev_state.py audit-brief {m} <agent> · plan: {qa_plan_path(store, m, n).relative_to(store.root)}")


def cmd_audit_brief(store: Store, a: argparse.Namespace) -> None:
    """The prompt of one auditor of a planned QA round (qa §2), from the plan `qa-plan` wrote and the state: scope,
    slot, output file, model and effort, files to review, baseline, facts, lessons, and from round 2 the previous
    findings of its dimension with what it did not run last round."""
    store.load()
    m = a.milestone
    if m not in store.milestones() and m != "release":
        fail(f"unknown milestone {m} (or release)")
    plan = latest_qa_plan(store, m, a.round)
    ag = qaprep.auditor_name(a.agent) or a.agent
    row = next((r for r in plan["auditors"] if r["agent"] == ag), None)
    if row is None:
        fail(f"{ag} is not in the plan of {m} round {plan['round']} ({', '.join(r['agent'] for r in plan['auditors'])})")
    if row["action"] != "spawn":
        print(f"{ag} is not spawned this round ({row['action']}: {row['action_why']})")
        sys.exit(3)
    kit = Path(__file__).resolve().parents[1]
    n = plan["round"]
    ms = store.milestones().get(m) or {}
    auto = store.state.get("autonomy") or {}
    out = [f"Kit root: {kit}", f"Project root: {store.root}", f"Scope: {m}", f"Slot: {row['slot']}",
           f"Agent description: {m} QA {row['dimension']}", f"Model: {row['model']} · effort: {row['effort']} (pass both in the Agent call)",
           f"Output file: {row['output']}", f"Language for prose: {store.state.get('language') or 'en'}",
           f"Audited commit: {plan['audited_commit']}", f"Baseline: .dev/qa/{m}/baseline.json",
           f"Time budget: {plan['budget_min']} min", f"Isolation: follow {kit}/shared/prompts/resource-isolation.md"]
    if plan.get("brownfield_ref"):
        out += [f"Existing project, baseline {plan['brownfield_ref']}: audit only `git diff {plan['brownfield_ref']}..HEAD`; a "
                "problem that exists only in untouched code is reported with \"legacy\": true (conventions.md §16)."]
    if plan.get("high_risk_tasks"):
        out += [f"High-risk tasks: {', '.join(plan['high_risk_tasks'])} (check the seams between them first)"
                + (f"; seams: {', '.join(f'{x}→{y}' for x, y in plan['seams'])}" if plan.get("seams") else "")]
    if ag in ("visual-reviewer", "a11y-auditor", "performance-auditor"):
        out += [f"may_run_servers: {str(bool(auto.get('may_run_servers', True))).lower()}"]
    if ag in qaprep.ENVIRONMENT:
        busy = [str(j["name"]) for j in jobs_all(store) if j.get("state") == "running"]
        out += ["A job is running (a write load may be): " + ", ".join(busy) if busy else "No job is running."]
    if m == "release":
        out += [f"Release audit of {', '.join(plan.get('release_milestones') or [])}: the full sweep (conventions.md §18), every "
                "file the release brings, no reuse; every must-have AC must be complete"]
    if row.get("release_sweep"):
        rs = plan.get("release_sweep") or {}
        out += [f"This round is also the release audit of {row['release_sweep']} ({', '.join(rs.get('milestones') or [])}): the "
                "full sweep of your dimension (conventions.md §18), every file the release brings, no reuse"
                + ("; every must-have AC of the release must be complete" if ag == "spec-tracer" else "")
                + ". The release keeps this result while only docs change after the gate"]
    if ag == "spec-tracer" and m != "release":
        ec = ms.get("exit_check")
        out += [f"Exit check: {'; '.join(f'{k}: {v}' for k in EXIT_KINDS for v in (ec or {}).get(k, []))}" if ec
                else "Exit check: none (a release fixes or maintenance milestone)"]
    if ag == "copy-reviewer":
        txt, err = _sub(store, cmd_strings, argparse.Namespace(since=plan["base"], json=False, worktree=False))
        if not err and txt.strip():
            out += ["", "New user-facing strings (dev_state.py strings):", txt.rstrip()]
    out += ["", f"Files to review ({len(row['files_review'])}):"] + [f"  - {f}" for f in row["files_review"]]
    out += [f"Reused (verified unchanged): {row['reused']}"]
    if n > 1:
        prev = store.dev / "qa" / m / f"findings-round-{n - 1}.json"
        try:
            items = score_mod.load_previous(prev) if prev.exists() else []
        except (OSError, ValueError, json.JSONDecodeError):
            items = []
        mine = [f for f in items if score_mod.finding_dimension(f) == row["dimension"]]
        if mine:
            out += ["", "Previous findings of your dimension (delta mode: report each as closed or open in `previous`; verify "
                    "them, do not take them as verdicts):"]
            for f in mine:
                where = f"{f.get('file') or '-'}" + (f":{f['line']}" if f.get("line") not in (None, "") else "")
                out += [f"  - {f.get('id')} ({f.get('severity')}) {f.get('title')} · {where}"
                        + (f" · verify_by: {f['verify_by']}" if f.get("verify_by") else "")]
        try:
            last = json.loads((store.dev / "qa" / m / "raw" / f"{ag}.json").read_text(encoding="utf-8"))
            not_run = ((last.get("stats") or {}).get("not_run") or []) if isinstance(last, dict) else []
        except (OSError, json.JSONDecodeError):
            not_run = []
        if not_run:
            out += [f"Not run last round: {'; '.join(str(x) for x in not_run)}"]
    known = facts_for(store, row["files_review"], [])
    if known:
        out += ["", "Verified facts of these files (.dev/facts.md; trust them unless a file changed):"]
        out += [f"  - {k} {f['text']} (evidence: {f['evidence']} @{f.get('sha') or '-'})" for k, f in known]
    lessons = lesson_lines(store, ag)
    if lessons:
        out += ["", f"Lessons for this role in this project (.dev/lessons/{ag}.md):"] + [f"  - {x}" for x in lessons]
    cl = qaprep.checklist_paths(ag)
    if cl:
        out += ["", "Checklist: " + ", ".join(cl)]
    out += [f"Output contract: {kit}/shared/prompts/auditor-output-contract.md"]
    print("\n".join(out))


def cmd_qa_baseline(store: Store, a: argparse.Namespace) -> None:
    """The shared baseline of a QA round (qa §2) with no model work: the suite result (a reusable recorded run; none
    -> exit 3 with the job to run), lint and type-check (reused through the ledger on this commit or run once), each
    `cmd:` and `e2e:` of the milestone's exit_check, and the data smoke of architecture.md §8 (a failure is written
    as an ops finding). Writes .dev/qa/<M>/baseline.json. Exit 0 written, 3 the suite must run first."""
    store.load()
    m = a.milestone
    # the release audit has its baseline too (release §4: audit-brief release points the auditors to it, 3.33.0)
    ms = {} if m == "release" else store.milestones().get(m)
    if ms is None:
        fail(f"unknown milestone {m} (or `release` for the release audit)")
    if m != "release":
        why_not = integrate_for_qa(store, m)
        if why_not:
            fail(why_not)
    sha = _git(store, "rev-parse", "HEAD")
    if not sha:
        fail("qa-baseline needs a git repository with at least one commit")
    qa = store.dev / "qa" / m
    qa.mkdir(parents=True, exist_ok=True)
    suite_cmd = qaprep.arch_command(store.root, "test")
    txt, err = _sub(store, cmd_tests, argparse.Namespace(action="lookup", kind="all", sha=None, paths=None, json=True))
    if err:
        if suite_cmd:
            print(f"no reusable suite run on {sha[:7]}: run it as a job, record it, then run qa-baseline again:\n"
                  f"  dev_state.py job start {m}-suite --cmd \"{suite_cmd}\"\n  dev_state.py job wait {m}-suite\n"
                  f"  dev_state.py tests record --kind all --from-job {m}-suite")
            sys.exit(3)
        suite = {"status": "n/a", "reason": "no test command in architecture.md §8"}
    else:
        r = json.loads(txt)
        suite = {"status": "pass" if not r.get("failed") else "fail", "passed": r.get("passed"), "failed": r.get("failed"),
                 "command": r.get("command"), "sha": r.get("sha"), "coverage": r.get("coverage"), "reused": True}
    base = {"milestone": m, "sha": sha, "at": now(), "suite": suite}
    recs = led.load(store.dev)
    ec = ms.get("exit_check") or {}
    e2e = qaprep.arch_command(store.root, "e2e")
    smoke = qaprep.arch_command(store.root, "smoke")
    covered = {kind: check_covered(store, recs, kind, cmd, sha) for kind, cmd in arch_check_commands(store)}
    checks = [(kind, cmd) for kind, cmd in arch_check_commands(store) if not covered.get(kind)]
    total = len(checks) + len(ec.get("cmd") or []) + (len(ec.get("e2e") or []) if e2e else 0) + (1 if smoke else 0)
    logs = qa / "baseline"
    for old in logs.glob("*.log") if logs.is_dir() else []:
        old.unlink(missing_ok=True)
    counter = {"n": 0}

    def run_one(label: str, cmd: str, timeout_s: float) -> dict:
        """One command of the baseline: its own log under .dev/qa/<M>/baseline/<n>.log, a progress line when it starts,
        while it runs and when it ends, so `job status` never reads a long exit check as stalled (3.41.0)."""
        counter["n"] += 1
        n = counter["n"]
        print(f"dev-kit progress: baseline step {n}/{total} {label} started (limit {_mins(timeout_s)})", flush=True)
        res = qaprep.run(cmd, store.root, timeout_s, log=logs / f"{n}.log",
                         beat=lambda el: print(f"dev-kit progress: baseline step {n}/{total} {label} running {_mins(el)}", flush=True),
                         env={**os.environ, "DEV_KIT_SMOKE_PHASE": smoke_phase} if label == "data smoke" else None)
        res["log"] = str((logs / f"{n}.log").relative_to(store.root))
        print(f"dev-kit progress: baseline step {n}/{total} {label} ended: {res['status']}"
              + (f" (exit {res['exit']})" if res.get("exit") is not None else "") + f" in {_mins(res.get('duration_s') or 0)}", flush=True)
        return res

    smoke_phase = "post_deploy" if milestone_deployed(store, m) else "pre_deploy"
    for kind, cmd in arch_check_commands(store):
        key = f"{kind}:{sha}"
        if covered.get(kind):
            # a green run on this commit, or on an earlier one with only docs or .dev/ changed since (3.41.0)
            base[kind] = {"status": "pass", "command": cmd, "reused": True,
                          **({"reused_from": covered[kind]} if covered[kind] != sha else {})}
            continue
        res = run_one(kind, cmd, check_timeout_s(store, a, ec, None))
        base[kind] = res
        if res["status"] in ("pass", "fail"):
            led.put(store.dev, key, led.fingerprint(store.root, [], [], []), "ok" if res["status"] == "pass" else "findings", None, cmd[:120],
                    toolchain=toolchain_fp(store, cmd))
    for kind in ("lint", "typecheck"):
        base.setdefault(kind, {"status": "n/a", "reason": f"no {kind} command in architecture.md §8"})
    runs = {"cmd": [], "e2e": []}
    full = bool(getattr(a, "full", False)) or m == "release"

    def exit_run(kind: str, i: int, label: str, cmd: str) -> dict:
        """An exit-check command, reused while the paths it declares (`[paths: …]`) are unchanged since its last green
        run: a QA round that fixed only UI files no longer reruns hours of integrations (3.41.0). --full and the
        release audit run everything."""
        paths = ((ec.get("opts") or {}).get(f"{kind}:{i}") or {}).get("paths") or []
        key = f"exit:{m}:{hashlib.sha256(cmd.encode()).hexdigest()[:12]}"
        fp = None
        if paths:
            listed = (_gitc(store.root, "ls-files", "-co", "--exclude-standard", "--", *paths, timeout=60).stdout or "").splitlines()
            fp = led.fingerprint(store.root, sorted(set(x for x in listed if x.strip())) or list(paths), [], [cmd])
            prev = recs.get(key)
            if not full and prev and prev.get("result") == "ok" and prev.get("fp") == fp:
                counter["n"] += 1
                print(f"dev-kit progress: baseline step {counter['n']}/{total} {label} reused: green at {str(prev.get('ref') or '')[:7]}, "
                      f"nothing under {', '.join(paths)} changed", flush=True)
                return {"status": "pass", "command": cmd[:300], "reused": True, "reused_from": prev.get("ref"), "paths": paths}
        res = run_one(label, cmd, check_timeout_s(store, a, ec, (kind, i)))
        if fp and res["status"] in ("pass", "fail"):
            led.put(store.dev, key, fp, "ok" if res["status"] == "pass" else "findings", sha, cmd[:120])
        return res

    for i, c in enumerate(ec.get("cmd") or []):
        runs["cmd"].append(exit_run("cmd", i, f"exit_check cmd {i + 1}", c))
    for i, t in enumerate(ec.get("e2e") or []):
        if e2e:
            # a §8 e2e command that already names the test is run as it is, never with the test twice (3.33.0)
            runs["e2e"].append({**exit_run("e2e", i, f"exit_check e2e {t}", e2e if t in e2e.split() else f"{e2e} {shlex.quote(t)}"),
                                "test": t})
        else:
            runs["e2e"].append({"test": t, "status": "not_run", "reason": "no e2e command in architecture.md §8"})
    if ec:
        base["exit_check"] = {**runs, "acs": ec.get("acs") or []}
    if smoke:
        res = run_one("data smoke", smoke, check_timeout_s(store, a, ec, None))
        res["phase"] = smoke_phase
        base["data_smoke"] = res
        p = qa / "raw" / "data-smoke.json"
        if res["status"] != "pass":
            p.parent.mkdir(parents=True, exist_ok=True)
            pre = smoke_phase == "pre_deploy"
            # before the milestone's own deploy its new tables and columns do not exist yet: the failure is a medium
            # note and the post-deploy smoke decides, instead of a new high finding every round that holds the
            # environment auditors (3.41.0). Its id stays F-900 (never an auditor's own F-001) so a challenge carries over.
            atomic_write(p, json.dumps({"auditor": "ops-reviewer", "verdict": "pass" if pre else "fail", "sha": sha, "findings": [
                {"id": "F-900", "severity": "medium" if pre else "high",
                 "title": "Data smoke fails before the milestone's deploy" if pre else "Data smoke fails",
                 "file": ".dev/architecture.md",
                 "evidence": f"`{smoke}` -> {res['status']} (exit {res['exit']}): {res['tail'][-400:]} (full log {res['log']})",
                 "recommendation": ("check it after the deploy (the post-deploy smoke decides); the smoke can skip objects that "
                                    "do not exist yet when DEV_KIT_SMOKE_PHASE=pre_deploy") if pre
                                   else "make the data smoke pass (new tables have rows, jobs report ok)",
                 "verify_by": smoke[:300]}]}, indent=2, ensure_ascii=False) + "\n")
            if not pre:
                base["environment_auditors"] = "skip: the data smoke fails"
        elif p.exists():
            p.unlink()
    ui = any(r["agent"] in qaprep.UI_AUDITORS for r in (latest_qa_plan(store, m, None).get("auditors") or [])) \
        if list(qa.glob("plan-round-*.json")) else False
    if ui:
        base["harness"] = {"shots": f".dev/qa/{m}/shots/", "axe": f".dev/qa/{m}/shots/axe.json",
                           "note": "run qa:shots and qa:a11y into these paths (qa §2); hard-floor run reads axe.json"}
    atomic_write(qa / "baseline.json", json.dumps(base, indent=2, ensure_ascii=False) + "\n")
    # telemetry takes short tokens only: "n/a" would drop the whole event (it did until 3.36.0), so it is logged as "na"
    tok = lambda st: "na" if st == "n/a" else st  # noqa: E731
    store.event("qa_baseline", scope=m, suite=tok(suite["status"]), lint=tok(base["lint"]["status"]),
                typecheck=tok(base["typecheck"]["status"]))
    print(f"{m} baseline on {sha[:7]}: suite {suite['status']} · lint {base['lint']['status']} · typecheck {base['typecheck']['status']}"
          + (f" · exit_check cmd {sum(r['status'] == 'pass' for r in runs['cmd'])}/{len(runs['cmd'])}"
             f", e2e {sum(r['status'] == 'pass' for r in runs['e2e'])}/{len(runs['e2e'])}" if ec else "")
          + (f" · data smoke {base['data_smoke']['status']}" if smoke else "")
          + f"\nwrote .dev/qa/{m}/baseline.json")


DURATION_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(s|sec|m|min|h|hr|hours?)?\s*$", re.I)


def duration_s(v: object) -> float | None:
    """`90` (minutes), `90m`, `4h`, `3600s` -> seconds; None when unreadable."""
    m = DURATION_RE.match(str(v if v is not None else ""))
    if not m:
        return None
    unit = (m.group(2) or "m").lower()
    return float(m.group(1)) * (1 if unit.startswith("s") else 3600 if unit.startswith("h") else 60)


def check_timeout_s(store: Store, a: argparse.Namespace, ec: dict, which: tuple | None) -> float:
    """The time limit of one baseline command: its own `[timeout: 4h]` in the exit_check, else the milestone's
    `timeout:` part, else --timeout, else autonomy.quality.watchdog.check_timeout_min (default 10) (3.41.0)."""
    if which:
        own = ((ec.get("opts") or {}).get(f"{which[0]}:{which[1]}") or {}).get("timeout")
        if duration_s(own):
            return duration_s(own)
        if duration_s(ec.get("timeout")):
            return duration_s(ec.get("timeout"))
    if getattr(a, "timeout", None):
        return float(a.timeout)
    return float((quality_cfg(store).get("watchdog") or {}).get("check_timeout_min", 10)) * 60


def milestone_deployed(store: Store, m: str) -> bool:
    """Whether a deploy of milestone `m` succeeded in any environment (its tables and columns exist there)."""
    return any(r.get("milestone") == m and r.get("status") == "ok"
               for d in (store.state.get("deploys") or {}).values() if isinstance(d, dict) for r in d.get("history") or [])


def _floor_from_run(res: dict, what: str) -> dict:
    if res.get("status") == "pass":
        return {"status": "pass", "tool": res.get("command")}
    if res.get("status") == "n/a":
        return {"status": "n/a", "reason": res.get("reason") or f"no {what}"}
    if res.get("status") == "timeout":
        return {"status": "fail", "severity": "high", "detail": f"{what} timed out", "tool": res.get("command")}
    return {"status": "fail", "severity": "high", "detail": (res.get("tail") or "")[-200:] or f"{what} fails", "tool": res.get("command")}


def cmd_hard_floor_run(store: Store, a: argparse.Namespace) -> None:
    """`hard-floor run <M>`: the deterministic checks of the round (conventions.md §7) with no model work, from the
    baseline (suite, lint, type-check, axe) plus the dependency auditor dev_detect_stack.py finds for each ecosystem
    (reused the same day while the lockfiles are unchanged) and the secret scan of checklists/security-secrets.md.
    Writes .dev/qa/<M>/hard-floor.json and records it as `hard-floor <M> --from` does."""
    store.load()
    m = a.milestone
    if m not in store.milestones():
        fail(f"unknown milestone {m}")
    qa = store.dev / "qa" / m
    try:
        base = json.loads((qa / "baseline.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fail(f"no baseline for {m}: run `dev_state.py qa-baseline {m}` first")
    sha = _git(store, "rev-parse", "HEAD") or ""
    if base.get("sha") != sha:
        fail(f"the baseline of {m} is for {str(base.get('sha'))[:7]}, HEAD is {sha[:7]}: run `dev_state.py qa-baseline {m}` again")
    checks: dict = {}
    suite = base.get("suite") or {}
    checks["tests"] = ({"status": "pass", "tool": suite.get("command")} if suite.get("status") == "pass"
                       else {"status": "n/a", "reason": suite.get("reason") or "no test suite"} if suite.get("status") == "n/a"
                       else {"status": "fail", "severity": "critical", "detail": f"{suite.get('failed')} failing test(s)", "tool": suite.get("command")})
    checks["lint"] = _floor_from_run(base.get("lint") or {"status": "n/a"}, "lint")
    checks["typecheck"] = _floor_from_run(base.get("typecheck") or {"status": "n/a"}, "type-check")
    import dev_detect_stack as stack  # noqa: E402 - only this command needs it
    audit = stack.detect_tools(store.root).get("audit") or {}
    deps: list[dict] = []
    for eco, tool, suggest in qaprep.ecosystems(audit):
        if not tool:
            deps.append({"status": "n/a", "reason": f"{eco}: no dependency auditor installed" + (f" (install {suggest})" if suggest else "")})
            continue
        locks = qaprep.lockfiles(store.root, eco)
        key = f"deps:{locks[0] if locks else eco}"
        fp = led.fingerprint(store.root, locks, [], [f"tool:{tool}", f"day:{today()}"])
        rec = led.load(store.dev).get(key)
        if not a.no_cache and led.reusable(rec, fp) and rec.get("result") == "ok":
            deps.append({"status": "pass", "detail": f"{tool}: reused (lockfile unchanged today)", "tool": tool})
            continue
        try:
            r = subprocess.run(["sh", "-c", qaprep.AUDIT_COMMAND.get(tool, tool)], cwd=str(store.root), capture_output=True,
                               text=True, timeout=a.timeout)
            res = qaprep.parse_audit(tool, {"status": "pass" if r.returncode == 0 else "fail"}, r.stdout or "")
        except subprocess.TimeoutExpired:
            res = {"status": "n/a", "reason": f"{tool} passed {a.timeout}s (network?): run it by hand", "tool": tool}
        deps.append(res)
        if res["status"] in ("pass", "fail"):
            led.put(store.dev, key, fp, "ok" if res["status"] == "pass" else "findings", None, res.get("detail"))
    fails = [d for d in deps if d["status"] == "fail"]
    if fails:
        worst = min(fails, key=lambda d: qaprep.SEV_ORDER.index(d.get("severity") or "high"))
        checks["deps"] = {"status": "fail", "severity": worst.get("severity"), "detail": "; ".join(d["detail"] for d in fails),
                          "tool": ", ".join(str(d.get("tool")) for d in fails)}
    elif any(d["status"] == "pass" for d in deps):
        checks["deps"] = {"status": "pass", "detail": "; ".join(d.get("detail") or "" for d in deps if d.get("detail") or d.get("reason")),
                          "tool": ", ".join(str(d.get("tool")) for d in deps if d.get("tool"))}
    else:
        checks["deps"] = {"status": "n/a", "reason": "; ".join(d["reason"] for d in deps) if deps else "no dependency manifest"}
    bf = (store.state.get("brownfield") or {}).get("baseline_ref")
    scope = set(changed_since(store, bf)) if bf and _git(store, "rev-parse", "--verify", "-q", bf) else None
    sec = qaprep.secret_scan(store.root, tracked_files(store), scope)
    if sec["hits"]:
        checks["secrets"] = {"status": "fail", "severity": "critical", "tool": "dev-kit secret scan",
                             "detail": "; ".join(f"{h['kind']} in {h['file']}:{h['line']}" for h in sec["hits"][:5])}
    else:
        extra = [f"{len(sec['legacy'])} in untouched legacy code"] if sec["legacy"] else []
        extra += [f"history has {sec['history']} commit(s) with a private key"] if sec["history"] else []
        checks["secrets"] = {"status": "pass", "tool": "dev-kit secret scan", "detail": "; ".join(extra) or None}
    # the harness template wrote `a11y.json` while this read only `shots/axe.json`, so the check said n/a and real
    # violations passed (3.40.0): the first that exists is read
    axe_p = next((p for p in (qa / "shots" / "axe.json", qa / "a11y.json", qa / "shots" / "a11y.json") if p.exists()),
                 qa / "shots" / "axe.json")
    if base.get("harness") and axe_p.exists():
        try:
            ax = json.loads(axe_p.read_text(encoding="utf-8"))
            runs = ax if isinstance(ax, list) else [ax]
            # axe's own result ({"violations": [...]}) per page, or the harness's flat list of violations
            viols = [v for r in runs if isinstance(r, dict) for v in (r.get("violations") if "violations" in r else [r]) or []]
            bad = [v for v in viols if isinstance(v, dict) and v.get("impact") in ("serious", "critical")]
            checks["a11y"] = ({"status": "fail", "severity": "critical" if any(v.get("impact") == "critical" for v in bad) else "high",
                               "detail": ", ".join(sorted({str(v.get("id") or v.get("rule")) for v in bad}))[:300], "tool": "axe"} if bad
                              else {"status": "pass", "tool": "axe"})
        except (OSError, json.JSONDecodeError):
            checks["a11y"] = {"status": "n/a", "reason": "axe.json is not valid JSON"}
    else:
        checks["a11y"] = {"status": "n/a", "reason": "no UI in this milestone" if not base.get("harness") else "the harness wrote no axe.json"}
    checks = {k: {x: y for x, y in v.items() if y not in (None, "")} for k, v in checks.items()}
    hf = qa / "hard-floor.json"
    atomic_write(hf, json.dumps(checks, indent=2, ensure_ascii=False) + "\n")
    if sec["hints"] or sec["env_committed"] or sec["legacy"]:
        print("for security-auditor: " + "; ".join(x for x in (
            f"{sec['hints']} literal(s) assigned to secret-looking names" if sec["hints"] else "",
            f".env committed: {', '.join(sec['env_committed'])}" if sec["env_committed"] else "",
            f"legacy secret hits: {', '.join(h['file'] for h in sec['legacy'][:5])}" if sec["legacy"] else "") if x))
    cmd_hard_floor(store, argparse.Namespace(milestone=m, from_file=str(hf)))


def _get_path(obj: object, parts: list[str], where: list[tuple[str, str]] | None = None) -> tuple[bool, object]:
    """Walk a dotted path; a dict key may itself hold dots (milestone M5.1), so the longest key that matches wins.
    `*` takes every entry of an object (those whose fields match `where`, when given) and returns key -> value."""
    if not parts:
        return True, obj
    if parts[0] == "*" and isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if where and not (isinstance(v, dict) and all(str(v.get(f)) == val for f, val in where)):
                continue
            ok, x = _get_path(v, parts[1:], where)
            if ok:
                out[k] = x
        return True, out
    if isinstance(obj, dict):
        for k in range(len(parts), 0, -1):
            key = ".".join(parts[:k])
            if key in obj:
                ok, v = _get_path(obj[key], parts[k:], where)
                if ok:
                    return ok, v
        return False, None
    if isinstance(obj, list) and parts[0].lstrip("-").isdigit():
        i = int(parts[0])
        return _get_path(obj[i], parts[1:], where) if -len(obj) <= i < len(obj) else (False, None)
    return False, None


ADHOC_HINT = {
    "kit-json": "a kit command's JSON piped into a script: use `dev_state.py get <path>` or the command's own flags",
    "heredoc": "a heredoc: write the file with Write, or the script into .dev/tmp/ and run it with a timeout",
    "python -c": "inline Python: a kit command if one exists (conventions.md §17), else a script file in .dev/tmp/",
    "node -e": "inline JavaScript: a kit command if one exists, else a script file in .dev/tmp/",
    "loop": "a shell loop: one command per call, or a kit command that takes the list",
}


def cmd_adhoc(store: Store, a: argparse.Namespace) -> None:
    """Which improvised scripts recur (the hook's .dev/run/adhoc.jsonl: kinds, length, known tools, agent; never the
    command), ranked, with what replaces each kind, so the next kit command is chosen from data (conventions.md §17)."""
    p = store.dev / "run" / "adhoc.jsonl"
    cut = (_clock() - timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ") if a.days else ""
    recs = []
    for ln in (p.read_text(encoding="utf-8", errors="replace").splitlines() if p.exists() else []):
        try:
            r = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if isinstance(r, dict) and str(r.get("ts") or "") >= cut:
            recs.append(r)
    kinds: dict[str, int] = {}
    shapes: dict[str, int] = {}
    agents: dict[str, int] = {}
    for r in recs:
        ks = list(r.get("kinds") or [])
        if any(str(t).startswith("dev_") for t in r.get("tools") or []) and ({"pipe to jq", "pipe to interpreter"} & set(ks)):
            ks.append("kit-json")
        for k in ks:
            kinds[k] = kinds.get(k, 0) + 1
        sh = " + ".join(sorted(set(ks))) + " · " + (", ".join(r.get("tools") or []) or "-")
        shapes[sh] = shapes.get(sh, 0) + 1
        ag = str(r.get("agent") or "main")
        agents[ag] = agents.get(ag, 0) + 1
    rank = lambda d: sorted(d.items(), key=lambda x: (-x[1], x[0]))  # noqa: E731
    res = {"scripts": len(recs), "days": a.days, "kinds": dict(rank(kinds)), "shapes": dict(rank(shapes)[:10]),
           "agents": dict(rank(agents)), "hints": {k: ADHOC_HINT[k] for k in kinds if k in ADHOC_HINT},
           "long_share": round(sum(1 for r in recs if "long" in (r.get("kinds") or [])) / len(recs), 2) if recs else 0}
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return
    if not recs:
        print("no improvised script recorded" + (f" in the last {a.days} day(s)" if a.days else "") + " (the plugin hooks record them)")
        return
    print(f"{len(recs)} improvised script(s)" + (f" in the last {a.days} day(s)" if a.days else "")
          + f" · {res['long_share']:.0%} over 300 characters")
    for k, v in res["kinds"].items():
        print(f"  {v:4}  {k}" + (f"  -> {ADHOC_HINT[k]}" if k in ADHOC_HINT else ""))
    print("most common shapes:")
    for k, v in res["shapes"].items():
        print(f"  {v:4}  {k}")
    print("by agent: " + ", ".join(f"{k} {v}" for k, v in res["agents"].items()))

def cmd_get(store: Store, a: argparse.Namespace) -> None:
    """One value of `status --json` by its dotted path (`milestones.M2.exit_check`, `autonomy.verify.batch_size`,
    `tasks.T-003.commit`, `next.task`, `tasks.*.commit --where milestone=M2`), so no step pipes the JSON into an
    improvised script. A string prints as it is, anything else as JSON (--json: always JSON). Exit 3 when the path
    does not exist."""
    where = []
    for w in a.where or []:
        f, sep, val = w.partition("=")
        if not sep or not f:
            fail(f"--where needs FIELD=VALUE, not {w!r}")
        where.append((f, val))
    txt, err = _sub(store, cmd_status, build_parser().parse_args(["status", "--json"]))
    if err:
        fail(err)
    data = json.loads(txt)
    for path in a.paths:
        ok, v = _get_path(data, [p for p in path.split(".") if p != ""], where)
        if not ok:
            print(f"no value at {path}", file=sys.stderr)
            sys.exit(3)
        print(v if isinstance(v, str) and not a.json else json.dumps(v, indent=2 if isinstance(v, (dict, list)) else None, ensure_ascii=False))


def ci_provider(store: Store) -> str:
    cfg = {**DEFAULT_AUTONOMY["ci"], **(store.state.get("autonomy", {}).get("ci") or {})}
    p = cfg["provider"]
    if p != "auto":
        return p
    wf = store.root / ".github" / "workflows"
    if wf.is_dir() and any(wf.glob("*.y*ml")):
        return "github"
    if (store.root / ".gitlab-ci.yml").exists():
        return "gitlab"
    return "none"


def ci_cfg(store: Store) -> dict:
    return {**DEFAULT_AUTONOMY["ci"], **(store.state.get("autonomy", {}).get("ci") or {})}


CI_STATUSES = ("success", "failure", "pending", "none")


def _gh_status(store: Store, sha: str) -> tuple[str | None, str | None]:
    """Aggregate GitHub Actions runs of one commit: failure if any failed, pending if any is not finished."""
    try:
        r = subprocess.run(["gh", "run", "list", "--commit", sha, "--json", "status,conclusion,url"], cwd=store.root,
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None, None
    if r.returncode != 0:
        return None, None
    try:
        runs = json.loads(r.stdout or "[]")
    except json.JSONDecodeError:
        return None, None
    if not runs:
        return "none", None
    if any(x.get("conclusion") in ("failure", "cancelled", "timed_out", "startup_failure") for x in runs):
        return "failure", next((x.get("url") for x in runs if x.get("conclusion") not in ("success", "skipped", "neutral")), None)
    if any(x.get("status") != "completed" for x in runs):
        return "pending", runs[0].get("url")
    return "success", runs[0].get("url")


def record_ci(store: Store, m: str, sha: str, status: str, url: str | None) -> dict:
    ms = store.milestones()[m]
    prev = ms.get("ci") or {}
    since = prev.get("since") if prev.get("sha") == sha and prev.get("status") == "pending" else None
    rec = {"provider": ci_provider(store), "sha": sha, "status": status, "at": now(), **({"url": url} if url else {})}
    if status == "pending":
        rec["since"] = since or now()
    ms["ci"] = rec
    return rec


def cmd_ci(store: Store, a: argparse.Namespace) -> None:
    """CI as the verdict of the gate's deterministic signals (§7). `check` asks the provider (gh for GitHub) about the
    round's commit and records the status; `record` stores a status read elsewhere; `status` prints what is recorded."""
    store.load()
    if a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone}")
    ms = store.milestones()[a.milestone]
    prov, cfg = ci_provider(store), ci_cfg(store)
    if a.action == "status":
        rec = ms.get("ci") or {}
        print(f"ci provider {prov} · required {str(cfg['required']).lower()} · " + (f"{a.milestone} {rec.get('status')} at {rec.get('sha', '?')[:12]}" if rec else "nothing recorded"))
        return
    sha = a.sha or _git(store, "rev-parse", "HEAD")
    if not sha:
        fail("no commit: pass --sha")
    if a.action == "record":
        if a.status not in CI_STATUSES:
            fail(f"--status must be one of {', '.join(CI_STATUSES)}")
        status, url = a.status, a.url
    else:
        if prov == "none":
            print("ci: none (no CI detected" + (", autonomy.ci.required is on: ask the user once and record an ADR)" if cfg["required"] else ")"))
            return
        if prov != "github":
            fail(f"ci check reads GitHub only; read the {prov} pipeline of {sha[:12]} and run `ci record {a.milestone} --sha {sha} --status <s>`")
        status, url = _gh_status(store, sha)
        if status is None:
            fail(f"gh could not read the runs of {sha[:12]}; read them another way and run `ci record {a.milestone} --sha {sha} --status <s>`")
    rec = record_ci(store, a.milestone, sha, status, url)
    store.save()
    store.log(f"ci {a.milestone} {status} at {sha[:12]}")
    store.event("ci", scope=a.milestone, status=status, provider=prov)
    print(f"{a.milestone} ci {status} at {sha[:12]}" + (f" · {url}" if url else ""))
    if status == "pending":
        waited = _secs_between(rec["since"], now()) or 0
        if waited >= int(cfg["timeout_min"]) * 60:
            print(f"ci_timeout: pending for {waited // 60} min (limit {cfg['timeout_min']}); pause point ci_timeout "
                  f"({pause_action(store.state, 'ci_timeout')})")
        else:
            print(f"ci pending: check again (timeout in {max(0, int(cfg['timeout_min']) * 60 - waited) // 60} min)")


def ci_problems(store: Store, ms: dict) -> list[tuple[str, bool]]:
    cfg = ci_cfg(store)
    prov = ci_provider(store)
    if not cfg["required"] or prov == "none":
        return []
    rec = ms.get("ci") or {}
    if rec.get("status") == "success":
        return []
    if not rec:
        return [(f"ci: no {prov} result recorded for the round's commit (run `ci check <M>`)", True)]
    return [(f"ci: {prov} is {rec['status']} at {str(rec.get('sha'))[:12]} (the CI verdict wins over local runs)", True)]


def exit_result(store: Store, m: str, scores: str | None) -> dict | None:
    path = Path(scores) if scores else store.dev / "qa" / m / "scores.json"
    if not path.is_absolute():
        path = store.root / path
    try:
        return (json.loads(path.read_text(encoding="utf-8")) or {}).get("exit")
    except (OSError, json.JSONDecodeError, AttributeError):
        return None


def gate_problems(store: Store, m: str, a: argparse.Namespace) -> list[tuple[str, bool]]:
    """What stops a gate from passing besides the score: the hard floor, CI and the exit check (§7)."""
    ms = store.milestones()[m]
    out: list[tuple[str, bool]] = []
    if hard_floor_on(store):
        if ms.get("hard_floor"):
            out += floor_problems(ms)
        elif store.state.get("exit_checks"):
            out.append((f"hard floor: no deterministic checks recorded for {m} (run `hard-floor {m} --from <json>`)", True))
    out += ci_problems(store, ms)
    if explicit_exit(ms):
        ex = exit_result(store, m, a.scores)
        if not ex:
            out.append((f"exit_check: no result in scores.json (spec-tracer runs {m}'s exit_check)", True))
        elif ex.get("result") != "pass":
            failed = [c.get("check") for c in ex.get("checks") or [] if c.get("result") != "pass"]
            out.append(("exit_check failed" + (f": {', '.join(map(str, failed))}" if failed else ""), True))
    return out


def debt_counts(store: Store) -> dict:
    seen, total, medium = set(), 0, 0
    for f in deferred_findings(store):
        key = (f.get("scope"), f.get("id"))
        if key in seen:
            continue
        seen.add(key)
        total += 1
        medium += f.get("severity") == "medium"
    cap = quality_cfg(store).get("deferred_cap") or {}
    over = (bool(cap.get("total")) and total > cap["total"]) or (bool(cap.get("medium")) and medium > cap["medium"])
    return {"total": total, "medium": medium, "cap_total": cap.get("total"), "cap_medium": cap.get("medium"), "over": over}


def debt_needs(store: Store) -> list[dict]:
    """The Needs-you item for deferred debt above the cap (§7), raised at a gate close until the user decides."""
    al = store.state.get("debt_alert")
    if not al or al.get("decided_at"):
        return []
    d = debt_counts(store)
    if not d["over"]:
        return []
    return [{"kind": "debt_over_cap", "total": d["total"], "medium": d["medium"], "cap_total": d["cap_total"],
             "cap_medium": d["cap_medium"], "since": al.get("at"), "milestone": al.get("milestone"),
             "text": f"Deferred debt above the cap: {d['total']} open (cap {d['cap_total']}), {d['medium']} medium (cap {d['cap_medium']})",
             "actions": ["promote", "accept", "cooldown"]}]


def check_debt(store: Store, m: str) -> dict | None:
    d = debt_counts(store)
    al = store.state.get("debt_alert")
    if d["over"] and (not al or al.get("decided_at")) and (not al or d["total"] > int(al.get("total_at_decision") or 0)):
        store.state["debt_alert"] = {"at": now(), "milestone": m, "total": d["total"], "medium": d["medium"]}
        return d
    return None


def cmd_debt(store: Store, a: argparse.Namespace) -> None:
    """Deferred debt (§7). status: the counts and the cap. decide promote|accept|cooldown: the user's decision on the
    Needs-you item (promote = the chosen findings become standard issues, through the issue skill; accept = an ADR
    lists them; cooldown = cool-down is turned on for the next milestone with these items)."""
    store.load()
    d = debt_counts(store)
    if a.action == "status":
        if a.json:
            print(json.dumps({**d, "needs": debt_needs(store)}, indent=2))
        else:
            print(f"deferred debt: {d['total']} open (cap {d['cap_total']}) · {d['medium']} medium (cap {d['cap_medium']})"
                  + (" · above the cap" if d["over"] else ""))
        return
    decision, ref = a.decision, None
    if decision not in ("promote", "accept", "cooldown"):
        fail("decide needs promote, accept or cooldown")
    al = store.state.setdefault("debt_alert", {"at": now(), "milestone": None, "total": d["total"], "medium": d["medium"]})
    al.update(decided_at=now(), decision=decision, total_at_decision=d["total"], **({"request": ref} if ref else {}))
    if decision == "cooldown":
        auto = store.state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
        auto["cooldown"] = {**DEFAULT_AUTONOMY["cooldown"], **(auto.get("cooldown") or {}), "enabled": True}
    store.save()
    store.log(f"debt decide {decision}" + (f" ({ref})" if ref else ""))
    store.event("debt", transition=decision, total=d["total"], medium=d["medium"])
    print({"promote": "debt: promote the chosen deferred findings with /dev-kit:issue --from <F-id> <M> (class standard)",
           "accept": "debt: accepted; record an ADR listing the open deferred findings (DS deferred lists them)",
           "cooldown": "debt: cool-down is on; after the next gate `cooldown <M>` takes these items into the next milestone"}[decision])


def fix_rounds_allowed(store: Store, m: str) -> int:
    """The agreed fix rounds of a milestone's gate: the project's setting plus the rounds the user added for it."""
    base = int((store.state.get("autonomy") or {}).get("max_fix_rounds_per_gate") or DEFAULT_AUTONOMY["max_fix_rounds_per_gate"])
    return base + int((store.milestones().get(m) or {}).get("extra_fix_rounds") or 0)


def cmd_qa_decide(store: Store, a: argparse.Namespace) -> None:
    """Needs you › QA rounds used up (§7): continue fixing with more rounds, accept the milestone as it is with an ADR,
    or replan."""
    store.load()
    m_id, decision, rounds, note = a.milestone, a.decision, a.rounds, a.note
    if m_id not in store.milestones():
        fail(f"unknown milestone {m_id}")
    if decision not in ("continue", "accept", "replan"):
        fail("qa-decide needs continue, accept or replan")
    m = store.milestones()[m_id]
    if m.get("gate") in ("passed", "skipped"):
        fail(f"{m_id} is already closed")
    held = [k for k, t in sorted(store.tasks().items()) if t["milestone"] == m_id and t["status"] == "blocked"
            and "rounds_exhausted" in str(t.get("blocked_reason") or "")]
    out = ""
    if decision == "continue":
        if not 1 <= rounds <= 5:
            fail("--rounds takes 1 to 5")
        m["extra_fix_rounds"] = int(m.get("extra_fix_rounds") or 0) + rounds
        for k in held:
            t = store.tasks()[k]
            t["status"], t["blocked_reason"] = "todo", None
        out = f"{m_id}: +{rounds} fix round(s) ({fix_rounds_allowed(store, m_id)} in all); next: /dev-kit:qa {m_id}"
    elif decision == "accept":
        if not note:
            fail("accepting with an ADR needs --note: why the milestone ships as it is")
        adr = append_adr(store, f"Accept {m_id} after the QA rounds were used up", [
            f"- context: {int(m.get('qa_runs') or 0) - 1} fix rounds used of {fix_rounds_allowed(store, m_id)}; open fixes: {', '.join(held) or 'none'}",
            f"- decision: {note}", "- consequence: the open fixes are dropped; the gate is forced with this ADR"], source="user")
        for k in held:
            t = store.tasks()[k]
            t.update(status="dropped", blocked_reason=None, dropped_reason=f"accepted with {adr}", dropped_at=now())
        m["accepted_adr"] = adr
        out = f"{m_id}: accepted with {adr}; next: DS gate {m_id} passed --force --note \"{adr}: accepted after the QA rounds\""
    else:
        m["replan_requested"] = now()
        out = f"{m_id}: replan; next: /dev-kit:plan {m_id} (the blocked fixes wait for the new plan)"
    store.save()
    store.log(f"qa-decide {m_id} {decision}")
    store.event("qa_decision", scope=m_id, decision=decision, rounds=rounds if decision == "continue" else None)
    print(out)


def cmd_task_decide(store: Store, a: argparse.Namespace) -> None:
    """Needs you › a blocked task (unblock with a note, skip to the next milestone, drop with a reason) or an open
    hotfix (run it now, drop it)."""
    store.load()
    tid, decision, note = a.task, a.decision, a.note
    t = store.task(tid)
    if t["status"] in FINISHED:
        fail(f"{tid} is {t['status']}")
    if decision == "unblock":
        if t["status"] != "blocked":
            fail(f"{tid} is {t['status']}, not blocked")
        t.update(status="todo", blocked_reason=None)
        t.pop("blocked_by", None)
        if note:
            t["unblock_note"] = note
        out = f"{tid} todo" + (f" (note: {note})" if note else "")
    elif decision == "skip":
        order = store.milestone_order()
        later = [x for x in order[order.index(t["milestone"]) + 1:] if store.milestones()[x].get("gate", "pending") == "pending"]
        if not later:
            fail(f"no open milestone after {t['milestone']}: replan with /dev-kit:plan")
        held = (t["status"], t.get("blocked_reason"))
        t["status"] = "todo"  # only a task not started moves; it stays blocked in the milestone it goes to
        apply_plan_ops(store, [{"op": "move_task", "task": tid, "milestone": later[0]}], dry_run=False, as_json=False, label="task-decide")
        t = store.task(tid)
        if held[0] == "blocked":
            t["status"], t["blocked_reason"] = held
            store.save()
        store.log(f"task-decide {tid} skip to {later[0]}")
        return
    elif decision == "drop":
        if not note:
            fail("dropping a task needs --note: the reason")
        t.update(status="dropped", blocked_reason=None, dropped_reason=note, dropped_at=now())
        t.pop("blocked_by", None)
        issue_sync(store, t)
        out = f"{tid} dropped: {note}"
    elif decision == "run":
        if t.get("lane") != "hotfix":
            fail(f"{tid} is not a hotfix: run is for the hotfix lane")
        if t["status"] == "blocked":
            t.update(status="todo", blocked_reason=None)
        out = f"{tid}: next: /dev-kit:implement {tid}"
    else:
        fail("task-decide needs unblock, skip, drop or run")
    store.save()
    store.log(f"task-decide {tid} {decision}" + (f": {note}" if note else ""))
    store.event("task", task=tid, transition={"unblock": "unblock", "drop": "drop"}.get(decision, decision), type=t.get("type"),
                milestone=t.get("milestone"))
    print(out)


def cmd_gate(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone}")
    if a.value not in GATES:
        fail(f"gate must be one of {', '.join(sorted(GATES))}")
    m = store.milestones()[a.milestone]
    if a.value == "passed":
        minimum = quality_cfg(store)["min_overall"]
        if a.score is None and not a.force:
            fail(f"gate {a.milestone} cannot pass without --score from dev_score.py (cut-off {minimum}); use --force only with a recorded decision")
        if a.score is not None and a.score < minimum and not a.force:
            fail(f"score {a.score} is below the cut-off {minimum}; fix findings and re-run qa (or --force with a recorded decision)")
        if a.force and (a.note or "").startswith("policy:"):
            check_policy_force(store, "gate", a.milestone, a.scores)
        probs = gate_problems(store, a.milestone, a)
        hard = [p for p, ok in probs if not ok]
        if hard:
            fail(f"gate {a.milestone} cannot pass, not even with --force: " + "; ".join(hard))
        if probs and not a.force:
            fail(f"gate {a.milestone} cannot pass: " + "; ".join(p for p, _ in probs) + " (whatever the score; --force only with a recorded decision)")
        m["passed_at"] = now()
    m["gate"] = a.value
    if a.score is not None:
        m["score"] = a.score
    if a.note:
        m["gate_note"] = a.note
    if a.force and a.value == "passed":
        m["forced"] = True
    if a.count_run:
        m["qa_runs"] = int(m.get("qa_runs", 0)) + 1
        if a.note and a.value != "passed":  # why the round failed, for its chip on the board ("2 blockers", "floor: deps")
            m.setdefault("round_reasons", {})[str(m["qa_runs"])] = a.note[:80]
    # past the agreed number of fix rounds the next round is the user's (or the policy's) decision, not automatic:
    # the open fix tasks of this milestone go to Blocked with the reason, so `next` stops picking them
    max_rounds = fix_rounds_allowed(store, a.milestone)
    exhausted = []
    if a.count_run and a.value == "pending" and m["qa_runs"] > max_rounds:
        for tid, t in store.tasks().items():
            if t.get("milestone") == a.milestone and t.get("type") == "fix" and t.get("status") in ("todo", "in_progress"):
                t["status"] = "blocked"
                t["blocked_reason"] = (f"QA round limit reached ({m['qa_runs'] - 1} fix rounds of {max_rounds}; rounds_exhausted): "
                                       f"keep fixing, accept with an ADR, or replan")
                exhausted.append(tid)
    flow = write_flow(store, a.milestone) if a.value == "passed" else None
    debt = check_debt(store, a.milestone) if a.value == "passed" or a.count_run else None
    store.save()
    for tid in exhausted:
        store.log(f"block {tid}: {store.tasks()[tid]['blocked_reason']}")
        store.event("task", task=tid, transition="block", type="fix", milestone=a.milestone)
    if flow:
        store.event("flow", scope=a.milestone, **{k: flow[k] for k in tel.SCHEMA["flow"] if k != "scope" and flow.get(k) is not None})
    store.event("gate", scope=a.milestone, value=a.value, score=a.score, qa_runs=m.get("qa_runs", 0),
                forced=bool(a.force and a.value == "passed"),
                force_source=("policy" if (a.note or "").startswith("policy:") else "user") if a.force and a.value == "passed" else None)
    store.log(f"gate {a.milestone} {a.value}" + (f" score={a.score}" if a.score is not None else "") + (f" ({a.note})" if a.note else ""))
    print(f"{a.milestone} gate: {a.value}" + (f" (score {a.score})" if a.score is not None else ""))
    if exhausted:
        print(f"{a.milestone}: {m['qa_runs'] - 1} fix rounds used of {max_rounds} (rounds_exhausted); blocked {', '.join(exhausted)}")
    if debt:
        store.event("debt", transition="over_cap", total=debt["total"], medium=debt["medium"])
        print(f"debt_over_cap: {debt['total']} deferred findings open (cap {debt['cap_total']}), {debt['medium']} medium "
              f"(cap {debt['cap_medium']}); Needs you: promote to issues, accept with an ADR, or use the next cool-down")
    if a.value == "passed" or a.count_run:
        queue_notice(store, f"dev-kit · {a.milestone} gate {a.value}" + (f" ({a.score})" if a.score is not None else "")
                     + f" · {next_command(store)}")
    if a.value == "passed":
        close_loop(store, a.milestone)
        try:
            swept = sweep_tmp(store)
        except OSError:
            swept = []
        if swept:
            print(f"scratch: deleted {len(swept)} old entr{'y' if len(swept) == 1 else 'ies'} of .dev/tmp/")
        print_tip(store, "gate_passed", a)


# ---------------------------------------------------------------- flow metrics (conventions.md §13)

def _secs_between(a: object, b: object) -> int | None:
    try:
        x = datetime.fromisoformat(str(a).replace("Z", "+00:00"))
        y = datetime.fromisoformat(str(b).replace("Z", "+00:00"))
    except ValueError:
        return None
    return max(0, round((y - x).total_seconds()))


def flow_metrics(store: Store, m: str, events: list[dict] | None = None) -> dict:
    """Cycle of one milestone over its whole history (every session): time, QA rounds, fixes, deferred findings,
    cost and scope added after the freeze. Written to .dev/qa/<M>/flow.json when the gate passes; read by feedback.
    The gate itself uses only the last round (the final state); this is for improving the kit."""
    if events is None:
        events, _ = tel.read_events(store.dev)
    ms = store.milestones().get(m) or {}
    ts = {k: v for k, v in store.tasks().items() if v.get("milestone") == m and v.get("status") != "dropped"}
    starts = sorted(str(v["started_at"]) for v in ts.values() if v.get("started_at"))
    end = ms.get("passed_at") or now()
    planned = [k for k, v in ts.items() if not (v.get("type") == "fix" and str(v.get("source") or "").startswith(("qa/", "hard_floor:")))]
    fixes = [k for k, v in ts.items() if v.get("type") == "fix" and str(v.get("source") or "").startswith(("qa/", "hard_floor:"))]
    scopes = {m, *ts}
    working = sum(float(e.get("duration_s") or 0) for e in events if e["event"] == "skill_end" and e.get("scope") in scopes)
    if not working:  # no skill windows logged: the agents' own time
        working = sum(float(e.get("duration_s") or 0) for e in events if e["event"] == "agent_end" and e.get("scope") in scopes)
    deferred = [f for f in deferred_findings(store) if f.get("scope") == m]
    out = {
        "milestone": m, "at": now(), "gate": ms.get("gate", "pending"), "score": ms.get("score"),
        "tasks": len(planned), "cycle_time_s": _secs_between(starts[0], end) if starts else None,
        "working_time_s": round(working), "qa_rounds": int(ms.get("qa_runs", 0)),
        "fix_tasks": len(fixes), "fixes_per_task": round(len(fixes) / len(planned), 2) if planned else 0.0,
        "deferred_open": len({str(f.get("id")) for f in deferred}),
        "scope_added_after_freeze": sum(1 for v in ts.values() if v.get("scope_after_freeze")),
        "human_wait_s": human_wait(events, scopes),  # questions, permissions, checkpoints raised during it (§19)
        "cost_usd": None, "tokens": None, "cost_per_task": None, "orchestration_usd": None, "agents_usd": None,
    }
    try:
        import dev_cost
        c = dev_cost.milestone_split(store.dev, m)
        if c["requests"]:
            out.update(cost_usd=c["usd"], tokens=c["tokens"], orchestration_usd=c["orchestration_usd"], agents_usd=c["agents_usd"],
                       cost_per_task=round(c["usd"] / len(planned), 4) if planned else None)
    except Exception:  # noqa: BLE001 - cost is best effort (no transcripts, no prices)
        pass
    return out


def cycle_grade(f: dict) -> tuple[int, list[str]]:
    """The kit's grade of a milestone's cycle (§13): 100 − 10 per QA round beyond the first − fixes per task × 20
    (max 20) − 2 per deferred finding left open (max 20) − 5 per item added after the freeze (max 15)."""
    reasons, score = [], 100
    rounds = int(f.get("qa_rounds") or 0)
    if rounds > 1:
        score -= 10 * (rounds - 1)
        reasons.append(f"{rounds} rounds (-{10 * (rounds - 1)})")
    pen = min(20, round(20 * float(f.get("fixes_per_task") or 0)))
    if pen:
        score -= pen
        reasons.append(f"{f.get('fix_tasks')} fixes (-{pen})")
    pen = min(20, 2 * int(f.get("deferred_open") or 0))
    if pen:
        score -= pen
        reasons.append(f"{f.get('deferred_open')} deferred (-{pen})")
    pen = min(15, 5 * int(f.get("scope_added_after_freeze") or 0))
    if pen:
        score -= pen
        reasons.append(f"{f.get('scope_added_after_freeze')} added after freeze (-{pen})")
    return max(0, score), reasons


def write_flow(store: Store, m: str) -> dict:
    f = flow_metrics(store, m)
    store.stage(store.dev / "qa" / m / "flow.json", json.dumps(f, indent=2) + "\n")
    return f


def close_loop(store: Store, m: str) -> None:
    """Slow feedback loop at a passed gate: the predicted × real report and dev_router.py learn (never fails the gate)."""
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            cmd_risk_report(store, argparse.Namespace(milestone=m, all=False, json=False))
        print(buf.getvalue().strip())
        if risk.model_policy(store.state)["router"].get("mode") != "off":
            r = router.learn(store, m)
            print(f"router learned {', '.join(r['milestones'])}: {r['records']} record(s)"
                  + "".join(f"; weight {c['signal']} {c['from']:+d} -> {c['to']:+d}" for c in r["weight_changes"]))
    except Exception as e:  # noqa: BLE001
        print(f"note: risk report or router learn skipped ({type(e).__name__}: {e})", file=sys.stderr)


def cmd_preview(store: Store, a: argparse.Namespace) -> None:
    """Record the local deploy of a milestone (URL or install path, commit, pid) or mark it stopped."""
    store.load()
    if a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone}")
    m = store.milestones()[a.milestone]
    if a.stopped:
        if "preview" not in m:
            fail(f"{a.milestone} has no recorded preview")
        m["preview"].pop("pid", None)
        m["preview"]["stopped_at"] = now()
        store.save()
        store.log(f"preview {a.milestone} stopped")
        store.event("preview", scope=a.milestone, status="stopped")
        print(f"{a.milestone} preview stopped")
        return
    if not a.url or not a.sha:
        fail("preview needs --url (URL, install path or command) and --sha")
    for other, info in store.milestones().items():  # only one preview runs at a time
        if other != a.milestone and info.get("preview", {}).get("pid") is not None:
            info["preview"].pop("pid", None)
            info["preview"]["stopped_at"] = now()
    m["preview"] = {"url": a.url, "sha": a.sha, "at": now(), **({"pid": a.pid} if a.pid is not None else {})}
    store.save()
    store.log(f"preview {a.milestone} {a.url} ({a.sha[:7]})")
    store.event("preview", scope=a.milestone, mode=store.state.get("autonomy", {}).get("local_deploy", {}).get("mode"), status="running" if a.pid else "ok")
    print(f"{a.milestone} preview: {a.url} ({a.sha[:7]})")


def _parse_set(pairs: list[str] | None) -> dict:
    out: dict = {}
    for kv in pairs or []:
        if "=" not in kv:
            fail(f"--set expects key=value, got {kv!r}")
        k, v = kv.split("=", 1)
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            out[k] = v
    return out


def cmd_event(store: Store, a: argparse.Namespace) -> None:
    """Append a structured event to .dev/telemetry.jsonl (allowlisted keys and values only)."""
    if not store.exists():  # logging never blocks work: before `init` there is no session to log into
        print("event skipped: no state yet (run init first; the session starts after it)", file=sys.stderr)
        return
    store.load()
    fields = _parse_set(a.set)
    if a.type == "skill_end":  # the words a run reaches for first mean its status (3.33.0)
        for alias in ("result", "outcome", "state"):
            if alias in fields and "status" not in fields:
                fields["status"] = fields.pop(alias)
    if a.json:
        try:
            extra = json.loads(a.json)
        except json.JSONDecodeError as e:
            fail(f"--json is not valid JSON: {e}")
        if not isinstance(extra, dict):
            fail("--json must be an object")
        fields.update(extra)
    if a.type in ("agent_spawn", "agent_end") and not fields.get("scope"):
        agent = str(fields.get("agent") or "").removeprefix("dev-kit:")
        doing = [t for t, v in store.tasks().items() if v.get("status") == "in_progress"]
        if agent == "implementer" and len(doing) == 1:
            fields["scope"] = doing[0]
            print(f"warning: {a.type} without scope: using {doing[0]}, the only task in progress "
                  "(always pass --set scope=T-xxx)", file=sys.stderr)
        else:
            print(f"warning: {a.type} without scope: the board cannot place this agent on a task or QA gate "
                  "(pass --set scope=T-xxx or Mn)", file=sys.stderr)
    if isinstance(fields.get("feedback"), str):
        fields["feedback"] = tel.feedback_from_text(fields["feedback"], str(fields.get("skill") or "other"))
    for kind in tel.FEEDBACK_LISTS:  # --worked/--failed/--improve area:note, as `feedback` takes them (3.32.0)
        for item in getattr(a, kind, None) or []:
            area, _, note = item.partition(":")
            fb = fields.setdefault("feedback", {})
            fb.setdefault(kind, []).append({"area": area.strip().lower() if note else "other", "note": (note or area).strip()})
    no_status = a.type == "skill_end" and not fields.get("status")
    if no_status:  # a run that ends says how (§13); none given counts as ok, and the gap is logged (3.32.0)
        fields["status"] = "ok"
    gap = False
    if a.type in ("skill_start", "skill_end"):
        # the duration is measured here, never taken from the skill (§13)
        fields.pop("duration_s", None)
        try:
            tel.validate(a.type, fields, set())
        except ValueError as e:
            fail(f"event rejected: {e}")
        dur = tel.skill_clock(store.dev, a.type, fields.get("skill"), fields.get("scope"))
        if a.type == "skill_end":
            fields["duration_s"] = dur
            gap = dur is None
    try:
        rec = tel.emit(store.dev, a.type, fields, rotate_session=(a.type == "session_start"))
        if gap:
            tel.emit(store.dev, "telemetry_gap", {"kind": "skill_end_without_start", "skill": fields.get("skill"),
                                                  "scope": fields.get("scope")})
        if no_status:
            tel.emit(store.dev, "telemetry_gap", {"kind": "skill_end_without_status", "skill": fields.get("skill"),
                                                  "scope": fields.get("scope")})
    except ValueError as e:
        fail(f"event rejected: {e}")
    print(f"event {rec['event']} recorded (session {rec['session']})"
          + (f" · {rec['duration_s']} s" if a.type == "skill_end" and rec.get("duration_s") is not None else "")
          + (" · no matching skill_start: duration not measured (telemetry_gap)" if gap else ""))


def cmd_feedback(store: Store, a: argparse.Namespace) -> None:
    """Record brief feedback about the dev-kit itself: what worked, what failed, what to improve."""
    store.load()
    fb: dict[str, list] = {}
    for kind in tel.FEEDBACK_LISTS:
        for item in getattr(a, kind) or []:
            if ":" not in item:
                fail(f"--{kind} expects area:note, got {item!r}")
            area, note = item.split(":", 1)
            fb.setdefault(kind, []).append({"area": area.strip(), "note": note.strip()})
    if a.json:
        try:
            fb = json.loads(a.json)
        except json.JSONDecodeError as e:
            fail(f"--json is not valid JSON: {e}")
    if not fb:
        fail("give at least one --worked/--failed/--improve area:note (or --json)")
    try:
        tel.emit(store.dev, "session_feedback", {"trigger": a.trigger, "feedback": fb})
    except ValueError as e:
        fail(f"feedback rejected: {e}")
    print("feedback recorded")


def stamped_path(folder: Path, prefix: str, ext: str, stamp: str | None = None) -> Path:
    """<folder>/<prefix>-<YYYYMMDD-HHMMSS>[-n].<ext>, never overwriting an existing file."""
    stamp = stamp or datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True, exist_ok=True)
    path, n = folder / f"{prefix}-{stamp}.{ext}", 2
    while path.exists():
        path, n = folder / f"{prefix}-{stamp}-{n}.{ext}", n + 1
    return path


def _stage_tokens(store: Store, mode: str, since: str | None) -> dict | None:
    try:
        import dev_cost
        return dev_cost.stage_tokens(store.dev, mode, since) or None
    except Exception:  # noqa: BLE001
        return None


def session_cycles(store: Store, period_events: list[dict]) -> list[dict]:
    """Every milestone the period touched, read over its whole history: the final state (last round's score, as the
    gate) and the cycle (rounds, fixes, deferred, time, cost), with the kit's cycle grade (§13)."""
    touched: list[str] = []
    for e in period_events:
        for k in ("scope", "milestone"):
            v = str(e.get(k) or "")
            v = v if v in store.milestones() else (store.tasks().get(v) or {}).get("milestone") or ""
            if v and v not in touched:
                touched.append(v)
    all_events, _ = tel.read_events(store.dev)
    out = []
    for m in sorted(touched, key=mkey):
        p = store.dev / "qa" / m / "flow.json"
        try:
            f = json.loads(p.read_text(encoding="utf-8")) if store.milestones()[m].get("gate") == "passed" else None
        except (OSError, json.JSONDecodeError):
            f = None
        if f is None and store.milestones()[m].get("gate") == "passed" and not (store.dev / "qa" / m / "flow.json").exists() \
                and (store.milestones()[m].get("passed_at") or "") < str((store.state.get("migrated") or {}).get("v2_at") or "0"):
            out.append({"milestone": m, "gate": "passed", "score": store.milestones()[m].get("score"), "no_data": True,
                        "cycle_grade": None, "cycle_reasons": ["closed before 3.0: no cycle data"]})
            continue
        f = f or flow_metrics(store, m, all_events)
        g, why = cycle_grade(f)
        out.append({**f, "cycle_grade": g, "cycle_reasons": why})
    return out


def cmd_telemetry(store: Store, a: argparse.Namespace) -> None:
    store.load()
    events, dropped = tel.read_events(store.dev)
    mode = "all" if a.all else ("since" if a.since else "session")
    events = tel.filter_period(events, mode, a.since)
    period = {"mode": mode, "since": a.since, "from": events[0]["ts"] if events else None, "to": events[-1]["ts"] if events else None}
    summary = tel.summarize(events, dropped, store.state.get("stack") or {})
    if a.action == "summary":
        print(tel.render_summary(summary))
        return
    if a.action == "report":
        rep = tel.stage_report(events, store.state, cycles=session_cycles(store, events), tokens=_stage_tokens(store, mode, a.since))
        if a.json:
            print(json.dumps({"period": period, "summary": summary, "report": rep}, indent=2, ensure_ascii=False))
        else:
            print(tel.render_report(rep))
        return
    if a.out:
        out = Path(a.out)
        if not out.is_absolute():
            out = store.root / out
    else:
        out = stamped_path(store.dev / "feedback", "telemetry-export", "json", a.stamp)
    bundle = {"format": "dev-kit-telemetry-export", "v": tel.VERSION, "period": period, "summary": summary,
              "report": tel.stage_report(events, store.state, cycles=session_cycles(store, events), tokens=_stage_tokens(store, mode, a.since)),
              "events": events if a.events else []}
    out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(tel.render_summary(summary))
    print(f"\nexport written to {out} ({len(events)} events{' included' if a.events else ' summarised'}); "
          "review it before sending it to the dev-kit author")


def _proc_in_project(pid: int, root: Path) -> bool:
    try:
        cwd = Path(os.readlink(f"/proc/{pid}/cwd")).resolve()
        if cwd == root or root in cwd.parents:
            return True
    except OSError:
        pass
    try:
        cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")
        return str(root) in cmd
    except OSError:
        return False


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def leftover_pids(store: Store) -> list[tuple[Path, int]]:
    run = store.dev / "run"
    out = []
    for pf in sorted(run.glob("*.pids")) if run.exists() else []:
        for tok in pf.read_text(encoding="utf-8").split():
            if tok.isdigit() and _alive(int(tok)):
                out.append((pf, int(tok)))
    return out


def board_line(store: Store) -> str | None:
    """The running /dev-kit:board server of this project (dev_board.py records it in .dev/run/board.json)."""
    try:
        rec = json.loads((store.dev / "run" / "board.json").read_text(encoding="utf-8"))
        pid = int(rec["pid"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not _alive(pid) or not _proc_in_project(pid, store.root.resolve()):
        return None
    shared = f" · shared on the network ({rec.get('host')})" if rec.get("exposed") else ""
    return f"Board: {rec.get('url')} (pid {pid}){shared} · stop with /dev-kit:board stop"


LOCK_NAME = re.compile(r"^[a-z0-9][a-z0-9_.-]{0,59}$")


def _lock_path(store: Store, name: str) -> Path:
    if not LOCK_NAME.match(name):
        fail("lock names are short lowercase tokens (e.g. remote-session, shared-db, emulator)")
    return store.dev / "run" / "locks" / f"{name}.json"


def _lock_read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _lock_expired(rec: dict | None) -> bool:
    """Free to take: no lock, a holder process that is gone (a lock with a PID never expires while it lives), or
    past its ttl (3.41.0: a killed holder's lock used to stay until a human removed it)."""
    if not rec:
        return True
    if rec.get("pid"):
        return not _same_proc(rec.get("pid"), rec.get("pid_start"))
    try:
        at = datetime.fromisoformat(str(rec.get("at")).replace("Z", "+00:00"))
    except ValueError:
        return True
    ttl = rec.get("ttl_min")
    return (datetime.now(timezone.utc) - at).total_seconds() >= float(30 if ttl is None else ttl) * 60


def cmd_lock(store: Store, a: argparse.Namespace) -> None:
    """Exclusive resources (architecture.md "Exclusive resources"): one holder at a time, with expiry, so parallel
    agents never share a remote session, a shared database or an emulator."""
    store.load()
    if a.action == "status":
        d = store.dev / "run" / "locks"
        recs = {p.stem: _lock_read(p) for p in sorted(d.glob("*.json"))} if d.exists() else {}
        if a.json:
            print(json.dumps({k: {**(v or {}), "expired": _lock_expired(v)} for k, v in recs.items()}, indent=2))
        else:
            print("\n".join(f"{k}: {v.get('holder')} since {v.get('at')}"
                            + ((" (its process is gone: the next acquire takes it over)" if v.get("pid") else " (expired)") if _lock_expired(v) else "")
                            for k, v in recs.items() if v) or "no locks held")
        return
    if not a.name:
        fail(f"lock {a.action} needs a resource name")
    path = _lock_path(store, a.name)
    if a.action == "release":
        rec = _lock_read(path)
        if rec and rec.get("holder") != a.holder and not a.force:
            fail(f"{a.name} is held by {rec.get('holder')}, not {a.holder}; use --force only for a dead holder")
        path.unlink(missing_ok=True)
        print(f"released {a.name}")
        return
    run = a.action == "run"
    if run and not (a.cmd or "").strip():
        fail('lock run needs --cmd "<command>"')
    pid = os.getpid() if run else int(a.pid) if a.pid else None
    if pid and not a.holder:
        a.holder = f"pid-{pid}"
    if not a.holder:
        fail("lock acquire needs --holder <agent-slot> (e.g. implementer-2) or --pid <the holder's process>")
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + max(0, a.wait or 0)
    while True:
        body = json.dumps({"holder": a.holder, "at": now(), "ttl_min": a.ttl, "note": (a.note or "")[:120],
                           **({"pid": pid, "pid_start": _proc_start(pid)} if pid else {})})
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(body)
            if run:
                break
            print(f"acquired {a.name} for {a.holder}" + (f" (while pid {pid} lives)" if pid else f" (expires in {a.ttl} min unless renewed)"))
            return
        except FileExistsError:
            rec = _lock_read(path)
            if rec and rec.get("holder") == a.holder or _lock_expired(rec):
                path.write_text(body, encoding="utf-8")  # renew own lock, or take over an expired or dead one
                if rec and rec.get("holder") != a.holder:
                    store.log(f"lock {a.name}: taken over from {rec.get('holder')} (expired or its process is gone)")
                if run:
                    break
                print(f"acquired {a.name} for {a.holder}" + ("" if rec and rec.get("holder") == a.holder else
                                                              " (previous holder gone)" if rec and rec.get("pid") else " (previous lock expired)"))
                return
            if time.monotonic() >= deadline:
                print(f"{a.name} is held by {rec.get('holder')} since {rec.get('at')}; retry later or pass --wait <seconds>")
                sys.exit(3)
            time.sleep(min(5.0, max(0.2, deadline - time.monotonic())))
    # run: hold the lock for one command and release it however the command ends, SIGTERM included, so its traps
    # run and nothing is left behind (3.41.0)
    proc = subprocess.Popen(["sh", "-c", a.cmd], cwd=str(store.root), start_new_session=True)

    def forward(signum, _frame):
        with contextlib.suppress(OSError):
            os.killpg(proc.pid, signum)
    old = {sig: signal.signal(sig, forward) for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
    try:
        code = proc.wait()
    finally:
        for sig, h in old.items():
            signal.signal(sig, h)
        if (_lock_read(path) or {}).get("pid") == pid:
            path.unlink(missing_ok=True)
    sys.exit(code if code >= 0 else 128 - code)


TMP_SWEEP_AGE_S = 3600  # a sweep without paths leaves what changed in the last hour (a parallel worker's scratch)


def _remove_scratch(p: Path) -> None:
    if p.is_symlink() or not p.is_dir():
        p.unlink(missing_ok=True)  # a symlink goes, never what it points to
    else:
        shutil.rmtree(p)


def sweep_tmp(store: Store, older_than_s: float = TMP_SWEEP_AGE_S) -> list[str]:
    """Delete the entries of .dev/tmp/ not changed for older_than_s (each checked like `tmp clean`); returns them."""
    import dev_perms
    base = store.dev / "tmp"
    if base.is_symlink() or not base.is_dir():
        return []
    cut, gone = time.time() - older_than_s, []
    for e in sorted(base.iterdir()):
        try:
            if e.lstat().st_mtime > cut or dev_perms.scratch_target(store.root, store.root, str(e)) is None:
                continue
            if dev_perms._tracked(store.root, [e]):
                continue
            _remove_scratch(e)
            gone.append(e.relative_to(store.root).as_posix())
        except OSError:
            continue
    return gone


def cmd_tmp(store: Store, a: argparse.Namespace) -> None:
    """`tmp clean [PATH ...]`: delete scratch inside .dev/tmp/ or .dev/preview/ with the checks of the permission
    hook (dev_perms.scratch_target: no `..`, glob, symlink on the way, nothing git tracks), so no agent needs a raw
    `rm` under .dev/. Without paths: every entry of .dev/tmp/ unchanged for --older-than-min (default 60)."""
    import dev_perms
    store.load()
    cwd = Path.cwd()
    if not cwd.resolve().is_relative_to(store.root.resolve()):
        cwd = store.root  # relative paths are the project's when run from elsewhere (with --root)
    if a.paths:
        targets = []
        for x in a.paths:
            t = dev_perms.scratch_target(store.root, cwd, x)
            if t is None:
                fail(f"tmp clean: {x} is not inside .dev/tmp/ or .dev/preview/ (or goes through a symlink, `..` or a glob); nothing deleted")
            targets.append(t)
        if dev_perms._tracked(store.root, targets):
            fail("tmp clean: git tracks some of these paths; nothing deleted (`git rm` them yourself if that is meant)")
        gone = []
        for t in targets:
            if t.exists() or t.is_symlink():
                _remove_scratch(t)
                gone.append(t.relative_to(store.root).as_posix() if t.is_relative_to(store.root) else str(t))
    else:
        gone = sweep_tmp(store, (a.older_than_min if a.older_than_min is not None else TMP_SWEEP_AGE_S / 60) * 60)
    if a.json:
        print(json.dumps({"deleted": gone}))
    else:
        print(f"deleted {len(gone)} scratch entr{'y' if len(gone) == 1 else 'ies'}" + (": " + ", ".join(gone[:8]) + (" ..." if len(gone) > 8 else "") if gone else ""))


def cmd_cleanup(store: Store, a: argparse.Namespace) -> None:
    """Kill the background processes agents recorded in .dev/run/*.pids, but only those inside this project."""
    store.load()
    for lp in sorted((store.dev / "run" / "locks").glob("*.json")) if (store.dev / "run" / "locks").exists() else []:
        if _lock_expired(_lock_read(lp)) and not getattr(a, "dry_run", False):
            lp.unlink(missing_ok=True)  # expired exclusive-resource locks
    root = store.root.resolve()
    run = store.dev / "run"
    files = sorted(run.glob("*.pids")) if run.exists() else []
    killed = skipped = 0
    for pf in files:
        for tok in pf.read_text(encoding="utf-8").split():
            if not tok.isdigit():
                continue
            pid = int(tok)
            if pid in (os.getpid(), os.getppid()) or not _alive(pid):
                continue
            if not _proc_in_project(pid, root):
                skipped += 1
                print(f"skip {pid} (not in this project)")
                continue
            if a.dry_run:
                print(f"would kill {pid} ({pf.name})")
                continue
            try:
                os.kill(pid, signal.SIGTERM)
                killed += 1
                print(f"killed {pid} ({pf.name})")
            except OSError as e:
                print(f"cannot kill {pid}: {e}")
        if not a.dry_run:
            pf.unlink(missing_ok=True)
    if not a.dry_run:
        store.event("cleanup", killed=killed, stale_files=len(files), skipped=skipped)
        store.log(f"cleanup killed={killed} files={len(files)} skipped={skipped}")
    print(f"cleanup: {killed} killed · {skipped} skipped · {len(files)} pid files")


DEPLOY_STATUS = ("ok", "failed", "rolled_back")


def _git(store: Store, *args: str) -> str | None:
    try:
        r = run_soft(["git", "-C", str(store.root), *args], timeout=10, env=git_env())
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


TEST_KINDS = ("unit", "integration", "e2e", "all")


def _tree_dirty(store: Store) -> bool | None:
    out = _git(store, "status", "--porcelain", "--", ".", ":(exclude).dev")
    return None if out is None else bool(out)


def test_runs_path(store: Store) -> Path:
    return store.dev / "run" / "test-runs.jsonl"


# what a green run of the suite, lint or type-check covers: the code, not the kit's records, docs or markdown
CODE_SCOPE = (".", ":(exclude).dev", ":(exclude)*.md", ":(exclude)docs")
_TOOLCHAIN: dict[str, str] = {}


def toolchain_fp(store: Store, command: str | None) -> str:
    """A short fingerprint of the tools a check runs with (3.41.0): `--version` of the command's own program and of
    python3 and node when installed. A green run recorded under another toolchain (an upgraded runtime on the same
    machine) is not reused, even on the same code."""
    first = ""
    try:
        words = shlex.split(command or "")
    except ValueError:
        words = (command or "").split()
    for w in words:
        if "=" in w and not w.startswith(("/", ".")):
            continue  # an environment assignment before the program
        first = Path(w).name
        break
    tools = sorted({t for t in (first, "python3", "node") if t and t not in ("sh", "bash", "env", "cd")})
    key = ",".join(tools)
    if key in _TOOLCHAIN:
        return _TOOLCHAIN[key]
    h = hashlib.sha256()
    for t in tools:
        exe = shutil.which(t)
        if not exe:
            continue
        try:
            r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10, cwd=str(store.root))
            ver = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[:1]
        except (OSError, subprocess.SubprocessError):
            ver = []
        h.update(f"{t}={ver[0] if ver else '?'}\n".encode())
    _TOOLCHAIN[key] = h.hexdigest()[:12]
    return _TOOLCHAIN[key]


def run_covers(store: Store, sha: str, head: str, scope: list[str] | tuple[str, ...] | None = None) -> bool:
    """Whether a run on `sha` stands for `head`: the same commit, or an ancestor with nothing changed in `scope`
    (the code by default: .dev/, docs/ and markdown left out) up to it."""
    if not sha or not head:
        return False
    if sha == head:
        return True
    if _git(store, "merge-base", "--is-ancestor", sha, head) is None:
        return False
    changed = _git(store, "diff", "--name-only", sha, head, "--", *(scope or CODE_SCOPE))
    return changed is not None and not changed.strip()


def check_covered(store: Store, recs: dict, kind: str, cmd: str, head: str) -> str | None:
    """The commit of a green lint or type-check run (`<kind>:<sha>` in the ledger) that covers `head` with the same
    command and toolchain, so a docs or .dev/ commit after the gate no longer runs them again (3.41.0). None: run it."""
    own = recs.get(f"{kind}:{head}") or {}
    if own.get("result") == "ok":
        return head
    tc = toolchain_fp(store, cmd)
    cands = sorted(((k, r) for k, r in recs.items() if k.startswith(f"{kind}:") and r.get("result") == "ok"),
                   key=lambda kr: str(kr[1].get("at") or ""), reverse=True)[:20]
    for k, r in cands:
        if r.get("note") and r["note"] != cmd[:120]:
            continue
        if r.get("toolchain") and r["toolchain"] != tc:
            continue
        if run_covers(store, k.split(":", 1)[1], head):
            return k.split(":", 1)[1]
    return None


def suite_counts(log: str) -> tuple[int, int] | None:
    """(passed, failed) from the end of a test runner's output: pytest, unittest, jest/vitest, go test, cargo."""
    m = list(re.finditer(r"(?m)^Ran (\d+) tests? in", log))
    if m:
        total = int(m[-1].group(1))
        tail = log[m[-1].end():]
        bad = sum(int(x) for x in re.findall(r"(?:failures|errors)=(\d+)", tail))
        return total - bad, bad
    pas = re.findall(r"(\d+) passed", log)
    if pas:
        tail = log[log.rfind(pas[-1] + " passed") - 200:]
        bad = sum(int(x) for x in re.findall(r"(\d+) (?:failed|errors?)\b", tail))
        return int(pas[-1]), bad
    m2 = re.findall(r"Tests:\s+(?:(\d+) failed, )?(\d+) passed", log)
    if m2:
        return int(m2[-1][1]), int(m2[-1][0] or 0)
    m3 = re.findall(r"test result: \w+\. (\d+) passed; (\d+) failed", log)
    if m3:
        return sum(int(x) for x, _ in m3), sum(int(y) for _, y in m3)
    return None


def cmd_tests(store: Store, a: argparse.Namespace) -> None:
    """Test results per commit (machine-local), so the same suite is not run again on the same code by the
    implementer, the test auditor and the gate (qa §2)."""
    store.load()
    if a.kind not in TEST_KINDS:
        fail(f"--kind must be one of {', '.join(TEST_KINDS)}")
    path = test_runs_path(store)
    if a.action == "record":
        sha = _git(store, "rev-parse", a.sha or "HEAD")
        if not sha:
            fail(f"unknown commit {a.sha or 'HEAD'}")
        if getattr(a, "from_job", None):  # the counts read from the job's log, not typed by hand (3.34.0)
            jr = _read_json(store.dev / "run" / "jobs" / f"{a.from_job}.json")
            if not jr:
                fail(f"no job {a.from_job}")
            if jr.get("state") in ("running", "starting"):
                fail(f"job {a.from_job} is still running: `job wait {a.from_job}` first")
            try:
                log = (store.root / str(jr.get("log") or "")).read_text(encoding="utf-8", errors="replace")[-20000:]
            except OSError:
                log = ""
            counts = suite_counts(log)
            if counts is None:
                fail(f"could not read the test counts in {jr.get('log')}: pass --passed and --failed")
            a.passed, a.failed = counts
            a.command = a.command or jr.get("command")
            if a.duration is None and jr.get("ended_ts") and jr.get("started_ts"):
                a.duration = round(float(jr["ended_ts"]) - float(jr["started_ts"]), 1)
        if a.passed is None or a.failed is None:
            fail("tests record needs --passed and --failed (or --from-job NAME)")
        flaky = _csv(getattr(a, "flaky", None))
        if flaky and a.failed:
            fail("--flaky records the tests that failed in the full run and passed when run again alone: the run is then "
                 "green (--failed 0)")
        rec = {"sha": sha, "kind": a.kind, "command": (a.command or "")[:200], "passed": a.passed, "failed": a.failed,
               "coverage": a.coverage, "duration_s": a.duration, "dirty": bool(_tree_dirty(store)) if not a.sha else False,
               "toolchain": toolchain_fp(store, a.command), "at": now(), **({"flaky": flaky[:50]} if flaky else {})}
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"tests {a.kind}: {a.passed} passed, {a.failed} failed at {sha[:7]}" + (" (dirty tree: not reusable)" if rec["dirty"] else ""))
        for name in flaky[:50]:
            # a test that fails under parallel load and passes alone is its own finding, never a red run (3.41.0)
            title = f"Flaky test: {name}"[:200]
            open_iss = next((k for k, v in issues(store).items() if v.get("title") == title and v.get("status") not in ("done", "wontfix", "duplicate")), None)
            if open_iss:
                print(f"flaky {name}: already {open_iss}")
                continue
            out, err = _sub(store, cmd_add_issue, argparse.Namespace(
                type="bug", title=title, cls="intangible", severity="medium", effort="S", affects=None, origin="verify",
                acceptance=[f"{name} passes 20 runs in a row under the full suite's parallel load"], force=False, force_class=None,
                note=f"failed in the full run at {sha[:7]} and passed when run again alone", files=None))
            print(f"flaky {name}: {out.strip().splitlines()[0] if out.strip() else err}")
            store.load()
        return
    # lookup
    head = _git(store, "rev-parse", a.sha or "HEAD")
    if not head:
        fail(f"unknown commit {a.sha or 'HEAD'}")
    if not a.sha and _tree_dirty(store):
        print("no reusable run: the working tree has uncommitted changes outside .dev/; run the suite")
        sys.exit(3)
    recs = []
    if path.exists():
        for ln in path.read_text(encoding="utf-8").splitlines():
            try:
                recs.append(json.loads(ln))
            except json.JSONDecodeError:
                continue
    scope = [x.strip() for x in (a.paths or "").split(",") if x.strip()] or list(CODE_SCOPE)
    for r in reversed(recs):
        # a run of the full suite ("all") covers any kind; a partial run covers only its own kind
        if r.get("failed") != 0 or r.get("dirty") or r.get("kind") not in (a.kind, "all"):
            continue
        # a run under another toolchain (python, node or the suite's own program upgraded) is not this code's run (3.41.0)
        if r.get("toolchain") and r["toolchain"] != toolchain_fp(store, r.get("command")):
            continue
        if not run_covers(store, str(r.get("sha") or ""), head, scope):
            continue
        hit = {**r, "reused": True, "same_commit": r.get("sha") == head}
        if a.json:
            print(json.dumps(hit))
        else:
            print(f"reuse: {r['kind']} run at {r['sha'][:7]} ({r['passed']} passed, 0 failed"
                  + (f", coverage {r['coverage']}%" if r.get("coverage") is not None else "") + ")"
                  + ("" if hit["same_commit"] else f"; nothing it covers changed up to {head[:7]}"))
        return
    print(f"no reusable {a.kind} run for {head[:7]}; run the suite and record it")
    sys.exit(3)


def _csv(v: str | None) -> list[str]:
    return [x.strip() for x in (v or "").split(",") if x.strip()]


def _files_arg(store: Store, a: argparse.Namespace) -> list[str]:
    files = _csv(getattr(a, "files", None))
    src = getattr(a, "files_from", None)
    if src:
        path = Path(src) if Path(src).is_absolute() else store.root / src
        try:
            files += [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        except OSError as e:
            fail(f"cannot read {src}: {e}")
    return list(dict.fromkeys(files))


def _finding_refs(store: Store, paths: list[str]) -> list[dict]:
    out = []
    for src in paths:
        path = Path(src) if Path(src).is_absolute() else store.root / src
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            fail(f"cannot read findings from {src}: {e}")
        items = data.get("findings", []) if isinstance(data, dict) else data
        for f in items if isinstance(items, list) else []:
            if not isinstance(f, dict) or f.get("legacy") or f.get("out_of_scope"):
                continue
            files = f.get("files") if isinstance(f.get("files"), list) else [f.get("file")]
            for x in files:
                if x:
                    out.append({"file": str(x).split(":")[0], "line": f.get("line")})
    return out


def _norm_rel(store: Store, rel: str) -> str:
    if (store.root / rel).exists() or not (store.dev / rel).exists():
        return rel
    return f".dev/{rel}"


def _norm_ctx(store: Store, c: str) -> str:
    """One spelling per context file, so two skills that name it differently (`skills/implement/../core/...` and
    `skills/qa/../core/...`, or relative and absolute) give the same ledger fingerprint."""
    p = Path(c) if Path(c).is_absolute() else store.root / c
    try:
        p = p.resolve()
    except OSError:
        return c
    try:
        return str(p.relative_to(store.root.resolve()))
    except ValueError:
        return str(p)


def _green_full_runs(store: Store) -> list[dict]:
    path = test_runs_path(store)
    recs = []
    if path.exists():
        for ln in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(ln)
            except json.JSONDecodeError:
                continue
            if r.get("kind") == "all" and r.get("failed") == 0 and not r.get("dirty") and r.get("sha"):
                recs.append(r)
    return recs


def verify_status(store: Store) -> dict:
    """The full-suite policy (autonomy.verify) against what is committed: the last green full run that HEAD contains
    and the done tasks committed after it, which no full run has covered yet."""
    cfg = {**DEFAULT_AUTONOMY["verify"], **(store.state.get("autonomy", {}).get("verify") or {})}
    head = _git(store, "rev-parse", "HEAD")
    base = None
    for r in reversed(_green_full_runs(store)):
        if head and (r["sha"] == head or _git(store, "merge-base", "--is-ancestor", r["sha"], head) is not None):
            base = r
            break
    scope = [".", ":(exclude).dev", ":(exclude)*.md", ":(exclude)docs"]
    covered = bool(base and head and (base["sha"] == head or _git(store, "diff", "--name-only", base["sha"], head, "--", *scope) == ""))
    ms = store.milestones()
    pending = []
    for tid, t in sorted(store.tasks().items(), key=lambda kv: int(kv[0][2:]) if kv[0][2:].isdigit() else 0):
        c = t.get("commit")
        if covered or t.get("status") != "done" or not c or not head:
            continue
        if _git(store, "merge-base", "--is-ancestor", c, head) is None:
            continue  # not on this branch (another pipeline branch, or rewritten)
        if base:
            if c == base["sha"] or _git(store, "merge-base", "--is-ancestor", c, base["sha"]) is not None:
                continue  # the green run already contains it
        elif (ms.get(t.get("milestone")) or {}).get("gate") in ("passed", "skipped"):
            continue  # no green run recorded: only the milestones still open count
        pending.append({"task": tid, "commit": c, "milestone": t.get("milestone")})
    open_ms = sorted({p["milestone"] for p in pending if p["milestone"]})
    milestone_done = [m for m in open_ms if not any(v.get("milestone") == m and v.get("status") not in ("done", "dropped")
                                                    for v in store.tasks().values())]
    return {"mode": cfg["full_suite"], "batch_size": cfg["batch_size"], "head": head,
            "base": base["sha"] if base else None, "covered": covered, "pending": pending, "milestone_done": milestone_done}


def verify_due(st: dict, boundary: bool) -> tuple[bool, str]:
    n = len(st["pending"])
    if not n:
        return False, "nothing to verify: a green full run covers HEAD" if st["covered"] else "nothing to verify: no task committed since the last green full run"
    if st["milestone_done"]:
        return True, f"the tasks of {', '.join(st['milestone_done'])} are done ({n} task(s) not covered by a full run)"
    if st["mode"] == "per_task":
        return True, f"per_task: {n} task(s) not covered by a full run"
    if st["mode"] == "per_batch":
        if n >= st["batch_size"]:
            return True, f"per_batch: {n} task(s) since the last green full run (batch_size {st['batch_size']})"
        if boundary:
            return True, f"per_batch: end of a batch or of the run, {n} task(s) not covered"
        return False, f"per_batch: {n} of {st['batch_size']} task(s); run the full suite at the end of the batch or the run"
    return False, f"per_milestone: {n} task(s) wait for the end of the milestone (qa runs the suite if the run stops first)"


def _bisect_run(wt: Path, cmd: str, timeout: int) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["sh", "-c", cmd], cwd=str(wt), capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", f"timed out after {timeout}s")
    except OSError as e:
        return subprocess.CompletedProcess(cmd, 1, "", str(e))


def verify_bisect(store: Store, test_cmd: str, setup: str | None, timeout: int) -> dict:
    """Find the first commit since the last green full run where `test_cmd` fails, in a scratch worktree (the main
    checkout and its HEAD are never touched). Walks the pending task commits oldest first (a batch is small)."""
    st = verify_status(store)
    if not st["base"]:
        fail("verify bisect: no green full-suite run on this branch to start from; fix forward on HEAD")
    commits = (_git(store, "rev-list", "--reverse", f"{st['base']}..{st['head']}") or "").split()
    if not commits:
        fail("verify bisect: HEAD is the last green full run; nothing to bisect")
    wt = store.dev / "run" / "worktrees" / "verify-bisect"
    if wt.exists():
        _gitc(store.root, "worktree", "remove", "--force", str(wt))
    wt.parent.mkdir(parents=True, exist_ok=True)
    r = _gitc(store.root, "worktree", "add", "--detach", str(wt), st["head"])
    if r.returncode != 0:
        fail(f"verify bisect: cannot create the scratch worktree: {(r.stderr or '').strip()[:200]}")
    by_commit = {t.get("commit"): tid for tid, t in store.tasks().items() if t.get("commit")}
    tried = []
    first_bad = None
    try:
        if setup:
            s = _bisect_run(wt, setup, timeout)
            if s.returncode != 0:
                fail(f"verify bisect: setup failed ({s.returncode}): {(s.stderr or s.stdout).strip()[-300:]}")
        # HEAD first: a test that passes there in a clean tree is flaky or depends on local state, not on a commit
        res = _bisect_run(wt, test_cmd, timeout)
        tried.append({"commit": st["head"], "ok": res.returncode == 0})
        if res.returncode == 0:
            return {"base": st["base"], "head": st["head"], "first_bad": None, "task": None, "tried": tried,
                    "verdict": "passes_on_head", "note": "the tests pass on HEAD in a clean worktree: flaky, or they depend on local state"}
        lo, hi = 0, len(commits) - 1  # commits[hi] (HEAD) fails; base passes
        while lo < hi:
            mid = (lo + hi) // 2
            _gitc(wt, "checkout", "--quiet", "--detach", commits[mid])
            res = _bisect_run(wt, test_cmd, timeout)
            tried.append({"commit": commits[mid], "ok": res.returncode == 0})
            if res.returncode == 0:
                lo = mid + 1
            else:
                hi = mid
        first_bad = commits[lo]
    finally:
        _gitc(store.root, "worktree", "remove", "--force", str(wt))
    subject = _git(store, "log", "-1", "--format=%s", first_bad) or ""
    task = by_commit.get(first_bad)
    if not task:
        m = re.search(rf"\b({dids.TASK})\b", subject)
        task = m.group(1) if m else None
    store.event("verify_bisect", commit=first_bad[:12], task=task or "-", steps=len(tried))
    return {"base": st["base"], "head": st["head"], "first_bad": first_bad, "task": task, "subject": subject,
            "tried": tried, "verdict": "found"}


def cmd_verify(store: Store, a: argparse.Namespace) -> None:
    """Full-suite cadence (autonomy.verify, conventions.md §18): status, whether the full suite is due now, and the
    bisect of a red full run to the task that broke it."""
    store.load()
    if a.action == "bisect":
        if not a.test:
            fail("verify bisect needs --test \"<command that runs the failing tests>\"")
        res = verify_bisect(store, a.test, a.setup, a.timeout)
        if a.json:
            print(json.dumps(res, indent=2))
        elif res["verdict"] == "found":
            print(f"first bad commit {res['first_bad'][:7]} ({res['task'] or 'no task'}): {res['subject']}"
                  f" · {len(res['tried'])} run(s) since {res['base'][:7]}")
        else:
            print(res["note"])
        return
    st = verify_status(store)
    due, why = verify_due(st, a.boundary)
    st = {**st, "due": due, "reason": why}
    if a.action == "status":
        if a.json:
            print(json.dumps(st, indent=2))
        else:
            print(f"full suite: {st['mode']} (batch {st['batch_size']}) · last green full run "
                  f"{(st['base'] or 'none')[:7]} · not covered: {', '.join(p['task'] for p in st['pending']) or 'none'}")
            print(("due: " if due else "not due: ") + why)
        return
    print(json.dumps(st) if a.json else ("due: " if due else "not due: ") + why)
    sys.exit(0 if due else 3)


# ------------------------------------------------------------------ long commands as kit jobs (conventions.md §17)
# A long command (the full suite, a build, a scan) runs under a supervisor: `job start` launches it detached, the
# supervisor writes its exit code into .dev/run/jobs/<name>.json when it ends (the sentinel), kills it at its time
# limit, and `job wait` reads that file with a bounded wait. Whether it is running is never guessed from a process
# listing: `ps | grep` and `pgrep -f` match their own command line and report "running" forever.
JOB_NAME = re.compile(r"^[a-z0-9][a-z0-9._-]{0,40}$")
JOB_ENDED = ("passed", "failed", "timed_out", "stopped")
JOB_WAIT_MAX_S = 540  # below the 10 min a Bash tool call may last
JOB_BEAT_S = 15  # the supervisor's own keep-alive in the job file while the command runs
JOB_BEAT_LOST_S = 180  # no keep-alive for this long while "running": the supervisor is gone (where /proc cannot tell)
JOB_PROGRESS_S = 5  # how often the supervisor reads the end of the log for progress


# ------------------------------------------------------------------ progress beats (conventions.md §17)
# Long work says where it is: a stage, a percent, a step i/n. A job prints `dev-kit progress: 40% build step 2/5` (or
# pytest's `[ 40%]`) and its supervisor reads it from the log; a script, an agent or a round child runs `dev_state.py
# progress report`. Every beat is also a keep-alive: what reports is not stalled, whatever its output does.
PROGRESS_MARK = re.compile(r"dev-kit progress:\s*(.*\S)", re.I)
PYTEST_PCT = re.compile(r"\[\s*(\d{1,3})%\]\s*$")
PROGRESS_STEP = re.compile(r"\b(?:step\s+)?(\d{1,6})\s*/\s*(\d{1,6})\b", re.I)
PROGRESS_PCT = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*%")
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
PROGRESS_FILE = re.compile(r"[^a-z0-9._-]+")


def parse_progress(text: str) -> dict:
    """`40% build step 2/5` -> {pct: 40, step: [2, 5], stage: "build"}; any part may be missing."""
    out: dict = {}
    rest = str(text or "")
    m = PROGRESS_PCT.search(rest)
    if m:
        out["pct"] = max(0, min(100, round(float(m.group(1)))))
        rest = rest[:m.start()] + rest[m.end():]
    m = PROGRESS_STEP.search(rest)
    if m and 0 < int(m.group(2)):
        out["step"] = [min(int(m.group(1)), int(m.group(2))), int(m.group(2))]
        rest = rest[:m.start()] + rest[m.end():]
    stage = " ".join(rest.replace("·", " ").split()).strip(" -:,;")
    if stage:
        out["stage"] = stage[:80]
    return out


def progress_from_log(tail: str) -> dict:
    """The progress a job's output shows: its latest `dev-kit progress:` line, a later pytest `[ NN%]` over its
    percent, and the last line printed (what it is doing, for a command that reports nothing)."""
    lines = [ln.strip() for ln in ANSI.sub("", tail).replace("\r", "\n").splitlines() if ln.strip()]
    out: dict = {}
    mark_i = pct_i = -1
    for i in range(len(lines) - 1, -1, -1):
        if mark_i < 0:
            m = PROGRESS_MARK.search(lines[i])
            if m:
                mark_i, out = i, {**parse_progress(m.group(1)), **({"pct": out["pct"]} if "pct" in out else {})}
        if pct_i < 0 and mark_i < 0:
            m = PYTEST_PCT.search(lines[i])
            if m:
                pct_i, out["pct"] = i, min(100, int(m.group(1)))
        if mark_i >= 0:
            break
    if lines and not PROGRESS_MARK.search(lines[-1]):
        out["last_line"] = lines[-1][:160]
    return out


def progress_text(p: dict | None) -> str:
    """`40% · step 2/5 · build` (empty when nothing was reported)."""
    p = p or {}
    bits = []
    if isinstance(p.get("pct"), (int, float)):
        bits.append(f"{round(p['pct'])}%")
    if isinstance(p.get("step"), list) and len(p["step"]) == 2:
        bits.append(f"step {p['step'][0]}/{p['step'][1]}")
    if p.get("stage"):
        bits.append(str(p["stage"]))
    return " · ".join(bits)


def progress_dir(store: Store) -> Path:
    return store.dev / "run" / "progress"


def progress_path(store: Store, kind: str, *parts: object) -> Path:
    name = ".".join([kind, *(PROGRESS_FILE.sub("-", str(x).lower()).strip("-") or "x" for x in parts if x)])
    return progress_dir(store) / f"{name[:120]}.json"


def progress_read(store: Store, kind: str, *parts: object) -> dict:
    return _read_json(progress_path(store, kind, *parts))


def jobs_dir(store: Store) -> Path:
    return store.dev / "run" / "jobs"


def job_cfg(store: Store) -> dict:
    """The job watchdog (autonomy.quality.watchdog): the time limit of a job and how long its log may stay silent
    before it shows in Needs you. DEV_KIT_JOB_TIMEOUT_S / DEV_KIT_JOB_STALL_S pin them in seconds (tests)."""
    wd = quality_cfg(store).get("watchdog") or {}
    out = {"timeout_s": int(wd.get("job_timeout_min", 90)) * 60.0, "stall_s": int(wd.get("job_stall_min", 30)) * 60.0}
    for k, env in (("timeout_s", "DEV_KIT_JOB_TIMEOUT_S"), ("stall_s", "DEV_KIT_JOB_STALL_S")):
        with contextlib.suppress(ValueError):
            if os.environ.get(env):
                out[k] = max(1.0, float(os.environ[env]))
    return out


def _iso_ts(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _proc_start(pid: object) -> str | None:
    """The kernel's start time of a process (Linux), so a reused PID is never taken for the job; None elsewhere."""
    try:
        stat = Path(f"/proc/{int(pid)}/stat").read_text(encoding="utf-8", errors="replace")
        return stat.rsplit(")", 1)[1].split()[19]
    except (OSError, ValueError, IndexError, TypeError):
        return None


def _same_proc(pid: object, start: object) -> bool:
    if not pid or not _pid_alive(pid):
        return False
    if _zombie(pid):
        return False
    cur = _proc_start(pid)
    return not (start and cur and cur != start)


def _zombie(pid: object) -> bool:
    try:
        stat = Path(f"/proc/{int(pid)}/stat").read_text(encoding="utf-8", errors="replace")
        return stat.rsplit(")", 1)[1].split()[0] in ("Z", "X")
    except (OSError, ValueError, IndexError, TypeError):
        return False


def job_view(store: Store, rec: dict, ref: float | None = None) -> dict:
    """A job record as it is now: `running` only while its supervisor is alive and has not written an end; `lost`
    when the supervisor is gone without one (killed, the machine restarted). Adds elapsed, log silence, stalled."""
    ref = ref or time.time()
    v = dict(rec)
    if v.get("state") == "starting" and ref - float(v.get("started_ts") or ref) > 30:
        v["state"] = "lost"  # the supervisor never came up
    # the supervisor's keep-alive: where /proc cannot tell a reused PID (macOS), a job file not refreshed for
    # JOB_BEAT_LOST_S while "running" means its supervisor is gone
    # JOB_BEAT_LOST_S while "running" means its supervisor is gone, unless both the supervisor and the command still
    # answer kill -0: a laptop that slept for an hour skipped beats without losing the job (3.41.0)
    beat_gone = (v.get("state") == "running" and v.get("beat_ts") is not None and _proc_start(v.get("supervisor")) is None
                 and ref - float(v.get("beat_ts") or 0) > JOB_BEAT_LOST_S
                 and not (_pid_alive(v.get("supervisor")) and _pid_alive(v.get("pid"))))
    if v.get("state") == "running" and (beat_gone or not _same_proc(v.get("supervisor"), v.get("supervisor_start"))):
        again = _read_json(jobs_dir(store) / f"{v.get('name')}.json")  # it may have ended between the two reads
        v = dict(again) if again.get("state") in JOB_ENDED else {**v, "state": "lost"}
    ack = jobs_dir(store) / f"{v.get('name')}.ack"
    with contextlib.suppress(OSError, ValueError):
        v["acked"] = float(ack.read_text(encoding="utf-8").strip()) == float(v.get("started_ts") or 0)
    started = float(v.get("started_ts") or ref)
    end = float(v.get("ended_ts") or ref)
    v["elapsed_s"] = round(max(0.0, end - started))
    log = store.root / str(v.get("log") or "")
    try:
        last_out = log.stat().st_mtime if v.get("log") else started
    except OSError:
        last_out = started
    # what the job reported itself (`progress report` from inside it) is newer than what its log showed: it wins
    rep = progress_read(store, "job", v.get("name"))
    prog = dict(v.get("progress") or {})
    if rep and float(rep.get("ts") or 0) >= started and float(rep.get("ts") or 0) >= float(prog.get("ts") or 0):
        prog = {**prog, **{k: rep[k] for k in ("stage", "pct", "step", "note", "ts", "at") if k in rep}}
    if rep and float(rep.get("ts") or 0) >= started:
        last_out = max(last_out, float(rep.get("ts") or 0))
    v["progress"] = prog
    v["silent_s"] = round(max(0.0, ref - max(started, last_out))) if v.get("state") == "running" else 0
    v["stalled"] = v.get("state") == "running" and v["silent_s"] > float(v.get("stall_s") or 1800)
    return v


def jobs_all(store: Store) -> list[dict]:
    d = jobs_dir(store)
    out = []
    for p in sorted(d.glob("*.json")) if d.is_dir() else []:
        rec = _read_json(p)
        if rec.get("name"):
            out.append(job_view(store, rec))
    return out


def job_needs(store: Store) -> list[dict]:
    """Needs you: a job that hit its time limit, lost its supervisor, or whose output has been silent past
    job_stall_min while it runs. `job ack NAME` (or starting it again) takes it off."""
    try:
        rows = jobs_all(store)
    except Exception:  # noqa: BLE001 - a status read never fails on a job file
        return []
    out = []
    for j in rows:
        if j.get("acked"):
            continue
        why = "timed_out" if j["state"] == "timed_out" else "lost" if j["state"] == "lost" else "stalled" if j["stalled"] else None
        if why:
            out.append({"kind": "long_job", "job": j["name"], "why": why, "elapsed_s": j["elapsed_s"], "silent_s": j["silent_s"],
                        "timeout_s": j.get("timeout_s"), "since": j.get("started_at"), "log": j.get("log"),
                        "command": str(j.get("command") or "")[:120], "progress": progress_text(j.get("progress"))})
    return out


def _job_write(store: Store, rec: dict) -> None:
    atomic_write(jobs_dir(store) / f"{rec['name']}.json", json.dumps(rec, indent=2) + "\n")


def job_log_progress(log: Path, prev: dict | None) -> dict:
    """The progress the end of a job's log shows (the last 32 KB), stamped when it changed."""
    with log.open("rb") as fh:
        fh.seek(0, os.SEEK_END)
        fh.seek(max(0, fh.tell() - 32768))
        tail = fh.read().decode("utf-8", errors="replace")
    prog = progress_from_log(tail)
    prev = dict(prev or {})
    core = lambda d: {k: d.get(k) for k in ("stage", "pct", "step")}  # noqa: E731
    if core(prog) == core(prev):  # only a new last line: the progress itself (and its time) stays
        return {**prog, **{k: prev[k] for k in ("ts", "at") if k in prev}}
    t = time.time()
    return {**prog, "ts": t, "at": _iso_ts(t)}


def job_supervise(store: Store, name: str) -> int:
    """The supervisor (run detached by `job start`): runs the command in its own process group, writes the end
    (exit code, state) into the job file, and stops the whole group at the time limit."""
    path = jobs_dir(store) / f"{name}.json"
    rec = _read_json(path)
    if not rec or rec.get("state") != "starting":
        return 1
    log = store.root / rec["log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("ab") as out:
        try:
            proc = subprocess.Popen(["sh", "-c", rec["command"]], cwd=rec.get("cwd") or str(store.root), stdout=out,
                                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True,
                                    env={**os.environ, "DEV_KIT_JOB": name, "DEV_KIT_PROJECT_ROOT": str(store.root)})
        except OSError as e:
            out.write(f"\n[dev-kit job] cannot start: {e}\n".encode())
            rec.update(state="failed", exit_code=127, ended_ts=time.time(), ended_at=_iso_ts(time.time()))
            _job_write(store, rec)
            return 1
        rec.update(state="running", pid=proc.pid, pid_start=_proc_start(proc.pid), supervisor=os.getpid(),
                   supervisor_start=_proc_start(os.getpid()), beat_ts=time.time())
        _job_write(store, rec)
        deadline = float(rec["started_ts"]) + float(rec["timeout_s"])
        state, code = None, None
        last_read = last_beat = time.monotonic()
        while True:
            try:
                code = proc.wait(timeout=1.0)
                break
            except subprocess.TimeoutExpired:
                pass
            if time.monotonic() - last_read >= JOB_PROGRESS_S:
                last_read = time.monotonic()
                with contextlib.suppress(Exception):  # the keep-alive never stops the job
                    out.flush()
                    prog = job_log_progress(log, rec.get("progress"))
                    if prog != rec.get("progress") or time.monotonic() - last_beat >= JOB_BEAT_S:
                        last_beat = time.monotonic()
                        rec.update(progress=prog, beat_ts=time.time())
                        _job_write(store, rec)
            if path.with_suffix(".stop").exists():
                state = "stopped"
            elif time.time() >= deadline:
                state = "timed_out"
            if state:
                with contextlib.suppress(OSError):
                    os.killpg(proc.pid, signal.SIGTERM)
                with contextlib.suppress(subprocess.TimeoutExpired):
                    proc.wait(timeout=10)
                with contextlib.suppress(OSError):  # whatever of the group ignored SIGTERM (a child in the background)
                    os.killpg(proc.pid, signal.SIGKILL)
                with contextlib.suppress(subprocess.TimeoutExpired):
                    proc.wait(timeout=10)
                code = 124 if state == "timed_out" else proc.returncode
                out.write(f"\n[dev-kit job] {state} after {round(time.time() - float(rec['started_ts']))}s\n".encode())
                break
    t = time.time()
    rec = {**_read_json(path), "exit_code": code, "ended_ts": t, "ended_at": _iso_ts(t),
           "state": state or ("passed" if code == 0 else "failed")}
    _job_write(store, rec)
    with contextlib.suppress(OSError):
        path.with_suffix(".stop").unlink()
    store.event("job", name=name, transition=rec["state"], exit_code=code if isinstance(code, int) else -1,
                duration_s=round(t - float(rec["started_ts"])))
    if rec["state"] == "timed_out":
        queue_notice(store, f"dev-kit: job {name} hit its {round(float(rec['timeout_s']) / 60)} min limit and was stopped")
    return 0


def _mins(s: object) -> str:
    return f"{round(float(s) / 60)} min" if float(s) >= 90 else f"{round(float(s))}s"


def _job_line(j: dict) -> str:
    mins = _mins
    head = f"{j['name']}: {j['state']}"
    if j["state"] in ("passed", "failed", "timed_out", "stopped"):
        head += f" (exit {j.get('exit_code')}) after {mins(j['elapsed_s'])} · ended {j.get('ended_at')}"
    elif j["state"] == "running":
        head += f" for {mins(j['elapsed_s'])} of {mins(j.get('timeout_s') or 0)}"
        head += f" · {progress_text(j.get('progress'))}" if progress_text(j.get("progress")) else ""
        head += f" · output silent {mins(j['silent_s'])}"
        head += " · STALLED" if j["stalled"] else ""
    elif j["state"] == "lost":
        head += " (its supervisor is gone without an exit code: run it again)"
    return head + f" · log {j.get('log')}"


def cmd_job(store: Store, a: argparse.Namespace) -> None:
    """Long commands under a supervisor (conventions.md §17): start NAME --cmd "<command>" [--timeout-min N] |
    wait NAME [--max S] | status [NAME] | log NAME [--lines N] | stop NAME | ack NAME. `wait` exits 0 passed,
    1 failed, 3 still running (call it again), 4 timed out, stopped or lost."""
    store.load()
    d = jobs_dir(store)
    if a.action != "status" and (not a.name or not JOB_NAME.match(a.name)):
        fail(f"job {a.action} needs a NAME (lowercase letters, digits, . _ -; e.g. full-suite)")
    path = d / f"{a.name}.json" if a.name else None
    if a.action == "supervise":
        sys.exit(job_supervise(store, a.name))
    if a.action == "start":
        if not (a.cmd or "").strip():
            fail('job start needs --cmd "<command>"')
        cur = _read_json(path)
        if cur and job_view(store, cur)["state"] in ("running", "starting"):
            fail(f"job {a.name} is already running (since {cur.get('started_at')}): `job wait {a.name}` or `job stop {a.name}`")
        cfg = job_cfg(store)
        timeout_s = a.timeout_min * 60.0 if a.timeout_min else cfg["timeout_s"]
        t = time.time()
        log = f".dev/tmp/jobs/{a.name}.log"
        (store.root / log).parent.mkdir(parents=True, exist_ok=True)
        (store.root / log).write_bytes(b"")
        rec = {"name": a.name, "command": a.cmd, "cwd": str(Path(a.cwd).resolve()) if a.cwd else str(store.root),
               "state": "starting", "started_ts": t, "started_at": _iso_ts(t), "timeout_s": timeout_s,
               "stall_s": cfg["stall_s"], "log": log}
        for extra in (".stop", ".ack"):
            with contextlib.suppress(OSError):
                path.with_suffix(extra).unlink()
        progress_path(store, "job", a.name).unlink(missing_ok=True)
        _job_write(store, rec)
        subprocess.Popen([sys.executable, "-I", str(Path(__file__).resolve()), "--root", str(store.root), "job", "supervise", a.name],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               start_new_session=True, close_fds=True)
        # the supervisor records its own pid and the command's with `running`; wait for it so `wait` can tell lost
        end = time.monotonic() + 10
        while time.monotonic() < end and _read_json(path).get("state") == "starting":
            time.sleep(0.05)
        store.event("job", name=a.name, transition="start", exit_code=-1, duration_s=0)
        print(f"job {a.name} started (limit {_mins(timeout_s)}) · log {log} · wait with "
              f"`dev_state.py job wait {a.name}`")
        return
    if a.action == "status":
        rows = [job_view(store, _read_json(path))] if a.name and path.exists() else ([] if a.name else jobs_all(store))
        if a.name and not rows:
            fail(f"no job {a.name}", 3)
        if a.json:
            print(json.dumps(rows[0] if a.name else rows, indent=2))
            return
        print("\n".join(_job_line(j) for j in rows) if rows else "no jobs")
        return
    rec = _read_json(path)
    if not rec:
        fail(f"no job {a.name} (start it with `job start {a.name} --cmd \"<command>\"`)", 3)
    if a.action == "log":
        try:
            lines = (store.root / rec["log"]).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = []
        print("\n".join(lines[-max(1, a.lines):]))
        return
    if a.action == "ack":
        atomic_write(path.with_suffix(".ack"), f"{rec.get('started_ts')}\n")
        print(f"job {a.name}: acknowledged (off Needs you)")
        return
    if a.action == "stop":
        v = job_view(store, rec)
        if v["state"] != "running":
            print(f"job {a.name} is not running ({v['state']})")
            return
        path.with_suffix(".stop").write_text("stop\n", encoding="utf-8")
        end = time.monotonic() + 20
        while time.monotonic() < end and job_view(store, _read_json(path))["state"] == "running":
            time.sleep(0.2)
        v = job_view(store, _read_json(path))
        if v["state"] == "running":
            with contextlib.suppress(OSError, TypeError, ValueError):
                os.killpg(int(rec["pid"]), signal.SIGKILL)
        print(_job_line(job_view(store, _read_json(path))))
        return
    # wait: bounded, reading the job file the supervisor writes at the end
    deadline = time.monotonic() + max(0, min(JOB_WAIT_MAX_S, a.max))
    while True:
        v = job_view(store, _read_json(path))
        if v["state"] not in ("running", "starting") or time.monotonic() >= deadline:
            break
        time.sleep(min(2.0, max(0.1, deadline - time.monotonic())))
    if a.json:
        print(json.dumps(v, indent=2))
    else:
        print(_job_line(v))
        if v["state"] == "failed":
            try:
                tail = (store.root / v["log"]).read_text(encoding="utf-8", errors="replace").splitlines()[-15:]
            except OSError:
                tail = []
            print("\n".join(f"  | {ln}" for ln in tail))
        elif v["state"] == "lost":
            # lost is not failed: the command's result is unknown, so nothing may be recorded from it (3.41.0)
            print(f"lost, not failed: its supervisor ended without writing an exit code, so the result is unknown. Run it again: "
                  f"dev_state.py job start {a.name} --cmd {shlex.quote(str(v.get('command') or ''))}"
                  + (f" --timeout-min {round(float(v['timeout_s']) / 60)}" if v.get("timeout_s") else ""))
        elif v["state"] in ("running", "starting"):
            print(f"still running: call `job wait {a.name}` again" + (" · its output is silent past the stall limit: look at the log"
                                                                     if v.get("stalled") else ""))
    sys.exit({"passed": 0, "failed": 1, "running": 3, "starting": 3}.get(v["state"], 4))


def _agents_ended(run: Path) -> set[str]:
    """From the hooks' log: the ids of the agents that ended."""
    ended: set[str] = set()
    with contextlib.suppress(OSError):
        for line in (run / "agents.jsonl").read_text(encoding="utf-8").splitlines()[-4000:]:
            with contextlib.suppress(json.JSONDecodeError, AttributeError):
                r = json.loads(line)
                if r.get("event") == "agent_stop" and r.get("agent_id"):
                    ended.add(str(r["agent_id"]).lower())
    return ended


def _beat_status(idle: float, stall: float) -> str:
    return "stalled" if idle > stall else "quiet" if idle > stall / 2 else "moving"


def _report_fields(rec: dict) -> dict:
    return {k: rec[k] for k in ("stage", "pct", "step", "note") if rec.get(k) is not None}


def live_work(store: Store, scope: str | None = None) -> list[dict]:
    """Everything long that runs now and its last sign of life (conventions.md §17): kit jobs (their supervisor's
    keep-alive and output), agents (each tool call is a beat in agent-beats.json; a TodoWrite gives its step; a
    `progress report` gives its stage) and the headless round (its last tool call; done tasks or delivered auditors as
    its percent). `status` is `moving`, `quiet` (silent past half the stall limit) or `stalled` (past it)."""
    ref = time.time()
    stall = watchdog(store)["stall_s"]
    rows: list[dict] = []
    for j in jobs_all(store):
        if j.get("state") not in ("running", "starting"):
            continue
        p = j.get("progress") or {}
        js = float(j.get("stall_s") or 1800)
        rows.append({"kind": "job", "name": j["name"], "scope": None, "since": j.get("started_at"), "elapsed_s": j["elapsed_s"],
                     "idle_s": j["silent_s"], "stall_s": round(js),
                     "progress": {k: p[k] for k in ("stage", "pct", "step", "note", "last_line") if p.get(k) is not None},
                     "status": "stalled" if j.get("stalled") else _beat_status(j["silent_s"], js)})
    run = store.dev / "run"
    slots = _read_json(run / "agent-slots.json")
    beats = _read_json(run / "agent-beats.json")
    ended = _agents_ended(run)
    for aid, b in slots.items():
        if not isinstance(b, dict) or str(aid).lower() in ended:
            continue
        age = _iso_age(b.get("at"), ref)
        if age is None or age > 6 * 3600:
            continue
        started = ref - age
        bt = beats.get(aid) if isinstance(beats.get(aid), dict) else {}
        last = max(started, ref - (_iso_age(bt.get("last"), ref) or age))
        prog: dict = {}
        todo = bt.get("todo") if isinstance(bt.get("todo"), dict) else {}
        if todo.get("total"):
            prog = {"step": [int(todo.get("done") or 0), int(todo["total"])], **({"stage": todo["stage"]} if todo.get("stage") else {})}
        rep = progress_read(store, "agent", b.get("agent"), b.get("scope"))
        rts = float(rep.get("ts") or 0)
        if rep and rts >= started - 1:
            last = max(last, rts)
            if rts >= ref - (_iso_age(todo.get("at"), ref) or age) - 1 or not prog:
                prog = {**prog, **_report_fields(rep)}
        idle = ref - last
        if idle > 6 * 3600:
            continue
        rows.append({"kind": "agent", "name": str(b.get("agent") or "agent").removeprefix("dev-kit:"), "scope": b.get("scope"),
                     "agent_id": aid, "since": b.get("at"), "elapsed_s": round(age), "idle_s": round(idle), "stall_s": round(stall),
                     "last": " ".join(x for x in (str(bt.get("tool") or ""), str(bt.get("what") or "")[:80]) if x) or None,
                     "progress": prog, "status": _beat_status(idle, stall)})
    if not slots:  # no hooks here: the agents are known only from what they reported, while it is recent
        d = progress_dir(store)
        for f in sorted(d.glob("agent.*.json")) if d.is_dir() else []:
            rep = _read_json(f)
            idle = ref - float(rep.get("ts") or 0)
            if not rep or idle > stall:
                continue
            rows.append({"kind": "agent", "name": rep.get("agent") or "agent", "scope": rep.get("scope"), "agent_id": None,
                         "since": rep.get("first_at"), "elapsed_s": round(ref - float(rep.get("first_ts") or ref)),
                         "idle_s": round(idle), "stall_s": round(stall), "last": None, "progress": _report_fields(rep),
                         "status": _beat_status(idle, stall)})
    mk = _read_json(round_marker(store))
    if mk and (_pid_alive(mk.get("child")) or _pid_alive(mk.get("pid"))):
        rid = mk.get("round")
        age = _iso_age(mk.get("started"), ref) or 0.0
        act = _read_json(run / "round-activity.json")
        last = ref - age
        if act.get("round") == rid:
            last = max(last, ref - (_iso_age(act.get("at"), ref) or age))
        rep = progress_read(store, "round", rid)
        prog = {}
        if rep and float(rep.get("ts") or 0) >= ref - age - 1:
            last = max(last, float(rep["ts"]))
            prog = _report_fields(rep)
        ms = mk.get("scope")
        if "pct" not in prog and "step" not in prog:
            if mk.get("skill") == "implement":
                ts_ = [t for t in store.tasks().values() if isinstance(t, dict) and t.get("milestone") == ms and t.get("status") != "dropped"]
                if ts_:
                    prog["step"] = [sum(1 for t in ts_ if t.get("status") == "done"), len(ts_)]
                    prog.setdefault("stage", "tasks done")
            elif mk.get("skill") == "qa" and ms:
                aud = qa_auditors(store, ms, ref - age - 5)
                if aud:
                    prog["step"] = [sum(1 for r in aud if r["status"] == "delivered"), len(aud)]
                    prog.setdefault("stage", "auditors delivered")
        idle = ref - last
        rows.append({"kind": "round", "name": f"{mk.get('skill')} {ms or ''}".strip(), "scope": ms, "round": rid,
                     "since": mk.get("started"), "elapsed_s": round(age), "idle_s": round(idle), "stall_s": round(stall),
                     "last": (f"{act.get('agent') or 'orchestrator'}: {act.get('tool') or ''} {str(act.get('what') or '')[:80]}".strip()
                              if act.get("round") == rid else None),
                     "progress": prog, "status": _beat_status(idle, stall)})
    if scope:
        tasks = store.tasks()
        rows = [r for r in rows if r["kind"] == "job" or r.get("scope") == scope
                or (tasks.get(str(r.get("scope") or "")) or {}).get("milestone") == scope]
    return rows


def _work_line(r: dict) -> str:
    who = r["name"] + (f" ({r['scope']})" if r.get("scope") and r["kind"] == "agent" else "")
    bits = [f"{r['kind']} {who}: {r['status'].upper() if r['status'] == 'stalled' else r['status']}"]
    if progress_text(r.get("progress")):
        bits.append(progress_text(r["progress"]))
    bits.append(f"running {_mins(r['elapsed_s'])}")
    bits.append(f"last sign of life {_mins(r['idle_s'])} ago (stall at {_mins(r['stall_s'])})")
    if r.get("last"):
        bits.append(f"last: {r['last']}")
    elif (r.get("progress") or {}).get("last_line"):
        bits.append(f"output: {r['progress']['last_line'][:80]}")
    return " · ".join(bits)


def cmd_progress(store: Store, a: argparse.Namespace) -> None:
    """Progress beats (conventions.md §17). `report [--stage S] [--pct N] [--step I/N] [--note T] [--agent A --scope ID]
    [--job NAME]`: a sign of life with where the work is; with no option it is a bare keep-alive. Inside a job the
    target is that job (DEV_KIT_JOB), inside a round child the round (DEV_KIT_ROUND_ID). `show [--scope ID] [--wait S]
    [--json]`: everything long running now with its stage and last sign of life; exit 4 when any is stalled."""
    if a.action == "report":
        step = None
        if a.step:
            m = re.fullmatch(r"\s*(\d{1,6})\s*/\s*(\d{1,6})\s*", a.step)
            if not m or int(m.group(2)) < 1:
                fail("--step takes I/N, e.g. 3/7")
            step = [min(int(m.group(1)), int(m.group(2))), int(m.group(2))]
        if a.pct is not None and not 0 <= a.pct <= 100:
            fail("--pct takes 0 to 100")
        job = a.job or (None if a.agent else os.environ.get("DEV_KIT_JOB"))
        rnd = None if (job or a.agent) else os.environ.get("DEV_KIT_ROUND_ID")
        if job:
            if not JOB_NAME.match(job):
                fail(f"no job {job}")
            path, ident = progress_path(store, "job", job), {"kind": "job", "job": job}
        elif a.agent:
            agent = a.agent.removeprefix("dev-kit:").lower()
            path, ident = progress_path(store, "agent", agent, a.scope), {"kind": "agent", "agent": agent, "scope": a.scope}
        elif rnd:
            path, ident = progress_path(store, "round", rnd), {"kind": "round", "round": rnd}
        else:
            fail("progress report needs --agent NAME --scope ID (an agent), --job NAME, or to run inside a job or a round child")
        prev = _read_json(path)
        t = time.time()
        first = float(prev.get("first_ts") or 0)
        if not first or t - float(prev.get("ts") or 0) > 6 * 3600:
            first = t
        stage = " ".join(str(a.stage or "").split())[:80] or None
        note = " ".join(str(a.note or "").split())[:160] or None
        rec = {**ident, "stage": stage, "pct": a.pct, "step": step, "note": note,
               "ts": t, "at": _iso_ts(t), "first_ts": first, "first_at": _iso_ts(first), "reports": int(prev.get("reports") or 0) + 1}
        if stage is None and a.pct is None and step is None and note is None:  # a bare keep-alive keeps where it was
            rec.update({k: prev.get(k) for k in ("stage", "pct", "step", "note")})
        atomic_write(path, json.dumps({k: v for k, v in rec.items() if v is not None}, indent=1) + "\n")
        # inside the job its output is the job's log: the marker line keeps the log's order of reports
        print(f"dev-kit progress: {progress_text(rec) or 'alive'}" if job and os.environ.get("DEV_KIT_JOB") == job
              else f"progress: {progress_text(rec) or 'alive'}")
        return
    store.load()
    deadline = time.monotonic() + max(0, min(JOB_WAIT_MAX_S, a.wait or 0))
    rows = live_work(store, a.scope)
    keys = {(r["kind"], r["name"], r.get("scope")) for r in rows}
    while rows and time.monotonic() < deadline and not any(r["status"] == "stalled" for r in rows):
        time.sleep(min(5.0, max(0.2, deadline - time.monotonic())))
        rows = live_work(store, a.scope)
        now_keys = {(r["kind"], r["name"], r.get("scope")) for r in rows}
        if keys - now_keys:  # something ended: let the caller read it
            break
        keys = now_keys
    stalled = [r for r in rows if r["status"] == "stalled"]
    if a.json:
        print(json.dumps({"work": rows, "stalled": len(stalled)}, indent=2))
    else:
        print("\n".join(_work_line(r) for r in rows) if rows else "nothing long is running")
    if stalled:
        raise SystemExit(4)


def cmd_ledger(store: Store, a: argparse.Namespace) -> None:
    """Work ledger (conventions.md §18): reuse verified work whose inputs did not change."""
    store.load()
    inc = {"enabled": True, "spot_check_pct": 10, **(store.state.get("autonomy", {}).get("incremental") or {})}
    salt = _csv(getattr(a, "salt", None)) + [f"kit:{tel.kit_version()}"]
    context = [_norm_ctx(store, c) for c in _csv(getattr(a, "context", None))]
    no_cache = bool(getattr(a, "no_cache", False)) or not inc.get("enabled", True)
    spot = inc.get("spot_check_pct", 10) if getattr(a, "spot_pct", None) is None else a.spot_pct
    seed = getattr(a, "seed", None) or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    act = a.action

    def out(obj: dict, human: str) -> None:
        print(json.dumps(obj, indent=2, ensure_ascii=False) if getattr(a, "json", False) else human)

    if act in ("plan", "record"):
        if not a.prefix:
            fail(f"ledger {act} needs --prefix (e.g. audit:code)")
        files = _files_arg(store, a)
        if not files:
            fail(f"ledger {act} needs --files or --files-from")
        # an entry is a file (its own unit) or `unit=file1+file2` (e.g. a screen and the files of its route)
        units = {}
        for f in files:
            name, _, ins = f.partition("=")
            units[name] = [x for x in ins.split("+") if x] if ins else [name]
        if act == "plan":
            res = led.plan(store.dev, store.root, a.prefix, units, context, salt, _csv(a.shared), spot, seed, no_cache)
            res.pop("fingerprints", None)
            if getattr(a, "save", None):  # what `qa-close` records after the auditor returns (qa §2)
                sv = Path(a.save) if Path(a.save).is_absolute() else store.root / a.save
                sv.parent.mkdir(parents=True, exist_ok=True)
                rev = {x["unit"] for x in res["review"]}
                atomic_write(sv, json.dumps({"prefix": a.prefix, "units": {u: ins for u, ins in units.items() if u in rev},
                                             "context": context, "salt": salt, "shared": _csv(a.shared), "spot": res["spot"],
                                             "reuse": len(res["reuse"])}, indent=2, ensure_ascii=False) + "\n")
            store.event("ledger", scope=tel.scope_token(a.prefix), review=len(res["review"]), reuse=len(res["reuse"]),
                        spot=len(res["spot"]), no_cache=no_cache)
            out(res, f"{a.prefix}: review {len(res['review'])} · reuse {len(res['reuse'])} · spot {len(res['spot'])}"
                + f" · never reviewed {len(res['never'])}" + (" · shared changed" if res["shared_changed"] else "")
                + "".join(f"\n  review {x['unit']} ({x['why']})" for x in res["review"]))
            return
        hits = {_norm_rel(store, r["file"]) for r in _finding_refs(store, _csv(a.findings_from))}
        # a unit has findings when a finding names the unit itself (a screen id) or one of its files
        with_findings = {u for u, ins in units.items() if u in hits or hits & set(ins)}
        res = led.record(store.dev, store.root, a.prefix, units, context, salt, with_findings, a.ref, _csv(a.shared))
        out(res, f"{a.prefix}: recorded {res['ok']} ok, {res['findings']} with findings")
        return
    if act in ("sections", "record-sections"):
        if not a.target:
            fail(f"ledger {act} needs --target (prd, design, plan, docs)")
        files = _files_arg(store, a) or [f".dev/{x}" for n in led_review_artifacts(a.target) for x in ARTIFACT_FILES[n] if "*" not in x]
        # a document section is judged by its text and the context given, not by the kit's version: with the version in
        # the salt every plugin update flagged all sections as changed (3.41.0). The context is kept so `review
        # --count-run` records the round's sections even when this step was skipped.
        salt = [x for x in salt if not x.startswith("kit:")]
        with contextlib.suppress(OSError):
            ctxf = store.dev / "reviews" / a.target / "sections-context.json"
            ctxf.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(ctxf, json.dumps({"context": context, "salt": salt, "files": files}, indent=2) + "\n")
        if act == "sections":
            res = led.section_plan(store.dev, store.root, a.target, files, context, salt, spot, seed, no_cache)
            if res["sections"] and not any(r.get("key", "").startswith(f"review:{a.target}:") for r in led.load(store.dev).values()):
                res["no_records"] = True  # nothing recorded yet: every section reads as never reviewed
            store.event("ledger", scope=tel.scope_token(f"review:{a.target}"), review=len(res["review"]),
                        reuse=len(res["reuse"]), spot=len(res["spot"]), no_cache=no_cache)
            out(res, (f"review {a.target}: no section was ever recorded (record-sections after each round; `review --count-run` "
                      "now does it), so every section is listed: use the snapshot diff of the previous round instead\n" if res.get("no_records") else "")
                + f"review {a.target}: {len(res['review'])} of {res['sections']} section(s) to review, {len(res['reuse'])} reused"
                + "".join(f"\n  {x['file']} § {x['section']} (lines {x['lines'][0]}-{x['lines'][1]}): {x['why']}" for x in res["review"]))
            return
        lines: dict[str, list[int]] = {}
        for r in _finding_refs(store, _csv(a.findings_from)):
            if isinstance(r.get("line"), int):
                lines.setdefault(_norm_rel(store, r["file"]), []).append(r["line"])
        res = led.section_record(store.dev, store.root, a.target, files, context, salt, lines)
        out(res, f"review {a.target}: recorded {res['ok']} section(s) ok, {res['findings']} with findings")
        return
    if act == "drop":
        if not a.prefix:
            fail("ledger drop needs --prefix")
        n = led.drop(store.dev, a.prefix)
        print(f"dropped {n} unit(s) under {a.prefix}")
        return
    if not a.key:
        fail(f"ledger {act} needs a KEY")
    recs = led.load(store.dev)
    if act == "get":
        rec = recs.get(a.key)
        if not rec:
            print(f"no record for {a.key}")
            sys.exit(3)
        print(json.dumps(rec, ensure_ascii=False))
        return
    fp = led.fingerprint(store.root, _files_arg(store, a), context, salt)
    if act == "check":
        ok = not no_cache and led.reusable(recs.get(a.key), fp)
        out({"key": a.key, "reusable": ok, "record": recs.get(a.key)}, f"{a.key}: {'reuse' if ok else 'redo'}")
        if not ok:
            sys.exit(3)
        return
    if act == "put":
        try:
            rec = led.put(store.dev, a.key, fp, a.result or "ok", a.ref, a.note)
        except ValueError as e:
            fail(str(e))
        out(rec, f"{a.key}: {rec['result']}")
        return
    fail(f"unknown ledger action {act}")


def led_review_artifacts(target: str) -> list[str]:
    return REVIEW_ARTIFACTS.get(target, [])


def _section_rows(text: str, heading_re: str) -> list[tuple[str, str]]:
    m = re.search(heading_re, text, flags=re.M)
    if not m:
        return []
    body = text[m.end():]
    nxt = re.search(r"^## ", body, flags=re.M)
    body = body[:nxt.start()] if nxt else body
    rows = []
    for ln in body.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")] if ln.strip().startswith("|") else []
        if len(cells) >= 2 and cells[1] and not set(cells[1]) <= set("-: ") and cells[0].lower() not in ("purpose",):
            rows.append((cells[0], cells[1]))
    return rows


def _tool_of(cmd: str) -> tuple[str | None, str | None]:
    """(executable, python module) a §8 command starts with, after env assignments; module for `python3 -m X`."""
    try:
        words = shlex.split(cmd)
    except ValueError:
        return None, None
    words = [w for w in words if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", w)] or [""]
    exe = words[0]
    mod = words[words.index("-m") + 1] if exe.startswith("python") and "-m" in words[:-1] else None
    return exe, mod


def cmd_arch_verify(store: Store, a: argparse.Namespace) -> None:
    """Check the commands of architecture.md §8 before anyone relies on them (3.32.0): a cell holds one command (in
    backticks) or n/a, never a sentence around a command; each command's program is installed (and the module of
    `python3 -m X`); a script it runs exists or is planned. Exit 0 fine, 1 a problem the architect fixes now. Nothing
    is run: the commands may need code that does not exist yet."""
    store.load()
    arch = store.dev / "architecture.md"
    text = arch.read_text(encoding="utf-8", errors="replace") if arch.exists() else ""
    rows = _section_rows(text, r"^## 8\b.*$")
    if not rows:
        fail("architecture.md has no §8 commands table")
    planned = {str(f) for t in store.tasks().values() for f in t.get("files") or []}
    problems, notes, checked = [], [], []
    for purpose, cell in rows:
        raw = cell.strip()
        if qaprep.is_na_cell(raw):
            continue
        ticks = re.findall(r"`([^`]+)`", raw)
        outside = re.sub(r"`[^`]+`", "", raw).strip(" ;,.")
        if ticks and outside:
            problems.append(f"{purpose}: text around the command ({raw[:80]}): keep only the command in backticks, the reason "
                            "goes above the table")
            continue
        cmd = ticks[0] if ticks else raw
        exe, mod = _tool_of(cmd)
        if not exe:
            problems.append(f"{purpose}: cannot read the command {cmd[:80]!r}")
            continue
        if exe in ("sh", "bash") and len(cmd.split()) > 1:
            script = cmd.split()[1]
            if not (store.root / script).exists():
                (notes if script in planned else problems).append(
                    f"{purpose}: {script} does not exist yet" + (" (a task plans it)" if script in planned else
                                                                 " and no task plans it"))
            checked.append(purpose)
            continue
        if "/" not in exe and not shutil.which(exe):
            problems.append(f"{purpose}: `{exe}` is not installed here")
            continue
        if mod:
            r = subprocess.run([exe, "-c", f"import importlib.util,sys;sys.exit(0 if importlib.util.find_spec({mod!r}) else 1)"],
                               capture_output=True, text=True, timeout=30)
            top = mod.split(".")[0]
            # the module is the project's own when it exists or a task plans it, in a flat or a src/ layout (3.33.0)
            own = any((store.root / pre / mod.replace(".", "/")).exists() for pre in ("", "src", "lib")) or any(
                re.match(rf"(?:(?:src|lib)/)?{re.escape(top)}(?:/|\.py$|$)", f.lstrip("./")) for f in planned)
            if r.returncode != 0 and not own:
                problems.append(f"{purpose}: python module `{mod}` is not installed for `{exe}`")
                continue
        checked.append(purpose)
    out = {"ok": not problems, "problems": problems, "notes": notes, "checked": checked}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"arch-verify: {len(checked)} command(s) fine" + (f", {len(problems)} problem(s)" if problems else ""))
        for x in problems:
            print(f"  problem: {x}")
        for x in notes:
            print(f"  note: {x}")
    sys.exit(0 if not problems else 1)


def cmd_brief(store: Store, a: argparse.Namespace) -> None:
    """The base prompt of an implementer for one task, generated from state and architecture (implement)."""
    store.load()
    t = store.tasks().get(a.task)
    if t is None:
        fail(f"unknown task {a.task}")
    arch = (store.dev / "architecture.md").read_text(encoding="utf-8", errors="replace") if (store.dev / "architecture.md").exists() else ""
    brief = (store.dev / "brief.md").read_text(encoding="utf-8", errors="replace") if (store.dev / "brief.md").exists() else ""
    m = re.search(r"(?im)^\W*(?:application|app|ui|interface|product)\s+language[^:\n]*:\s*(.+)$", brief)
    app_lang = m.group(1).strip()[:80] if m else "see .dev/brief.md block 2"
    cmds = _section_rows(arch, r"^## 8\b.*$")
    why_dep = parse_dep_reasons(t.get("dep_reasons"))
    deps = [f"{d} ({(store.tasks()[d].get('commit') or '')[:7] or 'no commit'}) {store.tasks()[d]['title']}" + (f" - needed because {why_dep[d]}" if why_dep.get(d) else "")
            for d in t.get("deps") or [] if d in store.tasks()]
    hist = led.load(store.dev).get(f"task:{a.task}")
    kit = Path(__file__).resolve().parents[1]
    out = [f"Task: {a.task} — {t['title']} (milestone {t['milestone']}, type {t['type']})",
           f"Scope: {a.task}", f"Kit root: {kit}", f"Project root: {store.root}",
           f"Language for prose (report): {store.state.get('language') or 'en'} · application language (UI copy): {app_lang}",
           f"Base commit: {_git(store, 'rev-parse', '--short', 'HEAD') or '-'}"]
    wts = [r for r in open_slots(store).values() if r.get("task") == a.task and r.get("worktree")]
    if wts:
        out[-1] = f"Base commit: {wts[0]['base_sha'][:7]} ({wts[0]['base_ref']})"
        out += [f"Worktree: {wts[0]['worktree']} (branch {wts[0]['branch']}). Work only there: first `cd {wts[0]['worktree']}`; "
                "never edit the main checkout (the fence denies it)."]
        out += [f"Worktree environment: {x}" for x in wts[0].get("env") or []]
        out += [f"Fence: {', '.join((wts[0].get('files') or []) + (wts[0].get('allow') or []))} (+ their tests, changelog.d/, "
                "docs/setup.d/). A file outside it: say so in the report (land offers `slot widen`), never edit it silently"]
    out += ["", "Acceptance:"]
    out += [f"  - {x}" for x in t.get("acceptance") or ["(none listed: ask the orchestrator)"]]
    out += [f"Test notes: {t.get('test_notes') or '-'}", f"Files: {', '.join(t.get('files') or []) or '-'}"]
    fnd = t.get("finding") if isinstance(t.get("finding"), dict) else None
    if fnd:
        where = f"{fnd.get('file') or '-'}" + (f":{fnd['line']}" if fnd.get("line") not in (None, "") else "")
        out += ["", f"Finding {fnd.get('id') or '-'} ({fnd.get('severity') or '-'}) that this fix closes, as the auditor proved it "
                "(start from it; do not investigate it again):", f"  - where: {where}"]
        out += [f"  - {label}: {fnd[k]}" for k, label in (("evidence", "evidence"), ("failure_scenario", "failure scenario"),
                                                         ("verify_by", "verify (run it before the fix: it must fail; after: it must pass)"))
                if fnd.get(k)]
    if deps:
        out += ["Depends on (done): " + "; ".join(deps)]
    if t.get("contract"):
        out += [f"Contract this task must provide: {t['contract']}"]
    for c in t.get("consumes") or []:
        ct = store.tasks().get(c, {})
        if ct.get("contract"):
            out += [f"Contract you consume from {c}: {ct['contract']}"]
    if cmds:
        out += ["", "Commands (architecture.md §8):"] + [f"  - {k}: {v}" for k, v in cmds]
    out += ["", "Verification you run (conventions.md §18): unit tests, lint and type-check, plus only the integration tests "
            "of this task's ACs and of the modules you changed (e.g. -k AC-n or their paths). The orchestrator runs the full "
            "suite after merging (per batch by default, autonomy.verify), so do not run it more than once yourself.",
            "Worktree rules (resource-isolation.md): the shell's directory is not kept between your Bash calls, so a command "
            "that must run in your worktree carries it in the same call (`cd <worktree> && <command>`, or `git -C <worktree>`, "
            "a path under it); otherwise one simple command per Bash call and no heredocs; "
            "write scripts and files with Write/Edit; link node_modules/.venv from the Project root instead of installing; "
            "never commit or touch git state; take a lock (dev_state.py lock acquire <resource> --holder <you>) before "
            "using an exclusive resource listed in architecture.md, and release it when done."]
    if hist:
        out += ["", f"Previous attempt ({hist.get('result')}, {hist.get('at')}): {hist.get('note') or '-'}"
                + (f" · its work is on {hist['ref']}: start from it, do not redo what it finished" if hist.get("ref") else "")]
    known = facts_for(store, t.get("files") or [], t.get("acceptance") or [])
    if known:
        out += ["", "Verified facts (.dev/facts.md; trust them, and record what you verify with `dev_state.py fact add`):"]
        out += [f"  - {k} {f['text']} (evidence: {f['evidence']} @{f.get('sha') or '-'})" for k, f in known]
    lessons = lesson_lines(store, "implementer")
    if lessons:
        out += ["", "Lessons for this role in this project (.dev/lessons/implementer.md):"] + [f"  - {x}" for x in lessons]
    out += ["", f"Conventions you need (shared/conventions.md §{', §'.join(IMPLEMENTER_SECTIONS)}; do not read the whole file; "
            "`dev_state.py conventions <N>` prints any other section a step of yours cites):", ""]
    out += conventions_sections(IMPLEMENTER_SECTIONS)
    r = safe_route(store, a.task)
    if r:
        out += ["", risk.tier_line(r), router.route_line(r), implementer_line(r)]
    print("\n".join(out))


IMPLEMENTER_SECTIONS = ("3", "6")  # identifiers and the autonomy rule; the language is on the brief's own line


def conventions_sections(numbers) -> list[str]:
    """The given sections of shared/conventions.md, whole (heading to the next `## N.` heading), in the order asked."""
    path = Path(__file__).resolve().parents[1] / "shared" / "conventions.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    heads = [(m.start(), m.group(1)) for m in re.finditer(r"(?m)^## (\d+)\. ", text)]
    out = []
    for n in numbers:
        n = str(n).strip().lstrip("§").rstrip(".")
        for i, (pos, num) in enumerate(heads):
            if num == n:
                end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
                out.append(text[pos:end].rstrip())
                break
        else:
            out.append(f"## {n}. (no such section in conventions.md)")
    return out


def cmd_conventions(store: Store, a: argparse.Namespace) -> None:
    """Print sections of conventions.md (a skill reads only what it needs, 3.32.0); --index lists them with their size."""
    if a.index or not a.sections:
        text = (Path(__file__).resolve().parents[1] / "shared" / "conventions.md").read_text(encoding="utf-8")
        heads = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r"(?m)^## (\d+)\. (.*)$", text)]
        for i, (pos, num, title) in enumerate(heads):
            end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
            print(f"§{num} {title} ({round((end - pos) / 1024, 1)} KB)")
        return
    print("\n\n".join(conventions_sections(a.sections)))


def implementer_line(r: dict) -> str:
    """The one model/effort to spawn the task's implementer with: the route. When the router moved it away from the
    tier's arm, say so, so the orchestrator never has to choose between the two lines (§9 "Router")."""
    line = f"Implementer: spawn with model {r['final_model']}, effort {r['final_effort']} (the Route line"
    tier_arm = str(r.get("arm") or "")
    if tier_arm and tier_arm != r.get("final_arm"):
        line += f"; it replaces the tier's {tier_arm.replace('/', ' / ')}: {r['route'].get('reason', r['route'].get('reason_code'))}"
    return line + ")"


def risk_args(a: argparse.Namespace) -> dict:
    """Risk fields given on the command line (add-task, set-risk), normalised as parse_plan stores them."""
    out: dict = {}
    for k in ("risk", "complexity", "uncertainty", "tier"):
        v = getattr(a, k, None)
        if v not in (None, ""):
            out[k] = v.strip().lower()
    for k in ("risk_reasons", "tier_reason"):
        v = getattr(a, k, None)
        if v not in (None, ""):
            out[k] = v.strip()
    if getattr(a, "opportunity", None) not in (None, ""):
        out["opportunity"] = [o for o in risk.parse_opportunity(a.opportunity) if o != "none"]
    return out


def cmd_tier(store: Store, a: argparse.Namespace) -> None:
    """Risk tier of a task and its model/effort route (the orchestrator passes final_model and final_effort)."""
    store.load()
    store.task(a.task)
    r = router.route_task(store, a.task)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(risk.tier_line(r))
        print(router.route_line(r))


def cmd_set_risk(store: Store, a: argparse.Namespace) -> None:
    """Set or clear (value `-`) the risk fields of a planned task in plan.md and state together (conventions.md §4)."""
    store.load()
    t = store.task(a.task)
    vals = risk_args(a)
    clear = [k for k in risk.RISK_FIELDS if getattr(a, k, None) == "-"]
    for k in clear:
        vals.pop(k, None)
    if not vals and not clear:
        fail("nothing to set: pass --risk, --complexity, --uncertainty, --opportunity, --risk-reasons or --tier/--tier-reason")
    new = {**t, **vals}
    for k in clear:
        new.pop(k, None)
    probs = risk.check_risk_fields(a.task, new)
    if probs:
        fail("; ".join(probs))
    plan = store.dev / "plan.md"
    if plan.exists():
        doc = PlanDoc(store.read_text(plan))
        i = doc.find(a.task)
        if i is None:
            fail(f"{a.task} has no section in plan.md")
        kept, skip = [], False  # a risk field goes with its sub-items (multi-line risk_reasons)
        for ln in doc.segs[i]["lines"]:
            m = FIELD_RE.match(ln)
            if m:
                skip = m.group(1) in risk.RISK_FIELDS
            if not skip:
                kept.append(ln)
        doc.segs[i]["lines"] = kept + risk_lines(new)
        store.stage(plan, doc.text())
    for k in risk.RISK_FIELDS:
        if k in new:
            t[k] = new[k]
        else:
            t.pop(k, None)
    store.save()
    store.log(f"set-risk {a.task} " + " ".join(f"{k}={v}" for k, v in vals.items()) + (f" cleared={','.join(clear)}" if clear else ""))
    info = risk.task_tier(store, a.task)
    print(f"{a.task}: " + risk.tier_line(info))


def cmd_risk_profile(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone}")
    prof = risk.risk_profile(store, a.milestone)
    if a.json:
        print(json.dumps(prof, indent=2))
        return
    flags = [k.replace("touches_", "") for k in ("touches_auth_send_secrets", "touches_schema", "touches_data_jobs_send") if prof[k]]
    print(f"{a.milestone} risk profile: {prof['profile']} · max tier {prof['max_tier'] or '-'} · touches {', '.join(flags) or 'nothing risky'}")
    if prof["high_risk_tasks"]:
        print(f"  high-risk tasks: {', '.join(prof['high_risk_tasks'])}"
              + (f" · seams: {', '.join(f'{x}→{y}' for x, y in prof['seams'])}" if prof["seams"] else ""))
    print("  round-1 auditors: " + ", ".join(f"{k} {v}" for k, v in prof["auditors"].items()))


def risk_report_md(store: Store, m: str, rows: list[dict], summ: dict) -> str:
    mm = store.milestones().get(m, {})
    retro = any(r["retro"] for r in rows)
    out = [f"# Risk report — {m}", "",
           f"> Predicted tier (dev_risk.py rule, router route) against what happened. Generated {today()} by `dev_state.py risk-report`.",
           "> Findings are attributed by file (a finding belongs to every task whose files or commit contain its file).", ""]
    if retro:
        out += ["> predicted tier is retroactive (computed after the fact) for tasks started before the risk rule existed.", ""]
    out += ["| task | tier (score) | arm | findings c/h/m/l | rounds | time | tokens | readings |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        f = r["findings"]
        out.append(f"| {r['task']} | {r['tier']} ({r['score']}){' retro' if r['retro'] else ''} | {r['arm'] or '-'}"
                   f"{' routed' if r['routed'] else ''} | {f['critical']}/{f['high']}/{f['medium']}/{f['low']} | {r['rounds']} | "
                   f"{str(round(r['duration_s'] / 60, 1)) + ' min' if r['duration_s'] else '-'} | {r['tokens'] or '-'} | "
                   f"{', '.join(r['readings']) or '-'} |")
    out += ["", "## Per tier", "", "| tier | tasks | escape rate | rounds per task | tokens | agent time |", "|---|---|---|---|---|---|"]
    for tier, b in summ.items():
        out.append(f"| {tier} | {b['tasks']} | {b['escape_rate']:.0%} | {b['rounds_per_task']} | {b['tokens']} | {round(b['duration_s'] / 60, 1)} min |")
    agent_s = sum(r["duration_s"] for r in rows)
    out += ["", f"QA rounds: {mm.get('qa_runs', 0)} · implementer agent time {round(agent_s / 60, 1)} min "
            "(the rest of the milestone's wall time is platform time: tests, deploys, jobs, QA)", ""]
    reads = sorted({x for r in rows for x in r["readings"]})
    if reads:
        out += ["## Readings", ""] + [f"- **{x}**: {risk.READING_TEXT[x]} ({', '.join(r['task'] for r in rows if x in r['readings'])})" for x in reads] + [""]
    return "\n".join(out)


def cmd_risk_report(store: Store, a: argparse.Namespace) -> None:
    """Predicted tier × real outcome per task and per tier (conventions.md §9 "Calibration")."""
    store.load()
    try:
        events, _ = tel.read_events(store.dev)
    except Exception:  # noqa: BLE001
        events = []
    ms = store.milestone_order() if a.all else [a.milestone]
    if not a.all and a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone} (or use --all)")
    rows_all, by_m = [], {}
    for m in ms:
        rows = risk.risk_rows(store, m, events)
        by_m[m] = rows
        rows_all += rows
    summ = risk.summarize_rows(rows_all)
    if a.json:
        print(json.dumps({"milestones": by_m, "per_tier": summ}, indent=2))
        return
    if a.all:
        path = store.dev / "qa" / "risk-report.md"
        text = "\n".join(risk_report_md(store, m, by_m[m], risk.summarize_rows(by_m[m])) for m in ms if by_m[m])
    else:
        path = store.dev / "qa" / a.milestone / "risk-report.md"
        text = risk_report_md(store, a.milestone, rows_all, summ)
    store.stage(path, text + "\n")
    esc = sum(1 for r in rows_all if r["escape"])
    print(f"risk report: {len(rows_all)} task(s), {esc} with a high finding; "
          + ", ".join(f"{t} {b['tasks']} (escape {b['escape_rate']:.0%})" for t, b in summ.items()) + f" -> {path.relative_to(store.root)}")


UI_FILE = re.compile(r"\.(tsx|jsx|vue|svelte|astro|html?|hbs|ejs|erb|jinja2?|j2|liquid|twig|php|po|pot|json|ya?ml|arb|strings|xliff)$")
CATALOG = re.compile(r"(^|/)(locales?|i18n|lang|messages|translations)/|\.(po|pot|arb|strings|xliff)$")
STR_PATTERNS = [
    re.compile(r">\s*([^<>{}]*[^\W\d_][^<>{}]*?)\s*<"),
    re.compile(r"\b(?:placeholder|aria-label|title|alt|label|helperText|errorMessage)\s*=\s*[\"']([^\"']+)[\"']"),
    re.compile(r"\b(?:toast|alert|confirm|notify|message\.\w+|setError|showError|flash|t|i18n\.t|_)\(\s*[\"'`]([^\"'`]+)[\"'`]"),
]
CATALOG_PATTERNS = [re.compile(r"^\s*[\"']?[\w.-]+[\"']?\s*[:=]\s*[\"'](.+?)[\"'],?\s*$"), re.compile(r'^msgstr\s+"(.+)"\s*$')]


def _user_string(t: str) -> bool:
    t = t.strip()
    if len(t) < 2 or not re.search(r"[^\W\d_]", t):
        return False
    if " " not in t and re.search(r"[-_./:#]|^[a-z]+[A-Z]", t):
        return False  # identifiers, classes, paths, keys
    return not re.fullmatch(r"\{\{?.*\}\}?|\$\{.*\}", t)


def cmd_strings(store: Store, a: argparse.Namespace) -> None:
    """User-facing strings added since a commit (copy-reviewer gets only these): literals in templates and
    components, UI attributes, message calls and i18n catalogs. A heuristic: it lists candidates, not a verdict."""
    store.load()
    args = ["diff", "-U0", "--no-color", a.since] + (["HEAD"] if not a.worktree else []) + ["--", ".", ":(exclude).dev"]
    diff = _git(store, *args)
    if diff is None:
        fail(f"git diff from {a.since} failed")
    out, cur, ln = [], None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)", line)
        if m:
            ln = int(m.group(1))
            continue
        if cur is None or not line.startswith("+") or line.startswith("+++"):
            continue
        text = line[1:]
        if UI_FILE.search(cur) and (not cur.endswith((".json", ".yaml", ".yml")) or CATALOG.search(cur)):
            pats = CATALOG_PATTERNS if CATALOG.search(cur) else STR_PATTERNS
            for pat in pats:
                for hit in pat.findall(text):
                    if _user_string(hit):
                        out.append({"file": cur, "line": ln, "text": hit.strip()[:200]})
        ln += 1
    seen, uniq = set(), []
    for x in out:
        k = (x["file"], x["text"])
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    if a.json:
        print(json.dumps({"since": a.since, "strings": uniq}, indent=2, ensure_ascii=False))
    else:
        print(f"{len(uniq)} new user-facing string(s) since {a.since}")
        for x in uniq:
            print(f"  {x['file']}:{x['line']}  {x['text']}")


def _rgb(v: str) -> tuple[float, float, float] | None:
    v = v.strip().lower()
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})(?:[0-9a-f]{2})?", v)
    if m:
        h = m.group(1)
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]
    m = re.fullmatch(r"rgba?\(\s*(\d+)\s*,?\s*(\d+)\s*,?\s*(\d+).*\)", v)
    if m:
        return tuple(int(x) / 255 for x in m.groups())  # type: ignore[return-value]
    return None


def contrast_ratio(fg: str, bg: str) -> float | None:
    a_, b_ = _rgb(fg), _rgb(bg)
    if a_ is None or b_ is None:
        return None
    def lum(c):
        lin = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    l1, l2 = sorted((lum(a_), lum(b_)), reverse=True)
    return round((l1 + 0.05) / (l2 + 0.05), 2)


TOKEN_LINE = [re.compile(r"^\s*\|\s*`?([\w.-]+)`?\s*\|\s*`?(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\))`?\s*\|"),
              re.compile(r"^\s*(--[\w-]+|[\w.-]+)\s*:\s*(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\))\s*;?")]
FG_NAME = re.compile(r"text|fg|foreground|on-|on_|link|icon|primary|danger|error|success|warning|accent|border|focus", re.I)
BG_NAME = re.compile(r"bg|background|surface|canvas|base|paper|page", re.I)


def cmd_contrast(store: Store, a: argparse.Namespace) -> None:
    """WCAG contrast of colour token pairs read from the UI spec (design-reviewer interprets, never computes)."""
    store.load()
    spec = Path(a.spec) if a.spec and Path(a.spec).is_absolute() else store.root / (a.spec or ".dev/design/ui-spec.md")
    if not spec.exists():
        fail(f"{spec} not found")
    tokens: dict[str, str] = {}
    for ln in spec.read_text(encoding="utf-8", errors="replace").splitlines():
        for pat in TOKEN_LINE:
            m = pat.match(ln)
            if m and _rgb(m.group(2)):
                tokens.setdefault(m.group(1).lstrip("-"), m.group(2))
                break
    if a.pairs:
        pairs = [tuple(x.split("/", 1)) for x in _csv(a.pairs) if "/" in x]
    else:
        fgs = [t for t in tokens if FG_NAME.search(t) and not BG_NAME.search(t)]
        bgs = [t for t in tokens if BG_NAME.search(t)]
        pairs = [(f, b) for f in fgs for b in bgs]
    rows = []
    for f, b in pairs:
        if f not in tokens or b not in tokens:
            rows.append({"fg": f, "bg": b, "ratio": None, "note": "token not found"})
            continue
        r = contrast_ratio(tokens[f], tokens[b])
        ui = bool(re.search(r"border|focus|icon", f, re.I))
        need = 3.0 if ui else 4.5
        rows.append({"fg": f, "bg": b, "fg_value": tokens[f], "bg_value": tokens[b], "ratio": r,
                     "required": need, "large_text_ok": r is not None and r >= 3.0, "ok": r is not None and r >= need})
    if a.json:
        print(json.dumps({"spec": str(spec), "tokens": len(tokens), "pairs": rows}, indent=2))
    else:
        print(f"{len(tokens)} colour token(s), {len(rows)} pair(s) (WCAG 2.2: 4.5 text, 3.0 large text and UI parts)")
        for r in rows:
            mark = "?" if r["ratio"] is None else ("ok " if r["ok"] else "LOW")
            print(f"  {mark} {r['fg']} on {r['bg']}: " + (f"{r['ratio']}:1 (needs {r['required']})" if r["ratio"] else r.get("note", "")))
    if a.strict and any(r["ratio"] is not None and not r["ok"] for r in rows):
        sys.exit(1)


def _int_tail(rev: str | None) -> int | None:
    m = re.search(r"(\d+)\D*$", str(rev or ""))
    return int(m.group(1)) if m else None


def cmd_deploy(store: Store, a: argparse.Namespace) -> None:
    """Record a deploy to an environment (production by default): commit, migration head, status."""
    store.load()
    if a.status not in DEPLOY_STATUS:
        fail(f"--status must be one of {', '.join(DEPLOY_STATUS)}")
    if a.milestone and a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone}")
    if a.milestone and a.env == "production" and a.status == "ok":
        gate = store.milestones()[a.milestone].get("gate", "pending")
        if gate not in ("passed", "skipped") and not any(t.get("lane") == "hotfix" for t in store.tasks().values()
                                                          if t.get("milestone") == a.milestone):
            print(f"warning: gate of {a.milestone} is {gate}; production gets one deploy per approved gate, "
                  "after the whole fix round (conventions §12)", file=sys.stderr)
    d = store.state.setdefault("deploys", {}).setdefault(a.env, {"history": []})
    rec = {"sha": a.sha, "milestone": a.milestone, "migration": a.migration, "status": a.status, "at": now()}
    pw = ((store.state.get("autonomy") or {}).get("production") or {}).get("when")
    rid = release_of(store, a.milestone) if a.milestone else None
    f = (store.state.get("flags") or {}).get(flag_name(rid)) if rid else None
    if f and a.env == "production":
        rec["flag"] = {"name": flag_name(rid), "state": f["state"]}  # what users see of it: nothing while it is off
        if pw == "per_milestone_flagged" and f["state"] == "on" and release_status(store, rid)["status"] not in ("deploying_prod", "released"):
            fail(f"{flag_name(rid)} is on before {rid} is approved; turn it off first (DS flag set {flag_name(rid)} off)")
    d["history"] = (d.get("history") or [])[-19:] + [rec]
    if a.status == "ok":
        d["current"] = rec
    store.save()
    store.log(f"deploy {a.env} {a.status} {a.sha[:7]}" + (f" migr={a.migration}" if a.migration else ""))
    store.event("deploy", scope=a.milestone or "other", env=tel.scope_token(a.env), status=a.status)
    print(f"deploy {a.env}: {a.status} ({a.sha[:7]})" + (f" · {rec['flag']['name']} {rec['flag']['state']}" if rec.get("flag") else ""))


def deploy_drift(store: Store, env: str, head_migration: str | None = None) -> str | None:
    cur = (store.state.get("deploys", {}).get(env) or {}).get("current")
    if not cur:
        return None
    parts = [f"{env.capitalize()}: {cur['sha'][:7]}" + (f" ({cur['milestone']}" if cur.get("milestone") else "") +
             (f", migr {cur['migration']}" if cur.get("migration") else "") + (")" if cur.get("milestone") else "")]
    head = _git(store, "rev-parse", "--short", "HEAD")
    if head:
        parts.append(f"HEAD {head}")
        behind = _git(store, "rev-list", "--count", f"{cur['sha']}..HEAD")
        if behind is not None and behind.isdigit():
            parts.append(f"{behind} commits behind")
    order = store.milestone_order()
    if cur.get("milestone") in order:
        passed_after = [m for m in order[order.index(cur["milestone"]) + 1:] if store.milestones()[m].get("gate") == "passed"]
        if passed_after:
            parts.append(f"{len(passed_after)} approved milestone(s) not deployed")
    hm, cm = _int_tail(head_migration), _int_tail(cur.get("migration"))
    if hm is not None and cm is not None and hm > cm:
        parts.append(f"{hm - cm} migrations behind")
    return " · ".join(parts)


# ---------------------------------------------------------------- issues (conventions.md §15)

def issues(store: Store) -> dict:
    return store.state.setdefault("issues", {})


def new_issue_id(store: Store) -> str:
    n = int(store.state.get("next_issue_id", 1))
    existing = {int(i[2:]) for i in issues(store)}
    while n in existing:
        n += 1
    store.state["next_issue_id"] = n + 1
    return f"I-{n:03d}"


def current_milestone(store: Store) -> str | None:
    """First milestone with work or a pending gate; else the last one (all passed)."""
    order = store.milestone_order()
    for m in order:
        ts = [v for v in store.tasks().values() if v["milestone"] == m]
        if store.milestones()[m].get("gate", "pending") == "pending" and ts:
            return m
    return order[-1] if order else None


def issue_event(store: Store, iid: str, transition: str) -> None:
    i = issues(store)[iid]
    store.event("issue", issue=iid, type=i.get("type"), **{"class": i.get("class")}, transition=transition,
                severity=i.get("severity"), origin=i.get("origin"))


def link_task(store: Store, iid: str, tid: str, milestone: str) -> None:
    i = issues(store)[iid]
    if tid not in i.setdefault("tasks", []):
        i["tasks"].append(tid)
    if i["status"] == "open":
        i["status"] = "scheduled"
        i["scheduled_in"] = milestone
        issue_event(store, iid, "scheduled")
    write_issues_md(store)


def issue_sync(store: Store, task: dict) -> None:
    """Move the linked issue forward when its tasks start or are all done."""
    src = str(task.get("source") or "")
    if not src.startswith("issue:"):
        return
    iid = src.split(":", 1)[1]
    i = issues(store).get(iid)
    if i is None or i["status"] in ("done", "wontfix", "duplicate"):
        return
    states = [store.tasks()[x]["status"] for x in i.get("tasks", []) if x in store.tasks()]
    if states and all(s in FINISHED for s in states) and "done" in states:
        i["status"], i["closed_at"] = "done", now()
        issue_event(store, iid, "done")
    elif task["status"] == "in_progress" and i["status"] != "in_progress":
        i["status"] = "in_progress"
        issue_event(store, iid, "in_progress")
    write_issues_md(store)


def write_issues_md(store: Store) -> None:
    rows = issues(store)
    open_ = {k: v for k, v in rows.items() if v["status"] not in ("done", "wontfix", "duplicate")}
    closed = {k: v for k, v in rows.items() if k not in open_}
    out = ["# Issues", "", "Generated by dev_state.py; edit through `/dev-kit:issue`. Classes: conventions.md §15.", "",
           "## Open", "| id | class | type | severity | effort | status | scheduled in | tasks | origin | title |", "|---|---|---|---|---|---|---|---|---|---|"]
    order = {c: n for n, c in enumerate(ISSUE_CLASSES)}
    for k, v in sorted(open_.items(), key=lambda kv: (order.get(kv[1].get("class"), 9), SEV_RANK.get(kv[1].get("severity"), 4), kv[0])):
        out.append(f"| {k} | {v.get('class')} | {v.get('type')} | {v.get('severity') or '-'} | {v.get('effort') or '-'} | {v['status']} | "
                   f"{v.get('scheduled_in') or '-'} | {', '.join(v.get('tasks', [])) or '-'} | {v.get('origin') or '-'} | {v['title'].replace('|', '/')} |")
    out += ["", "## Closed", "| id | status | closed | tasks | title |", "|---|---|---|---|---|"]
    for k, v in sorted(closed.items()):
        out.append(f"| {k} | {v['status']} | {str(v.get('closed_at') or '-')[:10]} | {', '.join(v.get('tasks', [])) or '-'} | {v['title'].replace('|', '/')} |")
    store.stage(store.dev / "issues.md", "\n".join(out) + "\n")


def check_issue_fields(itype: str | None, iclass: str | None, severity: str | None, effort: str | None, force: bool) -> None:
    if itype is not None and itype not in ISSUE_TYPES:
        fail(f"--type must be one of {', '.join(ISSUE_TYPES)}")
    if iclass is not None and iclass not in ISSUE_CLASSES:
        fail(f"--class must be one of {', '.join(ISSUE_CLASSES)}")
    if severity is not None and severity not in ISSUE_SEVERITIES:
        fail(f"--severity must be one of {', '.join(ISSUE_SEVERITIES)}")
    if effort is not None and effort not in ("S", "M", "L"):
        fail("--effort must be S, M or L")
    if (itype == "change") != (iclass == "change") and itype is not None and iclass is not None:
        fail("type change and class change go together (scope changes go through prd → review → plan)")
    if iclass == "expedite" and not force and not (itype == "bug" and severity in ("critical", "high")):
        fail("expedite (hotfix) is only for critical/high bugs in delivered work; use standard, or --force with a reason")


def check_issue_class(iclass: str | None, severity: str | None, reason: str | None) -> None:
    """§15: a low-severity item is intangible, a high/critical one is never intangible (unless --force-class "<reason>")."""
    if reason:
        return
    if iclass == "standard" and severity == "low":
        fail("class standard with severity low: low bugs, polish and debt are intangible (--class intangible), "
             'or keep standard with --force-class "<reason>"')
    if iclass == "intangible" and severity in ("high", "critical"):
        fail(f"class intangible with severity {severity}: use standard (or expedite/current for a bug), "
             'or keep intangible with --force-class "<reason>"')


def cmd_add_issue(store: Store, a: argparse.Namespace) -> None:
    store.load()
    check_issue_fields(a.type, a.cls, a.severity, a.effort, a.force)
    check_issue_class(a.cls, a.severity, a.force_class)
    origin, origin_text = issue_origin(a.origin)
    remind_on = getattr(a, "remind_on", None)
    if remind_on:
        try:
            datetime.strptime(remind_on, "%Y-%m-%d")
        except ValueError:
            fail("--remind-on must be a date, YYYY-MM-DD")
    if a.type == "reminder" and not remind_on:
        fail("a reminder needs --remind-on YYYY-MM-DD (it shows in Needs you that day, and is never pulled into a milestone)")
    iid = new_issue_id(store)
    issues(store)[iid] = {
        "title": a.title, "type": a.type, "class": a.cls, "severity": a.severity, "effort": a.effort,
        "status": "open", "affects": [x.strip() for x in (a.affects or "").split(",") if x.strip()],
        "acceptance": a.acceptance or [], "origin": origin, "tasks": [], "scheduled_in": None,
        **({"origin_text": origin_text} if origin_text else {}), **({"remind_on": remind_on} if remind_on else {}),
        "duplicate_of": None, "created_at": now(), "closed_at": None, "note": a.note, "files": _csv(getattr(a, "files", None)),
        "closed_milestones_at_creation": closed_count(store),
        **({"class_reason": a.force_class} if a.force_class else {}),
    }
    write_issues_md(store)
    store.save()
    store.log(f"add-issue {iid} ({a.type}/{a.cls}) {a.title}")
    issue_event(store, iid, "created")
    print(iid)
    print_tip(store, f"issue_created:{a.cls}", a)


def cmd_issue(store: Store, a: argparse.Namespace) -> None:
    store.load()
    i = issues(store).get(a.id)
    if i is None:
        fail(f"unknown issue {a.id}")
    check_issue_fields(None, a.cls, a.severity, a.effort, True)
    if a.cls is not None or a.severity is not None:
        check_issue_class(a.cls or i.get("class"), a.severity or i.get("severity"), a.force_class or i.get("class_reason"))
    changed = []
    for key, val in (("class", a.cls), ("severity", a.severity), ("effort", a.effort)):
        if val is not None:
            i[key] = val
            changed.append(key)
    if a.note is not None:  # notes add up (reproduced, then a link); --note "" clears them (3.33.0)
        i["note"] = f"{i['note']} · {a.note}" if a.note and i.get("note") and a.note not in i["note"] else (a.note or None)
        changed.append("note")
    if getattr(a, "files", None) is not None:
        i["files"] = _csv(a.files)
        changed.append("files")
    if a.duplicate_of:
        if a.duplicate_of not in issues(store) or a.duplicate_of == a.id:
            fail(f"unknown issue {a.duplicate_of}")
        i["duplicate_of"], i["status"], i["closed_at"] = a.duplicate_of, "duplicate", now()
        changed.append("duplicate")
    if a.status:
        if a.status not in ISSUE_STATUSES:
            fail(f"--status must be one of {', '.join(ISSUE_STATUSES)}")
        if a.status == "parked" and i["status"] in ("done", "wontfix", "duplicate"):
            fail(f"{a.id} is {i['status']}; a closed issue is not parked")
        if a.status == "parked" and i["status"] in ("scheduled", "in_progress"):
            # parked from a milestone (3.41.0): its tasks not started leave the plan; one being built must end first
            busy = [x for x in i.get("tasks") or [] if (store.tasks().get(x) or {}).get("status") == "in_progress"]
            if busy:
                fail(f"{a.id}: {', '.join(busy)} is being built; finish or block it first, then park the issue")
            for x in i.get("tasks") or []:
                tx = store.tasks().get(x)
                if tx and tx.get("status") in ("todo", "blocked"):
                    tx.update(status="dropped", blocked_reason=None, dropped_reason=f"{a.id} parked", dropped_at=now())
                    store.event("task", task=x, transition="drop", type=tx.get("type"), milestone=tx.get("milestone"))
            i["scheduled_in"] = None
        if i["status"] == "parked" and a.status not in ("open", "parked", "wontfix", "duplicate"):
            fail(f"{a.id} is parked; make it open first (it leaves parked only by your decision or a replan)")
        i["status"] = a.status
        if a.status == "parked":
            i["parked_at"] = now()
        if a.status in ("done", "wontfix", "duplicate"):
            i["closed_at"] = now()
        changed.append("status")
    if getattr(a, "schedule", None):
        m = a.schedule
        ms = store.milestones().get(m)
        if ms is None:
            fail(f"unknown milestone {m}")
        if ms.get("gate") in ("passed", "skipped"):
            fail(f"{m} is closed; schedule {a.id} in an open milestone")
        if i.get("type") == "reminder":
            fail(f"{a.id} is a reminder: it is never scheduled (it shows in Needs you on {i.get('remind_on')})")
        if i["status"] == "parked":
            i["status"] = "open"
        if i["status"] != "open":
            fail(f"{a.id} is {i['status']}; only an open or parked issue is scheduled")
        if i.get("class") in ("expedite", "change") or i.get("type") == "change":
            fail(f"{a.id} is {i.get('class')}: it goes through /dev-kit:issue {a.id} (hotfix lane or the PRD)")
        info = buffer_info(store, m)
        if info["free"] <= 0 and not a.force_buffer:
            fail(f"the issue buffer of {m} is full ({info['used']} of {info['capacity']}); --force-buffer to go over it")
        tid = task_for_issue(store, a.id, m, None)
        if ms.get("frozen_at"):
            store.tasks()[tid]["scope_after_freeze"] = True
        changed.append(f"scheduled in {m} as {tid}")
    if a.link:
        if a.link not in store.tasks():
            fail(f"unknown task {a.link}")
        store.tasks()[a.link]["source"] = f"issue:{a.id}"
        link_task(store, a.id, a.link, store.tasks()[a.link]["milestone"])
        changed.append("link")
    write_issues_md(store)
    store.save()
    if changed:
        store.log(f"issue {a.id} " + ", ".join(changed))
        issue_event(store, a.id, i["status"] if "status" in changed or "duplicate" in changed else "updated")
    print(f"{a.id} [{i['class']}/{i['type']}] {i['status']}: {i['title']}" + (f" · tasks {', '.join(i['tasks'])}" if i["tasks"] else ""))


def planned_count(store: Store, m: str) -> int:
    return sum(1 for v in store.tasks().values() if v["milestone"] == m and not str(v.get("source") or "").startswith("issue:"))


def queue(store: Store, classes: tuple[str, ...]) -> list[str]:
    q = [k for k, v in issues(store).items() if pullable(v) and v.get("class") in classes]
    return sorted(q, key=lambda k: (CLASS_RANK.get(issues(store)[k]["class"], 5), SEV_RANK.get(issues(store)[k].get("severity"), 4),
                                    issues(store)[k]["created_at"], k))


def task_for_issue(store: Store, iid: str, milestone: str, lane: str | None) -> str:
    i = issues(store)[iid]
    ttype = "fix" if i["type"] == "bug" else ("chore" if i.get("class") == "intangible" else "feature")
    acc = i.get("acceptance") or [f"{iid} resolved: {i['title']}"]
    notes = f"start with a failing regression test that reproduces {iid}" if i["type"] == "bug" else f"cover the change with tests; see {iid}"
    tid = store.new_task_id()
    t = {"title": i["title"], "milestone": milestone, "type": ttype, "status": "todo", "deps": [], "acceptance": acc,
         "test_notes": notes, "files": list(i.get("files") or []), "commit": None, "blocked_reason": None, "source": f"issue:{iid}",
         "started_at": None, "done_at": None}
    if lane:
        t["lane"] = lane
    store.tasks()[tid] = t
    append_task_to_plan(store, store.dev / "plan.md", milestone, store.milestones()[milestone]["title"], tid, t)
    link_task(store, iid, tid, milestone)
    return tid


def buffer_info(store: Store, m: str) -> dict:
    pct = int(store.state.get("autonomy", {}).get("issue_buffer_pct", DEFAULT_AUTONOMY["issue_buffer_pct"]))
    floor = int(queue_cfg(store.state)["buffer_floor"]) if pct > 0 else 0
    cap = max(floor, -(-planned_count(store, m) * pct // 100))  # ceil, never below the floor (§15)
    used = sum(1 for v in store.tasks().values() if v["milestone"] == m and str(v.get("source") or "").startswith("issue:")
               and v.get("lane") not in ("hotfix", "cooldown"))
    return {"milestone": m, "pct": pct, "capacity": cap, "used": used, "free": max(0, cap - used)}


def cmd_pull_issues(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if a.milestone not in store.milestones():
        fail(f"unknown milestone {a.milestone} (issues never create milestones)")
    if frozen(store, a.milestone):
        print(f"{a.milestone} is frozen since its QA began: no issue is pulled into it (the queue waits for the next milestone)")
        return
    info = buffer_info(store, a.milestone)
    picked = queue(store, ("standard", "intangible"))[: info["free"]]
    created = []
    if not a.dry_run:
        for iid in picked:
            created.append((iid, task_for_issue(store, iid, a.milestone, None)))
        store.save()
        store.log(f"pull-issues {a.milestone}: " + (", ".join(f"{i}->{t}" for i, t in created) or "none"))
        store.event("issue", transition="pulled", issue=None)
    print(f"{a.milestone} buffer {info['pct']}%: capacity {info['capacity']} · used {info['used']} · "
          + ("would pull" if a.dry_run else "pulled") + f" {len(picked)}" + (": " + ", ".join(picked) if picked else ""))
    for iid, tid in created:
        print(f"  {iid} -> {tid} {issues(store)[iid]['title']}")
    left = len(queue(store, ("standard", "intangible")))
    if left:
        print(f"  {left} issue(s) stay in the queue for the next milestones")
    print_tip(store, "milestone_start", a)


def cmd_cooldown(store: Store, a: argparse.Namespace) -> None:
    store.load()
    cd = {**DEFAULT_AUTONOMY["cooldown"], **store.state.get("autonomy", {}).get("cooldown", {})}
    if not cd.get("enabled"):
        print("cool-down is off (autonomy.cooldown.enabled = false)")
        print_tip(store, "gate_passed", a)
        return
    order = store.milestone_order()
    if a.milestone not in order:
        fail(f"unknown milestone {a.milestone}")
    if store.milestones()[a.milestone].get("gate") not in ("passed", "skipped"):
        fail(f"cool-down runs after the gate of {a.milestone} passes")
    nxt = order[order.index(a.milestone) + 1] if order.index(a.milestone) + 1 < len(order) else None
    if nxt is None:
        print("no next milestone: the queue waits for the next cycle (plan it with /dev-kit:plan)")
        return
    if frozen(store, nxt):
        print(f"{nxt} is frozen (its QA began): the cool-down takes nothing into it")
        return
    already = sum(1 for v in store.tasks().values() if v["milestone"] == nxt and v.get("lane") == "cooldown")
    room = max(0, int(cd.get("max_tasks", 5)) - already)
    small = [k for k in queue(store, ("standard", "intangible"))
             if issues(store)[k].get("effort") == "S" and issues(store)[k].get("severity") in (None, "low", "medium")][:room]
    created = []
    if not a.dry_run:
        for iid in small:
            created.append((iid, task_for_issue(store, iid, nxt, "cooldown")))
        store.save()
        store.log(f"cooldown {a.milestone}->{nxt}: " + (", ".join(f"{i}->{t}" for i, t in created) or "none"))
    print(f"cool-down after {a.milestone}: " + ("would take" if a.dry_run else "took") + f" {len(small)} small issue(s) into {nxt} (lane cooldown, audited in its qa)")
    for iid, tid in created:
        print(f"  {iid} -> {tid} {issues(store)[iid]['title']}")


def deferred_findings(store: Store) -> list[dict]:
    out = []
    for base in ("qa", "reviews"):
        root = store.dev / base
        if not root.exists():
            continue
        for scope_dir in sorted(p for p in root.iterdir() if p.is_dir()):
            rounds = sorted(scope_dir.glob("findings-round-*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
            if not rounds:
                continue
            try:
                data = json.loads(rounds[-1].read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            items = (data.get("deferred") or []) if isinstance(data, dict) else []
            items += [{**f, "disputed": True} for f in ((data.get("disputed") or []) if isinstance(data, dict) else [])]  # §7
            items += [f for f in ((data.get("findings") or []) if isinstance(data, dict) else data)
                      if isinstance(f, dict) and str(f.get("severity")) in ("medium", "low")]
            for f in items:
                if isinstance(f, dict) and not f.get("legacy") and f.get("status") != "closed":
                    out.append({"scope": scope_dir.name, "id": f.get("id"), "severity": f.get("severity"), "title": f.get("title"),
                                **({"disputed": True} if f.get("disputed") else {})})
    return out


def queue_needs(store: Store) -> list[dict]:
    """Needs-you items about the issue queue (§15): the queue above its limit (with the draft of a milestone of the
    queue, sent only by the user) and issues aging without being scheduled. Nothing here changes the plan."""
    cfg = queue_cfg(store.state)
    iss = issues(store)
    waiting = [k for k, v in iss.items() if v["status"] in ("open", "scheduled") and v.get("type") != "reminder"]
    remaining = sum(1 for v in store.tasks().values() if v["status"] not in FINISHED)
    out: list[dict] = []
    over_pct = remaining and len(waiting) * 100 > cfg["limit_pct_remaining"] * remaining
    if len(waiting) > cfg["limit"] or (waiting and over_pct):
        size_max = int(((store.state.get("autonomy") or {}).get("milestone_size") or {}).get("max", 12))
        pick = [k for k in queue(store, ("standard", "intangible"))][:size_max]
        pick.sort(key=lambda k: (SEV_RANK.get(iss[k].get("severity"), 4), iss[k]["created_at"], k))
        nxt = next_ids(store, "milestone", 1)[0]
        out.append({"kind": "queue_over_limit", "count": len(waiting), "limit": cfg["limit"],
                    "limit_pct_remaining": cfg["limit_pct_remaining"], "remaining_tasks": remaining,
                    "milestone": nxt, "issues": pick,
                    "draft": {"ops": [{"op": "new_milestone", "milestone": nxt, "title": "Issues"}]
                              + [{"op": "schedule_issue", "issue": k, "milestone": nxt, "force": True} for k in pick]}})
    md = maintenance_draft(store)
    if md and not any(n["kind"] == "queue_over_limit" for n in out):
        out.append({"kind": "maintenance_ready", "count": len(md["issues"]) + len(md["left"]), "milestone": md["milestone"],
                    "release": md["release"], "issues": md["issues"]})
    closed = [v.get("passed_at") for v in store.milestones().values() if v.get("gate") in ("passed", "skipped")]
    today = _clock().strftime("%Y-%m-%d")
    for k, v in sorted(iss.items()):
        if v.get("type") == "reminder":
            if v["status"] == "open" and str(v.get("remind_on") or "9999") <= today:
                out.append({"kind": "reminder_due", "issue": k, "remind_on": v.get("remind_on"), "actions": ["done", "park"]})
            continue
        if v["status"] != "open" or v.get("class") in ("expedite", "change"):
            continue
        base = v.get("closed_milestones_at_creation")
        age = (len(closed) - int(base)) if isinstance(base, int) else sum(1 for p in closed if p and str(p) > str(v.get("created_at")))
        if age >= cfg["aging_milestones"]:
            out.append({"kind": "issue_aging", "issue": k, "milestones": age, "actions": ["schedule_next", "park", "wontfix"]})
    return out


def backlog_data(store: Store) -> dict:
    ts = store.tasks()
    iss = issues(store)
    cur = current_milestone(store)
    hot_open = [k for k, v in ts.items() if v.get("lane") == "hotfix" and v["status"] not in FINISHED]
    hot_in_cur = sum(1 for v in ts.values() if v.get("lane") == "hotfix" and v["milestone"] == cur)
    q = {c: [k for k, v in iss.items() if pullable(v) and v.get("class") == c] for c in ISSUE_CLASSES}
    pending = {}
    for m in store.milestone_order():
        rows = [{"task": k, "status": v["status"], "type": v["type"], "lane": v.get("lane"), "title": v["title"],
                 "issue": str(v.get("source") or "")[6:] if str(v.get("source") or "").startswith("issue:") else None,
                 "blocked_reason": v.get("blocked_reason")}
                for k, v in sorted(ts.items(), key=lambda kv: int(kv[0][2:])) if v["milestone"] == m and v["status"] not in FINISHED]
        if rows:
            pending[m] = rows
    nxt = next((m for m in store.milestone_order() if store.milestones()[m].get("gate", "pending") == "pending"), None)
    warnings = [n] if (n := presence_notice(store.state)) else []
    if hot_in_cur > 2:
        warnings.append(f"{hot_in_cur} hotfixes in {cur}: expedite is being overused")
    deploy = [d for env in sorted(store.state.get("deploys") or {}) if (d := deploy_drift(store, env))]
    return {
        "current_milestone": cur, "hotfix_open": hot_open, "brownfield": store.state.get("brownfield"),
        "issues": {k: {**{f: v.get(f) for f in ("title", "type", "class", "severity", "effort", "status", "scheduled_in", "tasks", "created_at", "origin", "note")}}
                   for k, v in iss.items() if v["status"] not in ("done", "wontfix", "duplicate")},
        "queue": q, "buffer": buffer_info(store, nxt) if nxt else None,
        "tasks": pending, "open_questions": count_open_questions(store),
        "deferred_findings": deferred_findings(store), "deploy": deploy,
        "leftover_processes": len(leftover_pids(store)), "warnings": warnings,
        "needs": all_needs(store), "parked": [k for k, v in iss.items() if v["status"] == "parked"],
        "debt": debt_counts(store),
        "paused": {k: v["blocked_by"] for k, v in store.tasks().items() if v.get("status") == "blocked" and v.get("blocked_by")},
    }


def cmd_backlog(store: Store, a: argparse.Namespace) -> None:
    store.load()
    d = backlog_data(store)
    if a.json:
        if getattr(a, "fields", None):  # only what the caller needs: the whole backlog is long (3.34.0)
            want = _csv(a.fields)
            bad = [k for k in want if k not in d]
            if bad:
                fail(f"unknown field(s) {', '.join(bad)}; one of {', '.join(d)}")
            d = {k: d[k] for k in want}
        print(json.dumps(d, indent=2, ensure_ascii=False))
        return
    sec = a.section
    if sec in (None, "issues"):
        print(f"Hotfix open: {', '.join(d['hotfix_open']) or 'none'}")
        for c in ISSUE_CLASSES:
            ids = d["queue"][c]
            if ids:
                print(f"Queue {c}: " + ", ".join(f"{i} ({d['issues'][i].get('severity') or '-'}) {d['issues'][i]['title']}" for i in ids))
        sched = [k for k, v in d["issues"].items() if v["status"] in ("scheduled", "in_progress")]
        if sched:
            print("Scheduled: " + ", ".join(f"{k}→{d['issues'][k]['scheduled_in']}" for k in sched))
        if d["buffer"]:
            b = d["buffer"]
            print(f"Buffer {b['milestone']}: {b['used']}/{b['capacity']} used ({b['pct']}%)")
    if sec in (None, "tasks"):
        for m, rows in d["tasks"].items():
            print(f"{m}: " + ", ".join(f"{r['task']}{'[' + r['lane'] + ']' if r['lane'] else ''} {r['status']}" for r in rows))
    if sec in (None, "questions") and d["open_questions"]:
        print(f"Open questions / parked: {d['open_questions']} (resolve with /dev-kit:interview --gaps)")
    if sec in (None, "findings") and d["deferred_findings"]:
        print(f"Deferred findings: {len(d['deferred_findings'])} (promote with /dev-kit:issue --from <F-id> <scope>)")
    if sec in (None, "deploy") and d["deploy"]:
        for line in d["deploy"]:
            print(line)
    for w in d["warnings"]:
        print(f"! {w}")
    print_tip(store, "expedite_overuse" if d["warnings"] else "backlog", a)


# ---------------------------------------------------------------- tips (shared/tips.json)

TIPS_PATH = Path(__file__).resolve().parents[1] / "shared" / "tips.json"


def load_tips() -> list[dict]:
    try:
        return json.loads(TIPS_PATH.read_text(encoding="utf-8")).get("tips", [])
    except (OSError, json.JSONDecodeError):
        return []


def pick_tip(store: Store, context: str) -> dict | None:
    """English text only (kit files are English); the skill showing it translates to the user's language."""
    mode = store.state.get("autonomy", {}).get("tips", "on")
    if mode == "off":
        return None
    seen_path = store.dev / "tips-seen.json"
    try:
        seen = json.loads(seen_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        seen = {}
    cands = [t for t in load_tips() if t.get("context") == context or (":" in context and t.get("context") == context.split(":")[0])]
    if mode != "always":
        cands = [t for t in cands if seen.get(t["id"], 0) < 2]
    if not cands:
        return None
    tip = min(cands, key=lambda t: (seen.get(t["id"], 0), t["id"]))
    seen[tip["id"]] = seen.get(tip["id"], 0) + 1
    atomic_write(seen_path, json.dumps(seen, indent=1) + "\n")
    store.event("tip", tip=tip["id"], context=context)
    return {"id": tip["id"], "text": tip.get("en"), "command": tip.get("command")}


def print_tip(store: Store, context: str, a: argparse.Namespace | None = None) -> None:
    if a is not None and getattr(a, "json", False):
        return
    tip = pick_tip(store, context)
    if tip:
        print(f"💡 {tip['text']}")


def cmd_tip(store: Store, a: argparse.Namespace) -> None:
    store.load()
    tip = pick_tip(store, a.context)
    if a.json:
        print(json.dumps(tip, ensure_ascii=False))
    elif tip:
        print(f"💡 {tip['text']}")


def cmd_tips(store: Store, a: argparse.Namespace) -> None:
    store.load()
    if a.reset:
        (store.dev / "tips-seen.json").unlink(missing_ok=True)
        print("tips reset: every tip can show again")
        return
    for tp in load_tips():
        print(f"[{tp['context']}] {tp.get('en')}")


REVIEW_VALUES = {"pass", "fail", "pending", "n/a"}


# ------------------------------------------------------------------ artifact dependencies (conventions.md §7)
# Each planning artifact is derived from the ones listed; when an upstream changes after an artifact was produced
# (`artifact mark`), the artifact is stale and must be refreshed before any review that reads it runs.
ARTIFACT_FILES = {
    "brief": ["brief.md"],
    "prd": ["prd.md", "prd/*.md"],
    "architecture": ["architecture.md"],
    "ux": ["design/ux-flows.md"],
    "ui": ["design/ui-spec.md"],
    "plan": ["plan.md"],
}
ARTIFACT_DEPS = {
    "brief": [],
    "prd": ["brief"],
    "architecture": ["prd"],
    "ux": ["prd", "architecture"],
    "ui": ["ux"],
    "plan": ["prd", "architecture", "ux", "ui"],
}
REVIEW_ARTIFACTS = {"prd": ["prd"], "design": ["ux", "ui"], "plan": ["plan"]}
ARTIFACT_PRODUCER = {"brief": "interview", "prd": "prd", "architecture": "architecture", "ux": "ux", "ui": "ui", "plan": "plan replan"}
# Header lines that change without changing the content (conventions.md §8 header: date, status).
_VOLATILE = re.compile(r"^\W*(date|status|updated|last updated|revision|rev)\W*\s*[:=]", re.I)


def artifact_paths(store: Store, name: str) -> list[Path]:
    out: list[Path] = []
    for pat in ARTIFACT_FILES[name]:
        out += sorted(store.dev.glob(pat)) if "*" in pat else ([store.dev / pat] if (store.dev / pat).exists() else [])
    return out


_DEP_LINE = re.compile(r"^-\s+(deps|dep_reasons):")


def _without_risk(body: list[str]) -> list[str]:
    """A plan without its risk fields (risk, complexity, uncertainty, risk_reasons and its sub-items, opportunity, tier):
    `set-risk` changes how a task is routed, not its scope, so it keeps the plan review valid (3.33.0)."""
    out, skip = [], False
    for ln in body:
        m = FIELD_RE.match(ln)
        if m:
            skip = m.group(1) in risk.RISK_FIELDS
        elif skip and not re.match(r"^\s{2,}-\s", ln):
            skip = False
        if not skip:
            out.append(ln)
    return out


def artifact_hash(store: Store, name: str, legacy: bool = False) -> str | None:
    """The artifact's content hash. `legacy` is the hash before 3.33.0 (risk fields included), so a review recorded
    then still matches after the upgrade."""
    paths = artifact_paths(store, name)
    if not paths:
        return None
    h = hashlib.sha256()
    for path in paths:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        body = [ln.rstrip() for i, ln in enumerate(lines) if not (i < 12 and _VOLATILE.match(ln))]
        if name == "plan":  # dependency-only edits are not scope: they keep the plan review valid
            body = [ln for ln in body if not _DEP_LINE.match(ln)]
            if not legacy:
                body = _without_risk(body)
        h.update(path.relative_to(store.dev).as_posix().encode() + b"\0" + "\n".join(body).strip().encode() + b"\0")
    return h.hexdigest()[:16]


def stale_report(store: Store) -> dict:
    """Which artifacts are stale (an upstream changed after they were marked, directly or through a stale
    upstream), which passed reviews no longer match their artifact, and which artifacts are not tracked yet."""
    recs = store.state.get("artifacts") or {}
    cur = {n: artifact_hash(store, n) for n in ARTIFACT_FILES}
    direct: dict[str, list[str]] = {}
    untracked = []
    for n in ARTIFACT_FILES:
        if cur[n] is None:
            continue
        r = recs.get(n)
        if not r:
            untracked.append(n)
            continue
        ups = r.get("upstream") or {}
        why = [d for d in ARTIFACT_DEPS[n] if cur.get(d) is not None and ups.get(d) != cur[d]
               and not (d == "plan" and ups.get(d) == artifact_hash(store, d, legacy=True))]
        if why:
            direct[n] = why
    stale: dict[str, list[str]] = {}
    for n in ARTIFACT_FILES:  # declaration order is topological
        if cur[n] is None or n in untracked:
            continue
        why = [f"{d} changed" for d in direct.get(n, [])]
        why += [f"{d} is stale" for d in ARTIFACT_DEPS[n] if d in stale and f"{d} changed" not in why]
        if why:
            stale[n] = why
    reviews = []
    # Once a task is done, dev_state.py itself appends fix and issue tasks to plan.md: a passed plan review is no
    # longer re-checked against the file (a stale upstream still makes plan.md stale, above). PRD and design reviews
    # are always checked, so a scope change during construction reopens them (conventions.md §19).
    built = any(v.get("status") == "done" for v in store.tasks().values())
    for rname, arts in REVIEW_ARTIFACTS.items():
        r = (store.state.get("reviews") or {}).get(rname) or {}
        if r.get("verdict") == "pass" and r.get("stale_reason"):
            reviews.append({"review": rname, "changed": list(arts), "stale_artifacts": [], "reason": r["stale_reason"]})
            continue
        if built and rname == "plan":
            continue
        if r.get("verdict") != "pass" or not r.get("hashes"):
            continue
        changed = [x for x in arts if cur.get(x) is not None and r["hashes"].get(x) != cur[x]
                   and not (x == "plan" and r["hashes"].get(x) == artifact_hash(store, x, legacy=True))]
        upstream = sorted({x for x in arts if x in stale})
        if changed or upstream:
            reviews.append({"review": rname, "changed": changed, "stale_artifacts": upstream})
    order = [n for n in ARTIFACT_FILES if n in stale]
    return {"stale": [{"artifact": n, "because": stale[n], "refresh_with": ARTIFACT_PRODUCER[n]} for n in order],
            "reviews": reviews, "untracked": untracked}


def cmd_artifact(store: Store, a: argparse.Namespace) -> None:
    store.load()
    names = list(ARTIFACT_FILES) if a.name == "all" else [a.name]
    if a.name != "all" and a.name not in ARTIFACT_FILES:
        fail(f"unknown artifact {a.name}; one of {', '.join(ARTIFACT_FILES)}, all")
    recs = store.state.setdefault("artifacts", {})
    marked = []
    for n in names:
        h = artifact_hash(store, n)
        if h is None:
            if a.name != "all":
                fail(f"artifact {n} does not exist yet (.dev/{ARTIFACT_FILES[n][0]})")
            continue
        recs[n] = {"hash": h, "at": now(),
                   "upstream": {d: artifact_hash(store, d) for d in ARTIFACT_DEPS[n] if artifact_hash(store, d)}}
        if a.note:
            recs[n]["note"] = a.note[:200]
        marked.append(n)
    store.save()
    store.log(f"artifact mark {', '.join(marked) or '-'}" + (f" ({a.note})" if a.note else ""))
    print(f"marked: {', '.join(marked) or 'nothing'}")


def cmd_stale(store: Store, a: argparse.Namespace) -> None:
    store.load()
    rep = stale_report(store)
    if a.json:
        print(json.dumps(rep, indent=2))
    else:
        if not rep["stale"] and not rep["reviews"]:
            print("stale: nothing" + (f" (not tracked yet: {', '.join(rep['untracked'])}; run `artifact mark all` once)" if rep["untracked"] else ""))
        for it in rep["stale"]:
            print(f"stale: {it['artifact']} ({'; '.join(it['because'])}) -> refresh with {it['refresh_with']}, or `artifact mark {it['artifact']} --note \"no impact: ...\"`")
        for it in rep["reviews"]:
            print(f"review {it['review']}: passed on an older version ({', '.join(it['changed'] + it['stale_artifacts'])}) -> re-run review {it['review']}")
    if a.strict and (rep["stale"] or rep["reviews"]):
        sys.exit(1)


def xref_report(store: Store) -> dict:
    """Deterministic cross-document checks the producing skills run before a review (shared/prompts/self-check.md)."""
    def read(paths: list[Path]) -> str:
        return "\n".join(x.read_text(encoding="utf-8", errors="replace") for x in paths)
    problems: list[dict] = []
    prd = read(artifact_paths(store, "prd"))
    defined, inactive = set(), set()
    for ln in prd.splitlines():
        m = re.match(rf"^\s*(?:[-*]|\d+\.)\s*\**({dids.AC})\b", ln)
        if not m:
            continue
        defined.add(m.group(1))
        low = ln.lower()
        if "superseded" in low or "~~" in ln or re.search(r"\[\s*existing\s*\]|\(existing\)|`existing`", low):
            inactive.add(m.group(1))
    tasks = {k: v for k, v in store.tasks().items() if v.get("status") != "dropped"}
    planned: dict[str, list[str]] = {}
    for tid, t in tasks.items():
        for item in t.get("acceptance") or []:
            for ac in re.findall(rf"\b{dids.AC}\b", str(item)):
                planned.setdefault(ac, []).append(tid)
        for d in t.get("deps") or []:
            if d not in store.tasks():
                problems.append({"check": "dep_unknown", "id": tid, "detail": f"depends on {d}, which does not exist"})
    for tid, t in tasks.items():
        for c in t.get("consumes") or []:
            if c in store.tasks() and not store.tasks()[c].get("contract"):
                problems.append({"check": "contract_missing", "id": tid, "detail": f"consumes {c}, which declares no contract"})
    notes: list[str] = []
    pending = {k: v for k, v in tasks.items() if v.get("status") in ("todo", "blocked")}
    for tid, t in pending.items():
        if t.get("risk") not in ("low", "medium"):
            continue
        try:
            info = risk.task_tier(store, tid)
        except Exception:  # noqa: BLE001
            continue
        objective = [s for s in info["reasons"] if s["signal"] not in ("planner_high", "complex", "downgrade_ok")]
        obj_score = sum(s["weight"] for s in objective)
        objective_tier = risk.tier_of_score(obj_score)
        if (t["risk"] == "low" and risk.TIERS.index(objective_tier) >= 2) or (t["risk"] == "medium" and objective_tier == "quality"):
            problems.append({"check": "risk_disagrees", "id": tid,
                             "detail": f"plan says risk {t['risk']} but objective signals give {objective_tier} "
                                       f"({', '.join(s['signal'] for s in objective)})"})
    unjust = unjustified_deps(store.tasks())
    for tid, d in unjust:
        notes.append(f"unjustified_dep: {tid} depends on {d} with no consumes, no common file, not shared and no dep_reasons entry "
                     "(remove the dependency, or add consumes or dep_reasons)")
    try:
        denied = {k: n for k, n in tel.fence_denials(tel.read_events(store.dev)[0]).items() if dids.is_id("task", k)}
        for tid, n in sorted(denied.items()):
            notes.append(f"fence_denied: {tid} was denied {n} edit(s) outside its files (its files: may be incomplete; "
                         "plan the next tasks of that area with the files they really touch)")
    except (OSError, ValueError):
        pass
    paths = critical_paths(store.tasks())
    for mid, e in paths.items():
        if e["tasks"] >= 3 and e["critical_path"] * 2 > e["tasks"]:
            notes.append(f"critical_path: {mid} has a chain of {e['critical_path']} of {e['tasks']} tasks ({' -> '.join(e['chain'])})")
    without = [k for k, v in pending.items() if not risk.has_planner_fields(v)]
    if without:
        notes.append(f"{len(without)} pending task(s) without risk fields (run plan --annotate-risk to add them)")
    acn = lambda x: int(x.split("-")[1])  # noqa: E731
    if defined and tasks:
        for ac in sorted(defined - inactive - set(planned), key=acn):
            problems.append({"check": "ac_unplanned", "id": ac, "detail": "AC in the PRD with no task"})
    if prd:
        for ac in sorted(set(planned) - defined, key=acn):
            problems.append({"check": "ac_unknown", "id": ac, "detail": f"cited by {', '.join(planned[ac])} but not defined in the PRD"})
    ux = read(artifact_paths(store, "ux"))
    ui = read(artifact_paths(store, "ui"))
    if ux and ui:
        screens = {}
        for ln in ux.splitlines():
            m = re.match(rf"^\s*\|\s*({dids.SCREEN})\s*\|", ln)
            if m:
                screens[m.group(1)] = "existing" in ln.lower().split("|")[-2] if ln.count("|") > 2 else False
        specced = set(re.findall(rf"^#{{2,4}}\s*({dids.SCREEN})\b", ui, flags=re.M))
        for sid in sorted(screens):
            if not screens[sid] and sid not in specced:
                problems.append({"check": "screen_unspecified", "id": sid, "detail": "screen in ux-flows.md with no section in ui-spec.md"})
        for sid in sorted(specced - set(screens)):
            problems.append({"check": "screen_unknown", "id": sid, "detail": "section in ui-spec.md for a screen not in the ux-flows.md inventory"})
    dec = store.dev / "decisions.md"
    adrs = set(re.findall(rf"^#{{2,4}}\s*({dids.ADR})\b", dec.read_text(encoding="utf-8", errors="replace"), flags=re.M)) if dec.exists() else set()
    cited: dict[str, set[str]] = {}
    for n in ("prd", "architecture", "ux", "ui", "plan"):
        for adr in re.findall(rf"\b{dids.ADR}\b", read(artifact_paths(store, n))):
            cited.setdefault(adr, set()).add(n)
    for adr in sorted(set(cited) - adrs, key=acn):
        problems.append({"check": "adr_unknown", "id": adr, "detail": f"cited in {', '.join(sorted(cited[adr]))} but not in decisions.md"})
    counts: dict[str, int] = {}
    for x in problems:
        counts[x["check"]] = counts.get(x["check"], 0) + 1
    return {"problems": problems, "counts": counts, "notes": notes,
            "unjustified_deps": [{"task": t, "dep": d} for t, d in unjust], "critical_path": paths,
            "acs": {"defined": len(defined), "inactive": len(inactive), "planned": len(set(planned) & defined)}}


def cmd_xref(store: Store, a: argparse.Namespace) -> None:
    store.load()
    rep = xref_report(store)
    if a.json:
        print(json.dumps(rep, indent=2))
    else:
        acs = rep["acs"]
        print(f"xref: {len(rep['problems'])} problem(s) · ACs {acs['planned']}/{acs['defined'] - acs['inactive']} planned")
        for x in rep["problems"]:
            print(f"  {x['check']}: {x['id']} - {x['detail']}")
        for mid, e in (rep.get("critical_path") or {}).items():
            print(f"  {mid}: {e['tasks']} task(s), critical path {e['critical_path']}")
        for x in rep.get("notes") or []:
            print(f"  note: {x}")
    if a.strict and rep["problems"]:
        sys.exit(1)


def record_review_sections(store: Store, target: str) -> dict | None:
    """Record the sections of a document review round in the ledger (ok, or findings where a finding's line falls),
    with the context the round's `ledger sections` used: a skipped `record-sections` left no record, and the next
    round listed all 146 sections as changed (3.41.0)."""
    ctx = _read_json(store.dev / "reviews" / target / "sections-context.json")
    files = ctx.get("files") or [f".dev/{x}" for n in REVIEW_ARTIFACTS.get(target, []) for x in ARTIFACT_FILES[n] if "*" not in x]
    lines: dict[str, list[int]] = {}
    fpath = store.dev / "reviews" / target / "findings.json"
    if fpath.exists():
        with contextlib.suppress(SystemExit):
            for ref in _finding_refs(store, [str(fpath)]):
                if isinstance(ref.get("line"), int):
                    lines.setdefault(_norm_rel(store, ref["file"]), []).append(ref["line"])
    try:
        return led.section_record(store.dev, store.root, target, files, ctx.get("context") or [], ctx.get("salt") or [], lines)
    except (OSError, ValueError):
        return None


def cmd_review(store: Store, a: argparse.Namespace) -> None:
    """Record the outcome of a pre-implementation or documentation review (prd, design, plan, docs, ...)."""
    store.load()
    if a.value not in REVIEW_VALUES:
        fail(f"review value must be one of {', '.join(sorted(REVIEW_VALUES))}")
    if a.value == "n/a" and not a.note:
        fail(f"review {a.name} n/a needs --note with the reason (e.g. 'no new UI in this project')")
    reviews = store.state.setdefault("reviews", {})
    r = reviews.setdefault(a.name, {"rounds": 0})
    if a.value == "n/a":
        r.pop("score", None)
    if a.value == "pass":
        minimum = quality_cfg(store)["review_min_overall"]
        if a.score is None and not a.force:
            fail(f"review {a.name} cannot pass without --score (cut-off {minimum})")
        if a.score is not None and a.score < minimum and not a.force:
            fail(f"score {a.score} is below the review cut-off {minimum}; revise the artifact and re-run review")
        if a.force and (a.note or "").startswith("policy:"):
            check_policy_force(store, "review", a.name, a.scores)
    r["verdict"] = a.value
    r.pop("stale_reason", None)
    if a.score is not None:
        r["score"] = a.score
    if a.note:
        r["note"] = a.note
    if a.force and a.value == "pass":
        r["forced"] = True
    if a.value == "pass" and a.name in REVIEW_ARTIFACTS:
        r["hashes"] = {x: artifact_hash(store, x) for x in REVIEW_ARTIFACTS[a.name] if artifact_hash(store, x)}
    if a.value in ("pass", "fail") and a.name in REVIEW_ARTIFACTS:
        # the version reviewed as git and shasum know it (the hashes above are normalized and match no file), so the
        # previous reviewed version can be found again (3.41.0)
        r["reviewed_sha"] = _git(store, "rev-parse", "HEAD")
        r["files_sha256"] = {str(p.relative_to(store.root)): hashlib.sha256(p.read_bytes()).hexdigest()
                             for n in REVIEW_ARTIFACTS[a.name] for p in artifact_paths(store, n)}
    if a.count_run:
        # one count with the round folders the skill made (raw/round-<n>): they disagreed when a run was not counted
        rdir = store.dev / "reviews" / a.name / "raw"
        folders = [int(m.group(1)) for d in (rdir.glob("round-*") if rdir.is_dir() else []) if (m := re.fullmatch(r"round-(\d+)", d.name))]
        r["rounds"] = max(int(r.get("rounds", 0)) + 1, max(folders, default=0))
        if a.value in ("pass", "fail") and a.name in REVIEW_ARTIFACTS:
            record_review_sections(store, a.name)
    r["at"] = now()
    cp = open_checkpoint(store, a.name) if a.value == "pass" and a.name in CHECKPOINT_TARGETS else None
    store.save()
    if cp:
        store.event("checkpoint", target=a.name, transition="open", round=cp.get("round"))
    store.event("review", scope=tel.scope_token(a.name), value="na" if a.value == "n/a" else a.value, score=a.score, round=r.get("rounds", 0),
                forced=bool(a.force and a.value == "pass"),
                force_source=("policy" if (a.note or "").startswith("policy:") else "user") if a.force and a.value == "pass" else None)
    store.log(f"review {a.name} {a.value}" + (f" score={a.score}" if a.score is not None else ""))
    print(f"review {a.name}: {a.value}" + (f" (score {a.score})" if a.score is not None else "") + f" · rounds {r['rounds']}")
    if cp:
        print(f"checkpoint {a.name}: waiting for the user's confirmation ({CHECKPOINT_TITLE[a.name]}: "
              f"the user answers in Claude Code with /dev-kit:review {a.name}, never on the board; record it with `checkpoint confirm {a.name}` after they say so); " + ("no milestone that has not started begins before it"
                                                                           if a.name == "plan" else "architecture waits for it"))
        queue_notice(store, f"dev-kit: {CHECKPOINT_TITLE[a.name]} waits for you")
    if a.value == "pass" and a.name == "plan":
        paused = sorted((k for k, v in store.tasks().items() if v.get("status") == "blocked" and v.get("blocked_by")), key=lambda k: int(k[2:]))
        if paused:
            print("paused by a scope change: " + ", ".join(f"{k} ({store.tasks()[k]['blocked_by']})" for k in paused)
                  + "; the replan resolves each one: `unblock T-nnn` (still valid) or `drop T-nnn --reason`")


# ---------------------------------------------------------------- human checkpoints on the PRD and the plan (§19)
CHECKPOINT_TARGETS = ("prd", "plan")
CHECKPOINT_TITLE = {"prd": "Confirm PRD", "plan": "Confirm plan"}
CHECKPOINT_DOC = {"prd": "prd.md", "plan": "plan.md"}


def checkpoints(store: Store) -> dict:
    return store.state.setdefault("checkpoints", {})


def open_checkpoint(store: Store, target: str) -> dict | None:
    """A passed review of the PRD or the plan opens its checkpoint, unless the same version was already confirmed."""
    ver = artifact_hash(store, target)
    cp = checkpoints(store).get(target)
    if cp and cp.get("status") == "confirmed" and cp.get("version") == ver:
        return None
    rnd = int((cp or {}).get("round") or 0) + 1
    hist = (cp or {}).get("history") or []
    checkpoints(store)[target] = {"status": "pending", "version": ver, "created_at": now(), "round": rnd, "history": hist}
    return checkpoints(store)[target]


def checkpoint_pending(store: Store, target: str) -> bool:
    return ((store.state.get("checkpoints") or {}).get(target) or {}).get("status") in ("pending", "adjust")


def checkpoint_needs(store: Store) -> list[dict]:
    out = []
    for t in CHECKPOINT_TARGETS:
        cp = (store.state.get("checkpoints") or {}).get(t) or {}
        if cp.get("status") == "pending":
            out.append({"kind": "checkpoint", "target": t, "title": CHECKPOINT_TITLE[t], "doc": CHECKPOINT_DOC[t],
                        "summary": cp.get("summary"), "version": cp.get("version"), "since": cp.get("created_at"),
                        "round": cp.get("round"), "actions": ["confirm", "adjust"]})
    return out


def all_needs(store: Store) -> list[dict]:
    """Needs-you items the state derives (production health, long jobs past their limits, checkpoints, deferred debt, proposed lessons, the issue
    queue), in that order."""
    return (health_needs(store) + job_needs(store) + checkpoint_needs(store) + debt_needs(store) + lesson_needs(store)
            + queue_needs(store))


def lesson_needs(store: Store) -> list[dict]:
    """The Needs-you items for proposed lessons of method (§13): each one the user approves or dismisses."""
    try:
        return [{"kind": "lesson", **x, "actions": ["approve", "dismiss"]} for x in lesson_suggestions(store)]
    except Exception:  # noqa: BLE001 - a status read never fails on the session log
        return []


def cmd_checkpoint(store: Store, a: argparse.Namespace) -> None:
    """The user's confirmation of the PRD or the plan (§19). confirm | adjust --feedback | summary --text (what the
    board shows) | status."""
    store.load()
    if a.target not in CHECKPOINT_TARGETS:
        fail(f"checkpoint target must be {' or '.join(CHECKPOINT_TARGETS)}")
    cp = checkpoints(store).get(a.target)
    if a.action == "status":
        print(f"checkpoint {a.target}: " + ((cp or {}).get("status") or "none (no passed review since 3.0)")
              + (f" · version {cp.get('version')}" if cp and cp.get("version") else "")
              + (f" · confirmed {cp.get('confirmed_at')} by {cp.get('by')}" if cp and cp.get("status") == "confirmed" else ""))
        return
    if not cp:
        fail(f"no checkpoint for {a.target}: it opens when review {a.target} passes")
    if a.action == "summary":
        if not (a.text or "").strip():
            fail("summary needs --text")
        cp["summary"] = a.text.strip()[:4000]
        store.save()
        print(f"checkpoint {a.target}: summary recorded")
        return
    decision, feedback, by = a.action, (a.feedback or "").strip(), a.by or "user"
    if cp.get("status") != "pending":
        fail(f"checkpoint {a.target} is {cp.get('status')}, not waiting for a decision")
    if decision == "adjust" and not feedback:
        fail("adjust needs --feedback: what must change")
    entry = {"at": now(), "decision": decision, "by": by, "version": cp.get("version"),
             **({"feedback": feedback[:4000]} if feedback else {})}
    cp.setdefault("history", []).append(entry)
    if decision == "confirm":
        cp.update(status="confirmed", confirmed_at=now(), by=by)
        cp.pop("feedback", None)
    else:
        cp.update(status="adjust", feedback=feedback[:4000], adjusted_at=now())
    store.save()
    store.log(f"checkpoint {a.target} {decision} by {by}")
    store.event("checkpoint", target=a.target, transition=decision, round=cp.get("round"))
    record_wait(store, "checkpoint", cp.get("created_at"), a.target)
    if decision == "confirm":
        print(f"checkpoint {a.target}: confirmed by {by} (version {cp.get('version')})")
    else:
        print(f"checkpoint {a.target}: changes asked; run /dev-kit:{a.target} with the feedback, then review {a.target} again "
              f"(a new checkpoint follows)")


def cmd_set(store: Store, a: argparse.Namespace) -> None:
    store.load()
    _after(store, lambda: maintenance_permission(store))
    key, val = a.key, a.value
    if key == "phase":
        fail("the phase is derived from the artifacts, reviews, milestones and releases (conventions.md §19); "
             "run the skill of the step instead (`status` shows it)")
    if key in ("language", "project"):
        store.state[key] = val
    elif key.startswith("autonomy."):
        field = key.split(".", 1)[1]
        auto = store.state.setdefault("autonomy", _copy(DEFAULT_AUTONOMY))
        try:
            parsed = json.loads(val)
        except json.JSONDecodeError:
            parsed = val
        top, _, sub = field.partition(".")
        if field == "level":
            apply_level(store.state, val)
        elif top == "presence":
            if sub == "overrides":
                if not isinstance(parsed, dict):
                    fail('autonomy.presence.overrides must be a JSON object ({} clears every exception)')
                ov = {k: v for k, v in parsed.items() if k != "model_escalation"}
                check_pause_policy(ov)
                if parsed.get("model_escalation") not in (None, *MODEL_POLICY_MODES):
                    fail(f"model_escalation must be one of {', '.join(MODEL_POLICY_MODES)}")
                apply_presence(store.state, None, parsed)
            elif sub:
                fail("set autonomy.presence <step> | autonomy.presence.overrides <json> | autonomy.pause_policy.<point> <action|default>")
            else:
                apply_presence(store.state, val)
            pr = auto["presence"]
            if (pr.get("migrated") or {}).get("notice"):
                pr["migrated"]["notice"] = False  # the user chose: the migration notice is done
            print(presence_line(store.state))
        elif top == "pause_policy":
            if not sub:
                fail("set one point at a time: autonomy.pause_policy.<point> <action|default> (or autonomy.presence <step>)")
            rule = parsed if isinstance(parsed, dict) else {"action": val}
            if rule.get("action") != "default":
                check_pause_policy({sub: rule})
            elif sub not in PAUSE_ACTIONS:
                fail(f"unknown pause point {sub}; one of {', '.join(PAUSE_ACTIONS)}")
            set_presence_overrides(store.state, {sub: "default" if rule.get("action") == "default" else rule})
            print(presence_line(store.state))
            if store.state.get("brownfield") and pause_action(store.state, "dirty_tree") != "ask":
                print("note: existing project; dirty_tree is no longer ask, so the user's own uncommitted work may be stashed", file=sys.stderr)
        elif sub:
            # nested key, e.g. autonomy.quality.min_overall or autonomy.production.when: merge into the object
            cur = auto.get(top)
            if cur is None and isinstance(DEFAULT_AUTONOMY.get(top), dict):  # object added in a later kit version
                cur = _copy(DEFAULT_AUTONOMY[top])
            if not isinstance(cur, dict):
                fail(f"autonomy.{top} is not an object; set it as a whole")
            node = merged = _copy(cur)
            parts = sub.split(".")
            for part in parts[:-1]:
                node = node.setdefault(part, {})
                if not isinstance(node, dict):
                    fail(f"autonomy.{field}: {part} is not an object")
            node[parts[-1]] = parsed
            store_autonomy_object(auto, top, merged)
        elif top in ("production", "local_deploy", "cooldown", "quality", "model_policy", "ui", "queue", "milestone_size", "ci", "pipeline",
                     "release_flags", "git", "verify"):
            if top == "local_deploy" and not isinstance(parsed, dict):
                parsed = {"mode": val}
            elif top == "model_policy" and not isinstance(parsed, dict):
                parsed = {"mode": val}
            elif top == "ci" and not isinstance(parsed, dict):
                parsed = {"provider": val}
            elif top == "verify" and not isinstance(parsed, dict):
                parsed = {"full_suite": val}
            elif top == "cooldown" and not isinstance(parsed, dict):
                if val not in ("on", "off", "true", "false", "yes", "no"):
                    fail('autonomy.cooldown must be on | off or {"enabled": true, "max_tasks": 5}')
                parsed = {"enabled": val in ("on", "true", "yes")}
            if not isinstance(parsed, dict):
                fail(f"autonomy.{top} must be a JSON object")
            base = _copy(auto.get(top) or DEFAULT_AUTONOMY.get(top) or {})
            store_autonomy_object(auto, top, merge_quality(base, parsed) if top == "quality" else {**base, **parsed})
        else:
            auto[field] = check_autonomy_field(field, val if field in ("commit_style", "tips", "on_park", "task_checks") else parsed)
        if top == "model_policy":  # the escalation mode set by hand is the user's exception over the presence step
            set_presence_overrides(store.state, {"model_escalation": auto["model_policy"].get("mode", "ask")})
    elif key.startswith("stack."):
        store.state.setdefault("stack", {})[key.split(".", 1)[1]] = val
    else:
        fail("key must be language | project | autonomy.<field> | stack.<field>")
    if ((store.state.get("autonomy") or {}).get("production") or {}).get("when") == "per_milestone_flagged" \
            and not flags_cfg(store)["enabled"]:
        fail("production.when per_milestone_flagged needs autonomy.release_flags enabled (with its provider) first")
    if key == "autonomy.release_flags" and flags_cfg(store)["enabled"]:
        ensure_flags(store)
    store.save()
    store.log(f"set {key}={val}")
    if key.startswith("autonomy."):
        short = val if tel.TOKEN_RE.match(val or "") else None
        store.event("config", key=key.replace("autonomy.", "")[:40].lower(), value=short)
    print(f"{key} = {val}")


def store_autonomy_object(auto: dict, top: str, obj: dict) -> None:
    """Validate and store a whole autonomy sub-object after a merge."""
    if top == "production":
        check_production({**DEFAULT_AUTONOMY["production"], **obj})
        obj = {**DEFAULT_AUTONOMY["production"], **obj}
    elif top == "model_policy":
        check_model_policy(obj)
        dflt = DEFAULT_AUTONOMY["model_policy"]
        obj = {"mode": obj.get("mode", "ask"), "tiers": obj.get("tiers", {}),
               "risk_tiers": obj.get("risk_tiers", dflt["risk_tiers"]), "risk_weights": obj.get("risk_weights", {}),
               "router": {**dflt["router"], **(obj.get("router") or {})}}
    elif top == "local_deploy":
        check_local_deploy(obj)
        obj = {**DEFAULT_AUTONOMY["local_deploy"], **obj}
    elif top in ("cooldown", "quality", "incremental"):
        check_autonomy_field(top, obj)
    elif top in ("queue", "milestone_size", "ci", "pipeline", "release_flags", "git", "verify"):
        obj = {**DEFAULT_AUTONOMY[top], **obj}
        check_autonomy_field(top, obj)
    elif top == "ui":
        obj = check_autonomy_field(top, obj)
    auto[top] = obj


def render_short(store: Store) -> str:
    s = store.state
    p = store.progress()
    order = store.milestone_order()
    gates = ", ".join(
        f"{m}:{store.milestones()[m].get('gate', 'pending')}" + (f"({store.milestones()[m]['score']})" if store.milestones()[m].get("score") is not None else "")
        for m in order) or "no milestones"
    inprog = store.in_progress()
    open_q = count_open_questions(store)
    name = s.get("project") or store.root.name
    bf = s.get("brownfield")
    l1 = (f"[dev-kit] {name} · phase: {phase_label(store, lifecycle(store))} · language: {s.get('language') or '?'}"
          + (f" · existing project: {bf.get('mode', 'feature')} (baseline {bf.get('baseline_ref', '?')})" if bf else "")
          + f" · tasks done {p['done']}/{p['total'] - p['dropped']} · gates: {gates}")
    if inprog:
        t = store.tasks()[inprog[0]]
        l2 = f"[dev-kit] in progress: {inprog[0]} {t['title']} (since {t.get('started_at')})"
    else:
        tid, why = pick_next(store, None)
        l2 = f"[dev-kit] next: {tid} {store.tasks()[tid]['title']}" if tid else f"[dev-kit] next: {why}"
    revs = s.get("reviews") or {}
    rv = ", ".join(f"{k}:{v.get('verdict')}" + (f"({v['score']})" if v.get("score") is not None else "") for k, v in revs.items()) or "none"
    l3 = f"[dev-kit] reviews: {rv} · blocked: {p['blocked']} · open questions: {open_q} · resume with /dev-kit:start"
    st = stale_report(store) if s.get("artifacts") else {"stale": [], "reviews": []}
    if st["stale"] or st["reviews"]:
        items = [x["artifact"] for x in st["stale"]] + [f"review {x['review']}" for x in st["reviews"]]
        l3 += f"\n[dev-kit] stale: {', '.join(items)} (dev_state.py stale)"
    note = presence_notice(s)
    return "\n".join([l1, l2, l3] + ([f"[dev-kit] {note}"] if note else []))


# --------------------------------------------------------------------------- project lifecycle (conventions.md §19)

DONE_STEP = ("done", "skipped")


def has_ui(store: Store) -> bool:
    """False when the design review was recorded n/a (product without a UI, or no new UI in an existing project)."""
    return ((store.state.get("reviews") or {}).get("design") or {}).get("verdict") != "n/a"


# ---------------------------------------------------------------- .dev/.gitignore and state versions (conventions.md §2)
GITIGNORE_BEGIN = "# >>> dev-kit: machine-local files (managed by dev_state.py; put your own rules outside this block)"
GITIGNORE_END = "# <<< dev-kit"
GITIGNORE_RULES = [
    "run/", "preview/", "tmp/", "backup/",        # board, locks, slots, skill stack, PIDs; local preview; scratch; backups
    "bin/",                                        # the `dev` entry point with this machine's kit path (3.41.0)
    "telemetry-session", "telemetry.jsonl",        # the session id and the raw session log (exports go to feedback/)
    "tips-seen.json", "state.json.bak",            # per-user tips; the previous copy of state.json
    "costs/*", "!costs/prices.json",               # usage caches rebuilt from the transcripts; the prices you edit are kept
]
LEGACY_GITIGNORE = {"# written by dev_state.py init", "run/", "preview/", "tmp/", "telemetry-session"}


def gitignore_text(old: str) -> str:
    """The .dev/.gitignore with the kit's block refreshed and every rule of the user kept as it was."""
    lines = old.splitlines()
    keep: list[str] = []
    inside = False
    legacy = bool(lines) and lines[0].strip() == "# written by dev_state.py init"
    for ln in lines:
        if ln.strip() == GITIGNORE_BEGIN:
            inside = True
            continue
        if inside:
            inside = ln.strip() != GITIGNORE_END
            continue
        if legacy and ln.strip() in LEGACY_GITIGNORE:
            continue  # the 2.x file the kit wrote: its lines are in the block now
        keep.append(ln)
    while keep and not keep[-1].strip():
        keep.pop()
    while keep and not keep[0].strip():
        keep.pop(0)
    block = [GITIGNORE_BEGIN, *GITIGNORE_RULES, GITIGNORE_END]
    return "\n".join(block + ([""] + keep if keep else [])) + "\n"


def stage_gitignore(store: Store) -> bool:
    gi = store.dev / ".gitignore"
    old = store.read_text(gi) if store.file_exists(gi) else ""
    new = gitignore_text(old)
    if new != old:
        store.stage(gi, new)
        return True
    return False


def kit_version() -> str | None:
    try:
        return tel.kit_version()
    except Exception:  # noqa: BLE001
        return None


def migrate_state(store: Store) -> None:
    """state.json from before 3.0 (version 1): a copy is kept in .dev/backup/ before anything changes it, the version
    goes to 2 and the kit's version is recorded; the plan itself migrates at the next sync-plan (§19). In memory only:
    the next command that saves writes it."""
    s = store.state
    if isinstance(s.get("autonomy"), dict):
        s["autonomy"].pop("board_executor", None)  # 3.12: the board no longer runs anything
        s["autonomy"].pop("pace", None)  # 3.38.1: autonomy.pace fast was measured slower and removed
    if migrate_presence(s):  # 3.17: presence steps; a copy of the state is kept before the next save changes it
        try:
            bdir = store.dev / "backup"
            if not any(bdir.glob("state-pre-presence-*.json")):
                bdir.mkdir(parents=True, exist_ok=True)
                stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
                (bdir / f"state-pre-presence-{stamp}.json").write_text(store.path.read_text(encoding="utf-8"), encoding="utf-8")
        except OSError:
            pass
    for g in (s.get("release_state") or {}).values():  # 3.0.0-alpha.6 renamed the "dossier" to the release review
        if isinstance(g, dict):
            for x in [g, *(g.get("history") or [])]:
                if isinstance(x, dict) and "dossier" in x:
                    x.setdefault("review_doc", x.pop("dossier"))
    if int(s.get("version") or 1) >= STATE_VERSION:
        return
    bdir = store.dev / "backup"
    try:
        if not any(bdir.glob("state-v1-*.json")):
            bdir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
            (bdir / f"state-v1-{stamp}.json").write_text(store.path.read_text(encoding="utf-8"), encoding="utf-8")
            if (store.dev / "plan.md").exists():
                (bdir / f"plan-v1-{stamp}.md").write_text((store.dev / "plan.md").read_text(encoding="utf-8"), encoding="utf-8")
    except OSError:
        pass
    s["version"] = STATE_VERSION
    s["migrated"] = {**(s.get("migrated") or {}), "v2_at": now(), "from_kit": s.get("kit_version")}
    s["needs_release_migration"] = bool(s.get("milestones")) and not s.get("release_plan")
    s["needs_gitignore"] = True


def migrate_releases(store: Store, text: str) -> tuple[str, list[str]] | None:
    """A plan without `## R<n>` (the 2.x cut model) gets planned releases (§19): the milestones already released go
    under `## R0 — Released before 3.0` (marked released, every 2.x version and tag kept), the others under
    `## R1 — <project>`; maintenance milestones under `## R<k> — Maintenance`. None when there is nothing to do."""
    if any(RELEASE_RE.match(ln.rstrip()) for ln in text.splitlines()):
        return None
    milestones, _ = parse_plan(text)
    if not milestones:
        return None
    released = {m for r in store.state.get("releases") or [] if not r.get("hotfix") for m in r.get("milestones") or []}
    order = list(milestones)
    lead = []
    for m in order:
        if m not in released:
            break
        lead.append(m)
    groups: list[tuple[str, str, list[str]]] = []
    if lead:
        groups.append(("R0", "Released before 3.0", lead))
    n = 1
    head = next((ln for ln in text.splitlines() if ln.startswith("# ")), "")
    hm = re.search(r"[—–-]\s*(.+?)\s*$", head)
    project = (hm.group(1) if hm else None) or store.state.get("project") or "First release"
    for m in order[len(lead):]:
        maint = bool(re.search(r"\bmaintenance\b", milestones[m]["title"], re.I))
        title = "Maintenance" if maint else str(project)
        if groups and groups[-1][0] != "R0" and groups[-1][1] == title and (not maint or len(groups[-1][2]) < RELEASE_SIZE[1]):
            groups[-1][2].append(m)
        else:
            groups.append((f"R{n}", title, [m]))
            n += 1
    first = {g[2][0]: g for g in groups}
    out = []
    for ln in text.splitlines():
        mm = MILESTONE_RE.match(ln.rstrip())
        if mm and mm.group(1) in first:
            rid, title, _ = first[mm.group(1)]
            if out and out[-1].strip():
                out.append("")
            out += [f"## {rid} — {title}", ""]
        out.append(ln)
    notes = [f"{rid} — {title}: {', '.join(ms)}" for rid, title, ms in groups]
    if lead:
        g = release_gate(store, "R0")
        g.update(status="released", historic=True)
        vers = []
        for r in store.state.get("releases") or []:
            if not r.get("hotfix") and r.get("milestones") and set(r["milestones"]) <= set(lead) and not r.get("release"):
                r["release"] = "R0"
                vers.append(r.get("tag") or r.get("version") or "?")
        g.setdefault("history", []).append({"at": now(), "event": "released", "version": ", ".join(map(str, vers)) or None,
                                            "note": "released before 3.0"})
    return "\n".join(out).rstrip("\n") + "\n", notes


def record_presence_adr(store: "Store") -> None:
    """The ADR of the presence migration (3.17), written with the first save after it."""
    pr = ((store.state.get("autonomy") or {}).get("presence") or {})
    mig = pr.get("migrated") or {}
    ov = pr.get("overrides") or {}
    try:
        adr = append_adr(store, "Autonomy presence steps", [
            "- context: dev-kit 3.17 separates the level (technical choices made alone) from the presence step (what a run "
            "does at each pause point: supervised, assisted, milestone, unattended; conventions.md §10).",
            f"- decision: level {mig.get('from_level') or '?'} became presence {pr.get('step')}"
            + (f" with the exceptions {', '.join(sorted(ov))}" if ov else "") + "; every pause point and the model escalation "
            "mode keep the action they had (a copy of the previous state is in .dev/backup/).",
            "- consequences: nothing changes in how runs stop; /dev-kit:settings can move the project to assisted or milestone."])
        mig["adr"] = adr
    except OSError:
        pass


def append_adr(store: Store, title: str, body: list[str], source: str = "auto") -> str:
    path = store.dev / "decisions.md"
    text = store.read_text(path) if store.file_exists(path) else "# Decisions\n"
    adr, _ = dids.next_seq("adr", 1, re.findall(rf"^###\s+({dids.ADR})", text, re.M))
    block = [f"### {adr} — {title} ({source})", f"- date: {today()} · status: accepted · source: {source}", *body]
    store.stage(path, text.rstrip("\n") + "\n\n" + "\n".join(block) + "\n")
    return adr



def migrate_legacy_phase(store: Store) -> None:
    """state.json written before 1.30 holds a phase of the old straight line; keep what it implied and let the
    lifecycle be derived from then on (the brief was finished, ux/ui were skipped, the product was released)."""
    s = store.state
    old = s.get("phase")
    if old in PHASES or old not in LEGACY_PHASES:
        return
    idx = LEGACY_PHASES.index(old)
    if idx >= LEGACY_PHASES.index("prd") and (store.dev / "brief.md").exists() and "brief" not in (s.get("artifacts") or {}):
        s.setdefault("artifacts", {})["brief"] = {"hash": artifact_hash(store, "brief"), "at": now(), "upstream": {},
                                                  "note": "interview finished before 1.30"}
    revs = s.setdefault("reviews", {})
    if idx >= LEGACY_PHASES.index("plan") and not (store.dev / "design" / "ux-flows.md").exists() and "design" not in revs:
        revs["design"] = {"rounds": 0, "verdict": "n/a", "note": "no UI (skipped before 1.30)", "at": now()}
    if old == "done" and not s.get("releases"):
        closed = [m for m, v in sorted((s.get("milestones") or {}).items(), key=lambda kv: mkey(kv[0]))
                  if v.get("gate") in ("passed", "skipped")]
        s["releases"] = [{"version": None, "tag": None, "milestones": closed, "at": s.get("updated_at") or now(),
                          "note": "released before 1.30"}]
    s["phase"], s["step"], s["reopened"] = None, None, False


def lifecycle_steps(store: Store, rep: dict) -> dict:
    """State of each conception and planning step: todo | doing | stale | review | done | skipped."""
    revs = store.state.get("reviews") or {}
    arts = store.state.get("artifacts") or {}
    stale = {x["artifact"]: x for x in rep["stale"]}
    outdated = {x["review"] for x in rep["reviews"]}
    out = {}
    for step in CONCEPTION_STEPS + PLANNING_STEPS:
        art = STEP_ARTIFACT[step]
        exists = bool(artifact_paths(store, art))
        rname = STEP_REVIEW.get(step)
        r = (revs.get(rname) or {}) if rname else {}
        note = None
        if step in ("ux", "ui") and not has_ui(store):
            st, note = "skipped", revs["design"].get("note") or "no UI"
        elif step == "interview":
            # the brief is written block by block; `artifact mark brief` closes the interview (a PRD implies it too)
            st = "done" if "brief" in arts or artifact_paths(store, "prd") else ("doing" if exists else "todo")
        elif not exists:
            st = "todo"
        elif art in stale:
            st, note = "stale", "; ".join(stale[art]["because"])
        elif rname and (r.get("verdict") not in ("pass", "n/a") or rname in outdated):
            st = "review"
            note = f"review {rname} " + ("outdated" if rname in outdated else (r.get("verdict") or "not run"))
        elif step in CHECKPOINT_TARGETS and checkpoint_pending(store, step):
            cp = (store.state.get("checkpoints") or {})[step]
            st = "checkpoint"
            note = (f"changes asked: {cp.get('feedback')}" if cp.get("status") == "adjust"
                    else f"waiting for your confirmation ({CHECKPOINT_TITLE[step]})")
        else:
            st = "done"
        out[step] = {"key": step, "state": st, "note": note}
    return out


# ---------------------------------------------------------------- planned releases and their human gate (§19)

def release_of(store: Store, m: str) -> str | None:
    """The planned release a milestone belongs to (None without a release plan)."""
    for r in store.state.get("release_plan") or []:
        if m in (r.get("milestones") or []):
            return r["id"]
    return None


def release_gate(store: Store, rid: str) -> dict:
    return store.state.setdefault("release_state", {}).setdefault(rid, {"status": None, "rounds": 0, "history": []})


def release_status(store: Store, rid: str) -> dict:
    """Where a planned release stands: in_progress -> ready_for_review -> awaiting_approval -> deploying_prod ->
    released. in_progress and ready_for_review are derived from its milestones; the others come from
    `release-submit`, `release-decide` and `release-record`."""
    r = next((x for x in store.state.get("release_plan") or [] if x["id"] == rid), None)
    mids = (r or {}).get("milestones") or []
    ts, ms = store.tasks(), store.milestones()
    live = {m: [v for v in ts.values() if v["milestone"] == m and v["status"] != "dropped"] for m in mids}
    closed = [m for m in mids if live[m] and ms.get(m, {}).get("gate") in ("passed", "skipped")]
    open_ = [m for m in mids if live[m] and m not in closed]
    rs = (store.state.get("release_state") or {}).get(rid) or {}
    shipped = any(x.get("release") == rid for x in store.state.get("releases") or []) or rs.get("status") == "released"
    if shipped:
        st = "released"
    elif open_ or not closed or store.in_progress() and any(ts[t]["milestone"] in mids for t in store.in_progress()):
        st = "in_progress"
    elif rs.get("status") == "approved":
        st = "deploying_prod"
    elif rs.get("status") == "awaiting_approval":
        st = "awaiting_approval"
    else:
        st = "ready_for_review"
    return {"id": rid, "title": (r or {}).get("title") or rid, "status": st, "milestones": mids, "closed": closed, "open": open_,
            "rounds": rs.get("rounds", 0), "review_doc": rs.get("review_doc"), "submitted_at": rs.get("submitted_at"),
            "decided_at": rs.get("decided_at"), "history": (rs.get("history") or [])[-5:]}


def release_plan_status(store: Store) -> list[dict]:
    return [release_status(store, r["id"]) for r in store.state.get("release_plan") or []]


def current_release(store: Store) -> dict | None:
    """The first planned release not released yet."""
    return next((x for x in release_plan_status(store) if x["status"] != "released"), None)


def pending_release(store: Store, mlist: list[dict]) -> dict:
    """Milestones closed since the last release and what the next release still needs (usability, docs). With
    planned releases the next release is the current one: its closed milestones, and it is ready once all are closed."""
    revs = store.state.get("reviews") or {}
    releases = store.state.get("releases") or []
    ms = store.milestones()
    pending = [x["id"] for x in mlist if x["state"] == "closed"]
    building = [x["id"] for x in mlist if x["state"] == "open" and x["started"]]
    cur = current_release(store) if store.state.get("release_plan") else None
    if cur:
        pending = [m for m in cur["closed"] if any(x["id"] == m and x["state"] == "closed" for x in mlist)]
        building = cur["open"]
    since = max((ms[m].get("passed_at") or "" for m in pending), default="")

    def fresh(name: str) -> str:
        r = revs.get(name) or {}
        if r.get("verdict") == "n/a" or (r.get("verdict") == "pass" and (r.get("at") or "") >= since):
            return "done"
        return "review" if r.get("verdict") in ("pending", "fail") and (r.get("at") or "") >= since else "todo"

    ui = has_ui(store) and (store.dev / "design" / "ui-spec.md").exists()
    return {"milestones": pending, "ready": bool(pending) and not building and not store.in_progress(),
            "waiting_for": building, "usability": (fresh("ux") if ui else "n/a") if pending else None,
            "docs": fresh("docs") if pending else None, "last": releases[-1] if releases else None,
            "count": len(releases), "release": cur["id"] if cur else None, "status": cur["status"] if cur else None,
            "title": cur["title"] if cur else None,
            **({"changed_since_submit": changes_since_submit(store, cur["id"])} if cur and cur["status"] == "deploying_prod" else {})}


def lifecycle(store: Store) -> dict:
    """Where the project is in its lifecycle: conception -> planning -> construction -> stable, as a cycle. The
    phase is the most upstream one with work left; the others report their own state, so a scope change in
    conception and a milestone in construction show side by side (conventions.md §19)."""
    rep = stale_report(store)
    steps = lifecycle_steps(store, rep)
    ts = store.tasks()
    ms = store.milestones()
    released = {m for r in store.state.get("releases") or [] for m in r.get("milestones") or []}
    mlist = []
    for m in store.milestone_order():
        live = [v for v in ts.values() if v["milestone"] == m and v["status"] != "dropped"]
        gate = ms[m].get("gate", "pending")
        st = "empty" if not live else ("released" if m in released else "closed") if gate in ("passed", "skipped") else "open"
        mlist.append({"id": m, "title": ms[m].get("title"), "state": st, "gate": gate,
                      "done": sum(1 for v in live if v["status"] == "done"), "total": len(live),
                      "started": any(v["status"] in ("done", "in_progress") for v in live)})
    train = pending_release(store, mlist)
    queue = sorted(k for k, v in issues(store).items() if pullable(v))
    planned = any(x["total"] for x in mlist)
    maintenance = (store.state.get("brownfield") or {}).get("mode") == "maintenance"
    open_ms = [x["id"] for x in mlist if x["state"] == "open"]
    pending = {
        "conception": [k for k in CONCEPTION_STEPS if steps[k]["state"] not in DONE_STEP],
        "planning": [k for k in PLANNING_STEPS if steps[k]["state"] not in DONE_STEP],
        "construction": bool(open_ms or any(v["status"] not in FINISHED for v in ts.values()) or queue
                             or train["milestones"] or (not planned and not maintenance)),
    }
    ever_built = any(v["status"] == "done" for v in ts.values()) or bool(released) or any(x["state"] == "closed" for x in mlist)
    cur = current_milestone(store)
    if pending["conception"]:
        phase, step = "conception", pending["conception"][0]
    elif pending["planning"]:
        phase, step = "planning", pending["planning"][0]
    elif pending["construction"]:
        phase = "construction"
        step = open_ms[0] if open_ms else ("release" if train["milestones"] else "issues" if queue else None)
    else:
        phase, step = "stable", None

    def pstate(p: str) -> str:
        if p == phase:
            return "current"
        if p == "stable":
            return "upcoming"
        if pending[p]:
            return "active" if p == "construction" and ever_built else "upcoming"
        return "upcoming" if p == "construction" and not ever_built else "done"

    closed = sum(1 for x in mlist if x["state"] in ("closed", "released"))
    live = [x for x in mlist if x["total"]]
    phases = [
        {"key": "conception", "state": pstate("conception"), "reopened": bool(pending["conception"]) and ever_built,
         "steps": [steps[k] for k in CONCEPTION_STEPS]},
        {"key": "planning", "state": pstate("planning"), "reopened": bool(pending["planning"]) and ever_built,
         "steps": [steps[k] for k in PLANNING_STEPS]},
        {"key": "construction", "state": pstate("construction"), "reopened": False, "current_milestone": cur,
         "milestones": mlist, "closed": closed, "queue": queue, "release": train,
         "steps": construction_steps(live, closed, open_ms, cur, train, queue, ever_built)},
        {"key": "stable", "state": pstate("stable"), "reopened": False},
    ]
    return {"phase": phase, "step": step, "reopened": phase in ("conception", "planning") and ever_built,
            "steps": steps, "phases": phases, "release": train, "queue": queue, "releases": release_plan_status(store)}


def _ms_range(ids: list[str]) -> str:
    """M1, M2, M3, M5 -> "M1–M3, M5": a short label however many milestones wait."""
    nums = sorted(mmajor(m) for m in ids if mkey(m)[1] == 0)
    subs = sorted((m for m in ids if mkey(m)[1]), key=mkey)
    runs: list[list[int]] = []
    for n in nums:
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return ", ".join([f"M{r[0]}" if len(r) == 1 else f"M{r[0]}–M{r[-1]}" for r in runs] + subs)


def construction_steps(live: list[dict], closed: int, open_ms: list[str], cur: str | None, train: dict,
                       queue: list[str], ever_built: bool) -> list[dict]:
    """The two finite sub-stages of construction for the board: milestones and release, each with a short count;
    milestone ids and the queue go only into the note (a tooltip), so the bar never grows with the project."""
    ms_state = "doing" if open_ms else "done" if ever_built else "todo"
    note = (f"{cur} in progress · " if open_ms and cur else "") + f"{closed} of {len(live)} closed"
    if queue:
        note += f" · {len(queue)} issue{'s' if len(queue) != 1 else ''} queued"
    waiting = train["milestones"]
    if train.get("status") == "awaiting_approval":
        return [{"key": "milestones", "state": ms_state, "count": f"{closed}/{len(live)}" if live else None, "note": note},
                {"key": "release", "state": "review", "count": train["release"], "note": f"{train['release']} waits for your approval"}]
    if waiting:
        rel_state = "doing" if train["ready"] else "todo"
        rel_note = (f"{train['release']}: " if train.get("release") else "") + f"{_ms_range(waiting)} waiting for the release" + (
            "" if train["ready"] else f" · after {', '.join(train['waiting_for'])}")
    else:
        last = train["last"]
        rel_state = "done" if last else "todo"
        rel_note = (f"last: {last.get('tag') or last.get('version') or 'released'}" if last else "no release yet")
    return [{"key": "milestones", "state": ms_state, "count": f"{closed}/{len(live)}" if live else None, "note": note},
            {"key": "release", "state": rel_state, "count": str(len(waiting)) if waiting else None, "note": rel_note}]


def phase_label(store: Store, lc: dict | None = None) -> str:
    """`conception · prd`, `construction · M3`, `stable`: one label for the status line, banner and reports."""
    if lc is None:
        s = store.state
        if s.get("phase") in PHASES:
            return " · ".join(x for x in (s["phase"], s.get("step")) if x) + (" (reopened)" if s.get("reopened") else "")
        lc = lifecycle(store)
    return " · ".join(x for x in (lc["phase"], lc["step"]) if x) + (" (reopened)" if lc.get("reopened") else "")


def next_command(store: Store) -> str:
    """The one command the user most likely runs next. Shown by the status line and the session banner, and the
    last line of a skill's report (conventions.md §15), so Claude Code's prompt suggestion (Tab / Right arrow) offers it."""
    ts = store.tasks()
    hot = sorted((t for t, v in ts.items() if v.get("lane") == "hotfix" and v["status"] in ("todo", "in_progress")),
                 key=lambda t: int(t[2:]))
    if hot:
        return f"/dev-kit:implement {hot[0]}"
    lc = lifecycle(store)
    if lc["phase"] in ("conception", "planning"):
        step = lc["step"]
        if lc["steps"][step]["state"] == "review":
            return f"/dev-kit:review {STEP_REVIEW[step]}"
        if lc["steps"][step]["state"] == "checkpoint":  # pending: review asks the user; adjust: the skill revises
            return f"/dev-kit:review {step}" if checkpoints(store)[step]["status"] == "pending" else f"/dev-kit:{step}"
        return f"/dev-kit:{step}"
    if lc["phase"] == "stable":
        return "/dev-kit:backlog"
    if lc["step"] == "issues" and maintenance_draft(store):
        return "/dev-kit:issue --maintenance"
    if store.in_progress():
        return "/dev-kit:implement"
    for m in store.milestone_order():
        live = gate_tasks(store, m)
        if live and store.milestones()[m].get("gate", "pending") == "pending":
            if all(v["status"] == "done" for v in live):
                aw = awaiting_integration(store, m)
                if aw and not aw["ready"]:
                    continue  # built ahead: its QA waits for the release or gate its branch waits for
                return f"/dev-kit:qa {m}"
            break
    tid, _ = pick_next(store, None)
    if tid:
        return "/dev-kit:implement"
    if any(v["status"] == "blocked" for v in ts.values()) or count_open_questions(store, blocking=True):
        return "/dev-kit:interview --gaps"
    rel = lc["release"]
    if rel.get("status") in ("awaiting_approval", "deploying_prod"):
        return "/dev-kit:release"  # the release asks for the decision, or finishes the approved one
    if rel["milestones"] and rel["ready"]:
        if rel["usability"] == "todo":
            return "/dev-kit:usability"
        if rel["docs"] == "review":
            return "/dev-kit:review docs"
        if rel["docs"] == "todo":
            return "/dev-kit:docs"
        return "/dev-kit:release"
    if ts and count_open_questions(store):  # the questions the work went on with, once nothing else is left
        return "/dev-kit:interview --gaps"
    return "/dev-kit:plan" if not ts else "/dev-kit:backlog"


def maintenance_preauthorized(store: Store) -> bool:
    """Whether pause point `maintenance_open` lets a run open the maintenance cycle alone: `preauthorize`, and every
    queued issue it would take has a severity in `limit.severities` (default: low only)."""
    pp = ((store.state.get("autonomy") or {}).get("pause_policy") or {}).get("maintenance_open") or {}
    if pp.get("action") != "preauthorize":
        return False
    md = maintenance_draft(store)
    if not md:
        return False
    allowed = set((pp.get("limit") or {}).get("severities") or ["low"])
    iss = issues(store)
    return all((iss.get(k) or {}).get("severity") in allowed for k in md["issues"])


def drive_step(store: Store) -> dict:
    """The autopilot loop's next move with no model judgement (3.32.0): the command `next_command` names, split into the
    skill and its arguments, or why the run must stop or ask instead. {"action": "run"|"ask"|"stop", "skill", "args",
    "command", "why", "phase", "step"}. `ask` is a decision for the user (a checkpoint, the release approval, the
    maintenance cycle, open questions or blocked tasks); under a pause policy that parks, the run stops on it."""
    lc = lifecycle(store)
    cmd = next_command(store)
    base = {"phase": lc["phase"], "step": lc["step"], "command": cmd}
    parts = cmd.split()
    skill = parts[0].split(":", 1)[-1] if parts else ""
    args = " ".join(parts[1:])
    if lc["phase"] == "stable":
        return {**base, "action": "stop", "why": "stable: nothing is open"}
    if lc["phase"] in ("conception", "planning") and lc["steps"].get(lc["step"], {}).get("state") == "checkpoint" \
            and checkpoints(store).get(lc["step"], {}).get("status") == "pending":
        return {**base, "action": "ask", "skill": skill, "args": args, "why": f"checkpoint: confirm {lc['step']}"}
    rel = lc.get("release") or {}
    if rel.get("status") == "awaiting_approval" and skill == "release":
        return {**base, "action": "stop", "skill": skill, "args": args, "why": f"{rel.get('release') or 'the release'} waits for the user's approval"}
    if skill == "issue" and args == "--maintenance":
        if maintenance_preauthorized(store):  # pause point maintenance_open (3.33.0)
            return {**base, "action": "run", "skill": skill, "args": args,
                    "why": "queued issues within the preauthorized severities: open the maintenance cycle"}
        return {**base, "action": "ask", "skill": skill, "args": args, "why": "queued issues and no open milestone: maintenance cycle"}
    if skill == "interview" and args == "--gaps":
        return {**base, "action": "ask", "skill": skill, "args": args, "why": "open questions or blocked tasks"}
    if skill == "backlog":
        return {**base, "action": "stop", "skill": skill, "args": args, "why": "nothing the run can do: show the backlog"}
    if skill == "implement" and not args:
        cur = current_milestone(store)
        args = f"--milestone {cur}" if cur else ""
    return {**base, "action": "run", "skill": skill, "args": args, "why": f"{lc['phase']} · {lc['step'] or '-'}"}


def cmd_drive(store: Store, a: argparse.Namespace) -> None:
    store.load()
    d = drive_step(store)
    if a.json:
        print(json.dumps(d, ensure_ascii=False))
    else:
        print(f"{d['action']}: " + (f"/dev-kit:{d['skill']} {d.get('args') or ''}".rstrip() if d.get("skill") else "-") + f" ({d['why']})")


RELEASE_FRAGMENT_DIRS = ("changelog.d", "docs/setup.d")


def cmd_release_check(store: Store, a: argparse.Namespace) -> None:
    """The release checklist steps that need no model (release §1, §2, §5; 3.32.0): the next release has closed
    milestones and nothing half built, every gate passed or skipped, the reviews and the usability and docs runs done
    after the milestones, the tree clean outside .dev/, a green full run on this commit (or the job to run), and no
    fragment left in changelog.d/ or docs/setup.d/. Exit 0 ready for the audit, 1 something missing (listed)."""
    store.load()
    lc = lifecycle(store)
    rel = lc.get("release") or {}
    missing, ok = [], []
    ms = list(rel.get("milestones") or [])
    if not ms:
        missing.append("nothing to release: no closed milestone since the last release")
    if rel.get("waiting_for"):
        missing.append(f"waiting for {', '.join(rel['waiting_for'])}")
    busy = [t for t, v in store.tasks().items() if v["status"] == "in_progress"]
    if busy:
        missing.append(f"tasks in progress: {', '.join(sorted(busy))}")
    for m in ms:
        g = store.milestones().get(m, {}).get("gate")
        (ok if g in ("passed", "skipped") else missing).append(f"gate {m}: {g}")
    revs = store.state.get("reviews") or {}
    for k in ("prd", "design", "plan"):
        v = str((revs.get(k) or {}).get("verdict") or "pending") if isinstance(revs.get(k), dict) else str(revs.get(k) or "pending")
        (ok if v in ("pass", "n/a") else missing).append(f"review {k}: {v}")
    for k in ("usability", "docs"):
        v = rel.get(k)
        (ok if v in ("done", "n/a", None) else missing).append(f"{k}: {v or 'not needed'}")
    dirty = (_git(store, "status", "--porcelain", "--", ".", ":(exclude).dev") or "").strip()
    (missing if dirty else ok).append("working tree " + ("has changes outside .dev/" if dirty else "clean outside .dev/"))
    head = _git(store, "rev-parse", "HEAD") or ""
    green = None
    path = test_runs_path(store)
    if head and path.exists():
        # the same rule as `tests lookup` (3.41.0): the last full run whose code is this commit's, docs and .dev/ aside
        for ln in reversed(path.read_text(encoding="utf-8").splitlines()):
            try:
                r = json.loads(ln)
            except json.JSONDecodeError:
                continue
            if r.get("kind") == "all" and not r.get("dirty") and r.get("sha"):
                if run_covers(store, r["sha"], head):
                    green = int(r.get("failed") or 0) == 0
                    if green and r.get("toolchain") and r["toolchain"] != toolchain_fp(store, r.get("command")):
                        green = None  # green, but under another toolchain: run it again
                break
    if green:
        ok.append("full suite: a green run covers this commit")
    else:
        missing.append("full suite: " + ("the last run on this code is red" if green is False else
                                         "no recorded run covers this commit: run it as the job release-suite"))
    recs, notes = led.load(store.dev), []
    for kind, cmd in arch_check_commands(store):
        # never missing: `qa-baseline release` (step 4) reuses or runs them; said here so nobody runs them twice (3.41.0)
        at = check_covered(store, recs, kind, cmd, head) if head else None
        if at:
            ok.append(f"{kind}: a green run covers this commit" + ("" if at == head else f" (from {at[:7]})"))
        else:
            notes.append(f"{kind}: no green run covers this commit; `qa-baseline release` runs it once")
    frags = [str(p.relative_to(store.root)) for d in RELEASE_FRAGMENT_DIRS for p in sorted((store.root / d).glob("*.md"))
             if (store.root / d).is_dir()]
    (missing if frags else ok).append("fragments " + (f"left: {', '.join(frags)} (run docs)" if frags else "merged"))
    out = {"release": rel.get("release"), "milestones": ms, "ready": not missing, "missing": missing, "ok": ok, "notes": notes}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"release-check {rel.get('release') or '-'}: " + ("ready for the audit" if not missing else f"{len(missing)} missing"))
        for x in missing:
            print(f"  missing: {x}")
        for x in ok:
            print(f"  ok: {x}")
        for x in notes:
            print(f"  note: {x}")
    sys.exit(0 if not missing else 1)


def _planned(store: Store, rid: str) -> dict:
    if not dids.is_id("release", rid):
        fail(f"invalid release id {rid!r} (R1, R2…)")
    if not any(r["id"] == rid for r in store.state.get("release_plan") or []):
        fail(f"{rid} is not a planned release (plan.md has no '## {rid} — …' heading)")
    return release_status(store, rid)


def changes_since_submit(store: Store, rid: str) -> list[str] | None:
    """The commits that changed something outside .dev/ since the release candidate was submitted ("<sha7> <subject>",
    newest first), None when git cannot tell. From the commit recorded at submission (3.42.0); an older submission has
    only its time, so the commits after it count."""
    g = (store.state.get("release_state") or {}).get(rid) or {}
    sha, at = g.get("submitted_sha"), g.get("submitted_at")
    if sha and _git(store, "cat-file", "-e", f"{sha}^{{commit}}") is not None:
        out = _git(store, "log", "--format=%h %s", f"{sha}..HEAD", "--", ".", ":(exclude).dev")
    elif at:
        out = _git(store, "log", "--format=%h %s", f"--since={at}", "HEAD", "--", ".", ":(exclude).dev")
    else:
        return None
    return None if out is None else [x for x in out.splitlines() if x.strip()]


def cmd_release_submit(store: Store, a: argparse.Namespace) -> None:
    """Freeze a release candidate: every milestone of the release closed, the release review written; the release then waits
    for the user's approval, the one human gate of construction (conventions.md §19). An approved release (deploying
    prod) takes a new candidate only when a commit changed something outside .dev/ since its submission (3.42.0): the
    approval is reopened, kept in the history as `reopened`, and the release waits for the user's approval again."""
    store.load()
    st = _planned(store, a.release)
    reopen = None
    if st["status"] == "deploying_prod":
        changed = changes_since_submit(store, a.release)
        if not changed:
            fail(f"{a.release} is deploying prod: approved" + (f" at {st['decided_at']}" if st.get("decided_at") else "")
                 + (" and no commit outside .dev/ since its submission, so the approved candidate stands: deploy it and "
                    "record it (/dev-kit:release)" if changed is not None else
                    "; git cannot tell what changed since its submission, so the approved candidate stands"))
        reopen = changed
    elif st["status"] not in ("ready_for_review", "awaiting_approval"):
        fail(f"{a.release} is {st['status'].replace('_', ' ')}" + (f"; still open: {', '.join(st['open'])}" if st["open"] else ""))
    if a.review and not (store.root / a.review).exists():
        fail(f"release review not found: {a.review}")
    g = release_gate(store, a.release)
    if reopen is not None:
        g.setdefault("history", []).append({"at": now(), "event": "reopened", "approved_at": g.get("decided_at"),
                                            "approved_sha": g.get("submitted_sha"), "review_doc": g.get("review_doc"),
                                            "commits": reopen[:20]})
        store.log(f"release {a.release} approval reopened: {len(reopen)} commit(s) outside .dev/ since its submission")
        store.event("release_gate", scope=a.release, transition="reopen", commits=len(reopen))
        f = (store.state.get("flags") or {}).get(flag_name(a.release))
        if f and f.get("state") == "on":
            print(f"warning: {flag_name(a.release)} is on: production already runs the approved candidate", file=sys.stderr)
    resumed = resume_ahead(store, a.release)
    head = _git(store, "rev-parse", "HEAD")
    g.update(status="awaiting_approval", submitted_at=now(), submitted_sha=head, review_doc=a.review or g.get("review_doc"))
    if reopen is not None:
        g["decided_at"] = None
    g.setdefault("history", []).append({"at": now(), "event": "submitted", "review_doc": a.review,
                                        **({"sha": head} if head else {})})
    store.save()
    store.log(f"release {a.release} submitted for approval" + (f" ({a.review})" if a.review else ""))
    store.event("release_gate", scope=a.release, transition="submit")
    queue_notice(store, f"dev-kit: {a.release} waits for your approval")
    print(f"{a.release}: awaiting approval · approve or reject with /dev-kit:release"
          + (f" · resumed ahead: {', '.join(resumed)}" if resumed else ""))


def _decision_args(store: Store, a: argparse.Namespace) -> tuple[str, list[str], str | None]:
    """--approve/--reject with --feedback."""
    if a.approve == a.reject:
        fail("give exactly one of --approve or --reject")
    return ("approve" if a.approve else "reject"), [f.strip() for f in a.feedback or [] if f.strip()], None


def cmd_release_decide(store: Store, a: argparse.Namespace) -> None:
    """The user's decision on a release waiting for approval. Approve: production deploy, smoke and release-record
    follow. Reject: the feedback becomes a fixes milestone at the end of the same release, one fix task per item,
    and the release goes back to construction (the only case where a milestone is created outside plan, §15)."""
    store.load()
    st = _planned(store, a.release)
    if st["status"] != "awaiting_approval":
        fail(f"{a.release} is {st['status'].replace('_', ' ')}, not awaiting approval" + (
            f"; a commit outside .dev/ since its submission? submit the new candidate: release-submit {a.release} "
            "--review <path> (it reopens the approval)" if st["status"] == "deploying_prod" else ""))
    decision, feedback, ref = _decision_args(store, a)
    g = release_gate(store, a.release)
    record_wait(store, "release", g.get("submitted_at"), a.release)
    if decision == "approve":
        g.update(status="approved", decided_at=now())
        g.setdefault("history", []).append({"at": now(), "event": "approved", **({"ref": ref} if ref else {})})
        store.save()
        store.log(f"release {a.release} approved" + (f" ({ref})" if ref else ""))
        store.event("release_gate", scope=a.release, transition="approve")
        fc = flags_cfg(store)
        if fc["enabled"] and flag_name(a.release) in (store.state.get("flags") or {}):
            print(f"{a.release}: approved · next: turn {flag_name(a.release)} on in production ({fc['provider']}), run the "
                  f"smoke checks, then DS flag set {flag_name(a.release)} on and release-record (/dev-kit:release)")
        else:
            print(f"{a.release}: approved · next: production deploy, smoke and release-record (/dev-kit:release)")
        return
    if not feedback:
        fail("a rejection needs feedback: at least one --feedback item (each becomes a fix task)")
    if len(feedback) > 20:
        fail("at most 20 feedback items per rejection")
    plan_path = store.dev / "plan.md"
    if not plan_path.exists():
        fail(f"plan not found: {plan_path}")
    rnd = int(g.get("rounds", 0)) + 1
    doc = PlanDoc(store.read_text(plan_path))
    last = sorted((m for m in st["milestones"] if doc.has_milestone(m)), key=mkey)
    if not last:
        fail(f"no milestone of {a.release} found in plan.md")
    # M<k>.<i>: k = the release's last milestone, i = the next free suffix (§3), so the id shows the order it runs in
    base = mmajor(last[-1])
    used = [mkey(x)[1] for x in store.milestones() if mmajor(x) == base]
    sfx = max(used + [0]) + 1
    mid = f"M{base}.{sfx}"
    title = f"{a.release} · Fixes {sfx}"
    doc.add_milestone(mid, title, after=last[-1])
    n = int(store.state.get("next_task_id", 1))
    existing = {int(x[2:]) for x in store.tasks()}
    tids = []
    for item_text in feedback:
        while n in existing:
            n += 1
        tid = f"T-{n:03d}"
        existing.add(n)
        tids.append(tid)
        block = task_block(tid, {"title": item_text[:100], "type": "fix", "deps": [], "acceptance": [item_text],
                                 "test_notes": f"From the rejection of {a.release}: show the reviewer it is fixed.", "files": []})
        doc.put({"kind": "task", "id": tid, "lines": block.rstrip("\n").splitlines()}, mid)
    text = doc.text()
    try:
        _, _, problems = sync_plan_text(store, text)
    except ValueError as e:
        fail(f"the edited plan does not parse: {e}")
    for tid in tids:
        store.tasks()[tid]["source"] = f"release:{a.release}"
    paused = pause_ahead(store, a.release)
    g.update(status=None, rounds=rnd, decided_at=now())
    g.setdefault("history", []).append({"at": now(), "event": "rejected", "milestone": mid, "tasks": tids, **({"ref": ref} if ref else {})})
    store.stage(plan_path, text)
    store.save()
    store.log(f"release {a.release} rejected: {mid} — {title} with {', '.join(tids)}" + (f" ({ref})" if ref else ""))
    store.event("release_gate", scope=a.release, transition="reject", tasks=len(tids))
    print(f"{a.release}: rejected · {mid} {title}: {', '.join(tids)}" + (f" · paused ahead: {', '.join(paused)}" if paused else ""))
    for w in problems:
        print(f"  warning: {w}")


def archive_release_qa(store: Store, rid: str) -> None:
    """The release audit works in .dev/qa/release/, one folder for every release: the next release's round 1 used to
    overwrite this one's plan and findings (3.33.0). Once a release is recorded its audit moves to
    .dev/qa/releases/<R>/, and the next release starts from an empty folder."""
    src = store.dev / "qa" / "release"
    if not src.is_dir() or not any(src.iterdir()):
        return
    dst = store.dev / "qa" / "releases" / rid
    if dst.exists():
        dst = dst.with_name(f"{rid}-{int(time.time())}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(src), str(dst))
    except OSError as e:
        print(f"note: the release audit stays in .dev/qa/release/ ({e})")
        return
    print(f"release audit kept in {dst.relative_to(store.root)}")


def integrate_after_release(store: Store, rid: str) -> None:
    """Once R<n> is recorded, the next release built ahead on dev-kit/R<n+1> joins the main branch (§19), so its
    milestones' QA runs on their code (3.38.0: the release step left it on its branch and `qa M<n>` audited main)."""
    store.load()
    for br in sorted({v["branch"] for v in ahead_tasks(store).values() if not v.get("integrated")
                      and v.get("ahead_of") == rid and v["branch"].split("/", 1)[-1].startswith("R")}):
        out, err = _sub(store, cmd_pipeline, argparse.Namespace(action="integrate", branch=br, json=False))
        store.load()
        print((err or out).strip() or f"{br}: integrate it with dev_state.py pipeline integrate {br}")


def commit_release_record(store: Store, rel: dict) -> None:
    """The record of a release (state, log, flow.json) is written after the release commit and its tag, so it used to
    be left uncommitted and the tag's successor never said the project was released (3.33.0). Commit only `.dev/`,
    when the repository has commits and nothing else is staged; the tag stays on the release commit."""
    if _git(store, "rev-parse", "--verify", "--quiet", "HEAD^{commit}") is None:
        return
    if (_git(store, "diff", "--cached", "--name-only") or "").strip():
        print("note: other changes are staged, so the release record was not committed: commit .dev/ yourself")
        return
    if _gitc(store.root, "add", "--", ".dev", timeout=60).returncode != 0:
        return
    if not (_git(store, "diff", "--cached", "--name-only", "--", ".dev") or "").strip():
        return
    r = _gitc(store.root, "commit", "-m", f"chore(release): record {rel['tag']} in .dev", "--", ".dev", timeout=60)
    if r.returncode == 0:
        print(f"release record committed ({str(_git(store, 'rev-parse', '--short', 'HEAD'))}); the tag {rel['tag']} stays on the release commit")


def cmd_release_record(store: Store, a: argparse.Namespace) -> None:
    """Record a cut release: the milestones it ships no longer wait for a release (conventions.md §19). A planned
    release is recorded only after its approval (`release-decide --approve`)."""
    store.load()
    ms = store.milestones()
    rid = None
    if a.release:
        st = _planned(store, a.release)
        if st["status"] != "deploying_prod":
            fail(f"{a.release} is {st['status'].replace('_', ' ')}; it is recorded after its approval (release-decide {a.release} --approve)")
        rid, names = a.release, st["closed"]
    elif not a.hotfix:
        cur = current_release(store) if store.state.get("release_plan") else None
        if cur:
            fail(f"releases are planned: record {cur['id']} with --release {cur['id']} after its approval")
        fail("every release is planned since 3.0 (conventions.md §19): group the milestones under `## R<n>` in plan.md "
             "(sync-plan does it for an older plan), then release-submit, release-decide --approve and release-record "
             "--release R<n>; only a hotfix (--hotfix T-nnn) is recorded without approval")
    if rid:
        pass
    elif a.hotfix:
        store.task(a.hotfix)
        names: list[str] = []
    elif a.milestones:
        names = _csv(a.milestones)
        bad = [m for m in names if m not in ms or ms[m].get("gate") not in ("passed", "skipped")]
        if bad:
            fail(f"not closed (gate passed or skipped): {', '.join(bad)}")
    else:
        names = lifecycle(store)["release"]["milestones"]
        if not names:
            fail("no closed milestone waiting for a release (use --hotfix T-nnn for a patch release)")
    rel = {"version": a.version, "tag": a.tag or f"v{a.version}", "milestones": names, "at": now()}
    if rid:
        rel["release"] = rid
        try:
            evs = tel.read_events(store.dev)[0]
        except (OSError, ValueError):
            evs = []
        scopes = {rid, *names, *(t for t, v in store.tasks().items() if v["milestone"] in names)}
        store.stage(store.dev / "releases" / rid / "flow.json", json.dumps({
            "release": rid, "version": a.version, "milestones": names, "at": now(), "human_wait_s": human_wait(evs, scopes),
            "milestones_wait_s": {m: _flow_field(store, m, "human_wait_s") for m in names}}, indent=2) + "\n")
        g = release_gate(store, rid)
        g.update(status="released")
        g.setdefault("history", []).append({"at": now(), "event": "released", "version": a.version})
        f = (store.state.get("flags") or {}).get(flag_name(rid))
        if f and f.get("state") != "on":
            print(f"warning: {flag_name(rid)} is {f.get('state')}: the release is recorded with its behaviour switched off "
                  f"(DS flag set {flag_name(rid)} on once it is on in production)", file=sys.stderr)
        cleanup = flag_cleanup_task(store, rid) if f else None
    if a.hotfix:
        rel["hotfix"] = a.hotfix
    store.state.setdefault("releases", []).append(rel)
    store.save()
    hooks = [lambda: archive_release_qa(store, rid)] if rid else []
    if not getattr(a, "no_commit", False):
        hooks.append(lambda: commit_release_record(store, rel))
        if rid:
            hooks.append(lambda: integrate_after_release(store, rid))
    store.after_commit = hooks
    store.log(f"release {rel['version']} ({rel['tag']}): {', '.join(names) or 'hotfix ' + str(a.hotfix)}")
    print(f"release {rel['version']} recorded ({rel['tag']}): {', '.join(names) or 'hotfix ' + a.hotfix} · phase {phase_label(store)}")
    if rid and (store.state.get("flags") or {}).get(flag_name(rid)):
        ct = store.state["flags"][flag_name(rid)].get("cleanup_task")
        print(f"{ct}: Remove flag {flag_name(rid)}" if ct and ct != "pending"
              else f"Remove flag {flag_name(rid)}: added to the next release once it is planned")


# --------------------------------------------------------------------------- release flags (conventions.md §21)
def flags_cfg(store: Store) -> dict:
    return {**DEFAULT_AUTONOMY["release_flags"], **((store.state.get("autonomy") or {}).get("release_flags") or {})}


def flag_name(rid: str) -> str:
    return f"release_{rid}"


def ensure_flags(store: Store) -> list[str]:
    """With release flags on, every planned release not released yet has its flag, created off."""
    if not flags_cfg(store)["enabled"]:
        return []
    reg = store.state.setdefault("flags", {})
    made = []
    for r in store.state.get("release_plan") or []:
        name = flag_name(r["id"])
        if name not in reg and release_status(store, r["id"])["status"] != "released":
            reg[name] = {"release": r["id"], "state": "off", "created_at": now(), "history": []}
            made.append(name)
    return made


def flag_problems(store: Store) -> list[str]:
    """Feature tasks of a release that do not wrap their behaviour in its flag (warnings of sync-plan)."""
    if not flags_cfg(store)["enabled"]:
        return []
    out = []
    for tid, t in store.tasks().items():
        rid = release_of(store, t["milestone"])
        if not rid or t.get("type") != "feature" or t.get("status") in FINISHED or t.get("lane") == "hotfix":
            continue
        if t.get("flag") != flag_name(rid):
            out.append(f"{tid}: feature task of {rid} without `flag: {flag_name(rid)}` (release flags are on, §21)"
                       if not t.get("flag") else f"{tid}: flag {t['flag']} is not the flag of its release ({flag_name(rid)})")
    return out


def cmd_flag(store: Store, a: argparse.Namespace) -> None:
    """list [--json] | set NAME on|off [--rollback] [--note]: what is switched where. The switch itself is done by
    `release` (on, after the approval) and `deploy --rollback R<n>` (off) with the project's provider; this records it."""
    store.load()
    reg = store.state.setdefault("flags", {})
    if a.action == "list":
        rows = [{"name": k, **{x: v.get(x) for x in ("release", "state", "created_at", "removed_at")},
                 "last": (v.get("history") or [None])[-1]} for k, v in sorted(reg.items())]
        if a.json:
            print(json.dumps({"config": flags_cfg(store), "flags": rows}, indent=2))
        else:
            print("\n".join(f"{r['name']}: {r['state']} ({r['release']})" for r in rows) or "no release flags")
        return
    if not a.name or a.value not in ("on", "off", "removed"):
        fail("usage: flag set release_R<n> on|off|removed [--rollback] [--note]")
    f = reg.get(a.name)
    if f is None:
        fail(f"unknown flag {a.name}" + (f"; flags: {', '.join(sorted(reg))}" if reg else " (release flags are off)"))
    if a.value == "on":
        st = release_status(store, f["release"])["status"]
        if st not in ("deploying_prod", "released"):
            fail(f"{a.name} turns on only after {f['release']} is approved (it is {st.replace('_', ' ')}): "
                 f"release-decide {f['release']} --approve")
    event = "rollback" if a.rollback else a.value
    f["state"] = a.value
    if a.value == "removed":
        f["removed_at"] = now()
    f.setdefault("history", []).append({"at": now(), "event": event, **({"note": a.note[:200]} if a.note else {})})
    store.save()
    store.log(f"flag {a.name} {event}" + (f": {a.note}" if a.note else ""))
    store.event("flag", scope=f["release"], transition=event)
    print(f"{a.name}: {f['state']}" + (" (rolled back)" if a.rollback else ""))


def flag_cleanup_task(store: Store, rid: str) -> str | None:
    """After a flagged release ships, the chore that removes its flag goes to the first open milestone of the next
    release (§12). None (and a pending mark) when no later release is planned yet: sync-plan adds it then."""
    name = flag_name(rid)
    f = (store.state.get("flags") or {}).get(name)
    if not f or f.get("cleanup_task"):
        return None
    rels = [r["id"] for r in store.state.get("release_plan") or []]
    later = rels[rels.index(rid) + 1:] if rid in rels else []
    target = next((m for r in later for m in next(x for x in store.state["release_plan"] if x["id"] == r)["milestones"]
                   if store.milestones().get(m, {}).get("gate", "pending") == "pending"), None)
    plan_path = store.dev / "plan.md"
    if target is None or not plan_path.exists():
        f["cleanup_task"] = "pending"
        return None
    doc = PlanDoc(store.read_text(plan_path))
    if not doc.has_milestone(target):
        f["cleanup_task"] = "pending"
        return None
    n = int(store.state.get("next_task_id", 1))
    while f"T-{n:03d}" in store.tasks():
        n += 1
    tid = f"T-{n:03d}"
    block = task_block(tid, {"title": f"Remove flag {name}", "type": "chore", "deps": [],
                             "acceptance": [f"{name} and the code paths for its off state are gone; the suite passes"],
                             "test_notes": f"{rid} is released with {name} on: delete the flag and its old branch.", "files": []})
    doc.put({"kind": "task", "id": tid, "lines": block.rstrip("\n").splitlines()}, target)
    text = doc.text()
    try:
        sync_plan_text(store, text)
    except ValueError:
        f["cleanup_task"] = "pending"
        return None
    store.tasks()[tid]["source"] = f"flag:{name}"
    store.stage(plan_path, text)
    f["cleanup_task"] = tid
    return tid


# --------------------------------------------------------------------------- production health (conventions.md §21)
HEALTH_FILE = "prod-health.json"
HEALTH_KEEP = 30


def health_cfg(store: Store) -> dict | None:
    pr = (store.state.get("autonomy") or {}).get("production") or {}
    hc = {**HEALTH_DEFAULTS, **(pr.get("health") or {})}
    return hc if (hc.get("command") or hc.get("url")) else None


def health_log(root: Path) -> dict:
    try:
        d = json.loads((root / ".dev" / "run" / HEALTH_FILE).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def run_health(root: Path, hc: dict) -> dict:
    """One health check: the command (exit 0) or the URL (a 2xx/3xx answer), with a time limit."""
    t0 = time.monotonic()
    if hc.get("command"):
        target = hc["command"]
        try:
            p = subprocess.run(hc["command"], shell=True, cwd=root, capture_output=True, text=True, timeout=120)
            out = (p.stderr or p.stdout or "").strip()[-200:]
            ok, detail = p.returncode == 0, f"exit {p.returncode}" + (f": {out}" if out and p.returncode else "")
        except subprocess.TimeoutExpired:
            ok, detail = False, "timed out after 120 s"
    else:
        import urllib.request
        import urllib.error
        target = hc["url"]
        try:
            with urllib.request.urlopen(urllib.request.Request(hc["url"], headers={"User-Agent": "dev-kit-health"}), timeout=20) as r:
                ok, detail = 200 <= r.status < 400, f"HTTP {r.status}"
        except urllib.error.HTTPError as e:
            ok, detail = False, f"HTTP {e.code}"
        except (urllib.error.URLError, OSError, ValueError) as e:
            ok, detail = False, str(getattr(e, "reason", e))[:200]
    return {"at": now(), "ok": ok, "target": target[:200], "detail": detail.strip()[:240], "duration_s": round(time.monotonic() - t0, 2)}


def health_issue(store: Store, res: dict) -> tuple[str, bool]:
    """A failed check opens one expedite issue per check; while it is open, the next failures update it."""
    key = hashlib.sha1(res["target"].encode()).hexdigest()[:10]
    for iid, i in issues(store).items():
        if i.get("health_check") == key and i["status"] not in ("done", "wontfix", "duplicate"):
            i["failures"] = int(i.get("failures") or 1) + 1
            i["last_failed_at"], i["last_detail"] = res["at"], res["detail"]
            write_issues_md(store)
            return iid, False
    iid = new_issue_id(store)
    issues(store)[iid] = {
        "title": f"Production health check failing: {res['target'][:80]}", "type": "bug", "class": "expedite",
        "severity": "high", "effort": None, "status": "open", "affects": [],
        "acceptance": [f"the production health check passes ({res['target'][:120]})"], "origin": "deploy", "tasks": [],
        "scheduled_in": None, "duplicate_of": None, "created_at": now(), "closed_at": None, "note": res["detail"],
        "closed_milestones_at_creation": closed_count(store), "health_check": key, "failures": 1,
        "last_failed_at": res["at"], "last_detail": res["detail"]}
    write_issues_md(store)
    return iid, True


def cmd_prod_check(store: Store, a: argparse.Namespace) -> None:
    """Run the production health check (autonomy.production.health) once and record it in .dev/run/prod-health.json;
    a failure opens (or updates) an expedite issue and shows in Needs you. `--due` runs it only when interval_min
    passed since the last check (autopilot and status run it so); `deploy` can offer a scheduled task."""
    store.load()
    hc = health_cfg(store)
    if hc is None:
        fail('no production health check: set autonomy.production.health {"command": "..."} or {"url": "https://..."}')
    if a.due:
        last = (health_log(store.root).get("checks") or [None])[-1]
        at = datetime.fromisoformat(str(last["at"]).replace("Z", "+00:00")) if last else None
        if at and (_clock() - at).total_seconds() < hc["interval_min"] * 60:
            print("prod-check: not due")
            return
    res = run_health(store.root, hc)  # outside the state lock: a slow check never holds other commands
    with store.transaction():
        log = health_log(store.root)
        checks = (log.get("checks") or [])[-(HEALTH_KEEP - 1):] + [res]
        issue, created = (None, False)
        if not res["ok"]:
            issue, created = health_issue(store, res)
            res["issue"] = issue
            store.save()
        streak = 0
        for c in reversed(checks):
            if c["ok"] != res["ok"]:
                break
            streak += 1
        out = {"checks": checks, "last": res, "streak": streak}
        store.stage(store.dev / "run" / HEALTH_FILE, json.dumps(out, indent=2) + "\n")
        store.save()
        store.event("prod_check", status="ok" if res["ok"] else "failed")
        if not res["ok"]:
            store.log(f"prod-check failed ({res['detail']}): {issue}" + (" opened" if created else " updated"))
            if created:
                queue_notice(store, f"dev-kit: production health check failing ({issue})")
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"prod-check: {'ok' if res['ok'] else 'FAILED'} · {res['detail']}"
              + (f" · {issue} {'opened' if created else 'updated'} (expedite)" if issue else ""))
    if not res["ok"]:
        sys.exit(1)


def health_needs(store: Store) -> list[dict]:
    """Needs you: the last health check failed and its issue is still open."""
    last = health_log(store.root).get("last") or {}
    i = issues(store).get(last.get("issue") or "")
    if last.get("ok") is not False or not i or i["status"] in ("done", "wontfix", "duplicate"):
        return []
    return [{"kind": "prod_health", "issue": last["issue"], "failures": i.get("failures", 1), "since": i.get("created_at"),
             "detail": last.get("detail"), "target": last.get("target"), "tasks": i.get("tasks") or []}]


def queue_notice(store: Store, text: str) -> None:
    """Queue a desktop notification; the Stop hook (dev_agent_hook.py) shows it at the end of the turn. Only when
    autonomy.ui.notify is on. Text only, never project data beyond ids and scores."""
    if not (store.state.get("autonomy", {}).get("ui") or {}).get("notify"):
        return
    run = store.dev / "run"
    run.mkdir(parents=True, exist_ok=True)
    clean = re.sub(r"[\x00-\x1f\x7f]", " ", text).strip()[:200]
    with (run / "notify.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": now(), "text": clean}, ensure_ascii=False) + "\n")


def cmd_notify(store: Store, a: argparse.Namespace) -> None:
    store.load()
    queue_notice(store, a.text)
    on = (store.state.get("autonomy", {}).get("ui") or {}).get("notify")
    print("notification queued: shown at the end of the turn" if on else
          "notification skipped: autonomy.ui.notify is off")  # a silent command looked like a failure (3.34.0)


def count_open_questions(store: Store, blocking: bool = False) -> int:
    """Open questions in open-questions.md. `blocking`: only those raised with no assumption: a question the work
    already went on with (an assumption recorded, usually an ADR) waits in Needs you without stopping the next step
    (3.34.0: such a question sent autopilot to interview --gaps before the release)."""
    path = store.dev / "open-questions.md"
    if not path.exists():
        return 0
    n = 0
    in_open = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("## "):
            in_open = line.strip().lower() == "## open"
            continue
        if in_open and re.match(rf"^\|\s*{dids.QUESTION}", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if blocking and len(cells) >= 5 and cells[4] not in ("", "-"):
                continue
            n += 1
    return n


def cmd_status(store: Store, a: argparse.Namespace) -> None:
    if not store.exists():
        if a.quiet_if_missing:
            return
        fail(f"no state at {store.path}", 2)
    store.load()
    if a.next:
        print(next_command(store))
        return
    if a.json:
        out = dict(store.state)
        out["progress"] = store.progress()
        tid, why = pick_next(store, None)
        out["next"] = {"task": tid, "reason": why}
        out["next_command"] = next_command(store)
        out["open_questions"] = count_open_questions(store)
        out["queue_needs"] = queue_needs(store)
        out["needs"] = all_needs(store)
        out["stale"] = stale_report(store)
        try:
            out["forecast"] = forecast(store)
        except Exception:  # noqa: BLE001
            out["forecast"] = None
        lc = lifecycle(store)
        out["phase"], out["step"], out["reopened"] = lc["phase"], lc["step"], lc["reopened"]
        out["lifecycle"] = {k: lc[k] for k in ("phases", "release", "queue", "releases")}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return
    if a.short:
        print(render_short(store))
        return
    s = store.state
    p = store.progress()
    print(f"Project: {s.get('project') or store.root.name}")
    lc = lifecycle(store)
    rel = lc["release"]
    print(f"Phase: {phase_label(store, lc)} · Language: {s.get('language') or '?'} · Autonomy: {s.get('autonomy', {}).get('level')}")
    stack = s.get("stack") or {}
    if stack:
        print("Stack: " + ", ".join(f"{k}={v}" for k, v in stack.items() if k != "detected_from" and v))
    bf = s.get("brownfield")
    if bf:
        print(f"Brownfield: mode {bf.get('mode', 'feature')} · baseline {bf.get('baseline_ref', '?')} ({str(bf.get('baseline_sha') or '?')[:7]})"
              + (f" · first milestone M{bf['first_milestone']}" if bf.get("first_milestone") else "")
              + f" · commit style {s.get('autonomy', {}).get('commit_style') or DEFAULT_COMMIT_STYLE}"
              + (" · test baseline: .dev/qa/baseline.md" if (store.dev / "qa" / "baseline.md").exists() else ""))
    revs = s.get("reviews") or {}
    if revs:
        print("Reviews: " + ", ".join(f"{k}:{v.get('verdict')}" + (f"({v['score']})" if v.get("score") is not None else "") for k, v in revs.items()))
    todo = [f"{x['key']} ({x['state']})" for x in lc["steps"].values() if x["state"] not in DONE_STEP]
    if todo and lc["phase"] in ("conception", "planning"):
        print("Steps left: " + ", ".join(todo))
    if lc.get("releases"):
        print("Releases: " + " · ".join(f"{x['id']} {x['status'].replace('_', ' ')} ({len(x['closed'])}/{len([m for m in x['milestones']])})"
                                        for x in lc["releases"]))
        if rel.get("status") == "awaiting_approval":
            g = (s.get("release_state") or {}).get(rel["release"]) or {}
            print(f"Needs your approval: {rel['release']}" + (f" · release review {g['review_doc']}" if g.get("review_doc") else "")
                  + " · approve or reject with /dev-kit:release")
    if rel["milestones"] or rel["last"]:
        last = rel["last"]
        print("Next release: " + (f"{', '.join(rel['milestones'])} closed " + ("since the last release" if store.state.get("releases") else "and not released yet") if rel["milestones"] else "nothing to release")
              + (f" · usability {rel['usability']} · docs {rel['docs']}" if rel["milestones"] else "")
              + (f" · waiting for {', '.join(rel['waiting_for'])}" if rel["waiting_for"] else "")
              + (f" · last: {last.get('tag') or last.get('version') or 'before 1.30'} ({str(last.get('at'))[:10]})" if last else ""))
    try:
        print(forecast_line(forecast(store)))
    except Exception:  # noqa: BLE001 - the status never fails on a forecast
        pass
    q = quality_cfg(store)
    print(f"Quality cut-off: overall {q['min_overall']} · per dimension {q['min_dimension']} · reviews {q['review_min_overall']}")
    if s.get("artifacts"):
        st = stale_report(store)
        items = [x["artifact"] for x in st["stale"]] + [f"review {x['review']}" for x in st["reviews"]]
        if items:
            print(f"Stale: {', '.join(items)} (the next review brings them up to date)")
    ld = store.dev / "run" / "locks"
    held = [(lp.stem, _lock_read(lp)) for lp in sorted(ld.glob("*.json"))] if ld.exists() else []
    if held:
        print("Locks: " + ", ".join(f"{n} by {(r or {}).get('holder', '?')}" + (" (expired)" if _lock_expired(r) else "") for n, r in held))
    pp = s.get("autonomy", {}).get("pause_policy", {})
    print(presence_line(s) + f" · on park: {s.get('autonomy', {}).get('on_park', 'stop_when_idle')}")
    if pp and any(v.get("action") != "ask" for v in pp.values()):
        print("Pause policy: " + " · ".join(f"{k} {v.get('action')}" for k, v in sorted(pp.items()) if v.get("action") != "ask")
              + " · every other point: ask")
    if presence_notice(s):
        print(presence_notice(s))
    for m in store.milestone_order():
        pv = store.milestones()[m].get("preview")
        if pv and not pv.get("stopped_at"):
            print(f"Preview: {m} {pv['url']} ({pv['sha'][:7]})")
    for env in sorted(s.get("deploys") or {}):
        drift = deploy_drift(store, env, getattr(a, "head_migration", None))
        if drift:
            print(drift)
    iss = [v for v in (s.get("issues") or {}).values() if v["status"] not in ("done", "wontfix", "duplicate")]
    if iss:
        hot = sum(1 for v in store.tasks().values() if v.get("lane") == "hotfix" and v["status"] not in FINISHED)
        queued = [v for v in iss if v["status"] == "open"]
        parked = sum(1 for v in iss if v["status"] == "parked")
        by = {}
        for v in queued:
            by[v.get("class")] = by.get(v.get("class"), 0) + 1
        print(f"Issues: {hot} hotfix · {len(queued)} queued (" + ", ".join(f"{n} {c}" for c, n in sorted(by.items())) +
              f") · {len(iss) - len(queued) - parked} scheduled" + (f" · {parked} parked" if parked else "") + " · run /dev-kit:backlog")
        for n in queue_needs(store):
            if n["kind"] == "queue_over_limit":
                print(f"Needs you: issue queue above the limit ({n['count']} > {n['limit']}) · plan {n['milestone']} — Issues "
                      f"with {len(n['issues'])} of them (/dev-kit:backlog)")
            elif n["kind"] == "maintenance_ready":
                print(f"Needs you: {n['count']} queued issue(s) and no open milestone · open maintenance {n['milestone']}"
                      + (f" ({n['release']})" if n["release"] else "") + " with /dev-kit:issue --maintenance")
            elif n["kind"] == "reminder_due":
                print(f"Needs you: reminder {n['issue']} is due ({n['remind_on']}) · `issue {n['issue']} --status done` when handled")
            else:
                print(f"Needs you: {n['issue']} waited {n['milestones']} closed milestones · schedule it next, park it or wontfix")
    for n in checkpoint_needs(store) + debt_needs(store):
        if n["kind"] == "checkpoint":
            print(f"Needs you: {n['title']} (review {n['target']} passed) · confirm it, or say what must change, with /dev-kit:review {n['target']}")
        else:
            print(f"Needs you: {n['text']} · promote to issues, accept with an ADR, or use the next cool-down")
    cs = store.dev / "costs" / "summary.json"
    if cs.exists():
        try:
            tot = json.loads(cs.read_text(encoding="utf-8")).get("total", {})
            tk = tot.get("tokens", 0)
            tks = f"{tk / 1e6:.1f}M" if tk >= 1e6 else f"{tk / 1e3:.0f}k"
            print(f"Cost (est., API-equivalent): US$ {tot.get('usd', 0):.2f}{'' if tot.get('usd_complete', True) else '+'} · {tks} tokens"
                  " · run /dev-kit:costs for the breakdown")
        except (OSError, json.JSONDecodeError):
            pass
    tl = store.dev / "telemetry.jsonl"
    if tl.exists():
        lines = tl.read_text(encoding="utf-8").splitlines()
        sid = (store.dev / "telemetry-session").read_text(encoding="utf-8").strip() if (store.dev / "telemetry-session").exists() else "?"
        print(f"Session log: {len(lines)} events · last session {sid} · run /dev-kit:feedback for the session evaluation")
    left = leftover_pids(store)
    if left:
        print(f"Leftover agent processes: {len(left)} (run `dev_state.py cleanup`)")
    bl = board_line(store)
    if bl:
        print(bl)
    print(f"Tasks: {p['done']}/{p['total'] - p['dropped']} done · {p['in_progress']} in progress · {p['blocked']} blocked · {p['todo']} todo"
          + (f" · {p['dropped']} dropped" if p["dropped"] else ""))
    for m in store.milestone_order():
        info = store.milestones()[m]
        ts = {t: v for t, v in store.tasks().items() if v["milestone"] == m}
        done = sum(1 for v in ts.values() if v["status"] == "done")
        live = sum(1 for v in ts.values() if v["status"] != "dropped")
        sc = f" score {info['score']}" if info.get("score") is not None else ""
        print(f"\n{m} — {info.get('title')} [{done}/{live}] gate: {info.get('gate', 'pending')}{sc} (qa runs: {info.get('qa_runs', 0)})")
        for tid in sorted(ts, key=lambda x: int(x[2:])):
            v = ts[tid]
            mark = {"done": "x", "in_progress": ">", "blocked": "!", "todo": " ", "dropped": "-"}[v["status"]]
            extra = f" — blocked: {v['blocked_reason']}" if v["status"] == "blocked" else ""
            extra += f" — dropped: {v.get('dropped_reason')}" if v["status"] == "dropped" else ""
            extra += f" ({v['commit'][:7]})" if v.get("commit") else ""
            print(f"  [{mark}] {tid} ({v['type']}) {v['title']}{extra}")
    tid, why = pick_next(store, None)
    # with no task left, the next command (queued issues, a release, the backlog) says more than "all tasks done" (3.32.0)
    print(f"\nNext: {tid + ' ' + store.tasks()[tid]['title'] if tid else why + ' · ' + next_command(store)}")
    oq = count_open_questions(store)
    if oq:
        print(f"Open questions: {oq} (see .dev/open-questions.md, resolve with interview --gaps)")
    print("Help: /dev-kit:help (what to do next, how each skill works)")
    print_tip(store, "status", a)


# --------------------------------------------------------------------------- questions with options

def question_sidecar(store: Store, qid: str) -> Path:
    return store.dev / "run" / "questions" / f"{qid}.json"


def _write_json(path: Path, obj: object, store: "Store | None" = None) -> None:
    text = json.dumps(obj, ensure_ascii=False, indent=1) + "\n"
    if store is not None:
        store.stage(path, text)
    else:
        atomic_write(path, text)


def cmd_answer_question(store: Store, a: argparse.Namespace) -> None:
    """Move a question from Open to Resolved in open-questions.md with its answer (interview --gaps and every
    skill that asks use it)."""
    store.load()
    if not dids.is_id("question", a.id):
        fail("question ids look like Q-3")
    answer = re.sub(r"\s+", " ", a.answer).strip().replace("|", "/")
    if not answer:
        fail("--answer is empty")
    path = store.dev / "open-questions.md"
    lines = store.read_text(path).splitlines() if store.file_exists(path) else []
    section, row_i = None, None
    for i, line in enumerate(lines):
        if line.strip().startswith("## "):
            section = line.strip().lower()
        elif section == "## open" and re.match(rf"^\|\s*{re.escape(a.id)}\s*\|", line):
            row_i = i
    if row_i is None:
        fail(f"{a.id} is not an open question in .dev/open-questions.md")
    del lines[row_i]
    res = next((i for i, line in enumerate(lines) if line.strip().lower() == "## resolved"), None)
    if res is None:
        lines += ["", "## Resolved", "| id | resolved on | answer | ADR / task |", "|---|---|---|---|"]
        res = len(lines) - 3
    j = res + 1
    while j < len(lines) and (lines[j].startswith("|") or not lines[j].strip() and j + 1 < len(lines) and lines[j + 1].startswith("|")):
        j += 1
    lines.insert(j, f"| {a.id} | {today()} | {answer} | {(a.ref or '-').replace('|', '/')} |")
    store.stage(path, "\n".join(lines).rstrip("\n") + "\n")
    side = question_sidecar(store, a.id)
    try:
        q = json.loads(store.read_text(side))
    except (OSError, json.JSONDecodeError):
        q = {"id": a.id}
    _write_json(side, store=store, obj={**q, "answered": True, "answer": answer, "answered_at": now()})
    meta = (store.state.get("question_meta") or {}).pop(a.id, None) or {}
    record_wait(store, "question", meta.get("at") or q.get("at"), meta.get("scope"))
    store.save()
    store.log(f"answer-question {a.id}: {answer}")
    print(f"{a.id} resolved: {answer}")


# --------------------------------------------------------------------------- plan edits (plan-apply, move-task, new-milestone, reorder)

HEADING_RE = re.compile(r"^#{1,3}\s")
TOP_HEADING_RE = re.compile(r"^#{1,2}\s")


class PlanDoc:
    """plan.md as segments: task sections (`### T-nnn` up to the next heading of level 3 or less) and text
    segments (everything else, a new one at every `#`/`##` heading), so tasks and milestones can be moved
    without touching the text around them."""

    def __init__(self, text: str):
        self.segs: list[dict] = []
        cur: dict | None = None
        for line in text.splitlines():
            tm = TASK_RE.match(line)
            if tm or TOP_HEADING_RE.match(line) or (cur and cur["kind"] == "task" and HEADING_RE.match(line)):
                cur = {"kind": "task", "id": tm.group(1), "lines": [line]} if tm else {"kind": "text", "lines": [line]}
                self.segs.append(cur)
            elif cur is None:
                cur = {"kind": "text", "lines": [line]}
                self.segs.append(cur)
            else:
                cur["lines"].append(line)
        for s in self.segs:
            if s["kind"] == "task":
                while len(s["lines"]) > 1 and not s["lines"][-1].strip():
                    s["lines"].pop()

    def milestone_of(self) -> list[str | None]:
        out, m = [], None
        for s in self.segs:
            first = s["lines"][0] if s["lines"] else ""
            mm = MILESTONE_RE.match(first)
            if s["kind"] == "text" and mm:
                m = mm.group(1)
            elif s["kind"] == "text" and TOP_HEADING_RE.match(first):
                m = None
            out.append(m)
        return out

    def find(self, tid: str) -> int | None:
        return next((i for i, s in enumerate(self.segs) if s["kind"] == "task" and s["id"] == tid), None)

    def has_milestone(self, m: str) -> bool:
        return m in self.milestone_of()

    def _end_of(self, m: str) -> int:
        owners = self.milestone_of()
        idx = [i for i, o in enumerate(owners) if o == m]
        return idx[-1] + 1

    def put(self, seg: dict, m: str, before: str | None = None) -> None:
        if before:
            self.segs.insert(self.find(before), seg)  # type: ignore[arg-type]
        else:
            self.segs.insert(self._end_of(m), seg)

    def move(self, tid: str, m: str, before: str | None = None) -> None:
        seg = self.segs.pop(self.find(tid))  # type: ignore[arg-type]
        self.put(seg, m, before)

    def reorder(self, order: list[str]) -> None:
        slots = sorted(self.find(x) for x in order)  # type: ignore[type-var]
        segs = {x: self.segs[self.find(x)] for x in order}  # type: ignore[index]
        for slot, x in zip(slots, order):
            self.segs[slot] = segs[x]

    def add_milestone(self, m: str, title: str, after: str | None = None) -> None:
        owners = self.milestone_of()
        nums = [(mkey(o), i) for i, o in enumerate(owners) if o]
        if after:
            at = self._end_of(after)
        else:
            at = (max(i for n, i in nums if n == max(n for n, _ in nums)) + 1) if nums else len(self.segs)
        self.segs.insert(at, {"kind": "text", "lines": [f"## {m} — {title}", ""]})

    @staticmethod
    def _first(s: dict) -> str:
        return s["lines"][0] if s["lines"] else ""

    def _is_top(self, s: dict) -> bool:
        return s["kind"] == "text" and bool(TOP_HEADING_RE.match(self._first(s)))

    def release_map(self) -> tuple[dict, list[str]]:
        """({milestone: release or None}, release ids in plan order), read the way parse_plan reads them."""
        rmap: dict = {}
        rids: list[str] = []
        cur: str | None = None
        for s in self.segs:
            if s["kind"] != "text":
                continue
            first = self._first(s)
            r, m = RELEASE_RE.match(first), MILESTONE_RE.match(first)
            if r:
                cur = r.group(1)
                rids.append(cur)
            elif m:
                rmap[m.group(1)] = cur
            elif first.startswith("# "):
                cur = None
        return rmap, rids

    def _block(self, m: str) -> tuple[int, int] | None:
        """The segments of a milestone: its heading and the tasks below it, up to the next `#`/`##` heading."""
        for i, s in enumerate(self.segs):
            mm = MILESTONE_RE.match(self._first(s)) if s["kind"] == "text" else None
            if mm and mm.group(1) == m:
                j = i + 1
                while j < len(self.segs) and not self._is_top(self.segs[j]):
                    j += 1
                return i, j
        return None

    def _release_at(self, rid: str) -> int | None:
        return next((i for i, s in enumerate(self.segs) if s["kind"] == "text" and (r := RELEASE_RE.match(self._first(s))) and r.group(1) == rid), None)

    def move_milestone(self, m: str, rid: str) -> None:
        """Move a milestone with its tasks under release `rid`, in milestone-number order among the ones already there."""
        i, j = self._block(m)  # type: ignore[misc]
        blk = self.segs[i:j]
        del self.segs[i:j]
        pos = k = (self._release_at(rid) or 0) + 1
        n = mkey(m)
        while k < len(self.segs):
            s = self.segs[k]
            if self._is_top(s):
                mm = MILESTONE_RE.match(self._first(s))
                if not mm:
                    break
                e = k + 1
                while e < len(self.segs) and not self._is_top(self.segs[e]):
                    e += 1
                if mkey(mm.group(1)) < n:
                    pos = e
                k = e
                continue
            k += 1
        self.segs[pos:pos] = blk

    def add_release(self, rid: str, title: str) -> None:
        self.segs.append({"kind": "text", "lines": [f"## {rid} — {title}" if title else f"## {rid}", ""]})

    def drop_release(self, rid: str) -> None:
        del self.segs[self._release_at(rid)]  # type: ignore[arg-type]

    def text(self) -> str:
        out: list[str] = []
        for s in self.segs:
            lines = list(s["lines"])
            if out and out[-1].strip() and lines and (s["kind"] == "task" or TOP_HEADING_RE.match(lines[0])):
                out.append("")
            out += lines
            if s["kind"] == "task":
                out.append("")
        return "\n".join(out).rstrip("\n") + "\n"


def plan_edit(store: Store, ops: list[dict], text: str) -> tuple[str, list[str], list[str], dict]:
    """Apply plan edits to state (in memory) and to plan.md text. Every operation is checked against the state
    as the earlier ones left it; nothing is written here. Returns (new plan text, changes, errors, effects)."""
    doc = PlanDoc(text)
    ts, ms = store.tasks(), store.milestones()
    errors: list[str] = []
    changes: list[str] = []
    moved: set[str] = set()
    effects: dict = {"new_milestones": [], "scheduled": [], "moved": [], "moved_milestones": [], "new_releases": [],
                     "dropped_releases": []}
    touched: set[str] = set()  # releases a change of this draft touched: their size is checked at the end
    moved_ms: set[str] = set()

    def gate(m: str) -> str:
        return ms[m].get("gate", "pending") if m in ms else "missing"

    def open_m(m: str, where: str, op: dict | None = None) -> bool:
        if m not in ms or not doc.has_milestone(m):
            errors.append(f"{where}: milestone {m} does not exist")
            return False
        if op is not None and ms[m].get("frozen_at") and not op.get("confirm_frozen"):
            errors.append(f"{where}: {m} is frozen since its QA began; confirm to add it anyway ({frozen_cost(m)})")
            return False
        if gate(m) != "pending":
            errors.append(f"{where}: the gate of {m} is {gate(m)}; a closed milestone takes no change")
            return False
        return True

    def rel_status(rid: str | None) -> str:
        return "in_progress" if not rid or rid in effects["new_releases"] else release_status(store, rid)["status"]

    def before_ok(before: str | None, m: str, where: str, tid: str | None = None) -> bool:
        if not before:
            return True
        if before == tid or before not in ts or ts[before]["milestone"] != m or doc.find(before) is None:
            errors.append(f"{where}: {before} is not a task of {m} in the plan")
            return False
        return True

    for n, op in enumerate(ops, 1):
        where, kind = f"change {n}", op.get("op")
        if kind == "new_milestone":
            m, title = op.get("milestone", ""), str(op.get("title") or "").strip()
            nxt = dids.next_milestone(ms, (store.state.get("ids") or {}).get("retired") or (),
                                      int((store.state.get("brownfield") or {}).get("first_milestone") or 1))
            if effects["new_milestones"]:
                errors.append(f"{where}: one new milestone per draft")
            elif m != nxt:
                errors.append(f"{where}: the new milestone must be {nxt} (milestones are never inserted or renumbered)")
            elif not title:
                errors.append(f"{where}: the new milestone needs a title")
            elif op.get("release") and op["release"] not in effects["new_releases"]:
                errors.append(f"{where}: a new milestone goes into a release only when this draft creates it")
            else:
                ms[m] = {"title": title, "gate": "pending", "qa_runs": 0}
                if op.get("release"):  # the release this draft appended last: the milestone goes under it (3.32.0)
                    doc.segs.append({"kind": "text", "lines": [f"## {m} — {title}", ""]})
                    touched.add(op["release"])
                else:
                    doc.add_milestone(m, title)
                effects["new_milestones"].append(m)
                changes.append(f"new milestone {m} — {title}" + (f" in {op['release']}" if op.get("release") else ""))
        elif kind == "move_milestone":
            m, rid = op.get("milestone", ""), op.get("release", "")
            rmap, rids = doc.release_map()
            if not rids:
                errors.append(f"{where}: the plan has no planned releases; group the milestones with /dev-kit:plan first")
            elif rid not in rids:
                errors.append(f"{where}: release {rid} does not exist")
            elif open_m(m, where):
                old = rmap.get(m)
                busy = [t for t, v in ts.items() if v["milestone"] == m and v["status"] == "in_progress"]
                if old == rid:
                    errors.append(f"{where}: {m} is already in {rid}")
                elif busy:
                    errors.append(f"{where}: {busy[0]} of {m} is running; the milestone stays where it is")
                elif rel_status(old) != "in_progress":
                    errors.append(f"{where}: {old} is {rel_status(old).replace('_', ' ')}; its milestones stay where they are")
                elif rel_status(rid) != "in_progress":
                    errors.append(f"{where}: {rid} is {rel_status(rid).replace('_', ' ')}; it takes no new milestone")
                else:
                    doc.move_milestone(m, rid)
                    ms[m]["release"] = rid
                    moved_ms.add(m)
                    touched.update(x for x in (old, rid) if x)
                    effects["moved_milestones"].append((m, old, rid))
                    changes.append(f"{m} {old or 'no release'} → {rid}")
        elif kind == "new_release":
            rid, title = op.get("release", ""), str(op.get("title") or "").strip()
            _, rids = doc.release_map()
            nxt = dids.next_release(rids, (store.state.get("ids") or {}).get("retired") or ())
            if not rids:
                errors.append(f"{where}: the plan has no planned releases; group the milestones with /dev-kit:plan first")
            elif rid != nxt:
                errors.append(f"{where}: the new release must be {nxt} (releases are never inserted or renumbered)")
            else:
                doc.add_release(rid, title)
                effects["new_releases"].append(rid)
                if op.get("maintenance"):  # a maintenance release may hold a single milestone (3.32.0)
                    effects.setdefault("maintenance_releases", []).append(rid)
                touched.add(rid)
                changes.append(f"new release {rid}" + (f" — {title}" if title else ""))
        elif kind == "drop_release":
            rid = op.get("release", "")
            rmap, rids = doc.release_map()
            left = [x for x, r in rmap.items() if r == rid]
            if rid not in rids:
                errors.append(f"{where}: release {rid} does not exist")
            elif left:
                errors.append(f"{where}: {rid} still holds {', '.join(left)}; move them out first")
            elif rel_status(rid) == "released":
                errors.append(f"{where}: {rid} is released and stays in the plan")
            else:
                doc.drop_release(rid)
                touched.discard(rid)
                effects["dropped_releases"].append(rid)
                changes.append(f"release {rid} removed")
        elif kind == "move_task":
            tid, m, before = op.get("task", ""), op.get("milestone", ""), op.get("before")
            t = ts.get(tid)
            if t is None or t["status"] == "dropped" or doc.find(tid) is None:
                errors.append(f"{where}: {tid} is not a task of the plan")
            elif t["status"] != "todo":
                errors.append(f"{where}: {tid} is {t['status']}; only tasks not started can move")
            elif t.get("lane") == "hotfix":
                errors.append(f"{where}: {tid} is a hotfix; it stays in its milestone")
            elif gate(t["milestone"]) != "pending":
                errors.append(f"{where}: {tid} is in {t['milestone']}, whose gate is {gate(t['milestone'])}")
            elif open_m(m, where, op if m != t["milestone"] else None) and before_ok(before, m, where, tid):
                old = t["milestone"]
                doc.move(tid, m, before)
                t["milestone"] = m
                if old != m and ms[m].get("frozen_at"):
                    t["scope_after_freeze"] = True
                moved.add(tid)
                effects["moved"].append((tid, old, m))
                changes.append(f"{tid} {old} → {m}" + (f" (before {before})" if before else "") if old != m
                               else f"{tid} placed before {before}" if before else f"{tid} to the end of {m}")
        elif kind == "reorder":
            m, order = op.get("milestone", ""), list(op.get("tasks") or [])
            if not open_m(m, where):
                continue
            if len(set(order)) != len(order):
                errors.append(f"{where}: a task appears twice in the new order")
                continue
            bad = [x for x in order if x not in ts or ts[x]["milestone"] != m or doc.find(x) is None]
            if bad:
                errors.append(f"{where}: {bad[0]} is not a task of {m} in the plan")
                continue
            fixed = [x for x in order if ts[x]["status"] not in ("todo", "blocked")]
            if fixed:
                errors.append(f"{where}: {fixed[0]} is {ts[fixed[0]]['status']}; only tasks not started are reordered")
                continue
            doc.reorder(order)
            changes.append(f"{m}: order {', '.join(order)}")
        elif kind == "set_issue_status":
            iid, to = op.get("issue", ""), op.get("status", "")
            i = issues(store).get(iid)
            if i is None:
                errors.append(f"{where}: unknown issue {iid}")
            elif to == "parked" and i["status"] != "open":
                errors.append(f"{where}: {iid} is {i['status']}; only an open issue is parked")
            elif to == "open" and i["status"] != "parked":
                errors.append(f"{where}: {iid} is {i['status']}, not parked")
            elif to == "wontfix" and i["status"] not in ("open", "parked"):
                errors.append(f"{where}: {iid} is {i['status']}; only an open or parked issue is closed as wontfix")
            else:
                i["status"] = to
                if to == "parked":
                    i["parked_at"] = now()
                if to == "wontfix":
                    i["closed_at"] = now()
                effects.setdefault("issue_status", []).append((iid, to))
                changes.append(f"{iid} → {to}")
        elif kind == "schedule_issue":
            iid, m, before = op.get("issue", ""), op.get("milestone", ""), op.get("before")
            i = issues(store).get(iid)
            if i is None:
                errors.append(f"{where}: unknown issue {iid}")
            elif i["status"] != "open":
                errors.append(f"{where}: {iid} is {i['status']}, not open")
            elif i.get("class") == "expedite":
                errors.append(f"{where}: {iid} is expedite; it goes through the hotfix lane (/dev-kit:issue {iid})")
            elif i.get("class") == "change" or i.get("type") == "change":
                errors.append(f"{where}: {iid} changes the scope; it goes through the PRD first (/dev-kit:issue {iid})")
            elif open_m(m, where, op) and before_ok(before, m, where):
                info = buffer_info(store, m)
                if m not in effects["new_milestones"] and info["free"] <= 0 and not op.get("force"):
                    errors.append(f"{where}: the issue buffer of {m} is full ({info['used']} of {info['capacity']}); "
                                  "confirm to go over it")
                    continue
                ttype = "fix" if i["type"] == "bug" else ("chore" if i.get("class") == "intangible" else "feature")
                tid = store.new_task_id()
                t = {"title": i["title"], "milestone": m, "type": ttype, "status": "todo", "deps": [],
                     "acceptance": i.get("acceptance") or [f"{iid} resolved: {i['title']}"],
                     "test_notes": f"start with a failing regression test that reproduces {iid}" if i["type"] == "bug"
                     else f"cover the change with tests; see {iid}",
                     "files": list(i.get("files") or []), "commit": None, "blocked_reason": None, "source": f"issue:{iid}",
                     "started_at": None, "done_at": None, **({"scope_after_freeze": True} if ms[m].get("frozen_at") else {})}
                ts[tid] = t
                doc.put({"kind": "task", "id": tid, "lines": task_block(tid, t).rstrip("\n").splitlines()}, m, before)
                i.setdefault("tasks", []).append(tid)
                i["status"], i["scheduled_in"] = "scheduled", m
                effects["scheduled"].append((iid, tid, m))
                changes.append(f"{iid} → {tid} in {m}" + (" (over the issue buffer)" if info["free"] <= 0 and m not in effects["new_milestones"] else ""))
        else:
            errors.append(f"{where}: unknown operation {kind}")

    # a release holds RELEASE_SIZE milestones: checked once the whole draft is in place
    rmap, rids = doc.release_map()
    for rid in sorted(touched):
        n = sum(1 for r in rmap.values() if r == rid)
        low = 1 if rid in effects.get("maintenance_releases", []) else RELEASE_SIZE[0]
        if rid in rids and not low <= n <= RELEASE_SIZE[1]:
            errors.append(f"{rid} would hold {n} milestone{'s' if n != 1 else ''}; a release holds {RELEASE_SIZE[0]} to {RELEASE_SIZE[1]}")

    # a task never sits in an earlier milestone (or release) than a task it depends on (done dependencies do not count)
    ridx = {r: i for i, r in enumerate(rids)}
    rank = {m: (ridx.get(rmap.get(m), len(rids)) if rids else 0, mkey(m)) for m in ms}
    moved |= {t for t, v in ts.items() if v["milestone"] in moved_ms and v["status"] not in FINISHED}
    for tid in sorted(moved):
        t = ts[tid]
        for d in sorted(set(t.get("deps", [])) | set(t.get("consumes") or [])):
            dt = ts.get(d)
            if dt and dt["status"] != "done" and rank.get(dt["milestone"], (0, 0)) > rank[t["milestone"]]:
                errors.append(f"{tid} depends on {d}, which is in a later milestone ({dt['milestone']})")
        for x, xt in sorted(ts.items()):
            if tid in (xt.get("deps") or []) and xt["status"] not in FINISHED and rank.get(xt["milestone"], (0, 0)) < rank[t["milestone"]]:
                errors.append(f"{x} depends on {tid}, which would come after it ({t['milestone']} after {xt['milestone']})")
    return doc.text(), changes, sorted(set(errors), key=errors.index), effects


PLAN_TASK, PLAN_MS = dids.TASK, dids.MILESTONE
PLAN_OPS = {
    "schedule_issue": {"issue": rf"^{dids.ISSUE}$", "milestone": rf"^{PLAN_MS}$"},
    "move_task": {"task": rf"^{PLAN_TASK}$", "milestone": rf"^{PLAN_MS}$"},
    "reorder": {"milestone": rf"^{PLAN_MS}$"},
    "new_milestone": {"milestone": rf"^{PLAN_MS}$"},
    "move_milestone": {"milestone": rf"^{PLAN_MS}$", "release": rf"^{dids.RELEASE}$"},
    "new_release": {"release": rf"^{dids.RELEASE}$"},
    "drop_release": {"release": rf"^{dids.RELEASE}$"},
    # an issue left waiting (conventions §15): park it, close it as wontfix, or open it again
    "set_issue_status": {"issue": rf"^{dids.ISSUE}$", "status": r"^(parked|wontfix|open)$"},
}
PLAN_MAX_OPS = 100
_BIDI = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069]")  # direction overrides hide what text says


def _plan_text(v: object, field: str, max_len: int, errors: list[str], required: bool = True) -> str:
    """A title in a plan operation: a string, no control or bidi-override characters, within its length."""
    if v is None or v == "":
        if required:
            errors.append(f"{field} is required")
        return ""
    if not isinstance(v, str):
        errors.append(f"{field} must be text")
        return ""
    t = "".join(c for c in _BIDI.sub("", unicodedata.normalize("NFC", v)) if unicodedata.category(c) != "Cc").strip()
    if len(t) > max_len:
        errors.append(f"{field} is longer than {max_len} characters")
    if not t and required:
        errors.append(f"{field} is required")
    return t


def plan_ops_valid(ops: object) -> tuple[list[dict], list[str]]:
    """The canonical plan operations of plan-apply, with every reason they are not valid."""
    errors: list[str] = []
    if not isinstance(ops, list) or not ops:
        return [], ["ops must be a non-empty list"]
    if len(ops) > PLAN_MAX_OPS:
        return [], [f"at most {PLAN_MAX_OPS} operations at once"]

    def pat(v: object, field: str, rx: str) -> str:
        if not isinstance(v, str) or not re.fullmatch(rx, v):
            errors.append(f"{field} is not valid")
            return ""
        return v
    out = []
    for i, op in enumerate(ops, 1):
        where = f"operation {i}"
        if not isinstance(op, dict) or op.get("op") not in PLAN_OPS:
            errors.append(f"{where}: op must be one of {', '.join(PLAN_OPS)}")
            continue
        kind = op["op"]
        o: dict = {"op": kind}
        for k, rx in PLAN_OPS[kind].items():
            o[k] = pat(op.get(k), f"{where}: {k}", rx)
        if kind in ("move_task", "schedule_issue") and op.get("before") is not None:
            o["before"] = pat(op.get("before"), f"{where}: before", rf"^{PLAN_TASK}$")
        if kind == "schedule_issue":
            o["force"] = op.get("force") is True
        if kind in ("schedule_issue", "move_task") and op.get("confirm_frozen") is True:
            o["confirm_frozen"] = True  # the user confirmed adding to a milestone frozen for QA (§15)
        if kind == "reorder":
            ts = op.get("tasks")
            if not isinstance(ts, list) or not ts or len(ts) > 200:
                errors.append(f"{where}: tasks must be a list of task ids")
            else:
                o["tasks"] = [pat(t, f"{where}: tasks", rf"^{PLAN_TASK}$") for t in ts]
        if kind == "new_milestone":
            o["title"] = _plan_text(op.get("title"), f"{where}: title", 80, errors).replace("|", "/")
        if kind == "new_release":
            o["title"] = _plan_text(op.get("title"), f"{where}: title", 80, errors, required=False).replace("|", "/")
        if kind == "new_milestone" and op.get("release") is not None:
            o["release"] = pat(op.get("release"), f"{where}: release", rf"^{dids.RELEASE}$")
        if kind == "new_release" and op.get("maintenance") is True:
            o["maintenance"] = True
        unknown = set(op) - {"op", "before", "force", "confirm_frozen", "tasks", "title", "release", "maintenance", *PLAN_OPS[kind]}
        if unknown:
            errors.append(f"{where}: unknown field {sorted(unknown)[0]}")
        out.append(o)
    return out, errors


def _load_ops(a: argparse.Namespace) -> list[dict]:
    try:
        raw = json.loads(Path(a.ops_file).read_text(encoding="utf-8") if a.ops_file else a.ops)
    except (OSError, TypeError, json.JSONDecodeError) as e:
        fail(f"the operations are not valid JSON: {e}")
    ops, errors = plan_ops_valid(raw if isinstance(raw, list) else raw.get("ops") if isinstance(raw, dict) else None)
    if errors:
        fail("; ".join(errors))
    return ops


def apply_plan_ops(store: Store, ops: list[dict], *, dry_run: bool, as_json: bool, label: str = "plan-apply") -> None:
    plan_path = store.dev / "plan.md"
    if not plan_path.exists():
        fail(f"plan not found: {plan_path}")
    text, changes, errors, eff = plan_edit(store, ops, store.read_text(plan_path))
    out = {"ok": not errors, "changes": changes, "errors": errors, "applied": False}
    if not errors and not dry_run:
        try:
            _, _, problems = sync_plan_text(store, text)
        except ValueError as e:
            fail(f"the edited plan does not parse: {e}")
        store.stage(plan_path, text)
        store.save()
        write_issues_md(store)
        for tid, old, new in eff["moved"]:
            store.event("task", task=tid, transition="move", milestone=new)
        for iid, tid, m in eff["scheduled"]:
            issue_event(store, iid, "scheduled")
        for iid, to in eff.get("issue_status") or []:
            issue_event(store, iid, to)
        store.log(f"{label}: " + "; ".join(changes))
        out.update(applied=True, warnings=problems + [f"{x['check']}: {x['id']} - {x['detail']}" for x in xref_report(store)["problems"]])
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        if errors:
            print("nothing changed:\n  " + "\n  ".join(errors))
        else:
            print(("would apply" if dry_run else "applied") + ":\n  " + "\n  ".join(changes))
            for w in out.get("warnings") or []:
                print(f"  warning: {w}")
    if errors:
        sys.exit(1)


def cmd_plan_apply(store: Store, a: argparse.Namespace) -> None:
    """Apply plan edits given as JSON: every change is checked first, then all are written together (plan.md and
    state), or none."""
    store.load()
    if sum(bool(x) for x in (a.ops, a.ops_file)) != 1:
        fail("give exactly one of --ops JSON or --ops-file FILE")
    apply_plan_ops(store, _load_ops(a), dry_run=a.dry_run, as_json=a.json)


def cmd_move_task(store: Store, a: argparse.Namespace) -> None:
    store.load()
    op = {"op": "move_task", "task": a.task, "milestone": a.milestone, **({"before": a.before} if a.before else {})}
    apply_plan_ops(store, [op], dry_run=a.dry_run, as_json=a.json, label="move-task")


def cmd_new_milestone(store: Store, a: argparse.Namespace) -> None:
    store.load()
    apply_plan_ops(store, [{"op": "new_milestone", "milestone": a.milestone, "title": a.title}], dry_run=a.dry_run,
                   as_json=a.json, label="new-milestone")


def maintenance_draft(store: Store) -> dict | None:
    """The maintenance cycle of a project whose plan is all built (3.32.0): queued standard and intangible issues with no
    open milestone to take them get a new release R<n+1> holding one new milestone M<n+1> "Maintenance", with the issues
    scheduled into it (up to autonomy.milestone_size.max). None when an open milestone can still take the queue, or the
    queue is empty. Applied only by the user (`maintenance`, from /dev-kit:issue --maintenance or autopilot's question)."""
    q = queue(store, ("standard", "intangible"))
    if not q or any(v.get("gate", "pending") == "pending" for v in store.milestones().values()):
        return None
    plan = store.dev / "plan.md"
    if not store.file_exists(plan):
        return None
    size_max = int(((store.state.get("autonomy") or {}).get("milestone_size") or {}).get("max", 12))
    pick = q[:size_max]
    m = next_ids(store, "milestone", 1)[0]
    _, rids = PlanDoc(store.read_text(plan)).release_map()
    ops: list[dict] = []
    rid = None
    if rids:
        rid = dids.next_release(rids, (store.state.get("ids") or {}).get("retired") or ())
        ops.append({"op": "new_release", "release": rid, "title": "Maintenance", "maintenance": True})
    ops.append({"op": "new_milestone", "milestone": m, "title": "Maintenance", **({"release": rid} if rid else {})})
    ops += [{"op": "schedule_issue", "issue": k, "milestone": m, "force": True} for k in pick]
    return {"milestone": m, "release": rid, "issues": pick, "left": q[size_max:], "ops": ops}


def cmd_maintenance(store: Store, a: argparse.Namespace) -> None:
    """Open the maintenance cycle (maintenance_draft): --dry-run shows it, without it the plan and state change."""
    store.load()
    d = maintenance_draft(store)
    if d is None:
        msg = ("nothing to open: " + ("no queued standard or intangible issue" if not queue(store, ("standard", "intangible"))
                                      else "an open milestone still takes the queue (pull-issues / cooldown)"))
        print(json.dumps({"ok": False, "reason": msg}) if a.json else msg)
        return
    if not a.json:
        print(f"maintenance: {d['milestone']}" + (f" in new release {d['release']}" if d["release"] else "")
              + f" with {', '.join(d['issues'])}" + (f" ({len(d['left'])} stay queued)" if d["left"] else ""))
    apply_plan_ops(store, d["ops"], dry_run=a.dry_run, as_json=a.json, label="maintenance")


def cmd_reorder(store: Store, a: argparse.Namespace) -> None:
    store.load()
    apply_plan_ops(store, [{"op": "reorder", "milestone": a.milestone, "tasks": a.tasks}], dry_run=a.dry_run,
                   as_json=a.json, label="reorder")


# --------------------------------------------------------------------------- cli

def add_risk_flags(s: argparse.ArgumentParser, tier: bool) -> None:
    s.add_argument("--risk", help="low | medium | high"); s.add_argument("--complexity", help="low | medium | high")
    s.add_argument("--uncertainty", help="low | medium | high (new API, preview, spike)")
    s.add_argument("--opportunity", help="downgrade-ok, parallel-safe, batchable, reuse:<module> (comma-separated)")
    s.add_argument("--risk-reasons", dest="risk_reasons", help="why, separated by ;")
    if tier:
        s.add_argument("--tier", help="override: speed | balanced | balanced+ | quality (needs --tier-reason)")
        s.add_argument("--tier-reason", dest="tier_reason")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="dev_state.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", help="project root (default: walk up from cwd to find .dev/state.json, else cwd)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init"); s.set_defaults(fn=cmd_init)
    s.add_argument("--project"); s.add_argument("--language")
    s.add_argument("--stack-json"); s.add_argument("--autonomy-json"); s.add_argument("--force", action="store_true")
    s.add_argument("--brownfield-json", help='existing-project marker, e.g. {"baseline_ref":"dev-kit-baseline","baseline_sha":"<sha>","mode":"feature","first_milestone":1}')

    s = sub.add_parser("sync-plan"); s.set_defaults(fn=cmd_sync_plan); s.add_argument("--plan")
    s = sub.add_parser("ids"); s.set_defaults(fn=cmd_ids); s.add_argument("action", choices=("check", "fix", "next"))
    s.add_argument("kind", nargs="?"); s.add_argument("--count", type=int, default=1); s.add_argument("--json", action="store_true")

    s = sub.add_parser("brief"); s.set_defaults(fn=cmd_brief); s.add_argument("task")
    s = sub.add_parser("conventions"); s.set_defaults(fn=cmd_conventions); s.add_argument("sections", nargs="*")
    s.add_argument("--index", action="store_true", help="list the sections and their size")
    s = sub.add_parser("tier"); s.set_defaults(fn=cmd_tier); s.add_argument("task"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("set-risk"); s.set_defaults(fn=cmd_set_risk); s.add_argument("task"); add_risk_flags(s, tier=True)
    s = sub.add_parser("risk-profile"); s.set_defaults(fn=cmd_risk_profile); s.add_argument("milestone")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("risk-report"); s.set_defaults(fn=cmd_risk_report); s.add_argument("milestone", nargs="?")
    s.add_argument("--all", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("strings"); s.set_defaults(fn=cmd_strings)
    s.add_argument("--since", required=True); s.add_argument("--worktree", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("contrast"); s.set_defaults(fn=cmd_contrast)
    s.add_argument("--spec"); s.add_argument("--pairs"); s.add_argument("--json", action="store_true"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("lock"); s.set_defaults(fn=cmd_lock)
    s.add_argument("action", choices=["acquire", "release", "status", "run"]); s.add_argument("name", nargs="?")
    s.add_argument("--pid", help="acquire: the holder's process; its lock is taken over once it is gone")
    s.add_argument("--cmd", help="run: the command to hold the lock for")
    s.add_argument("--holder"); s.add_argument("--ttl", type=float, default=30); s.add_argument("--wait", type=float, default=0)
    s.add_argument("--note"); s.add_argument("--force", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("next"); s.set_defaults(fn=cmd_next)
    s.add_argument("--milestone"); s.add_argument("--json", action="store_true")
    s.add_argument("--batch", help="up to N ready tasks that can run in parallel; auto = 3")

    s = sub.add_parser("start"); s.set_defaults(fn=cmd_start); s.add_argument("task"); s.add_argument("--force", action="store_true")
    s.add_argument("--resume", action="store_true", help="take over the work an earlier attempt left (worktree or dev-kit/T-nnn)")
    s = sub.add_parser("done"); s.set_defaults(fn=cmd_done); s.add_argument("task"); s.add_argument("--commit"); s.add_argument("--force", action="store_true")
    s = sub.add_parser("block"); s.set_defaults(fn=cmd_block); s.add_argument("task"); s.add_argument("--reason")
    s.add_argument("--blocked-by", help="I-nnn: paused until the replan of this scope change")
    s = sub.add_parser("unblock"); s.set_defaults(fn=cmd_unblock); s.add_argument("task")
    s = sub.add_parser("drop"); s.set_defaults(fn=cmd_drop); s.add_argument("task"); s.add_argument("--reason", required=True)

    s = sub.add_parser("add-task"); s.set_defaults(fn=cmd_add_task)
    s.add_argument("--milestone", required=True); s.add_argument("--milestone-title")
    s.add_argument("--title", required=True); s.add_argument("--type", default="feature")
    s.add_argument("--deps"); s.add_argument("--acceptance", action="append"); s.add_argument("--test-notes")
    s.add_argument("--files"); s.add_argument("--source"); s.add_argument("--issue"); s.add_argument("--lane")
    s.add_argument("--force", action="store_true"); add_risk_flags(s, tier=True)
    s.add_argument("--confirm-frozen", action="store_true", help="add to a milestone frozen for QA (it re-enters the next round)")
    s = sub.add_parser("freeze"); s.set_defaults(fn=cmd_freeze); s.add_argument("milestone")
    s = sub.add_parser("forecast"); s.set_defaults(fn=cmd_forecast); s.add_argument("--json", action="store_true")
    s = sub.add_parser("pipeline"); s.set_defaults(fn=cmd_pipeline)
    s.add_argument("action", choices=["status", "worktree", "integrate"]); s.add_argument("branch", nargs="?")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("qa-watch"); s.set_defaults(fn=cmd_qa_watch); s.add_argument("milestone")
    s.add_argument("--wait", type=int, default=0, help="seconds to wait while auditors work (at most 540)")
    s.add_argument("--since", help="ISO time the round started (default: the last 12 hours)")
    s.add_argument("--settle", action="store_true", help="write stalled auditors' results as incomplete")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("round"); s.set_defaults(fn=cmd_round); s.add_argument("action", choices=["run"])
    s.add_argument("skill"); s.add_argument("scope"); s.add_argument("--permission-mode")
    s.add_argument("--timeout", type=int, default=180, help="minutes (default 180)")
    s = sub.add_parser("fact"); s.set_defaults(fn=cmd_fact); s.add_argument("action", choices=["add", "stale", "list"])
    s.add_argument("id", nargs="?"); s.add_argument("--text"); s.add_argument("--evidence"); s.add_argument("--files")
    s.add_argument("--acs"); s.add_argument("--origin"); s.add_argument("--sha"); s.add_argument("--by")
    s.add_argument("--all", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("lesson"); s.set_defaults(fn=cmd_lesson)
    s.add_argument("action", choices=["add", "rm", "show", "list", "suggest", "dismiss"]); s.add_argument("agent", nargs="?")
    s.add_argument("rest", nargs="*"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("challenger"); s.set_defaults(fn=cmd_challenger); s.add_argument("milestone"); s.add_argument("finding")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("qa-challenges"); s.set_defaults(fn=cmd_qa_challenges); s.add_argument("milestone")
    s.add_argument("--auditor", required=True, help="the auditor whose result just arrived"); s.add_argument("--round", type=int)
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("challenge"); s.set_defaults(fn=cmd_challenge); s.add_argument("action", choices=["record"])
    s.add_argument("milestone"); s.add_argument("--from", dest="from_file", required=True)
    s = sub.add_parser("slot"); s.set_defaults(fn=cmd_slot); s.add_argument("action", choices=["open", "close", "show", "check", "apply", "list", "widen"])
    s.add_argument("n", type=int, nargs="?"); s.add_argument("--task"); s.add_argument("--agent"); s.add_argument("--allow", action="append")
    s.add_argument("--since"); s.add_argument("--cwd"); s.add_argument("--worktree", action="store_true")
    s.add_argument("--remove", action="store_true")
    s.add_argument("--dev", choices=["apply", "discard"], help="apply: the worktree's other .dev/ changes reach the main checkout too; discard: drop them")
    s.add_argument("--files", help="widen: comma-separated paths the fence takes in"); s.add_argument("--reason", help="widen: why")
    s = sub.add_parser("git-unlock"); s.set_defaults(fn=cmd_git_unlock)
    s = sub.add_parser("reconcile"); s.set_defaults(fn=cmd_reconcile); s.add_argument("--milestone"); s.add_argument("--since")
    s.add_argument("--reason"); s.add_argument("--adopt"); s.add_argument("--force", action="store_true")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("affected"); s.set_defaults(fn=cmd_affected); s.add_argument("--acs", required=True); s.add_argument("--json", action="store_true")
    s = sub.add_parser("hard-floor"); s.set_defaults(fn=cmd_hard_floor); s.add_argument("milestone", help="M, or `run M`")
    s.add_argument("run_milestone", nargs="?", help=argparse.SUPPRESS)
    s.add_argument("--from", dest="from_file", help="JSON file of the checks (- for stdin)")
    s.add_argument("--timeout", type=int, default=300, help="run: seconds per dependency auditor (default 300)")
    s.add_argument("--no-cache", action="store_true", help="run: audit the dependencies again even when reusable")
    s = sub.add_parser("qa-plan"); s.set_defaults(fn=cmd_qa_plan); s.add_argument("milestone")
    s.add_argument("--round", type=int); s.add_argument("--only", help="auditors to run (aliases: code, security, tests, spec, ops, data, deps, perf, a11y, visual, copy)")
    s.add_argument("--full", action="store_true", help="no reuse: every selected auditor reviews every file")
    s.add_argument("--no-cache", action="store_true", help="no ledger reuse (release)"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("audit-brief"); s.set_defaults(fn=cmd_audit_brief); s.add_argument("milestone"); s.add_argument("agent")
    s.add_argument("--round", type=int)
    s = sub.add_parser("qa-baseline"); s.set_defaults(fn=cmd_qa_baseline); s.add_argument("milestone")
    s.add_argument("--timeout", type=int, help="seconds per command (default: the exit_check's own timeout, else autonomy.quality.watchdog.check_timeout_min)")
    s.add_argument("--full", action="store_true", help="run every exit_check command, even one whose [paths: …] did not change")
    s = sub.add_parser("adhoc"); s.set_defaults(fn=cmd_adhoc); s.add_argument("--days", type=int, help="only the last N days")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("get"); s.set_defaults(fn=cmd_get); s.add_argument("paths", nargs="+", metavar="PATH")
    s.add_argument("--where", action="append", metavar="FIELD=VALUE", help="with *: only the entries whose field has this value")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("ci"); s.set_defaults(fn=cmd_ci); s.add_argument("action", choices=["check", "record", "status"])
    s.add_argument("milestone"); s.add_argument("--sha"); s.add_argument("--status"); s.add_argument("--url")
    s = sub.add_parser("debt"); s.set_defaults(fn=cmd_debt); s.add_argument("action", choices=["status", "decide"])
    s.add_argument("decision", nargs="?"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("checkpoint"); s.set_defaults(fn=cmd_checkpoint)
    s.add_argument("action", choices=["status", "confirm", "adjust", "summary"]); s.add_argument("target")
    s.add_argument("--feedback"); s.add_argument("--text"); s.add_argument("--by")

    s = sub.add_parser("selfcheck"); s.set_defaults(fn=cmd_selfcheck); s.add_argument("task"); s.add_argument("--cwd")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("land"); s.set_defaults(fn=cmd_land); s.add_argument("task"); s.add_argument("--slot", type=int)
    s.add_argument("--summary", help="commit summary (default: the task title)"); s.add_argument("--type", help="commit type (default from the task type)")
    s.add_argument("--body", help="commit body: what, ACs, how verified"); s.add_argument("--test", help="the task's affected tests")
    s.add_argument("--report", help="the implementer's report (JSON file): its facts are recorded")
    s.add_argument("--timeout", type=int, default=300, help="seconds per check (default 300)")
    s.add_argument("--no-checks", action="store_true", help="the checks already ran (as a job)")
    s.add_argument("--allow-shared", action="store_true", help="the task is about CHANGELOG.md or README.md itself")
    s.add_argument("--dev", choices=["apply", "discard"], help="the worktree's .dev/ changes outside the task's own (apply or discard them)")
    s.add_argument("--widen", action="store_true", help="files changed outside the fence join it (with the operator's yes), then land goes on")
    s = sub.add_parser("qa-close"); s.set_defaults(fn=cmd_qa_close); s.add_argument("milestone")
    s.add_argument("--round", type=int, required=True); s.add_argument("--include", help="more finding ids to turn into fix tasks")
    s.add_argument("--placeholder-invalid", action="store_true", help="record a blocking placeholder for a result still invalid")
    s.add_argument("--no-challenges", action="store_true", help="do not stop for challenges (rounds of a release fixes milestone)")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("fix-tasks"); s.set_defaults(fn=cmd_fix_tasks)
    s.add_argument("--from", dest="src_file", required=True); s.add_argument("--milestone", required=True)
    s.add_argument("--source"); s.add_argument("--include", help="comma-separated non-blocking finding ids to include")
    s.add_argument("--dry-run", action="store_true"); s.add_argument("--json", action="store_true")

    s = sub.add_parser("add-question"); s.set_defaults(fn=cmd_add_question)
    s.add_argument("text"); s.add_argument("--skill"); s.add_argument("--assumption"); s.add_argument("--impact")
    s.add_argument("--options", help="the answers offered, separated by | (2 to 6; the board shows them)")
    s.add_argument("--recommended", help="the option recommended, shown first")
    s.add_argument("--task", help="the task waiting on the answer (the board shows the question on it)")
    s = sub.add_parser("answer-question"); s.set_defaults(fn=cmd_answer_question)
    s.add_argument("id"); s.add_argument("--answer", required=True); s.add_argument("--ref")
    s = sub.add_parser("plan-apply"); s.set_defaults(fn=cmd_plan_apply)
    s.add_argument("--ops"); s.add_argument("--ops-file")
    s.add_argument("--dry-run", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("qa-decide"); s.set_defaults(fn=cmd_qa_decide)
    s.add_argument("milestone", nargs="?"); s.add_argument("decision", nargs="?", choices=["continue", "accept", "replan"])
    s.add_argument("--rounds", type=int, default=1); s.add_argument("--note")
    s = sub.add_parser("task-decide"); s.set_defaults(fn=cmd_task_decide)
    s.add_argument("task", nargs="?"); s.add_argument("decision", nargs="?", choices=["unblock", "skip", "drop", "run"])
    s.add_argument("--note")
    s = sub.add_parser("move-task"); s.set_defaults(fn=cmd_move_task)
    s.add_argument("task"); s.add_argument("milestone"); s.add_argument("--before")
    s.add_argument("--dry-run", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("new-milestone"); s.set_defaults(fn=cmd_new_milestone)
    s.add_argument("milestone"); s.add_argument("title")
    s.add_argument("--dry-run", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("drive"); s.set_defaults(fn=cmd_drive); s.add_argument("--json", action="store_true")
    s = sub.add_parser("arch-verify"); s.set_defaults(fn=cmd_arch_verify); s.add_argument("--json", action="store_true")
    s = sub.add_parser("release-check"); s.set_defaults(fn=cmd_release_check); s.add_argument("--json", action="store_true")
    s = sub.add_parser("maintenance"); s.set_defaults(fn=cmd_maintenance)
    s.add_argument("--dry-run", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("reorder"); s.set_defaults(fn=cmd_reorder)
    s.add_argument("milestone"); s.add_argument("tasks", nargs="+")
    s.add_argument("--dry-run", action="store_true"); s.add_argument("--json", action="store_true")

    s = sub.add_parser("gate"); s.set_defaults(fn=cmd_gate)
    s.add_argument("milestone"); s.add_argument("value"); s.add_argument("--note"); s.add_argument("--count-run", action="store_true")
    s.add_argument("--score", type=int); s.add_argument("--force", action="store_true"); s.add_argument("--scores")

    s = sub.add_parser("review"); s.set_defaults(fn=cmd_review)
    s.add_argument("name"); s.add_argument("value"); s.add_argument("--score", type=int); s.add_argument("--note")
    s.add_argument("--count-run", action="store_true"); s.add_argument("--force", action="store_true"); s.add_argument("--scores")

    s = sub.add_parser("artifact"); s.set_defaults(fn=cmd_artifact)
    s.add_argument("action", choices=["mark"]); s.add_argument("name"); s.add_argument("--note")
    s = sub.add_parser("ledger"); s.set_defaults(fn=cmd_ledger)
    s.add_argument("action", choices=["plan", "record", "sections", "record-sections", "put", "check", "get", "drop"])
    s.add_argument("key", nargs="?"); s.add_argument("--prefix"); s.add_argument("--target")
    s.add_argument("--files"); s.add_argument("--files-from"); s.add_argument("--context"); s.add_argument("--salt")
    s.add_argument("--shared"); s.add_argument("--findings-from"); s.add_argument("--result"); s.add_argument("--ref")
    s.add_argument("--note"); s.add_argument("--spot-pct", type=float); s.add_argument("--seed")
    s.add_argument("--no-cache", action="store_true"); s.add_argument("--json", action="store_true")
    s.add_argument("--save", help="plan: keep the plan in this file, for qa-close to record after the auditor returns")
    s = sub.add_parser("tests"); s.set_defaults(fn=cmd_tests)
    s.add_argument("action", choices=["record", "lookup"]); s.add_argument("--kind", default="all")
    s.add_argument("--sha"); s.add_argument("--command"); s.add_argument("--passed", type=int); s.add_argument("--failed", type=int)
    s.add_argument("--coverage", type=float); s.add_argument("--duration", type=float); s.add_argument("--paths")
    s.add_argument("--from-job", help="record: read the counts, command and duration from this job's log")
    s.add_argument("--flaky", help="record: comma-separated tests that failed in the full run and passed run again alone (each becomes an issue)")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("verify"); s.set_defaults(fn=cmd_verify)
    s.add_argument("action", choices=["status", "due", "bisect"]); s.add_argument("--boundary", action="store_true",
                   help="due: the end of a parallel batch or of the run")
    s.add_argument("--test", help="bisect: the command that runs the failing tests"); s.add_argument("--setup",
                   help="bisect: run once in the scratch worktree first (e.g. link node_modules)")
    s.add_argument("--timeout", type=int, default=900); s.add_argument("--json", action="store_true")
    s = sub.add_parser("job"); s.set_defaults(fn=cmd_job)
    s.add_argument("action", choices=["start", "wait", "status", "log", "stop", "ack", "supervise"])
    s.add_argument("name", nargs="?"); s.add_argument("--cmd", help="start: the shell command to run")
    s.add_argument("--cwd", help="start: run it there (default: the project root)")
    s.add_argument("--timeout-min", type=float, help="start: the time limit (default autonomy.quality.watchdog.job_timeout_min)")
    s.add_argument("--max", type=int, default=JOB_WAIT_MAX_S, help="wait: seconds to wait at most (at most 540)")
    s.add_argument("--lines", type=int, default=40); s.add_argument("--json", action="store_true")
    s = sub.add_parser("progress"); s.set_defaults(fn=cmd_progress)
    s.add_argument("action", choices=["report", "show"])
    s.add_argument("--stage", help="report: where the work is, in a few words (e.g. \"tests\")")
    s.add_argument("--pct", type=float, help="report: percent done, 0 to 100")
    s.add_argument("--step", help="report: step I/N (e.g. 3/7)")
    s.add_argument("--note", help="report: one line more")
    s.add_argument("--agent", help="report: the agent reporting (with --scope, its task or milestone)")
    s.add_argument("--scope", help="report: the agent's task or milestone; show: only work of this task or milestone")
    s.add_argument("--job", help="report: the job (default: the job it runs in, DEV_KIT_JOB)")
    s.add_argument("--wait", type=int, default=0, help="show: wait up to S seconds (at most 540) while nothing is stalled or ends")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("tmp"); s.set_defaults(fn=cmd_tmp)
    s.add_argument("action", choices=["clean"]); s.add_argument("paths", nargs="*")
    s.add_argument("--older-than-min", type=float, help="clean without paths: leave what changed more recently (default 60)")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("xref"); s.set_defaults(fn=cmd_xref)
    s.add_argument("--json", action="store_true"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("stale"); s.set_defaults(fn=cmd_stale)
    s.add_argument("--json", action="store_true"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("release-submit"); s.set_defaults(fn=cmd_release_submit)
    s.add_argument("release"); s.add_argument("--review", "--dossier", dest="review",
                                             help="path of the release review, relative to the project root (--dossier: old name)")
    s = sub.add_parser("release-decide"); s.set_defaults(fn=cmd_release_decide)
    s.add_argument("release"); s.add_argument("--approve", action="store_true"); s.add_argument("--reject", action="store_true")
    s.add_argument("--feedback", action="append", help="one rejection item (repeat); each becomes a fix task")
    s = sub.add_parser("release-record"); s.set_defaults(fn=cmd_release_record)
    s.add_argument("--version", required=True); s.add_argument("--tag"); s.add_argument("--no-commit", action="store_true", help="leave the record uncommitted (the release commit is made later)")
    s.add_argument("--release", help="the planned release (R1…) being recorded, after its approval")
    s.add_argument("--milestones", help="comma-separated; default: every closed milestone not released yet")
    s.add_argument("--hotfix", help="patch release of a hotfix task; ships no milestone")
    s = sub.add_parser("set"); s.set_defaults(fn=cmd_set); s.add_argument("key"); s.add_argument("value")

    s = sub.add_parser("event"); s.set_defaults(fn=cmd_event)
    s.add_argument("type"); s.add_argument("--set", action="append", metavar="KEY=VALUE"); s.add_argument("--json")
    s.add_argument("--worked", action="append", metavar="AREA:NOTE"); s.add_argument("--failed", action="append", metavar="AREA:NOTE")
    s.add_argument("--improve", action="append", metavar="AREA:NOTE")
    s = sub.add_parser("feedback"); s.set_defaults(fn=cmd_feedback)
    s.add_argument("--worked", action="append", metavar="AREA:NOTE"); s.add_argument("--failed", action="append", metavar="AREA:NOTE")
    s.add_argument("--improve", action="append", metavar="AREA:NOTE"); s.add_argument("--json"); s.add_argument("--trigger", default="manual")
    s = sub.add_parser("telemetry"); s.set_defaults(fn=cmd_telemetry)
    s.add_argument("action", choices=["summary", "report", "export"]); s.add_argument("--out"); s.add_argument("--events", action="store_true")
    g = s.add_mutually_exclusive_group(); g.add_argument("--all", action="store_true"); g.add_argument("--since", metavar="YYYY-MM-DD")
    s.add_argument("--json", action="store_true"); s.add_argument("--stamp", help="timestamp for the export name (YYYYMMDD-HHMMSS)")
    s = sub.add_parser("cleanup"); s.set_defaults(fn=cmd_cleanup); s.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("deploy"); s.set_defaults(fn=cmd_deploy)
    s.add_argument("env", nargs="?", default="production"); s.add_argument("--sha", required=True); s.add_argument("--status", required=True)
    s.add_argument("--milestone"); s.add_argument("--migration")
    s = sub.add_parser("flag"); s.set_defaults(fn=cmd_flag)
    s.add_argument("action", choices=("list", "set")); s.add_argument("name", nargs="?"); s.add_argument("value", nargs="?")
    s.add_argument("--rollback", action="store_true", help="the switch off is a rollback (deploy --rollback R<n>)")
    s.add_argument("--note"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("prod-check"); s.set_defaults(fn=cmd_prod_check)
    s.add_argument("--json", action="store_true"); s.add_argument("--due", action="store_true", help="only when interval_min has passed")
    s = sub.add_parser("preview"); s.set_defaults(fn=cmd_preview)
    s.add_argument("milestone"); s.add_argument("--url"); s.add_argument("--sha"); s.add_argument("--pid", type=int)
    s.add_argument("--stopped", action="store_true")
    s = sub.add_parser("add-issue"); s.set_defaults(fn=cmd_add_issue)
    s.add_argument("--type", required=True); s.add_argument("--title", required=True)
    s.add_argument("--class", dest="cls", required=True); s.add_argument("--severity"); s.add_argument("--effort")
    s.add_argument("--affects"); s.add_argument("--origin", default="user"); s.add_argument("--acceptance", action="append")
    s.add_argument("--note"); s.add_argument("--force", action="store_true")
    s.add_argument("--remind-on", help="--type reminder: the day it shows in Needs you (YYYY-MM-DD); a reminder is never pulled")
    s.add_argument("--files", help="comma-separated: the files the fix will touch (its task's files:, the fence)")
    s.add_argument("--force-class", metavar="REASON", help="keep a class the severity does not suggest (§15), with the reason")
    s = sub.add_parser("issue"); s.set_defaults(fn=cmd_issue); s.add_argument("id")
    s.add_argument("--status"); s.add_argument("--class", dest="cls"); s.add_argument("--severity"); s.add_argument("--effort")
    s.add_argument("--force-class", metavar="REASON")
    s.add_argument("--link"); s.add_argument("--duplicate-of"); s.add_argument("--note"); s.add_argument("--files")
    s.add_argument("--schedule", metavar="M", help="schedule the issue in an open milestone now (a task is created)")
    s.add_argument("--force-buffer", action="store_true", help="--schedule: go over the milestone's issue buffer")
    s = sub.add_parser("pull-issues"); s.set_defaults(fn=cmd_pull_issues); s.add_argument("milestone"); s.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("cooldown"); s.set_defaults(fn=cmd_cooldown); s.add_argument("milestone"); s.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("backlog"); s.set_defaults(fn=cmd_backlog)
    s.add_argument("section", nargs="?", choices=["issues", "tasks", "questions", "findings", "deploy"]); s.add_argument("--json", action="store_true")
    s.add_argument("--fields", help="with --json: comma-separated top-level keys (e.g. queue,buffer,issues)")
    s = sub.add_parser("tip"); s.set_defaults(fn=cmd_tip); s.add_argument("context"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("tips"); s.set_defaults(fn=cmd_tips); s.add_argument("--reset", action="store_true")
    s = sub.add_parser("status"); s.set_defaults(fn=cmd_status)
    s.add_argument("--short", action="store_true"); s.add_argument("--json", action="store_true")
    s.add_argument("--next", action="store_true", help="print only the next command (status line, session banner)")
    s.add_argument("--quiet-if-missing", action="store_true")
    s.add_argument("--head-migration", help="current migration head in the checkout, to show how far production is behind")
    s = sub.add_parser("notify"); s.set_defaults(fn=cmd_notify); s.add_argument("text")
    return p


# Commands that change state.json or the artifacts the kit keeps in step with it: each runs as one transaction.
MUTATING = frozenset({
    cmd_init, cmd_sync_plan, cmd_ids, cmd_set_risk, cmd_risk_report, cmd_start, cmd_done, cmd_block, cmd_unblock, cmd_drop,
    cmd_add_task, cmd_fix_tasks, cmd_add_question, cmd_answer_question, cmd_plan_apply, cmd_move_task,
    cmd_new_milestone, cmd_maintenance, cmd_reorder, cmd_gate, cmd_review, cmd_artifact, cmd_release_submit, cmd_release_decide,
    cmd_release_record, cmd_set, cmd_deploy, cmd_preview, cmd_add_issue, cmd_issue, cmd_pull_issues, cmd_cooldown,
    cmd_freeze, cmd_hard_floor, cmd_ci, cmd_debt, cmd_checkpoint, cmd_slot, cmd_challenge, cmd_fact, cmd_lesson, cmd_pipeline,
    cmd_qa_decide, cmd_task_decide, cmd_flag, cmd_reconcile,
})


SHIM = """#!/bin/sh
# dev-kit entry point, rewritten by every dev_state.py run (do not edit; machine-local, git-ignored).
# Usage: .dev/bin/dev <script> <args>, e.g. `.dev/bin/dev state status --short` runs dev_state.py.
# Project wrappers, hooks and scripts call this instead of a kit path, which changes with every plugin update.
KIT="{kit}"
if [ ! -f "$KIT/dev_state.py" ]; then
  # that version was removed by an update: take the newest dev-kit installed
  for d in $(ls -d "$HOME"/.claude/plugins/cache/*/dev-kit/*/skills/core/scripts 2>/dev/null | sort -V); do
    [ -f "$d/dev_state.py" ] && KIT="$d"
  done
fi
if [ $# -eq 0 ]; then echo "$KIT"; exit 0; fi
s="$1"; shift
exec python3 -I "$KIT/dev_${{s#dev_}}.py" "$@"
"""


def refresh_shim(store: Store) -> None:
    """Keep .dev/bin/dev pointing at the kit that runs now: after a plugin update the old version's folder goes away,
    and wrappers that named it failed with "No such file" (3.41.0)."""
    if not (store.dev / "state.json").exists():
        return
    p = store.dev / "bin" / "dev"
    text = SHIM.format(kit=str(Path(__file__).resolve().parent))
    with contextlib.suppress(OSError):
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            p.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(p, text)
            p.chmod(0o755)
        gi = p.parent / ".gitignore"  # ignored in projects whose .dev/.gitignore predates bin/
        if not gi.exists():
            gi.write_text("*\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    store = Store(find_root(args.root))
    refresh_shim(store)
    if args.fn in MUTATING:
        with store.transaction():
            args.fn(store, args)
        for hook in getattr(store, "after_commit", []):  # work on the files the transaction just wrote (git)
            hook()
        if getattr(store, "exit_code", 0):  # a refusal whose record (a question, an event) must still be committed
            sys.exit(store.exit_code)
    else:
        args.fn(store, args)


if __name__ == "__main__":
    try:
        main()
        sys.stdout.flush()
    except BrokenPipeError:  # `… | head` closed the pipe: the reader has what it wanted (3.33.0)
        with contextlib.suppress(OSError):
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
