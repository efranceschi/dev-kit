# Changelog

All notable changes to the dev-kit plugin. Versions follow `.claude-plugin/plugin.json`. Entries before 1.12.0 were reconstructed from the git history.

## 3.42.0 — 2026-12-11

An approved release could not take a correction. Once approved it sits in `deploying_prod`, and the release skill said to submit again when a commit landed outside `.dev/` after the submission, but `release-submit` refused ("R1 is deploying prod") and `release-decide --reject` refused too ("not awaiting approval"). The project had no way inside the kit to send a post-approval fix.

### Changed
- **`release-submit` reopens the approval of a release in `deploying_prod`** when a commit changed something outside `.dev/` since its submission. The release goes back to `awaiting_approval` and the user decides again. The earlier approval stays in the release's history as a `reopened` event (when it was approved, the commit it approved, its review and the commits that came after). With nothing changed outside `.dev/`, it still refuses and says the approved candidate stands.
- `release-submit` records the submitted commit (`submitted_sha`). A release submitted before 3.42.0 has only its time, so the commits after that time count.
- `lifecycle.release.changed_since_submit` lists those commits while the release is `deploying_prod`. The release skill reads it in its `deploying_prod` step: when it is not empty, it does not deploy the approved candidate, runs steps 1–5 and the release review on the new commit, and submits again. `conventions.md` §19 says the same.
- `release-decide` on a release in `deploying_prod` points to `release-submit`.
- Board: the release history shows the `reopened` event with the number of commits.
- Tests: `test_release_reopen.py`.

## 3.41.0 — 2026-12-10

Closing a release no longer repeats what the last milestone gate already checked on the same code. The test suite was already reused (3.18.0). Lint and type-check, and above all the release audit, still ran a second time.

### Changed
- **The last gate of a planned release runs the release sweep** (`conventions.md` §18 rule 6, `autonomy.incremental.release_on_last_gate`, default true). When every other milestone of the release has passed its gate, `qa-plan` adds the release auditors to that gate: spec-tracer, security, ops, deps, data and performance. They read every file the release brings, with no cache (`release_sweep` in the plan, and a line in each brief). The milestone's own auditors keep the milestone scope. `docs-reviewer` stays at the release, because the docs are written after the gate.
- **`qa-plan release` keeps that sweep** when the gate passed and only docs (README, CHANGELOG, `docs/`, `*.md`) changed since its audited commit. Only `docs-reviewer` runs, unless `review docs` already passed on these docs. Some results are never kept:
  - an auditor whose context changed since (`.dev/prd.md` for spec-tracer, `architecture.md`, the UI specs), so a replanned AC is traced again;
  - `deps-auditor` once its result is older than `autonomy.incremental.deps_reuse_days` (default 7), because advisories appear without any code change.
  The single-milestone exception of 3.32.0 follows the same context and age rules. A fix round of the last gate spawns again any release auditor whose earlier result read only the milestone.
- **Lint and type-check follow the suite's rule.** A green run on an earlier commit covers this one when only `.dev/`, `docs/` or `*.md` changed, with the same command and toolchain. Before, the run was keyed on the exact commit, so a docs commit after the gate ran both again. `qa-baseline` records `reused_from`. `release-check` lists them as notes, never as missing, and now uses the same rule as `tests lookup` for the suite: ancestry, docs left out, same toolchain.
- **Test, lint and type-check runs record a toolchain fingerprint**: the `--version` of the command's program, python3 and node. A green run under another toolchain is not reused, even on the same code.
- The build, the secret scan and the data smoke still run at every release, because they depend on the environment.
- `set autonomy.incremental.<key>` now validates the key, as `quality` and `cooldown` already did.

## 3.40.0 — 2026-12-09

A user ran the autopilot unattended for days (milestones M36 to M39 of a Databricks app, many parallel implementers, integration exit checks of 4 to 5 hours) and sent 17 problems with their causes. This version fixes the ones that lost work or recorded the wrong thing, makes long exit checks safe and incremental, and removes the friction of fences, worktrees, issues and document reviews. All 17 are addressed.

### Fixed
- **`land` lost the worktree's `.dev/` changes.** The patch left `.dev/` out and the worktree was removed afterwards, so QA evidence (`.dev/qa/T-xxx/compare.md`), new ADRs and `exit_check` edits disappeared. Now `slot apply` (and so `land`) carries the task's `.dev/qa/T-xxx/` and the `.dev/` files its plan lists to the main checkout at once, and stops on any other `.dev/` change with the list (`land` exit 10): `--dev apply` merges them (a 3-way merge, so the main checkout's own edits survive), `--dev discard` drops them. The worktree is never removed while one is pending. The kit's own files (`state.json`, `log.md`, `open-questions.md`, `run/`, `tmp/`) are never taken from a worktree.
- **Stale `index.lock` after a worktree.** `subprocess.run`'s timeout killed git with SIGKILL, which leaves `index.lock` behind; every later commit failed on it. The kit's git calls now take no optional lock (`GIT_OPTIONAL_LOCKS=0`) and end with SIGTERM first (git removes its lock), then SIGKILL 10 s later. `land`, `slot apply` and worktree removal stop on a stale lock (empty, at least 10 s old, no git process running) with the path, and the new `dev_state.py git-unlock` removes it.
- **`slot apply` said "nothing to apply" when `git add` failed** (a lock), and `land` then failed on missing files. A failing `git add` or `git diff` now stops with git's message.
- **`done` recorded another task's commit** when the task's own commit had failed and `--commit $(git rev-parse HEAD)` took the previous one. `done --commit` now refuses a commit another task already recorded, or one whose message names other tasks and not this one and that touches none of its files (`--force` keeps the old behaviour, with the reason in the log). An untagged commit is still accepted.
- **A challenge was recorded on the wrong finding.** A challenger that wrote the auditor-local `F-001` instead of `code-reviewer:F-001` landed on consolidated F-001, another finding. `challenge record` now reads the auditor from the output file `qa-challenges` named (`<auditor>-F-nnn.json`), and refuses a `title` or `file` that does not match the finding. The challenge prompt asks for the id exactly as given, plus the title.
- **The a11y gate never saw the harness's violations.** The harness template writes `.dev/qa/<M>/a11y.json`, while `hard-floor run` read only `shots/axe.json` and so said n/a. It now reads either, in axe's own shape or the harness's flat list.
- **A job was reported lost while the laptop slept.** On macOS a job file not refreshed for 3 minutes counted as lost; now it stays running while both its supervisor and its command still answer `kill -0`. `job wait` on a lost job says it is not a failure and prints the command that runs it again.

### Added
- **Long exit checks** (`qa-baseline`). Each command has its own limit: `cmd: make integ [timeout: 4h]` in the exit_check, a milestone-wide `timeout: 3h` part, `--timeout`, or `autonomy.quality.watchdog.check_timeout_min` (default 10). At the limit the command's process group gets SIGTERM, then SIGKILL 30 s later, so its traps run and remove their locks. A `dev-kit progress:` line when each command starts, every minute while it runs and when it ends (`baseline step 3/11 exit_check cmd 2 ended: pass (exit 0) in 74 min`), so a job running `qa-baseline` is never read as stalled. Each command's whole output is kept in `.dev/qa/<M>/baseline/<n>.log` and its result keeps the last 60 lines. `job_timeout_min` and `check_timeout_min` now go up to 1440 minutes.
- **Exit check options**: `[timeout: …]` and `[paths: …]` at the end of a `cmd:` or `e2e:` part (see the next item).
- **Incremental exit checks.** A `cmd:` or `e2e:` that declares `[paths: src/billing/, tests/integ/billing/]` is reused from its last green run while nothing under those paths changed (keyed by their content; never guessed from imports), so a QA round that fixed only UI files no longer reruns hours of integrations. `qa-baseline --full` and the release audit run everything. (QA screenshots were already scoped to the screens whose route files changed, through `ledger plan --prefix shot`.)
- **Data smoke before the deploy.** Before the milestone's own deploy (no successful `deploy` recorded for it) a failing smoke is a `medium` note and the post-deploy smoke decides; the environment auditors still run. The smoke gets `DEV_KIT_SMOKE_PHASE=pre_deploy|post_deploy` to skip what is not deployed yet. Its finding keeps the id F-900 (never an auditor's own F-001), so a challenge carries over.
- **`exit_check` pending.** When the baseline lags the audited commit, spec-tracer reports the part `pending` instead of `fail`; `qa-close` then exits 5 with `resume`: refresh the baseline, re-run spec-tracer alone, close again. No fix task is made from it.
- **Flaky tests.** `tests record --flaky "<tests>"` records a green run for tests that failed under load and passed when run again alone, and opens one issue per flaky test (`origin: verify`); `implement` 6b reruns the failing tests alone once before recording red.
- **Locks that heal.** `dev_state.py lock acquire NAME --pid $$` records the holder's process: the lock never expires while it lives and the next acquire takes it over once it is gone. `lock run NAME --cmd "<command>"` holds it for one command and releases it however the command ends, SIGTERM included: the kit's answer to a project's `mkdir` lock.
- **`slot widen N --files <paths> [--reason T]`** grows a fence in place (it took `slot close` and `slot open --worktree` again); `slot check` and `land` name the exact command when a file is outside, and `land T-xxx --widen` widens with the operator's yes and goes on. `autonomy.git.fence_extra` lists the registries every task touches (a lazy-route file, an applicability map, a mocks folder): every slot takes them in. `plan` now asks for a task's registries, mocks and smoke scripts in its `files:`, and `brief` prints the `Fence:`.
- **Worktree environment.** `slot open --worktree` also links subprojects' dependencies (`app/node_modules`, `services/api/.venv`), the git-ignored env files (`.env`, `app/.env`, so integration tests find their variables) and the paths of `autonomy.git.worktree_links`. A link the project's `node_modules/` rule does not ignore (a rule with a slash never matches a symlink) is made ignored through the repository's `info/exclude` instead of being dropped. `brief` prints `Worktree environment:` lines: `PYTHONPATH=<worktree>/src` when the shared `.venv`'s editable install points to the main checkout, and the `tsc -b` note; removing the worktree deletes the tsbuildinfo it wrote into the shared `node_modules/.tmp`.
- **A stable entry point.** Every `dev_state.py` run keeps `.dev/bin/dev` (git-ignored) pointing at the kit that runs now: `.dev/bin/dev state status --short`. Project wrappers and hooks call it instead of the versioned plugin path, which broke after updating 3.36 to 3.39; when that version is gone it takes the newest dev-kit installed.
- **Accessibility at the mobile viewport.** The QA harness template's `qa:a11y` now runs every screen at 390×844 too (a region that scrolls only on a short or narrow viewport passed every gate at 1440×900) and exits non-zero on a serious or critical violation not listed in `qa/a11y-known.json`. An implementer of a UI task runs `qa:a11y` and `qa:shots` on its screens before reporting. Existing harnesses keep working; update their `qa:a11y` by hand or with a chore task.
- **Reminders and issue scheduling.** `add-issue --type reminder --remind-on YYYY-MM-DD`: never pulled into a milestone, not counted in the queue limit or aging, and a Needs-you item (board and `status`) from that day. `issue I --status parked` works from scheduled too (its tasks not started are dropped; one being built must end first). `issue I --schedule M [--force-buffer]` schedules into an open milestone from the CLI. `add-issue --origin` takes natural words (`manual`, `customer`, `incident`, `CI`...) and keeps any other text as `origin_text`.
- **Document reviews keep their history.** `review <target> pass|fail --count-run` takes the round count from the `raw/round-<n>` folders when they are ahead, records the round's sections in the ledger (with the context `ledger sections` saved in `.dev/reviews/<target>/sections-context.json`) when `record-sections` was skipped, and stores `reviewed_sha` (git) and `files_sha256` (what `shasum -a 256` prints) next to the normalized hashes. Section fingerprints no longer include the kit version, which flagged every section as changed after a plugin update (one last full pass after this update). `ledger sections` says `no_records` when nothing was ever recorded.
- **Liveness from PID files.** `kill -0 <pid>` is in the kit's safe permission set; the fence's message and `conventions.md` §17 name PID files and `lock status` as the way to tell whether a holder lives.

## 3.39.0 — 2026-12-07

Eduardo asked that long subtasks and background jobs send a message, preferably the stage, percent or step, as a keep-alive that tells the main process the work moves and nothing is stuck. Before, a job showed only whether its log grew, an auditor only its last tool call, and an implementer, a reviewer or the architect nothing at all while it worked.

### Added
- **Progress beats** (`conventions.md` §17). `dev_state.py progress report [--stage S] [--pct N] [--step I/N] [--note T] [--agent A --scope ID] [--job NAME]` records where a piece of work is; with no option it is a bare keep-alive that keeps the last stage. Inside a job the target is the job (`DEV_KIT_JOB`), inside a round child the round (`DEV_KIT_ROUND_ID`). Files: `.dev/run/progress/`.
- **`dev_state.py progress show [--scope ID] [--wait S] [--json]`**: every job, agent and headless round running now, with its stage, percent or step, and its last sign of life: `moving`, `quiet` (silent past half the stall limit) or `stalled` (past it). Exit 4 when any is stalled; `--wait` (at most 540 s) returns as soon as one stalls or ends.
- **Jobs read their own progress.** The supervisor reads the end of the log every 5 s: a `dev-kit progress: 40% build step 2/5` line, or pytest's `[ 40%]`, is the job's progress, and the last line printed is what it is doing. `job wait` and `job status` print it (`full-suite: running for 4 min of 90 min · 40% · step 2/5 · build`), and Needs you carries it on a silent job.
- **Supervisor keep-alive.** The supervisor refreshes the job file every 15 s; where a PID cannot be checked against reuse (macOS has no `/proc`), a job file not refreshed for 3 minutes while it says running is `lost` instead of running forever.
- **Every kit agent beats**, not only the auditors: each tool call goes to `.dev/run/agent-beats.json`, and a TodoWrite also records the agent's step (done of total, the item in progress). The fence hook now also sees TodoWrite. The implementer reports each step it starts (`agents/implementer.md` step 6b).
- **`qa-watch` rows carry each auditor's progress** (its step and stage), and a progress report counts as a sign of life.
- **`implement` never waits blind on the pool**: between reports it waits with `progress show --scope <M> --wait 300`; a stalled implementer is stopped, its partial work kept, the task blocked and its slot refilled.
- **Board.** Live shows a bar and the stage on each long run, on each agent and on the headless round (with its tasks done or auditors delivered as its step), and "quiet N" or "stalled N" on whatever stopped answering. Board data: `work`, and `progress` on each job.

## 3.38.1 — 2026-12-06

### Removed
- **`autonomy.pace`.** A second measurement on the same 12-task project, two runs per mode, found `fast` slower and dearer than `standard` (45.9 against 37.2 min, US$ 15.70 against 12.60 on average): the implementers took the same time, and the auditors and reviewers more, since what a gate stops checking comes back as extra rounds later. The setting, its gate and review rules and its docs are gone; a state that has it drops it on load. The 3.38.0 fixes stay: in all four runs both releases shipped without the autopilot looping, and each milestone built ahead was audited on its own code.

## 3.38.0 — 2026-12-06

Eduardo found development slow and asked whether testing at every round was worth it. We measured it: one 12-task project, planned once, built three ways on his Mac (full suite per batch, per milestone, and a prototype with lean tests). Running the full suite cost 3 to 8 seconds over the whole build, and 58% fewer tests saved no time; the time goes to QA rounds, document reviews and coordination. The runs also hit a bug that looped the autopilot. So this version fixes the bug and adds a faster pace that lightens gates and reviews, never the tests.

### Fixed
- **A milestone built ahead was audited on the wrong code.** While R1 waited for approval, M2 was built on `dev-kit/R2`, but `qa M2` audited the main checkout, which has none of its code: the score fell to 59-75, the gate stayed pending and `status --next` offered `qa M2` again on every autopilot run (5 wasted runs per project). Now `status --next` does not offer the QA of a milestone whose branch still waits, and `qa-plan`/`qa-baseline` refuse it with the reason, or integrate the branch first once it may join.
- **The release never integrated the release built ahead.** The release step left `dev-kit/R<n+1>` on its branch. `release-record` now integrates it by itself and prints the result.
- **Integrating a branch ahead always conflicted on `.dev/`.** Each task commit on the branch carries a stale copy of `.dev/`, so the rebase conflicted on the state, or silently replaced it. `pipeline integrate` now replays the branch one task commit at a time without its `.dev/` files (the main checkout's state is the one record), keeps one commit per task for bisect, records the new SHAs on the tasks, and works in the branch's worktree or a scratch one, so the main checkout is untouched until the fast-forward. A conflict outside `.dev/` still changes nothing and becomes a question.
- **A task built ahead edited `CHANGELOG.md`** (allowed when the plan lists it), which conflicts with the release before it rewriting the file's top. `land` now refuses it on `dev-kit/R<n>`: the entry goes to `changelog.d/T-xxx.md`.

### Added
- **`autonomy.pace`: `standard` (default) or `fast`** (`conventions.md` §18, `/dev-kit:settings` "go faster while building"). `fast` keeps every test (test-first per task, affected tests, lint and type-check on every merge, the full suite per `autonomy.verify`) and the release audit (full sweep, standard cut-offs). It lightens what the release audit repeats anyway: a milestone gate leaves `ops-reviewer`, `data-reviewer`, `deps-auditor` and `performance-auditor` to the release audit and runs `spec-tracer` on sonnet / high (`qa-plan`; `--full` keeps everything), and a document review stops at the first round with no critical or high finding, at most 2 rounds.

## 3.36.0 — 2026-11-30

After 3.35.0 Eduardo asked for a sweep of what Claude Code's terminal shows and the board does not, and for all of it to reach the board.

### Fixed
- **The QA baseline never reached telemetry when a check had no command.** `qa-baseline` logged `"n/a"`, which telemetry refuses as a token, so the whole event was dropped (the hello-world runs have none). It is logged as `na` now.

### Added
- **Long runs on the board.** Commands run as kit jobs (`dev_state.py job`, the full suite for example) show in Live while they run (time against the limit, "silent N" once the output stops) and for half an hour after they end (how they ended, the exit code); they count in the Live badge and the header names them ("full-suite for 4m"). Before, the board listed a job only once it hit its limit or went silent, in Needs you. Board data: `jobs`.
- **QA baseline.** The milestone's QA view has a Baseline section (suite, lint, type check: pass, fail or none, and when) from the latest `qa_baseline` event; the activity feed says "Baseline of M1: suite pass · lint fail · type check none".
- **Settled auditors.** An auditor that `qa-watch --settle` records as incomplete shows as `stalled` in the round instead of `running`, and the feed says "test-auditor on M1 stopped answering (16 min idle): recorded as incomplete".
- **Fence denials in the activity feed.** Each `fence_deny` reads "implementer (T-003) was stopped by the fence: command outside its worktree (bash)"; a burst folds into "N more like this". Before, they only showed as a lesson after they repeated.
- **Long runs in the feed**: "Long run full-suite started" and "Long run full-suite failed after 4m".
- `/dev-kit:diagram` runs show on the Architecture step and `/dev-kit:backlog` on the Backlog, like the other skills (the rest of the commands with no place, such as costs, debug and settings, only read and already show in the header and in Live).

## 3.35.0 — 2026-11-30

Eduardo asked why `requirements-reviewer` had no sign on the board. The agent logged its start and end, with model and time, but the board never drew it: the panel under the flow skipped the review steps on purpose, the review nodes had no agent chips (the QA gate has them), and once the score was in nothing said who reviewed.

### Fixed
- **The reviewer of the PRD, the design and the plan showed nowhere.** While `/dev-kit:review prd|design|plan` runs, its node shows the reviewer's dot, and its details (and the step's line under the flow) show the "Running now" banner with the agent and its time. The PRD and plan step nodes no longer pulse while only their review runs.
- The node keeps the reviewer's name in its tooltip after the score replaces it.

### Added
- `review_agents` in the board data (`dev_board.py`): for each review scope (prd, design, plan, docs, ux), the agents of its latest run from telemetry (state, model, effort, start, duration, findings) and how many runs it had.
- Under each review score (Conception › Reviews, Plan review, Stable › Checks and the review's details): "Reviewer: requirements-reviewer · opus / high · 3m", with "run N" after a re-review and the state while it is not done.

## 3.34.0 — 2026-11-30

The third hello-world run (3.33.0) went from idea to v0.1.0 in 31 minutes (US$ 11.40, the fastest so far), but the maintenance cycle the policy preauthorized was refused by Claude Code's auto mode. Eduardo approved fixing what that run found.

### Fixed
- **Preauthorized maintenance could not run unattended.** Claude Code's auto mode refused `dev_state.py maintenance` as destructive although `pause_policy.maintenance_open` allowed it. Setting the point to `preauthorize` (`set`, or the interview's JSON at `init`) now also adds the allow rule `Bash(python3 -I *dev_state.py* maintenance)` to the project's `.claude/settings.local.json` (only that rule, merged, never removed). Verified on the hello-world project: the cycle opened with no one at the console.
- **A question the work already went on with stopped the release.** `drive` sent autopilot to `interview --gaps` for a low-impact question raised with an assumption (an ADR), one autopilot turn before the release. Such questions now wait in Needs you; only questions with no assumption, or blocked tasks, come first. Once nothing else is left, `interview --gaps` is the next command.
- **The release audit carried stale doc findings from the gate.** Reusing the gate's results kept "README/CHANGELOG missing" after the docs step wrote them; findings about a doc changed since the gate are dropped from the reused results.
- Feedback still refused "issue/maintenance." when punctuation followed the slash.
- The docs skill staged deleted fragments with `git add changelog.d`, which fails once the folder is gone (`git add -A -- changelog.d docs/setup.d`).

### Added
- `tests record --from-job NAME` reads the counts, the command and the duration from the job's log (unittest, pytest, jest/vitest, cargo), instead of typing them by hand; `qa`, `release`, `implement` and `qa-baseline` use it.
- `backlog --json --fields a,b` prints only those keys (the issue skill reads `issues,tasks`).

### Changed
- `notify` says whether it queued the notification or skipped it (it printed nothing).
- Autopilot skips an empty tip; `status` says "closed and not released yet" before the first release.

## 3.33.0 — 2026-11-29

The hello-world lifecycle ran again on 3.32.0 and went the whole way (idea to v0.1.0, then a reported bug through a maintenance cycle to v0.1.1). Eduardo approved fixing the 17 smaller findings of that run; this version holds them.

### Fixed
- **The release record was left uncommitted.** `release-record` runs after the release commit and its tag, so `state.json`, `log.md` and `releases/R<n>/flow.json` stayed dirty and the next commit still said the project was in construction. It now commits `.dev/` itself (`chore(release): record v<version> in .dev`; the tag stays on the release commit; `--no-commit` leaves it).
- **One folder for every release audit.** The next release's round 1 overwrote the last one's plan and findings in `.dev/qa/release/`. A recorded release's audit moves to `.dev/qa/releases/<R>/`.
- `qa-baseline release` and `qa-watch release` failed with "unknown milestone release", although `audit-brief release` points the auditors to the release baseline.
- Auditor slots stayed open after the gate: `qa-close` closes them, and the `qa` skill says an auditor's slot is only its `Slot:` line, never `slot open`.
- `arch-verify` reported a module planned under `src/` (or `lib/`) as not installed.
- The e2e command of `architecture.md` §8 ran with the test named twice when the cell already named it.
- `issue --note` replaced the earlier note; notes now add up.
- `set-risk` made a passed plan review stale: the risk fields are routing, not scope, and no longer count in the plan's hash (a review recorded before still matches).
- `dev_state.py … | head` printed a BrokenPipe traceback.
- The tip after an intangible issue said to turn the cool-down on even when it was on.

### Added
- `slot list`.
- Pause point `maintenance_open` (`conventions.md` §10): `preauthorize` with `limit.severities` (`low`, `medium`) lets an unattended run open the maintenance cycle alone (`drive` returns `run`); it parks by default at `milestone` and `unattended`.
- `add-issue --files` / `issue --files`: the files the fix will touch become its task's `files:` (they used to be empty, so the fence had nothing to allow).
- `sync-plan` warns about a feature or fix task with no test file in `files:` (the fence lets an implementer write only listed tests and tests named after a listed file).

### Changed
- Feedback notes read "plan/review" as "plan or review" instead of refusing a path, and common words ("only", "none", "tests", "program"…) no longer count as the project's name.
- `event skill_end` takes `result=` / `outcome=` as `status`; the escalation event's error shows the JSON form it expects.
- The release audit skips `docs-reviewer` when `review docs` passed on the docs as they are (they were reviewed twice on one commit), and `docs` keeps diagrams that `dev_diagram.py check` says are current.
- Autopilot reads conventions §6, §10, §15 and §19 up front (about 27 KB instead of 61 KB) and the others only when its text cites them.
- `dev_score.py score` says when an auditor wrote "pass" but the score is below the cut-off; the `review` skill says the score decides.
- The interview's `unattended` warning mentions preauthorizing the maintenance cycle; the architecture template says §8 commands use the project's own interpreter (`.venv/bin/python`).

## 3.32.0 — 2026-11-29

Eduardo had the whole lifecycle run on a throwaway hello-world project (idea to v0.1.0, then a bug reported after the release) and approved every proposal of the report (19, in four priorities). This version holds all of them: the bugs that broke the flow (P0), the release audit and the moves that need no model (P1), the checks of the record (P2) and the polish (P3).

### Fixed
- **A §8 cell with a reason is not a command.** `n/a (no type checker)` or `none — stdlib only` in `architecture.md` §8 was run as a shell command: the hard floor failed and a fix task was made only to rewrite the cell. `dev_qaprep.is_na_cell()` now treats a cell that starts with `n/a`, `none` or a dash, alone or followed by a reason, as no command, in the hard floor, `land`, the QA commands and the headless allowed tools.
- **A repository with no commit.** `git init` followed by conception and planning left no commit, so the first task worktree failed ("cannot resolve the work branch main") on a repository whose branch was `master`. The work branch is now read with `git symbolic-ref`, which works before the first commit, and the first worktree makes the baseline commit itself: only `.dev/` (its run files stay ignored) and `docs/diagrams/`, on the branch checked out.
- **The fence's advice about the working directory.** It told an agent to run `cd <worktree>` alone and then its command, but the shell's directory is not kept between an agent's Bash calls, so the next command was denied again. The denial (new code `outside_cwd`) and the implementer brief now say to carry the worktree in the same call (`cd <worktree> && <command>`, `git -C`); `resource-isolation.md` says the same.
- **A false lesson in Needs you.** Commands denied for running outside the worktree were counted as "edits outside the task's files", which proposed a lesson about files and told `xref` that the task's `files:` were too narrow. Denials are now grouped by kind (files, commands outside the worktree, forbidden git commands), each with its own lesson, and only edits count as `fence_denied`.
- **README and CHANGELOG planned in a task.** `land` refused them (exit 6) even when the plan listed them among the task's files, so `--allow-shared` had to be passed by hand. A shared file the task's `files:` lists is now its own work.
- **`sync-plan` warned "tier must be one of …" for every routed task**: the route recorded at start (an object) was checked as a plan override. It is skipped now.

### Added
- **The maintenance cycle.** After the last milestone (a stable project, or a release already out), a `standard` or `intangible` issue had no milestone to enter: autopilot only listed it, a replan changed nothing, and the cool-down needs a next milestone. `dev_state.py maintenance [--dry-run]` now adds the next release `R<n>` "Maintenance" holding one milestone `M<n>` with the queued issues as tasks (a maintenance release may hold a single milestone), applied only with the user's yes: `/dev-kit:issue --maintenance`, the `issue` triage when nothing can take the issue, or autopilot's question at `construction · issues`. The waiting queue is a Needs you item (`maintenance_ready`, on the board and in `status`), and the next command is `/dev-kit:issue --maintenance`.
- `new_milestone` in `plan-apply` takes an optional `release` (one this draft creates), and `new_release` an optional `maintenance`.

- **The release audit has its own plan** (pending item E). `qa-plan release`, `audit-brief release` and `qa-close release` treat the next release as one scope: the base is the oldest milestone's base, the release auditors are chosen (`spec-tracer`, `security-auditor`, `ops-reviewer`, `deps-auditor`, `data-reviewer`, `performance-auditor`, `docs-reviewer`), and fix tasks go to the release's last milestone. A one-milestone release whose gate passed, with only docs changed since, keeps the gate's results instead of auditing the same code again (the hello-world release reused nothing from its gate and paid for 5 auditors).
- **`dev_state.py drive --json`** (pending items C/D): the autopilot loop's next move with no model judgement, as `run` (skill and arguments), `ask` (a checkpoint, the release approval, the maintenance cycle, open questions) or `stop`. Autopilot reads it at the start of every turn.
- **`dev_state.py release-check --json`**: the release checklist steps that need no model (gates, reviews, usability and docs, a clean tree, a green full run covering HEAD, fragments merged). Exit 0 ready, 1 with the list of what is missing.
- **`dev_state.py arch-verify --json`**: checks `architecture.md` §8 as soon as the architecture is written: one command per cell, the program (and the `python3 -m` module) installed, scripts that exist or are planned. The architecture skill runs it in step 6.
- **`conventions --index`** lists the sections, and the skills read only the sections they need (16 skills used to read the whole file).
- `event` takes `--worked`, `--failed` and `--improve AREA:NOTE`, like `feedback`; a plain-text feedback is converted instead of crashing, and a `skill_end` without a status counts as ok and records a `telemetry_gap`.
- `dev_debug.py check` finds what the model found by hand in the same data: `commit_before_start`, `done_without_implementer`, `skill_end_without_status` and `agent_without_scope`.

### Changed
- The interview writes the recommended autonomy values for what the user delegates (issue buffer 20%, cool-down on with 5 tasks, tips on), never the script's defaults (the hello-world run had the cool-down off). Choosing `unattended` presence now says first that the PRD and plan checkpoints still need the user, and that the rest waits in Needs you.
- `done --commit` stores the full SHA, refuses a commit made before the task started (unless `--force`), and notes a task finished with no implementer recorded.
- `selfcheck` accepts an AC named in a test name (`test_ac3_greets`, `test_AC_03`), and a file with no test or assertion no longer counts (a `# AC-n` comment pasted above unrelated code passed it).
- The `issue` skill reproduces a reported bug when it can run the steps safely, and records whether it reproduced.
- The `review` skill names `dev_score.py consolidate` for the findings files and says which raw folder each round uses.
- Board: Stable says "every milestone released" with the items waiting for the user and the deferred findings, instead of "nothing open"; a milestone's Implement node shows its fixes in QA ("4/4 done · 1 fix in QA"); a closed milestone no longer shows "Closed" twice.
- `status` shows the next command when no task is left, instead of only "all tasks done".
- `dev_cost.py report`: a plan review's reviewer counts under the plan stage even when its own scope names a milestone (it was counted as QA), and the session report ends with the project's total so far.

## 3.31.1 — 2026-11-29

Eduardo asked to check that the board works with the changes of 3.28 to 3.31. It was checked on a test project driven by the real commands: a rolling pool, a QA round planned by `qa-plan`, an auditor delivering while the others ran, its challenger started by `qa-challenges`, `hard-floor run` failing on a committed key, and `land` held on a red suite. Three problems showed up.

### Fixed
- The `qa_plan`, `qa_baseline` and `qa_close` events, and the older `ids` and `verify_bisect`, were missing from `telemetry-schema.json`, so they were dropped without a word and never reached the session log or feedback. They are in the schema now, and a test checks that every event the scripts emit is in it.
- A challenger started while the auditors still run often has the role of an auditor still at work (test-auditor challenges a code finding). On the board, the two shared one row: the auditor showed as done when its challenger finished, and the challenger counted in "N of M auditors done". The board now tells them apart by the slot `qa-plan` gave each auditor (`qa-challenges` gives challengers the next free slots) and lists the challengers in their own "Challengers" section of the QA panel.
- A task held by `land` (exit 9: the full suite running, or red) looked like an ordinary task in progress with no agent. `land` now records `land_held` on the task until it lands, and the board shows "Waiting to land" on its card and on its chip, with the reason as the tooltip.

## 3.31.0 — 2026-11-29

The other two speed proposals Eduardo approved. The full suite stopped the implementers while it ran, and the challengers of a QA round started only after the slowest auditor had returned.

### Changed
- **The pool keeps working during the full suite.** While the suite job runs, implementers keep building in their worktrees and free slots are refilled. Only landing waits: `dev_state.py land` holds (exit 9) while a job whose name has `suite` is running, so the code never changes under the suite.
- **Nothing lands on red.** A red full run is now recorded too (`tests record --failed <n>`), and `land` then holds every task except the `verify:` fix task of what broke it. The reports that waited land once a green run is recorded.
- **Challenges start per auditor.** When an auditor delivers, `dev_state.py qa-challenges <M> --auditor <agent>` lists the challenges it owes, so its challengers start while the slower auditors still work. These are its new critical and high findings that are not legacy, not still open from the previous round and not challenged yet, each with its challenger and output file.
  - A challenge names the raw finding `<auditor>:F-nnn`. `challenge record` accepts that name, and the consolidated finding matches it by auditor and original id.
  - `qa-close` exit 4 lists only what is still owed.

## 3.30.0 — 2026-11-29

Eduardo approved two of the proposals to finish a milestone sooner with the same quality. Until now `implement --parallel` waited for the whole batch before it started the next one, so one slow task held the free slots. It also picked tasks in plan order, so the chain that decides when the milestone ends could wait behind side work.

### Changed
- **Rolling pool.** `implement --parallel N` keeps N implementers running: each time a task lands (or is blocked), it refills that slot at once with `next --batch <free slots>`, without waiting for the others. `next --batch` now never picks a task that shares a file with a task in progress, and counts a running task that touches a serialising file. Its JSON lists the tasks in progress (`running`). A hotfix still runs alone: it waits for the running tasks to land. The full suite's `per_batch` cadence counts landed tasks, and the pool draining is the boundary.
- **Critical path first.** Among the ready tasks, after the cool-down lane and the fix tasks, `next --batch` puts first the task with the longest chain of unfinished tasks waiting on it (`critical_tail` in its JSON), then plan order. `next` without `--batch` keeps the plan order.

## 3.29.0 — 2026-11-29

Eduardo approved moving the rest of a QA round's preparation into code, and noticed many long commands made up on the spot as scripts. The kit never asks for them: the model improvises one when a kit command does not give it the result ready, mostly to pull one field out of a kit command's JSON, to build a JSON file by hand (the baseline, the hard floor) or to measure something. This version gives each of those a command and starts measuring which improvised scripts still recur.

### Added
- `dev_state.py qa-plan <M> [--round N] [--only …] [--full] [--no-cache]` plans a QA round with no model work, in `.dev/qa/<M>/plan-round-<n>.json`:
  - which auditors run and why (the selection table on the milestone's changed files), and the ones skipped and why;
  - each one's model and effort (risk profile and router);
  - whether it is spawned, kept (delivered on this commit already) or carried (round 2 on: it marks the raw file `carried` itself);
  - the files it reviews (its ledger plan, saved for `qa-close`), its slot and output file, and whether it starts at once or after the baseline.
- `dev_state.py audit-brief <M> <agent>` prints that auditor's prompt from the plan and the state: scope, slot, description, model and effort, output file, audited commit, baseline, budget, the legacy rule, high-risk tasks, the exit check (spec-tracer), the new strings (copy-reviewer), files to review, facts, lessons and checklist. From round 2 it adds the previous findings of its dimension with `verify_by`, and the `Not run last round:` line.
- `dev_state.py qa-baseline <M>` writes `baseline.json`:
  - the recorded suite run, or exit 3 with the job to run;
  - lint and type-check, reused through the ledger;
  - each `cmd:` and `e2e:` of the exit check;
  - the data smoke (a failure is written as an ops finding).
- `dev_state.py hard-floor run <M>` runs the hard floor itself and records it:
  - suite, lint and type-check from the baseline;
  - the dependency auditor of each ecosystem, reused the same day while the lockfiles are unchanged;
  - the secret scan of `checklists/security-secrets.md` (in an existing project, a hit in untouched code is legacy);
  - axe from the harness.
- `dev_state.py get <path> [--where FIELD=VALUE] [--json]` prints one value of `status --json` (`milestones.M2.exit_check`, `'tasks.*.commit' --where milestone=M2`). Skills and agents now use it in place of "`status --json` → field", 21 places.
- The PostToolUse hook records the kind of every improvised Bash script in `.dev/run/adhoc.jsonl`: `python -c`, `node -e`, heredoc, loop, a pipe into jq or an interpreter, more than 300 characters. It keeps the kind, the length and the names of known tools, never the command. `dev_state.py adhoc [--days N]` ranks them with what replaces each kind; `/dev-kit:debug` and `/dev-kit:feedback` cite it.
- `dev_qaprep.py`: selection, context, secret scan and dependency audit used by the commands above.

### Changed
- `qa` §1–§2 run `qa-plan`, `qa-baseline`, `hard-floor run` and `audit-brief` in place of the selection table, the risk and route calls, the ledger plans, `SC select`, the hand-written `baseline.json` and `hard-floor.json`, and the prompt lines listed one by one.
- `conventions.md` §17 "No improvised scripts": never pipe a kit command's JSON into a script; write files with Write, not a heredoc; a measurement no command does goes into `.dev/tmp/` and runs with a timeout.

## 3.28.0 — 2026-11-29

Eduardo asked how to cut the rework of the agents without lowering quality, starting from the QA rounds that end below the cut-off: the next round's auditor is a fresh instance (by design: it never sees the previous verdict) that had to find out again how to prove each problem, and the fix task got only the recommendation. Every finding now says how to prove its fix, and the implementer starts from what the auditor already proved and from the brief alone. Eduardo then asked to move into code everything that can be done deterministically, leaving the model only what needs judgement: closing a QA round, the report's tables, integrating a task and the implementer's setup are now one command each. The plan had these as three versions (3.28 to 3.30); they ship together.

### Added
- `verify_by` on every finding (`auditor-output-contract.md`): how to prove the fix, at most 300 characters, preferably one command that fails now and passes once fixed, otherwise `file:line` steps. Required from `medium` up: `dev_score.py check` warns (`?` lines, also `warnings` in `--json`) without making the file invalid, so older results still pass; a longer one is cut, a list is joined. `consolidate` keeps it on findings still open in the next round.
- Fix tasks keep their finding (`finding`: id, severity, file, line, evidence, failure scenario, `verify_by`), and `test_notes` becomes `verify: <verify_by>` when there is one. `brief` prints a `Finding F-nnn … that this fix closes` block, so the implementer starts from the auditor's evidence instead of investigating again. A reopened fix task takes the latest round's evidence.
- The implementer runs a fix task's `verify` before the fix (it must fail) and after (it must pass), within the permissions it already has, and reports `self_check.verify` (`reproduced+passed`, `not_reproduced`, `still_failing`). `implement` sends a `still_failing` back and notes a `not_reproduced` in the commit body.
- QA delta rounds give each re-run auditor the previous findings with their `verify_by` and a `Not run last round:` line (that auditor's `stats.not_run`); it starts from `verify_by` but never closes a finding only because the check passes. From round 2 the report has a "Verification" line (previous blocking findings with `verify_by`: closed, still open, partly).
- `dev_state.py conventions N [N ...]` prints only the given sections of `conventions.md`.
- `dev_state.py qa-close <M> --round <n>`: the bookkeeping of a QA round in one command, with no model work. It runs `check --fix`, `score` and `consolidate` (with the previous round and the challenges), `cleanup`, records each auditor's facts once, records what each auditor reviewed from the plan `ledger plan --save` kept (and drops the reuse and asks for a re-run when a spot check found something, §18 rule 4), registers legacy and out-of-scope findings as issues once each (with an alert for a security one), stops while challenges are owed, creates the fix tasks, including the mediums that lift a dimension over its minimum (cheapest effort first, the formula the skill described), and writes the report's tables to `.dev/qa/<M>/report-tables.md` (labels in English or Portuguese, from the board's catalogs). Exit 0/1 pass/fail, 2 invalid results (`--placeholder-invalid` records the blocking placeholder), 4 challenges owed, 5 an auditor must re-run. Idempotent. `qa` §3 and §4 now run it instead of a dozen commands per round, and the model writes only the report's opening, decisions and next step.
- `ledger plan --save <file>` keeps the plan for `qa-close`.
- `dev_state.py land T-xxx`: integrates a delegated task in one command: slot close and apply (fence check), refuses an edit to `CHANGELOG.md` or `README.md` (`--allow-shared` when the task is about it), runs lint and type-check from `architecture.md` §8 and the affected tests given with `--test`, records the report's facts (`--report`), commits in `autonomy.commit_style`, `done` with the SHA, removes the worktree and says whether the full suite is due. It stops at the first failure with its exit code (1 apply, 3 check, 6 shared file, 7 check timeout, 8 commit refused) and skips what it already did when run again. `implement` steps 3, 3a and 6 use it.
- `slot open --worktree` links the Project root's `node_modules` and `.venv` into the new worktree (not for a task that changes a manifest or lockfile, and removed again when git does not ignore the link), which the implementer used to do by hand.
- `dev_state.py selfcheck T-xxx [--cwd DIR]` lists the task's ACs that no test names (implementer step 4b), instead of a `grep` per AC.

### Changed
- The implementer no longer reads the whole `conventions.md` (105 KB, about 26 thousand tokens kept in its context on every turn) nor runs `status --json` (the whole project state) for its task: the brief already holds the task, and now ends with the two sections it needs (§3 identifiers, §6 autonomy, about 3.6 KB); any other section is printed with `conventions <N>`.
- `requirements-reviewer` reads only §3, §4, §7 and §8 (`conventions 3 4 7 8`, about 18 KB) instead of the whole file.
- `conventions.md` §17 "Scripts over prose": a sequence of commands whose order and inputs are fixed belongs in a script; the model keeps code, audits, challenges, diff review, decisions and the text for the user.

## 3.27.1 — 2026-11-27

Eduardo showed the board's Backlog tile saying 13 queued issues, with the count 13 and an empty body holding only "See all (+13)", and asked whether other tiles did the same. They did: on three test projects (the demo, a 60-milestone one and one with very long texts) at four screen sizes, 83 tiles showed nothing but "See all", among them Documents, Reviews, Roadmap, Backlog, the release in numbers, Milestones, Holding back, Quality and documents, Project, Release flags, Release checks and Releases. After the fix, none does.

### Fixed
- A tile no longer hides a whole block because its end does not fit. The clamp hid every row whose bottom passed the tile, including the block that wraps a list (the issue queue, the later milestones, the facts of a release), so any list longer than its tile vanished at once. A block that holds rows of its own now goes only when it starts below the tile; otherwise its rows go one by one and the first ones stay, and "See all" counts the rest.
- A row taller than the whole tile (a very long title) no longer leaves the tile empty: the first row stays, cut at the bottom, and the rest count in "See all".
- Tiles keep at least 210 px on a desktop screen. Under a tall header (Releases on a 768 px screen) they had shrunk to 37 px of body; when the screen is too short for that, the page scrolls.
- Portuguese plurals use the plural form for zero, as Brazilian usage does (Intl files 0 under "one" in Portuguese), on the board and on the SPOG page.

## 3.27.0 — 2026-11-27

Eduardo asked how milestones should be numbered and approved a proposal to standardize, control and live with older numbering: ids stay global and continuous (a release groups milestones, it never restarts the count), and now the kit enforces it. Before, a plan that restarted at M1 in R2 was synced silently and the first M1 vanished from the state, and `add-task` accepted a milestone called `banana`.

### Added
- `scripts/dev_ids.py`: the one definition of every id (milestone, release, task, issue, question, fact, finding, ADR, request, AC, screen, story, journey): patterns, canonical forms, order (`M5 < M5.1 < M6`) and the next free number. Every script uses it, and the board gets the same patterns from the server (`__BOARD_IDS__` in the page) instead of its own copies, so an id valid in state is linked everywhere. The lint refuses an id pattern outside `dev_ids.py` (there were 64 copies with different limits).
- `sync-plan` makes the ids of `plan.md` canonical and unique before reading it: a `## M<n>`, `## R<n>` or `### T-nnn` written twice (numbering restarted per release) keeps its id once, where work started or else the first copy, and the others get the next free numbers; `M01`, `m1`, `Milestone 1`, `Release 2`, `T-1` become canonical (references in the plan follow) and `## M1: Title` becomes `## M1 — Title`. It keeps the old plan in `.dev/backup/plan-ids-<stamp>.md`, records an ADR, makes `review plan` stale and prints the changes (`ids:` lines). An id with history (gate run, QA folder, branch, work started) is never renamed: a non-canonical one is kept as legacy (`ids.legacy`), and a repeated id whose copies both started stops the sync for a repair by hand. Renamed ids go to `ids.retired` and are never given again.
- `dev_state.py ids check [--json]` (what sync-plan would change, ids in state that break the rule, counters behind), `ids fix` (runs sync-plan) and `ids next milestone|release|task|issue [--count N]` (the next free ids without taking them; the `plan` skill takes its numbers from it). `/dev-kit:debug` reports the same checks, ids only.
- Board: a milestone shows its place in its release, `R2 · 2 of 3` (heading, tab and roadmap tooltips; display only).

### Changed
- `add-task` creates a new milestone only with the next free number (`M<last+1>`, from `brownfield.first_milestone` on an existing project); `plan-apply`, the issue-queue draft and the gate-passed hint use the same next number, retired ids included.
- Question ids skip the ids already in `open-questions.md` (a lost counter no longer reuses one), like tasks and issues.
- A finding cited outside its report carries its scope (`M4/F-003`); `fact add --origin` accepts it.
- Older projects need no migration: ids the kit wrote are already canonical, and pre-3.0 fixes milestones (`M<n>`), `R0` and `R-001` requests keep working. No new state version.

## 3.26.0 — 2026-11-27

Eduardo asked to see on the board, in one map, every step recorded as activity since the kit started in the project, built when asked rather than live, and agreed to the design from the interview: a Journey tab, rebuilt on demand by a program from what .dev/ already keeps.

### Added
- Board **Journey** tab (next to Map and Architecture): one screen with a lane per phase (Conception, Planning, Construction, Releases, Stable, plus Questions and issues). Skill runs, agents and task runs are bars (start to end; running, blocked or failed shown apart); artifacts, plan changes, reviews, checkpoints, QA gates (a flag), hard floors, releases (a star), flags, deploys, production health checks, questions and issues are marks, clustered with a count when they would overlap. Releases and milestones run as bands on top with how long they took and their estimated cost.
- The axis is the calendar with idle stretches folded: a night becomes a thin break, days with nothing recorded a narrow strip labelled "3 d idle". Zoom by clicking a release, a milestone or a date (project, release, milestone, day, or a cluster's stretch), with a breadcrumb back; chips filter by kind (they are the legend too, with counts); a click on a bar or a mark shows what happened in a side panel (times, duration, model, route, tokens, commit, score, milestone) with buttons to open the task, zoom into its milestone or see that day; with nothing picked the panel sums up the window (duration, days with activity, tasks, skill runs, agents, QA rounds, releases, cost).
- `dev_journey.py build [--json]`: the journey rebuilt from `.dev/log.md`, `.dev/telemetry.jsonl`, `state.json`, `costs/milestones.json` and `run/prod-health.json`, read-only, the same files always giving the same output (no model involved). The board serves it at `/api/journey` only when the tab opens or **Refresh** is clicked, cached by the files' signatures; nothing new is recorded for it.
- `docs/demo/journey_history.py`: gives the Larder demo the skill runs, agents and costs a real project has, for the screenshots. `test_dev_journey.py`.

## 3.25.0 — 2026-11-27

Eduardo asked the spog page to say plainly that it is the Single Pane of Glass, translated, and to call him with a subtle sound that repeats until he acknowledges it or the block is gone, with a way to silence it.

### Added
- The spog page is titled **Single Pane of Glass**, translated in Portuguese with the English name kept beside it, in its heading and its tab.
- Sound alert on the spog page: a soft two-note chime while something needs you that you have not acknowledged, repeated every 5 minutes (2 or 15 in the ⋯ menu, which can also play it once). **Got it** in the top bar stops it until a project gets a new item (a count that grows); an item that is settled stops it by itself. The speaker button mutes it. The choices are kept in the browser. Browsers allow sound only after a click or a key on the page, so the first chime plays then.

## 3.24.0 — 2026-11-27

Eduardo asked that the next command a skill suggests in text, such as `/dev-kit:plan replan`, be offered as a question he can accept with one click, in every skill that ends by suggesting a command.

### Changed
- `conventions.md` §15, new rule "Next command as a question": after the report and the tip, a skill asks "Do you want to start `<command>`?" (AskUserQuestion, in the user's language) with **Yes (recommended)** and **No**. Yes invokes that skill with its arguments and follows it; No ends with the command alone on the last line, so Claude Code's greyed-out suggestion still offers it.
- It is asked only when the user started the skill with their own prompt and someone is there to answer. Never when another skill invoked it (autopilot, `start`, a review sending work back), never in a round child (`--round-child`, `DEV_KIT_ROUND_ID`) or a `claude -p` run (when AskUserQuestion is unavailable or returns no answer, the line is written instead), never for `/dev-kit:autopilot` (only the user starts it), and not right after a question that already decided the next step. Autopilot runs never wait on it.
- The "Last line" paragraph of the 26 skills that end with a next command, and `spog`, point to the new rule; their `allowed-tools` now include `AskUserQuestion` and `Skill`.
- `concepts.md`, `maintainers.md` and the first-steps recipe describe the question.

## 3.23.1 — 2026-11-27

Eduardo saw the autopilot end with "confirm the PRD with checkpoint confirm prd, or answer it on the board" and asked whether answering on the board had not been removed. It had: since 3.12.0 the board's only POST is stopping its server. The message came from texts the model relays: the review skill still said "the board offers the same buttons", and the review output handed the user an internal `dev_state.py` subcommand.

### Fixed
- Every text that offered an answer on the board now names the slash command that settles it in Claude Code: a pending checkpoint is `/dev-kit:review prd` or `/dev-kit:review plan` (it skips the reviewer and asks), parked questions are `/dev-kit:interview --gaps`.
- `review` skill, `conventions.md` §19, `backlog` skill, `GET_STARTED.md` and `concepts.md`: the board only shows checkpoints and offers; no more "buttons on the board" or "on the board, or here".
- `autopilot`: never tells the user to answer on the board nor hands them a `DS` command; the end-of-run report gives the command for each pending checkpoint and question, and the last line is `/dev-kit:review prd|plan` when a checkpoint waits.
- `dev_state.py review … pass` and `status`: the checkpoint lines name `/dev-kit:review <target>` instead of "`checkpoint confirm` after the user says so" and "say so here".
- Board: the checkpoint row in Needs you points to `/dev-kit:review prd|plan` (was `/dev-kit:backlog`) and its step reads "you confirm in Claude Code" (was "checkpoint on the board").
- `implement`: `--parallel auto` is 3 (it still pointed to the removed Autopilot card).

## 3.23.0 — 2026-11-26

Eduardo asked whether the model/effort matrix tunes itself per project when tasks keep failing and pass only after a higher model or effort. It did so only in part: two failures in a row raised a context until the end of the milestone, and the gate raised a context whose rule arm kept needing rounds. The case he described was lost: a retry runs one tier up, so its context key changed, and the gate deleted the failure records and filed the pass under the new key with `fails=1` on the arm that had solved it. The router now keeps both attempts where the task started and learns from the escalations themselves.

### Added
- Auto-tune (`dev_router.py`, slow loop at every passed gate): escalation records (`escalations` in `.dev/router.json`), one per task that passed only on a higher arm than its first attempt, and per auditor re-run on a higher arm. A context goes one tier up when escalation solved at least 3 tasks and 60% of the first attempts at the rule arm, weighted by age (half-life 3 milestones); after 5 clean runs up there one task probes the rule arm and a clean probe undoes the tune. State in `tune` and `tune_log`.
- `autonomy.model_policy.router.auto_tune` (`apply` default, `suggest`, `off`) and `router.max_offset` (`1` default, or `2` to allow two tiers when the escalations needed two).
- Optional `tags:` on plan tasks (synced to state): a tag with that evidence on its own is tuned alone (`<context>#tag:<tag>`).
- `dev_router.py untune <context>`: undo one tune; only newer escalations can bring it back. `explain` lists active tunes, their evidence and the undo command.
- Board, Metrics › Models: the tuned contexts with evidence, since when, clean runs and the next probe, recent changes and recent escalations (read-only; it shows the undo command).

### Changed
- `DS start` keeps the first attempt of a retried task in `tier.first` (context, arm, rule, returns), plus the route's `reason_code` and tune key; `sync-plan` no longer drops a started task's recorded tier.
- The fast and slow loops file a retry under its first attempt's context: `T#first` (failed, on the first arm) and `T#final` (passed, on the arm that solved it, `fails` 0), so the learned offsets and expected costs see "X failed, X+1 solved" too. Learned weights count each task once.
- A retry steps up from the arm the attempt really ran on (a router raise included), not only from its rule tier.
- The `Route:` line names an auto-tune (`auto-tune +1: escalation solved 3 of 4 (T-012, …)`), a probe, or, in `suggest`, what it would do.

## 3.22.0 — 2026-11-26

Eduardo saw many permission pauses during autopilot for `rm` inside `.dev/`. No skill or agent asks for it: agents clean their own scratch in `.dev/tmp/` on their own, the kit's safe set held only read-only commands, and the permission hook acted only in a round child, so in the main session every `rm` waited for an answer. Deleting scratch is now pre-authorised, but only scratch and only when the kit can verify it; a settings rule such as `Bash(rm .dev/*)` was rejected because Claude Code matches it on the start of the text (`rm .dev/tmp/../../src` would pass).

### Added
- `dev_perms.rm_scratch_paths`: a plain `rm [-f|-r|-v|-d] <paths>` whose every path is strictly inside `.dev/tmp/` or `.dev/preview/` (of the project or of a task worktree in `.dev/run/worktrees/`). Refused: globs, variables, `~`, `..`, a `cd` in the same line, a symlinked `.dev`, scratch folder or folder on the way, a symlink written with a trailing slash (`rm -r link/` empties its target), the scratch folder itself, any other command that is not read-only, and a file git tracks.
- The `PermissionRequest` hook allows such an `rm` at once in a round child and, in the main session, while `/dev-kit:autopilot` is open in it (its `skill_start` without `skill_end`). Outside autopilot the main session's prompts are unchanged.
- `dev_state.py tmp clean [PATH ...] [--older-than-min N] [--json]`: deletes scratch with the same checks (a symlink is removed, never its target). Without paths it deletes the entries of `.dev/tmp/` unchanged for an hour, so a parallel worker's scratch stays. A passed gate runs that sweep.

### Changed
- `conventions.md` §17 and `resource-isolation.md`: never a raw `rm`, `mv` or `rmdir` on the kit's files under `.dev/`; delete your scratch with a written-out `rm -rf .dev/tmp/<name>-<N>` or `tmp clean`, or leave it to the sweep.

## 3.21.0 — 2026-11-26

Eduardo asked whether other kinds of diagram made sense besides the high-level one, and to show them on the board. Two did: the data model (it changes most during construction and is what a migration review needs) and the deployment (what a release and `ops-reviewer` need). Sequence, class and module diagrams were left out: there are many, they age with every task, and Mermaid in the docs already covers the critical flows.

### Added
- `dev_diagram.py --kind architecture|data|deploy` on `render`, `check` and `example`: each kind has its own model, SVG and `.drawio` in `docs/diagrams/` (`architecture.*`, `data-model.*`, `deployment.*`). `check --kind all` checks the architecture diagram and the other two once they have a model.
- Each diagram is out of date only when its own source changes: the stamp hashes `.dev/architecture.md` whole for architecture, only §4 (data model) for data and only §7 (environments) for deploy (the whole file when the section is not found).
- Node kinds `entity` (a table: name header, one row per field, `PK`/`FK` marked; `fields`, at most 12) and `network` (DNS, CDN, load balancer); edge style `relation` (no arrow, the label is the cardinality, `1 — N`). Neighbours move apart so the label of the line between them fits, and side-to-side lines stay straight when nodes differ in height.
- Board, Architecture tab: a System · Data · Deployment switch shows one picture at a time (a `•` marks one out of date); `/api/diagram?kind=…` serves each; the empty state names the command for that kind (`/dev-kit:diagram data`).

### Changed
- `/dev-kit:diagram [update] [architecture | data | deploy]`: without a kind it draws every one that applies (architecture always, data when §4 has entities, deploy when §7 says where it runs), with the rules for each model, and links them from `architecture.md` §2, §4 and §7 and the developer docs.
- `architecture`, `qa` (after a passed gate) and `docs` use `check --kind all`, so they draw and refresh the three; commits are `docs: diagrams`.
- `docs-reviewer` and the docs checklist: a project with a database and no data diagram, or a deployment and no deployment diagram, is `medium`, as is an entity, host or managed service missing from them.

### Migration
Nothing to do: existing `architecture.*` files keep their paths and stamps. The data and deployment diagrams appear at the next `architecture`, passed gate or `docs`.

## 3.20.0 — 2026-11-26

Eduardo asked when `/dev-kit:diagram` runs without being asked: only inside `docs`, at release time, so the board's Architecture tab stayed empty or out of date for the whole construction. The diagram now also runs at the two moments the architecture takes shape or changes.

### Changed
- `architecture` (new step 5a) invokes `dev-kit:diagram` before `artifact mark architecture`: the diagram is drawn as planned from `.dev/architecture.md`, so the Architecture tab shows the system from conception on and the architecture is reviewed as a picture too. Its `review` mode redraws it (`update`) when `architecture.md` changed. The autopilot inherits both.
- `qa`: after `DS gate <M> passed`, `dev_diagram.py check`; when the diagram is missing (exit 3) or out of date (exit 4), it runs `dev-kit:diagram update` and commits it as `docs: architecture diagram`, so the picture follows the system as built milestone by milestone. A current diagram costs nothing.
- `diagram`: before construction (no done task) it draws the whole architecture as planned (`as planned` in the subtitle, no `(planned)` labels); after linking the SVG from `architecture.md` §2 it renders again, because the stamp hashes that file and the diagram was otherwise out of date at once. A new "Who runs it" section lists the callers.
- `docs` still runs it every time, as the release's final version; `implement` never does.

### Migration
Nothing to do: a project with no diagram gets one at its next passed gate or its next `architecture`.

## 3.19.0 — 2026-11-26

Field report (T-110): during the autopilot, the check "is the full pipeline still running?" matched its own command line (`ps | grep`), so the run reported "running" for 12 hours while the suite had finished green at 00:28. Nothing in the kit gave the orchestrator a reliable way to run a long command and learn that it ended, and nothing stopped one that ran too long.

### Added
- `dev_state.py job start NAME --cmd "<command>" [--timeout-min N] [--cwd DIR]`: runs a long command (the full suite, a build, a scan) under a detached supervisor in its own process group, output in `.dev/tmp/jobs/<name>.log`. The supervisor records the exit code and the end in `.dev/run/jobs/<name>.json` (the sentinel) and stops the whole group at the time limit (`timed_out`, exit 124).
- `dev_state.py job wait NAME [--max S] [--json]`: a bounded wait (at most 540 s per call) on that file: exit 0 passed, 1 failed (with the end of the log), 3 still running (call it again), 4 timed out, stopped or lost. A job whose supervisor died without writing an end is `lost`, never `running` (the PID is matched with its kernel start time, so a reused PID is not taken for it). `job status [NAME]`, `job log NAME`, `job stop NAME`, `job ack NAME`.
- Needs you › "Long runs that need a look" (board and `/dev-kit:spog`): a job that hit its limit, was lost, or whose output stayed silent past `job_stall_min` while it runs, until `job ack` or the next start. A timed-out job also queues a desktop notification.
- `autonomy.quality.watchdog` accepts `job_timeout_min` (default 90) and `job_stall_min` (default 30).
- `/dev-kit:debug` checks: `job_lost`, `job_timed_out`, `job_running`.

### Changed
- The fence denies `pgrep -f` and `ps … | grep` (and loops around them) to everyone, the main session included, and points to `job wait`; `kill -0 <pid>`, `wait <pid>` and `pgrep <name>` still pass.
- `implement` (the full suite of step 6b), `qa` (the shared baseline), `release` (suite and build) and the onboarding test baseline run their long commands as jobs; conventions §17 has the rule.
- `/dev-kit:debug`'s process check no longer counts a zombie as alive.

### Migration
Nothing to do: the new keys have defaults, and `.dev/run/` and `.dev/tmp/` are already machine-local.

## 3.18.0 — 2026-11-26

Eduardo asked whether the kit should build first and test once when the milestone or the release closes, because the same work seemed to run again and again. The review kept test-first per task (it is how an implementer knows it is done, and what keeps a break from spreading to the tasks built on it) and removed the three real repetitions: the full suite after every merged task, the suite run again at release on code the last gate had verified, and the gate reviewing again the UI files the task checks had just reviewed.

### Added
- Full-suite cadence (`autonomy.verify`, conventions §18): `full_suite` is `per_task` (as before), `per_batch` (default: every `batch_size` tasks, default 4, at the end of each parallel batch and of the run) or `per_milestone` (only when the milestone's tasks are done). Every mode also runs it when the milestone's tasks are done, so `qa` reuses a green run. Every merge still runs lint, type-check and the task's affected tests.
- `dev_state.py verify status|due [--boundary]`: the last green full run on this branch, the done tasks no full run covers yet, and whether the suite is due now (exit 0 due, 3 not).
- `dev_state.py verify bisect --test "<failing tests>" [--setup "<cmd>"]`: finds the first commit since the last green full run that fails those tests, in a scratch worktree (the main checkout is never touched), and names its task; `passes_on_head` when the failure does not reproduce in a clean tree. `implement` turns it into a fix task run before any other, and never starts a batch on a red suite.

### Changed
- `implement` runs lint, type-check and the affected tests after each merge, and the full suite per `autonomy.verify` (step 6b); the parallel integration no longer runs the full suite once per task.
- `implement` records the copy and static a11y task checks in the ledger (`audit:copy`, `audit:a11y`, same context and salt as `qa`), so the gate's first round reuses the unchanged files they passed; files with a finding left are reviewed again, and the harness's dynamic a11y checks still run.
- `release` step 2 reuses a green full run, lint and type-check recorded on the release commit instead of running them again; the build always runs. The release audit is still the full sweep without cache.
- Ledger context paths are normalised (`skills/implement/../core/...` and `skills/qa/../core/...` are the same file), so two skills naming a checklist differently share fingerprints.

### Migration
- Projects without `autonomy.verify` use the default `per_batch`: the full suite runs less often than before (at most every 4 tasks and always before the gate). `DS set autonomy.verify per_task` restores the 3.17 behaviour.

## 3.17.0 — 2026-11-25

Eduardo asked when the autopilot stops and whether autonomy could have steps between "ask everything" and "never wait". The level and the pause policy were one setting: `unattended` was a level that also filled the pause points. They are now two independent settings, with two new steps in between.

### Added
- Presence steps (`autonomy.presence`, conventions §10): how much of a run you follow, separate from the level (which still decides the technical choices made alone). `supervised` asks at every pause point (as `high` did); `assisted` decides the operational points alone (dirty tree, fix rounds used up, CI timeout, blocked environment, model escalation) and asks the product and external ones; `milestone` never interrupts inside a milestone: it parks the product and external decisions and autopilot asks them all together at the end of each milestone, then goes on with the answers; `unattended` never waits (as before). The interview recommends `assisted`; `/dev-kit:settings` changes it (`DS set autonomy.presence <step>`).
- Exceptions over the step (`autonomy.presence.overrides`): a point set by hand, or the model escalation mode, wins over the step and survives a change of step; `DS set autonomy.pause_policy.<point> default` drops one, `DS set autonomy.presence.overrides {}` clears them all. A `preauthorize` with its limit (spend cap, data environments, deploy targets) fits any step.
- `status` shows the presence step and its exceptions (`Presence: …`), and only the points that are not `ask`.

### Changed
- `autonomy.level unattended` is kept as an alias: level `high` plus the step `unattended`. A level no longer changes the pause points; going back from `unattended` is `DS set autonomy.presence supervised`.
- `pause_policy` and `model_policy.mode` are written from the step and the exceptions, so every reader (an older kit included) sees the same action per point. At `milestone` the parked points are recorded as `park`: an older kit parks them too, never waits.
- `qa` leaves debt above the cap in Needs you at every step but `supervised`; `review` leaves a checkpoint pending at `unattended`.

### Migration
- A state written before 3.17 is converted on load and keeps the action of every pause point and the model mode: a level without pause policy becomes `supervised`; `unattended` becomes level `high` + step `unattended`; every point set by hand, and a model mode other than the step's, becomes an exception. Existing projects keep `dirty_tree` at `ask` at every step. A copy of the state goes to `.dev/backup/state-pre-presence-<stamp>.json`, the first save records an ADR ("Autonomy presence steps"), and `status`, `status --short` and the board's Needs you show a one-line notice for a week or until a step is chosen. Nobody is moved to `assisted` automatically.

## 3.16.1 — 2026-11-25

Eduardo saw the QA tab still selected in Construction after M6 passed its gate and M7 started building.

### Fixed
- Construction: the task board / QA tab follows the stage of the milestone shown. It already opened QA by itself when QA & fixes started, but never came back, so the next milestone's build was shown on the QA tab. Now QA & fixes opens the QA tab and Plan or Build opens the task board, each time the milestone or its stage changes; a tab picked by hand is kept until the next change.

## 3.16.0 — 2026-11-25

Eduardo asked to replace the gate keeper animation and to find the parts of the board still without one; he picked the traffic light from four prototypes and took the recommended additions.

### Changed
- The QA gate in the milestone flow is a traffic light instead of the gate keeper: one lamp per rule (hard floor, exit check, cut-offs). Waiting, the middle lamp is amber; while QA runs the lamps turn green one by one; a passed gate shows three greens and a "go" arrow; a failed gate turns the lamp of the rule that failed red (the hard floor when a deterministic check failed, the exit check when a gate check names it, otherwise the cut-offs).
- Live, on the board and on the spog page, is a small antenna instead of a dot: it sends waves while connected and bends, grey, when the connection drops.

### Added
- Needs you: the drawer's icon is a bell that swings every few seconds while something waits and rings harder once when a new item arrives.
- QA panel: each open blocking finding is a bug crawling across its block (up to three); fixed findings lie on their back in the Fixes block next to a mascot with a swatter. Menu > Animations: still keeps them still, off hides them.

## 3.15.0 — 2026-11-25

Eduardo often has several Claude Code sessions open on different projects and wanted to follow them all in one place, a single pane of glass, opened from any session.

### Added
- `/dev-kit:spog`: one local page (127.0.0.1) with a card per dev-kit project on this machine. Each card says whether the project waits for you, runs or is idle, and since when; what needs you there (the board's Needs you items: production health, release approvals, QA rounds used up, confirmations, hotfixes, blocked tasks, questions, the issue queue, debt, lessons, denied permissions), the phase and current milestone, what runs, the next command and a link to its board when one is running. The projects that need you come first; the tab's title counts the items and the icon turns red; a card rings once when something new arrives. Filters: all, need you, running, idle. Read-only like the board, in English or Portuguese, light or dark; it can be run from any session, inside a project or not, and stops by itself after 4 hours with no open tab.
- The list of projects, `~/.dev-kit/projects.json`: a project joins it when `/dev-kit:board` starts its board or `/dev-kit:spog` runs in it. A project whose folder was moved or deleted, or that lost `.dev/state.json`, stays on the page greyed, with `/dev-kit:spog forget <path>`; `forget --missing` drops them all. `/dev-kit:spog list` prints the same overview in the terminal.
- Sessions waiting on you: the optional hooks now record what each Claude Code session of a project is doing (`.dev/run/sessions/<session>.json`: working, waiting on a permission or a question, idle; ids, the state and a tool name only), from UserPromptSubmit, PostToolUse, Notification (`permission_prompt`, `elicitation_dialog`), PermissionRequest, PreToolUse of AskUserQuestion, Stop and SessionEnd. The spog page shows a session waiting on a permission or a question first. Without the hooks the rest of the page still works. A headless round child records none.

### Changed
- `dev_board.py start` registers the project in the machine-wide list (it never fails the start because of it). The tests that start a board use a throwaway list (`DEV_KIT_HOME`).

## 3.14.0 — 2026-11-25

Field report: a project with 20 milestones in one release made the Roadmap unreadable (Eduardo's screenshot). A stress run of the board with far bigger projects (one release of 20 milestones; 20 releases, 60 milestones and about 1,200 tasks; very long names, unbroken words, emoji and CJK) found 23 places where the board degrades as items grow. This release fixes them together, with one shared idea: a timeline, newest first, with the past folded.

### Added
- One timeline for releases and milestones, newest first, in the milestone picker, the release picker and the Roadmap: the releases not started fold into one "Next" chip, the released ones past the latest two fold into one range, a released release folds to one chip with its version, and a release's closed milestones past the latest four fold into one chip. Each fold opens in place and closes with "‹"; the milestone picked or in progress is never hidden in a fold. The roadmap's road runs the same way, with the car facing the newer milestones.
- Grouped lists: Needs you folds by kind, in the order that costs most to leave waiting (production health, release approvals, QA rounds used up, confirmations, hotfixes, blocked tasks, questions, the issue queue, debt, lessons, denied permissions, warnings), the first two open, six rows each before "Show N more"; blocked tasks are grouped by what they wait on, in Needs you and in the Blocked column (and its "See all"); denied permissions are grouped by agent and tool and say how many more are recorded.
- Activity puts a heading per day and turns a burst of the same event (40 issues filed at once) into its newest line and "N more like this".
- The gates in Metrics fold by release when there are many, released ones closed, each group naming how many gates took fix rounds or still fail.
- Production lists the deploys, newest first, with the failed ones in red.
- `docs/demo/stress/`: `build_stress.py` builds the stress projects (`onerel`, `huge`, `text`) through `dev_state.py`, and `stress.js` screenshots every screen at four sizes and reports sideways scroll, spills, page errors, the size of the state and the main-thread time of live updates (`docs/maintainers.md`).

### Changed
- Live updates are lighter: `/api/state` is compact JSON, gzipped when the browser accepts it, without the duplicated backlog task list or empty task fields and the page skips the redraw when nothing changed. Fitting the tiles and columns reads every box before it hides anything (two layouts per redraw instead of two per box and one per card), and a column draws at most 24 cards (the rest only count in "+N more"). On the biggest stress project an update went from 678 KB to 35 KB and from 106–180 ms to 55–75 ms of main-thread time.
- The agent line of a milestone shows the three oldest chips and "+N more" (named by role), which opens all of them; the same for what runs outside the milestone. The task board keeps at least 260 px, so many agents no longer push it off a 1024×640 window.
- Within a class of service the issue queue lists the most severe first. The velocity and hours charts show the last 12 milestones, with "Show all"; their labels thin out instead of overlapping.
- Card titles in a column keep to three lines and a blocked reason to two (the details and "See all" show all of it); long questions and options keep to two lines and open on click; the milestone facts wrap instead of being cut.
- Codes the server sends are shown in the reader's language: issue type, class, severity and status, task types, review verdicts ("pass") and the gate's problems (hard floor, exit check, CI).

### Fixed
- On a phone the release strip no longer scrolls the page sideways.
- The Activity drawer's lines have their own layout again (time, then text).

## 3.13.0 — 2026-11-25

Field report: `/dev-kit:autopilot --parallel 6` started a batch of one `balanced+` task (T-098) and implemented it in the main session, outside any subagent, because `implement` step 2 said `balanced` and `balanced+` tasks are done inline. The task ran on the session's model instead of its route, did not show in `/tasks` and had no worktree or fence. The brief's `Tier:` and `Route:` lines also disagreed (sonnet / high and sonnet / medium), and the session had to pick one.

### Changed
- Every task, whatever its tier, is implemented by one `implementer` subagent in its own worktree, in the background, on its route's model and effort: also a batch of one task and `balanced+` or `quality` tasks. The orchestrating session only coordinates, integrates, runs the full suite, reviews and commits (`implement` steps 2 and 3, `autopilot`, `conventions.md` §9).
- `DS brief` ends with an `Implementer:` line: the one model and effort to spawn with (the route), naming the reason when the router moved it away from the tier's arm.
- `start --resume` no longer applies an earlier attempt to the main checkout: it records the start and leaves the work in its worktree, which `slot open --worktree` reuses and `slot apply` brings in after the fence check.
- An implementer of a task that changes manifests installs into its own worktree instead of running in the main checkout.

## 3.12.2 — 2026-11-24

Field report: in a milestone's QA block, the fix chips of the To do column ran over the Done column, and the Done chips ran out of the card (Eduardo's screenshot).

### Fixed
- The fix chips of a milestone's QA block fit their column: the task title takes the room left and ends in an ellipsis, at any width and in both themes. Hovering a chip shows the whole title.

## 3.12.1 — 2026-11-24

Field report: on a running step of a flow, the pulsing ring was drawn over the "now" tag (Eduardo's screenshot).

### Fixed
- The "now" and "you" tags and the Needs-you badge on a flow step now sit above the step's pulsing ring, so the pulse no longer crosses them.

## 3.12.0 — 2026-11-24

The board is read-only. Managing the project from the board and from the console at the same time kept the two out of step, so Eduardo decided the board only shows the project: every decision and every run happens in Claude Code.

### Changed
- **The board only shows.** No button changes the project or starts Claude Code, and nothing is copied: Needs you lists each item (questions with their options, Confirm PRD and Confirm plan, release approvals, blocked tasks, hotfixes, deferred debt, lessons, production health, the issue queue) with the command that settles it in Claude Code. Its only action is **Stop server** in the ⋯ menu; every POST but `/api/shutdown` answers 404. Animations, the architecture diagram, Live, the status pane, the theme and the language stay.
- **The Autopilot is shown, not driven.** The top bar shows "Autopilot running" (and since when) while `/dev-kit:autopilot` runs in a session; the switch, its card, Implementers at once and Force stop are gone. Parallel work is `/dev-kit:autopilot --parallel N` (1 to 6, default 3; `--parallel auto` = 3).
- **Autopilot rounds** run in the session by default (`--rounds session`); `--rounds child` sends each round to a headless child session as before. The `--board` mode is gone.
- **Production health** is no longer checked by the board's server: the autopilot runs `dev_state.py prod-check --due` at the start of each milestone and `/dev-kit:status` when its interval passed.
- `plan-apply` takes the moves only with `--ops` / `--ops-file` (asked for in Claude Code, e.g. `/dev-kit:plan replan`).

### Removed
- The board's request queue and executor: `dev_worker.py`, `/dev-kit:worker` (26 skills now), the board listener monitor (`monitors/`), the headless worker and the Autopilot hand-off, permission prompts answered on the board (the `UserPromptSubmit` hook, and the waits of the `PermissionRequest` hook: it now only allows the kit's safe set in a round child and records the other permissions, which Needs you still lists read-only), `verdict: parked` of `round run`, `dev_board.py --actions`, every `--request P-nnn` flag of `dev_state.py`, and `autonomy.board_executor` (dropped from `state.json` on the next command).
- The Replan screen (dragging tasks, issues and milestones), New issue, the Requests drawer and Run buttons. The documentation screenshots show the read-only board.

## 3.11.0 — 2026-11-24

Field report from M4: the performance-auditor ran a benchmark of its own that never returned, and in the next round `gzip -c` (to measure bundle sizes) asked a permission nobody saw. After 10 minutes the whole round stopped and the 8 auditors that had delivered were run again. Auditors no longer hold a QA round.

### Added
- **The kit's safe set of commands** (`dev_perms.py`): read-only git (`git show`, `git blame`, `git grep`…), file inspection (`ls`, `wc`, `du`, `stat`, `head`, `tail`, `grep`, `rg`, `jq`, `diff`), sizes (`gzip -c <file> | wc -c`, `brotli -c`), the dependency scanners and an auditor's own scripts in `.dev/tmp/` run under `timeout`. The PermissionRequest hook allows them at once in any unattended run (a round child, the board's worker or Autopilot), and headless runs get them as `--allowedTools`. A command line counts only when every part is in the set and nothing writes a file (no `>`, no `$(…)`).
- **`dev_perms.py show | apply`**: lists the set, what `.claude/settings*.json` lack and the permissions denied while nobody answered; `apply` merges allow rules into `.claude/settings.local.json` (never a deny rule or a mode). `/dev-kit:start` offers it once and `/dev-kit:settings` explains it, so nobody edits the file by hand.
- **Denied permissions are kept**: every permission denied because nobody answered in time is recorded (`.dev/run/permission-misses.json`) with the rule that would allow it. `dev_perms.py show` lists them, `apply --miss <key>` writes the rule, and the board shows them, read-only, under "Denied because nobody answered" in Needs you. Before, they vanished when the 10 minutes ran out.
- **Auditor heartbeat and time budget**: every tool call of an auditor is a heartbeat (`.dev/run/agent-beats.json`); its prompt has `Time budget:` (`autonomy.quality.watchdog.auditor_budget_min`, default 30) and once it is spent the fence lets it only write its result. A scratch script run without `timeout` is denied with the command to use.
- **`dev_state.py qa-watch <M>`**: where each auditor of the round is (`delivered`, `working`, `stalled` after `watchdog.stall_min`, default 20, with no tool call); QA waits with it instead of waiting blind, and `--settle` writes a stalled auditor's result as `incomplete`: its dimension is not judged, the gate cannot pass, no fix task comes from it.
- **`round run` stops a silent round** (no tool call for `stall_min`) with `verdict: stalled`, settles the auditors that did not deliver and lists `auditors.delivered` / `undelivered`; autopilot runs that QA round once more right away.

### Changed
- An auditor's permission outside the safe set waits at most 2 minutes on the board, is then denied for that call only (the auditor measures another way or names the check in `stats.not_run`) and never parks the round. The orchestrator's and implementers' permissions still park it as before.
- `dev_score.py select` takes `--raw-dir` and `--head`: an auditor that already delivered a valid result on the same commit is kept (`keep`) instead of spawned again, in round 1 too (`--previous` is now optional). `score` and `consolidate` report incomplete auditors.
- The fence hook also sees Read, Grep, Glob, WebFetch and WebSearch (heartbeat and budget).

## 3.10.0 — 2026-11-24

The animations reach the other blocks of the board, from a second round of prototypes Eduardo picked from (he left out a "done" stamp on finished conception steps).

### Added
- **Conception steps:** a step being written shows its agent writing on a clipboard, the lines appearing; a step waiting for its review shows the reviewer reading it with glasses.
- **Roadmap road:** above the Roadmap list, a road with a sign per milestone (green once closed) and a car parked at the current milestone next to a work cone; the car drives in when the current milestone changes.
- **Backlog mail carrier:** the issue queue has a mail carrier who throws an envelope when a new issue arrives, and the new row shakes as it lands.
- **High jump on every score bar** with a cut-off (plan review, release checks, QA scores): a mascot runs to the cut-off mark and clears it when the score passes, or trips before it when it does not.
- **Release trophies:** the Stable Releases block shows a trophy per released version on a shelf, and the next release as a dashed one.
- **Production heartbeat:** the health check shows a beating heart while production is healthy and a trace with a spike per check, red where a check failed; the heart stops while production fails.
- **Flag poles** on the release flags (up and waving when on, lowered and grey when off), a **siren** on the Expedite lane while a hotfix is open and a **bus** on the Standard lane while something waits for the next milestone.
- **Good empty states:** an empty column shows a mascot sweeping, and "Nothing blocked" or an empty list that is good news shows one resting in a hammock.
- All of them follow Menu > Animations (Full, Still, Off) and the system's reduce-motion setting.

## 3.9.0 — 2026-11-24

Eduardo picked, from live prototypes, the waiting animations that make the board show its work with some personality, with a menu setting to tone them down.

### Added
- **Mascots on the task cards.** An in-progress card with an agent on it shows the agent as a small figure in its color, walking along the card and pushing its commit. A blocked card (it waits for you) shows the implementer napping beside it, waking up now and then to wave.
- **Characters in the milestone flow.** While QA runs, its node shows an auditor with a magnifier and a raised eyebrow. The Gate node has a keeper with a clipboard who writes while QA checks, smiles and raises the barrier when the gate passes, and keeps it down when it fails.
- **Autopilot coffee and the milestone plant.** Beside the milestone progress, a coffee cup drains as the milestone advances while the Autopilot is on (steaming while it runs); with the Autopilot off, a plant grows a leaf for each part of the progress and flowers when the milestone closes.
- **The release train.** Under the Releases flow, a locomotive pulls the release's milestones as wagons (green once closed), moves while its work runs, stops at a red signal while the release waits for your approval and reaches the end of the line once released.
- **Menu > Animations: Full, Still or Off**, kept per browser. Still shows the drawings without motion; Off hides them. The system's reduce-motion setting stops every animation, as before. Looping animations keep their phase when the board redraws.

## 3.8.1 — 2026-11-24

Field report: after `/dev-kit:board restart` the session was armed as the board's listener but its monitor never started, and P-009, P-010 and P-011 waited with no worker. Eduardo's rule: a request from the board never waits in the queue because no worker takes it; the board's worker is there whenever the board is.

### Fixed
- **The board's worker always comes.** Only a session that is working on a request now makes the board's worker wait. A session that listens, or that has just gone idle, gets 30 seconds to take a new request (its monitor announces it); after that the board starts its own headless worker, whose claim is no longer refused by an idle session. Before, a session armed without a running monitor, or one that had run a request and was then interrupted, could hold the queue for as long as it stayed open.
- **A session that stopped in the middle of a request no longer holds it.** The hooks now record when the session that runs a request (or the board's Autopilot run in a session) ends a turn and when it works again (a prompt, a tool call, a subagent starting or stopping), in `.dev/run/sessions/<pid>.json`. When its last turn ended 5 minutes ago or more with no subagent still running, the session is parked: the request it left running becomes stale and the board's worker takes the next one; an Autopilot run it left open ends as failed and starts again.
- Failed headless worker runs retry after 15 s, 30 s, then every minute (before: 30 s, 2 min, then 10 min).
- `DW arm` without a monitor says the board's own worker runs the requests, and `dev_worker.py status` says who takes the waiting requests (or why nobody does).

### Tests
- `test_queue_taken.py`: a listening session that does not take a request in time, a session working on a request keeps the next one, a session parked mid-request, and the hooks' record of a tracked session's turns.

## 3.8.0 — 2026-11-24

### Added
- **Architecture diagram on the board.** Next to Map, an Architecture button shows the high-level diagram of the system being built (`docs/diagrams/architecture.svg`), fitted to the screen (click to zoom, or open it full size), with when it was drawn and whether the architecture changed since. Update diagram queues `/dev-kit:diagram update`; when there is no diagram yet, opening the screen queues `/dev-kit:diagram` once and says it is being drawn.
- **New `/dev-kit:diagram` skill and `dev_diagram.py`.** The skill writes a model of the system (layers of users, clients, services, jobs, data stores, queues and external services, and what flows between them) from `.dev/architecture.md` and the code as built; the script checks it and draws it in draw.io's style (its palette, swimlanes, cylinders, dashed external boxes, right-angle connectors, legend) as an SVG and as an uncompressed `.drawio` file with the same picture. **draw.io is not needed** for anything: the `.drawio` file is only for whoever wants to edit the picture there. `dev_diagram.py check` says whether the diagram is current (exit 0), missing (3) or out of date (4: the model or `.dev/architecture.md` changed since it was drawn); `--info` always exits 0, for the line the skill injects.
- The board's request queue accepts `/dev-kit:diagram` and `/dev-kit:diagram update`; `/api/state` carries `diagram` and `/api/diagram` serves the SVG (only that file, as an image).

### Changed
- **The diagram is part of the project's documentation and mandatory in docs.** `/dev-kit:docs` always runs `/dev-kit:diagram update` (step 2a) and links the SVG from the README and `architecture.md`; docs are not finished while `dev_diagram.py check` fails. The docs reviewer and its checklist report a missing or out-of-date diagram as `high` and a component the code has but the diagram lacks (or the reverse) as `medium`.

### Tests
- `test_dev_diagram.py`: model validation, layout inside the picture with right angles only (neighbours, same lane, skipped layers), well-formed SVG and draw.io output with escaped text, same model same picture, check missing/current/out of date, the queue's commands, the board's endpoint and state, the button next to Map, docs and reviewer requiring the diagram.

## 3.7.0 — 2026-11-24

The Autopilot's implementers and auditors were never visible in the user's Claude Code session: the board ran the Autopilot as a headless `claude -p`, which sent every round to yet another headless child, so their subagents lived in processes nobody sees. Eduardo chose to run the Autopilot in the session that listens to the board (option A).

### Changed
- **The board's Autopilot runs in the session that listens to it.** When a session listens (it ran `/dev-kit:board`), the switch hands each run to it instead of starting `claude -p`: the board's monitor announces `the Autopilot run is handed to this session`, the session invokes `/dev-kit:autopilot --milestones 1 --board --rounds session`, and its implementers and auditors are that session's own subagents, in its task list. With no session listening it runs headless as before; a handoff not taken in 10 minutes, or lost with the listener, also goes headless. `autonomy.board_executor.autopilot_in_session` (default true) turns it off. Force stop never ends the user's session; switching off makes the run finish its step, as before. The board's Live and Autopilot cards say where the run is.
- **Rounds run in the session by default where someone sees it.** `/dev-kit:autopilot --rounds session|child`: `session` invokes `implement` and `qa` in the session itself (the default at the console), `child` sends each round to a fresh headless session with a clean context (the default in a headless run). In the session the context grows with every round: the board hands one milestone per run, and the run suggests `/clear` before the next.
- **`/dev-kit:autopilot` may be invoked by the model, only for a board handoff.** It no longer sets `disable-model-invocation` (the monitor's notification is not typed by the user); the skill starts only when the user typed it or the board handed a run to this session, and with `--board` it first takes the run (`dev_worker.py autopilot take --pid $PPID`, refused when nothing was handed there), so a session never becomes a second driver.
- **Terminal status pane: what runs now.** The pane shows the Autopilot (state, here or headless, round, tasks, last action), an "Agents at work" section with the task or milestone of each agent, the agent beside each running task, permission prompts waiting on the board first in Needs you, and board requests waiting. The one-line widget adds the Autopilot mark (`AP here` / `AP bg`) and the number of agents. New key `a` hides or shows the agents. Its data comes from the new read-only `dev_board.py pane --json` (ids and actions only), read when a run file changes or every 30 s.

### Added
- `dev_worker.py autopilot take --pid N` and `autopilot where [--rounds session|child]`.

### Tests
- `test_autopilot_in_session.py`: the handoff, its take (and the refusal for another session), the exit, the fallback to headless, the setting off, Force stop sparing the session, claims while it runs, the monitor's line, the rounds mode, the skill's guard and `dev_board.py pane`. `hooks/status-pane.test.tsx`: the live view, the Autopilot line, the agents, permissions and requests in Needs you, the `a` key.

## 3.6.3 — 2026-11-24

Field reports: after `/dev-kit:board restart` the session said requests would run in a worker the board starts by itself, but a request (P-007) then waited and the Stop hook kept saying "run /dev-kit:worker"; later two requests (P-009, P-010) waited during an Autopilot run with the same advice.

### Fixed
- **An idle session no longer keeps the board's worker away.** A session that had run `/dev-kit:worker` left its heartbeat as `idle` with its own pid, so while it stayed open it counted as the project's executor: the board never started its headless worker, and a headless worker would have been refused as "another session". Now an executor holds the queue only while it works on a request, for a minute after one (its loop claims the next), or while it listens (`dev_worker.py`: `executor()["holds"]`, used by the board's executor and by `claim`).
- **Requests wait for an open Autopilot run, and say so.** The board runs one Claude Code at a time, so a request queued during an Autopilot run starts when that run ends; the prompt hook used to say "run /dev-kit:worker", which would have had two sessions change the project at once. The hook now says the requests run when the Autopilot run ends (switching it off runs them after its current step), and `claim` refuses while a board Autopilot run is open (exit 4).
- **The hooks only ask for `/dev-kit:worker` when nobody else will run the request.** When the board's own worker (or a session that holds the queue) takes it, the SessionStart, prompt and Stop hooks stay quiet; otherwise the line says why: the board is not running, requests are off, its worker is off, no `claude` command, or its worker failed and retries at a given time (see `.dev/run/worker-auto.log`). New `dev_worker.who_takes()`.

### Added
- `/dev-kit:debug` checks the board's queue: `queue_stuck` (a request waits and nobody will take it, with the reason), `queue_not_taken` (the board is up but has not started its worker for over a minute: an old server or a failing executor loop), `queue_waits_for_autopilot` and `request_stale`. The dump gains a `Board queue` section (ids, actions, statuses, times and question codes only) and the end of the board worker's log.

### Tests
- `test_queue_taken.py`: the field case (an idle session open for minutes, the board starts its worker and the headless claim is not refused), an executor between two requests and one working still hold the queue, the hooks' silence and reasons, requests waiting for an Autopilot run (hook text, refused claim), the new debug checks and the queue in the dump without request text.

## 3.6.2 — 2026-11-24

### Changed
- **Debug dumps keep codes only.** Neither dump carries the project's names any more, the local one included: no titles of tasks, milestones, releases or issues, no question texts, commit subjects, block reasons, log details, answers of the claude runs or the round's last action; tasks, questions, milestones and issues appear by their codes (T-, Q-, M-, I-, ADR-). Both dumps check their own text for these names and for secrets before writing, and write nothing (exit 3) when one is still there. The local dump still keeps paths and branches; `--share` also replaces them.

### Tests
- `test_adopt_start.py`: a question's text and a task's title in neither dump, their codes in both.

## 3.6.1 — 2026-11-24

### Fixed
- **No secrets in a debug dump.** Every dump of `dev_debug.py` now drops the values of keys named like token, secret, password, api key, credential or cookie (the board's own token in `.dev/run/board.json` was copied before) and redacts what looks like a credential in any text: private keys, AWS, GitHub, Slack, Google, Databricks and `sk-` keys, JWTs, Bearer tokens, `password=…`, credentials in URLs and e-mail addresses. The answers of the headless runs are kept only in the local dump.

### Added
- `dev_debug.py dump --share` (and `/dev-kit:debug --share`): a dump meant for someone else, `.dev/run/debug/dump-share-<stamp>.md`. The project folder, the home folder and the user name are replaced; every project path becomes a stable pseudonym (`p:3fa2c1.js`, the same in every section); branches other than the kit's and main/master become `<branch-n>`; free text is dropped (task titles, commit subjects, block reasons, questions, log details, the runs' answers, the round's last action), keeping ids, statuses, times, counts, codes and kit tokens. Before writing, it checks its own text for secrets, the folders, the user name, task titles and project paths; on a leak it writes nothing and exits 3. `/dev-kit:debug` attaches only this dump to a report for someone else.

### Tests
- `test_adopt_start.py`: secrets redacted in the local dump, the shareable dump anonymised, and a leak refused.

## 3.6.0 — 2026-11-24

Field report: after a question answered "adopt the work in the worktree", an autopilot implement round applied the earlier attempt of a task (a worktree Claude Code's own isolation had made in `.claude/worktrees/`) to the main checkout and ran the pipeline, while the state still said `todo`. The board showed nothing in progress and the Autopilot card only "finishing the step".

### Fixed
- **Work on a task is always started.** `slot open --task`, `slot apply` and `reconcile --adopt` record the start of a `todo` task when nobody did (the first start is kept); a blocked task is refused until it is unblocked. `done` on a task that is not in progress now says to run `start` first instead of suggesting `--force`.
- **Worktrees made outside the kit are reused.** When `dev-kit/T-nnn` is already checked out in another worktree (such as `.claude/worktrees/T-nnn` from before 3.5.0), `slot open --worktree`, `reconcile --adopt` and `start --resume` work in it instead of failing on `git worktree add`; its branch must still hold `.dev/state.json` and the task's files.
- **A round's reconcile catches work done without a start.** With `--since` (what `round run` passes), a `todo` task with a commit of its own since the round began (`[T-nnn]` or `Refs: T-nnn`) is recorded as done with that commit, so the next run does not pick it again; a `todo` task whose files were left changed in the main checkout gets them moved to its worktree and is blocked, its attempt in the ledger. The summary's `reconciled` gains `tasks_done`.
- **No manual adoption in a round.** In a headless round the fence hook denies the orchestrator `git apply`/`am`/`cherry-pick`, `git checkout|restore|merge` of a `dev-kit/T-nnn` branch and `cp`/`rsync` out of a `worktrees/` folder, and points to the kit's commands; `git apply` is no longer in the round's allowed tools.

### Added
- `dev_state.py start T-nnn --resume`: takes over an earlier attempt (the kit's worktree, another worktree on `dev-kit/T-nnn`, or the branch alone) and keeps the first start. An inline task gets the work applied, staged, to the main checkout after the fence check, and `done` then removes the old worktree and branch; for a delegated task `slot open --worktree` reuses the worktree.
- **The board sees the round.** The Autopilot card shows the round running now (skill, milestone, for how long), its tasks (each opens its card) and its last action, recorded by the fence hook in `.dev/run/round-activity.json`; it warns when an implement round runs with no task started, the switch reads "finishing implement M4" instead of "finishing the step", and the Live list names the round.
- **`/dev-kit:debug`** (26 skills now) and `dev_debug.py`: `check` compares the state with git and the running processes (round marker left by a dead round, a round with no task started, slots of tasks not started, worktrees made outside the kit, tasks committed but not done, uncommitted files of a task not started, among others; exit 1 on an error); `dump` writes `.dev/run/debug/dump-<stamp>.md` with the versions, the checks, git, the open tasks, the run files, the ends of the log, autopilot and round logs, the ledger's task records and the last telemetry events, never source files or the environment, and the home folder as `~`. The skill explains what is happening, separates a project problem from a kit gap after reading the kit's code, gives the recovery commands without running them, and drafts a report for a dev-kit patch with the dump as its attachment.

### Docs
- `conventions.md` §17 (work is always started, `start --resume`, reconcile of unstarted work, the round's activity), `implement` (setup step 2 and round child), help, maintainers.

### Tests
- `test_adopt_start.py`: the field case (a foreign worktree resumed with the first start kept, then removed at `done`), a resume with files outside the task, `slot open` and `adopt` starting the task and refusing a blocked one, a round that commits a task and leaves another's file changed without starting either, the round fence and its activity, the board's round view, and the debug checks and dump.

## 3.5.0 — 2026-11-24

Field report: on a project that works on `new_version` (with an old `main`), an autopilot implement round got worktrees of `main`, its permission requests waited 10 minutes each and were denied, the tasks stayed in progress with their slots open, and an implementer then edited the main checkout.

### Fixed
- **Worktrees from the work branch, created by the kit.** `implement` no longer uses Claude Code's own worktree isolation (it picks its base itself). `dev_state.py slot open N --task T-nnn --worktree` creates `.dev/run/worktrees/T-nnn` on `dev-kit/T-nnn` from the work branch (or the task's pipeline branch), reuses the branch of an earlier attempt, refuses a base without `.dev/state.json` or without the task's files that exist on HEAD, and records the worktree, branch and base in the slot; `brief` prints the `Worktree:` line.
- **The work branch is no longer always `main`.** New `autonomy.git.base_branch` (default null = the branch checked out in the main checkout); `pipeline worktree` and `pipeline integrate` use it, and `pipeline status --json` shows it.
- **The fence keeps an agent in its worktree.** With a worktree, `dev_fence.py` denies an edit outside it (the main checkout included) and a Bash command run from outside it, except `cd` into it, a read-only look, a kit script or a command that names the worktree. The implementer checks `git rev-parse --show-toplevel` first and stops as blocked without a worktree of its own.
- **A round that stops leaves a true state.** New `dev_state.py reconcile [--milestone M] [--since ISO] [--reason TEXT] [--json]`: closes the slots left open, blocks the tasks left in progress with the reason (their attempt in the ledger, with the branch when the worktree has changes), removes clean worktrees and keeps the others. `round run` calls it after every round and adds `reconciled` to its summary; `implement` runs it before it starts, and a task's changes left in the main checkout go to its worktree with `reconcile --adopt T-nnn` instead of being continued there.
- **Headless permissions.** `round run` and the board's autopilot start the child with `--allowedTools` for the kit's scripts, `cd`, the orchestrator's git commands and the project's `architecture.md` §8 commands. The first permission nobody answers on the board stops the round (`verdict: parked`, with the permission in the summary); later requests of that round are denied at once instead of waiting 10 minutes each, and the denial no longer asks the agent to run `block` itself.

### Added
- `slot apply N` (fence check from the worktree's base, then `git apply --3way` of the worktree's changes into the main checkout or the task's pipeline worktree, staged) and `slot close N --remove` (deletes the worktree and its branch once applied). `slot check` defaults to the worktree and its base.

### Docs
- `conventions.md` §17 (worktrees, reconcile, headless permissions), `implement`, `autopilot`, `implementer`, `resource-isolation.md`, `settings` (`autonomy.git`) and troubleshooting.

### Tests
- `test_worktree_isolation.py`: the field report's case (old `main`, work on `new_version`), a refused base, `slot apply` and `--remove`, the worktree fence, a round that dies, an unanswered permission that stops the round, and `reconcile --adopt`.

## 3.4.0 — 2026-11-24

### Added
- **Execution time on finished work** (board): a done task card shows how long the task took ("took 40m", from `started_at` to `done_at`), in the task details too; a closed milestone says it next to "closed" in its header, on its Closed step, in the milestone picker's tooltip, on the Replan screen and in its release's Milestones block ("took 7.0 h", from its first task's start to the gate); a released release says it next to "released" ("released in 4.4 d", from the first task of its milestones to the release) and in the release picker's tooltip. The tooltips add the working time (parallel work counted once). Spans of two days or more read in days; durations of a day or more on the live timers read as `1d02h`.

### Docs
- `stages.md` and `concepts.md` describe the execution time; new screenshot `board-release-done.png` (R1 released), and the others taken again on 3.4.0. `capture.js` takes the new shot.

### Tests
- `test_v3_board.py`: the board shows the execution time on done cards, closed milestones and released releases, with its strings in both catalogs.

## 3.3.1 — 2026-11-24

### Docs
- **Stage by stage** (`docs/stages.md`), a new page that walks through every stage of the flow diagram (conception, planning, milestones, releases, stable and maintenance) with the same four parts each: what to run, what the board shows, what needs you (the interview, Confirm PRD, Confirm plan, questions and permissions in Needs you, decisions after failed gates, Approve or Reject a release) and how to get unstuck. It opens with the two ways to drive (the board's Autopilot switch or a session), what each word next to the switch means and what to do, Implementers at once, Needs you and Live, and ends with coming from 2.x (the in-place migration: backup, R0, review and Confirm plan, `--annotate-exit`). Linked from both READMEs, `GET_STARTED.md` and `getting-started.md`.
- **3.2 and 3.3 in the docs**: `GET_STARTED.md` and `getting-started.md` show how to let the board drive the build with the Autopilot switch and set the implementers at once; `concepts.md` describes the switch and the top bar instead of the removed "running" chip and "Go on by itself"; both READMEs list the Autopilot; troubleshooting has rows for "waiting for you", "stopped", "waiting for another session", a manual autopilot that defers to the board and an overloaded machine; the recipe "Drive the work from the board" no longer mentions "Go on by itself", and a new recipe "Let the board drive the build" and glossary entries (Autopilot switch, implementers at once, Needs you) come from `help.json`; the e2e and autonomy checklists check the switch instead of continuous mode.
- **Screenshots** taken again on 3.3.1 (the top bar now has the Autopilot switch), with four new ones: the Conception and Milestones lanes, the Autopilot card and the Needs you drawer. `docs/demo/autopilot_running.py` shows the demo board's Autopilot as running without starting Claude Code, and `capture.js` takes the new shots.

### Tests
- `test_v3_docs.py`: every stage of `stages.md` has its four parts, every state of the Autopilot switch in `board.js` is explained there, and the entry pages link it.

## 3.3.0 — 2026-11-24

### Added
- **Implementers at once** on the Autopilot card: − N + from 1 to 6 (default 3; 1 = one task at a time), with how many implementers run now. Kept on this machine in `.dev/run/autopilot.json` (`parallel`), next to the switch; `dev_worker.py autopilot parallel N` and `POST /api/autopilot {"parallel": N}` do the same. Only implementers: QA keeps its rule (light auditors together, heavy ones `nproc ÷ 3`).
- `dev_state.py next --batch auto`: the batch size is that number (the JSON says `batch_size`). `implement --parallel auto` runs it again before every batch, so a change on the card applies from the next batch while running implementers finish; `--parallel N` given by hand still wins for its run. The autopilot (board or by hand) and its implement rounds use `auto`, so the "N from the brief" that no question ever set is gone.
- `/dev-kit:autopilot --parallel N`.

### Changed
- **One autopilot per project**: `/dev-kit:autopilot` started by hand while the board's Autopilot is running no longer tries to start a second driver. With only `--parallel N` it applies N to the run in progress (from its next batch) and says so; otherwise it says the board's Autopilot drives the project and how to turn it off.

## 3.2.0 — 2026-11-24

The board drives the project: an **Autopilot** switch in the top bar runs `/dev-kit:autopilot` from the board. Until now nothing moved unless a session ran the autopilot or a request was queued, and the top bar suggested otherwise.

### Added
- **Autopilot switch** (top bar, where the "running" chip was): on, the board's server runs the kit's own `/dev-kit:autopilot --milestones 1 --board` headless (`claude -p`, output in `.dev/run/autopilot.log`), one milestone per run with a fresh context, and starts the next run when one closes a milestone, until a release waits for your approval or the project is stable. Next to it, what it is doing: running (for how long), finishing the step, waiting for you (with the Needs-you count), waiting for your approval, waiting for another session, retrying soon, stopped (and why). Its popover has Turn on/off, Start again, Open Needs you and Force stop.
- **`/dev-kit:autopilot --board`** (board mode): every question, here or in a skill it invokes, goes to Needs you as a question with answers to pick (AskUserQuestion does not exist in `claude -p`), the task that waits is blocked, and the run goes on with independent work; when only such work is left it ends with `dev_worker.py autopilot-exit --reason waiting_for_user`, and the board starts it again once you answer or decide something. At every safe point it checks `dev_worker.py autopilot status`: switched off, it finishes the step in progress (green work only) and ends. Permission prompts of the run go to Needs you like a request's (no answer in 10 minutes = denied, and the task is blocked with the reason).
- `dev_worker.py autopilot on|off|status` and `autopilot-exit --reason milestone_done|waiting_for_user|release_approval|stable|stopped|until_reached`; board API `POST /api/autopilot` (`{"on": bool}` or `{"force_stop": true}`).
- **Live** opens, on hover or click, the list of what runs now: the autopilot run and the headless worker the board started (with the request), the skills of the session log and the agents, with a count on the pill.

### Changed
- One `claude` changes the project at a time: board requests run first, between autopilot runs; a `/dev-kit:autopilot` you run yourself in a session is never doubled (the board waits for it). The switch is kept in `.dev/run/autopilot.json`, so a board restart resumes it (a run still going is adopted, not started twice), and the board does not stop for idleness while it is on.
- `autonomy.board_executor`: `permission_mode` defaults to `acceptEdits` (the worker too; projects still on the untouched 3.x default get it), and `autopilot_timeout_min` (default 360) bounds one autopilot run.
- A run that ends without progress (state and plan unchanged) stops the autopilot with that reason instead of looping; three failed runs in a row stop it too (30 s, 2 min, 10 min apart).

### Removed
- **"Go on by itself"** (continuous mode) on the Requests card and `dev_worker.py continue-next`: the Autopilot switch replaces it. A project that had it on starts with the Autopilot on.
- The "running" chip of the top bar (its list moved under Live).

### Fixed
- `/dev-kit:board` logs its `skill_end`: the board showed itself as a skill running for up to 4 hours (`/dev-kit:board › /dev-kit:board 2h13m`); the board's own runs are no longer listed as work.

## 3.1.1 — 2026-11-24

### Docs
- **README**: the top picture is now the flow diagram (`docs/dev-kit-flow.svg`) instead of the four lifecycle chevrons, and the text under it follows its lanes (conception, planning, milestones, releases, stable); the Live board bullet describes the 3.1 board (a tab per lane, Map, Needs you button, panels and Metrics modal). The old `.github/assets/dev-kit-lifecycle.svg` is removed.
- **concepts.md**: the board section describes the 3.1 board instead of the 2.x chevron tabs; `e2e-checklist.md` points to the "Replan the milestones" screen instead of the Plan tab.

## 3.1.0 — 2026-11-23

The board, redrawn after the flow diagram (`docs/dev-kit-flow.svg`): one screen per lane, in the diagram's order and colours, each fitting the window.

### Changed
- **Tabs are the lanes of the diagram**: 1 Conception, 2 Planning, 3 Milestones and 3 Releases (construction in two) and 4 Stable, joined by arrows, each with its state, a "now" label where the project is, a badge with what waits on you and a dot while something runs there. A **Map** button shows the five lanes at once, with an "anytime" bar (Needs you, requests, new issue, activity). The board always opens on the lane where the project is.
- **Each screen fits the window** (no page scroll from 1024×640 up): on top the lane's strip, its steps as a flow coloured by who does them (yours yellow, agents orange, delivery green, gates red) with where the project is and a line on what happens there; below, blocks of the same size. What does not fit in a block or a kanban column is cut at a whole row and opens with "See all" / "+N more" in a modal, so neighbouring blocks never leave gaps. Every step of a flow opens its details in a modal.
- **Needs you is a button** in the top bar: calm when nothing waits, red when something does (it rings once when a new item arrives; the tab title and favicon still change). It opens a drawer with every item and its buttons; the badges sit on the lane and on the step the item belongs to. Requests and Activity are drawers too.
- **Milestones**: the milestone picker groups milestones by release; one line holds the title, goal (the whole goal opens in a modal), progress and forecast; the task board fills the rest of the screen in four columns of equal height, or the QA rounds. Burndown, velocity and gates moved to a **Metrics** modal.
- **Planning**: roadmap by release, backlog and plan review side by side; dragging tasks, issues and milestones has a screen of its own ("Replan the milestones").
- **Releases**: the release picked with its six stages and the rejection loop, then its numbers, milestones, what holds it back, and its quality and documents.
- **Stable**: the flow ends in the three classes of service (expedite, standard, change) with their queues; project, production, health check, release flags, release checks and releases as six blocks.
- The sticky, compacting chevron strips of 2.x are gone (nothing scrolls under them any more).

### Tests
- `test_v3_board.py` opens the Needs you, Activity and Requests drawers where it reads them, and checks release ids on the Map.

## 3.0.0 — 2026-11-23

dev-kit 3.0: every release planned and approved by you, milestones that end on an executable exit check, quality gates with a deterministic floor, your confirmation of the PRD and the plan, a board that forecasts, speaks your language and runs its own worker, deploys separated from releases by flags, and a production health check. The alpha line (3.0.0-alpha.1 to alpha.8, below) holds the details; this entry closes it with the documentation.

### Breaking
- **Every release is planned and approved** (item 5, conventions §19). The plan groups milestones under `## R<n>`; `release-record` needs `--release R<n>` after `release-decide --approve` (only `--hotfix T-nnn` goes without); `--milestones` is gone. There is no "next release" cut between milestones any more.
- **The gate needs the exit check** (item 7, §4, §7). Once a plan uses `exit_check` (every plan written by 3.0, or an older one after `plan --annotate-exit`), `sync-plan` refuses a new milestone without one and `gate <M> passed` refuses anything but `exit: pass`, besides the hard floor and, when CI is detected, a green run.
- **New fixes milestone ids** (item 9, §3): a rejected release gets `M<k>.<i>` (`M5.1`) right after its last milestone, titled `R<n> · Fixes <i>` (was `M<last+1>`).
- **Board requests are `P-nnn`** (item 15): `R<n>` now always means a release. QA rounds read "Round 1", "Round 2".
- The release dossier is now the **release review** (`releases/R<n>/review.md`, `release-submit --review`, state key `review_doc`), and the board starts a headless worker itself when no session listens (`autonomy.board_executor`, on by default).

### Added
- Documentation for 3.0: a quickstart (`GET_STARTED.md`) and getting-started guide that walk through checkpoints, releases, release flags and the health check, with screenshots of the real board fed by a fictional project (`docs/demo/build_demo.py` builds it through the kit's own commands; `docs/demo/capture.js` captures it with Playwright); `concepts.md` covers the release review, checkpoints, hard floor and exit check, release flags and production health (§21), the board's worker, forecast and language.
- `docs/dev-kit-flow.svg`: the whole flow as a hand-written vector diagram (viewBox only, text as text, a dark variant), replacing the Graphviz `.dot` and `.png`.
- Recipe "Deploy each milestone before its release (release flags)"; glossary entries release review, release flag, production health check, exit check, hard floor, checkpoint and forecast; the recipe "Ship a version" is now "Ship a release".

### Fixed
- Board text found untranslated in the screenshots now goes through the catalogs ("running", the gate and building labels, health details, document panel lines), and the board's text lint also catches a lone word left in an element.
- Board layout: Needs you lists wrap side by side, release stages and cards no longer stretch, and a milestone's goal on the board leaves out its plan fields (`exit_check:`, `size_reason:`).

### Tests
- `test_v3_docs.py`: the flow diagram is a true vector covering the whole flow, every image the docs embed exists, and the demo project still builds with releases, flags and health.

### Migration
Automatic, on the first command after updating (tested on projects written by 2.6.1, `test_v3_migration.py`):
- The first read of a 2.x `state.json` copies it and `plan.md` to `.dev/backup/`; the state moves to version 2 on the next write, and a `dossier` key becomes `review_doc`.
- The next `sync-plan` (any skill that syncs the plan runs it) puts the milestones already released under `## R0 — Released before 3.0`, keeping every version and tag, groups the rest into `R1`, records ADR-001 (auto), and marks the plan review stale.
- Request files named `R-nnn` are read as `P-nnn`; fixes milestones that already exist keep their ids.
- `.dev/.gitignore` gets its managed block; your own rules stay.

What is left to you: review the release grouping with `/dev-kit:review plan` and confirm the plan on the board; add `exit_check` to the open milestones with `/dev-kit:plan --annotate-exit` when you want the gate to require it; and, with CI in the project, record a green run at the gate (`DS ci check <M>`) or turn `autonomy.ci.required` off.

## 3.0.0-alpha.8 — 2026-11-23

Cross-cutting changes of the 3.0 specification.

### Changed
- conventions.md gets §21 "Release flags and production health": the rules of `autonomy.release_flags` and `production.health` moved there from §12, which now points to it; every reference was updated.
- `/dev-kit:settings` exposes every `autonomy.*` key, the older ones included (`decide_alone`/`always_ask`, `on_park`/`notify_on_park`, `task_time_budget_min`, `commit_per_task`).
- The lint rejects a skill that measures time or agents by hand in prose (note a start time, log how long something took, count the agents it spawned), not only one that names `agent_spawn`/`duration_s`.

### Tests
- `test_v3_cross.py`: every autonomy key is in settings, the lint catches manual measuring on a copy of the kit, and §21 holds the flags and the health check.

## 3.0.0-alpha.7 — 2026-11-23

Fifth phase of 3.0 (operations, item 12): release flags separate the deploy from the release, and production health becomes feedback instead of silence.

### Added
- **Release flags** (`autonomy.release_flags` `{"enabled": false, "provider": null}`, conventions §21). `architecture` records the mechanism (env var, config file, flag service) and turns them on; `sync-plan` creates `release_R<n>` (off) for every release not released and warns about a `feature` task of R<n> without `flag: release_R<n>` (new task field, §4); `plan` writes the field and `code-reviewer` checks that the new behaviour runs only with the flag on.
- `production.when` `per_milestone_flagged` (needs release flags): each milestone goes to production after its gate with its release's flag off; `DS deploy` records the flag's state with the deploy and refuses a flag turned on before its release is approved.
- `DS flag list [--json]` and `DS flag set release_R<n> on|off|removed [--rollback] [--note]`. Approving a flagged release prints the switch to make; `release` turns the flag on in production, runs the smoke checks, then records `flag set … on` and the release. `deploy --rollback R<n>` turns it off without a redeploy (`--rollback` in its history).
- Once a flagged release is recorded, a `chore` task "Remove flag release_R<n>" goes into the first open milestone of the next release (`source: flag:release_R<n>`); with no next release yet, the next `sync-plan` adds it.
- **Production health check** (`autonomy.production.health` `{"command" | "url", "interval_min": 15}`): `DS prod-check [--json] [--due]` runs it (a command exits 0, a URL answers 2xx/3xx) and keeps the last 30 results in `.dev/run/prod-health.json`. A failure opens one `expedite` issue per check (later failures update it: count, last result) and a Needs-you item until the issue is closed. The board's server runs it while it is up, `deploy --health` runs it and offers a scheduled task, and the Stable phase shows the last check, a short history and the release flags.
- Telemetry events `flag` and `prod_check`.

### Tests
- `test_v3_ops.py`: the acceptance criteria of item 12 (M3 deployed with `release_R2` off, approval turns it on, rollback turns it off; two failed checks make a single expedite issue), plus the removal task, the health history and interval, and the board's Stable phase rendered.

## 3.0.0-alpha.6 — 2026-11-23

Fourth phase of 3.0 (board): a delivery forecast, a way out of every item of Needs you, a cleaner board, the board in the user's language, and the worker inside the board, so a click never waits for a manual step.

### Breaking
- **The dossier is now the release review.** `release` writes `.dev/releases/<R>/review.md` from `templates/release-review.md` (was `release-dossier.md`), `release-submit --review PATH` (`--dossier` is still accepted), the state keeps the path as `review_doc`, and the board, docs and glossary say "Release review" (and its translation in the pt-BR catalog). Projects with a `dossier.md` keep it: the recorded path stays valid, and the old `dossier` key of `release_state` is read as `review_doc` and written under the new name at the next save.
- **The board starts the worker itself** (conventions §10, §17). When a request waits and no Claude Code session listens, the board's server runs `claude -p "/dev-kit:worker" --plugin-dir <kit>` headless after a few seconds and lets it work through the queue; a session that listens keeps priority, a paused queue is left alone, and permissions still come to Needs you. New `autonomy.board_executor` `{"auto": true, "permission_mode": "default", "timeout_min": 180}` (`off` turns it off). A run that fails, or leaves its request pending, backs off 30 s, 2 min, then 10 min; the top bar says what it is doing, and a missing `claude` binary is shown instead of a silent queue. Output in `.dev/run/worker-auto.log`.

### Added
- Delivery forecast (item 13): `DS forecast [--json]`, from the measured milestones (at least 2): from the cycle time, human wait and cost per task of those milestones and the tasks left, a probable date (median) and a "by" date (85th percentile) for each open release and milestone, with the cost to finish when costs are measured; `status` prints it and the board shows it as a chip. Below 2 measured milestones it says so instead of guessing.
- Every item of Needs you has an action (item 16): a QA gate out of fix rounds offers Continue (1–5 more rounds), Accept with a note (an ADR, then a forced gate) or Replan (`DS qa-decide M continue|accept|replan`, board action `qa_decision`); a blocked task offers Unblock, Skip to the next milestone, Drop with a note, or Run (hotfix lane) (`DS task-decide T …`, board action `task_decision`); a question raised by a task is linked to it (`add-question --task T`). Telemetry event `qa_decision`.
- Board cleanup (item 15): a QA tab with the rounds of the milestone (each with why it ran, its auditors, model, time and findings, and what blocks the gate); the gate checks, hard floor and exit check of each milestone; progress weighted by task size; a feed of what happened in user terms (the full log one click away); clearer selection and stage colours; "About the server" in the menu.
- The board in the user's language (item 14): catalogs `shared/board/i18n/en.json` and `pt-BR.json`, every visible string through `tr()`; it follows the project's `language`, and the menu's Language entry overrides it per browser. `test_v3_board.py` fails on any visible text outside the catalog.

### Tests
- `test_v3_board.py`: the acceptance criteria of items 13–16, the release review rename and its compatibility, and the board's own executor (with a fake `claude` through `DEV_KIT_CLAUDE`); the board tests never start the real `claude`.

## 3.0.0-alpha.5 — 2026-11-23

### Fixed
- The 2.6.1 migration fixtures now carry their board requests in a fresh clone (`.dev/run/` is kept as `run-fixture/`, since git ignores `run/`), so `test_v3_migration.py` passes outside the machine that built them.

## 3.0.0-alpha.4 — 2026-11-23

Third phase of 3.0 (flow): one release model, every release planned and approved; QA rounds and milestone builds in a child session with a clean context; work that goes on while a person decides; and the migration of 2.x projects.

### Breaking
- **Every release is planned** (item 5, conventions §19). `sync-plan` groups a plan without `## R<n>`; `release-record` without `--release R<n>` (after `release-decide --approve`) is refused, except `--hotfix T-nnn`; `--milestones` is gone. `plan` always writes `## R<n>` (a single release is one `R1`), and maintenance mode is `## R<k> — Maintenance`.
- **Migration of 2.x projects** (state version 2). The first command that reads a 2.x `state.json` copies it and `plan.md` to `.dev/backup/`. The next `sync-plan` puts the released milestones under `## R0 — Released before 3.0` (every 2.x version and tag kept), the others under `## R1 — <project>` (maintenance milestones under `## R<k> — Maintenance`), records an ADR (`auto`) and makes `review plan` stale. **When that review passes, Confirm plan holds every milestone not started yet until you confirm it** (the milestone in progress goes on).
- `.dev/.gitignore` now has a managed block (conventions §2): besides `run/`, `preview/` and `tmp/` it ignores `backup/`, the raw session log `telemetry.jsonl`, `tips-seen.json`, `state.json.bak` and `costs/*` (except `prices.json`). Your own rules outside the block are kept; files git already tracks are listed once to `git rm --cached`.

### Added
- Rounds in a child session (item 1a, conventions §17): `DS round run <qa|implement> <M> [--permission-mode MODE] [--timeout MIN]` runs `claude -p "/dev-kit:<skill> <M> --round-child" --plugin-dir <kit>` with a clean context and prints a JSON summary (`verdict`, `score`, `fix_tasks`, `tasks_done`, `deferred`, `gate`, `cost`, `duration_s`, `report`, `next`); the child logs into the parent's telemetry session (`parent_session`) and its permission requests go through Needs you. `autopilot` uses it for every QA round and every milestone build; without `claude` on PATH (exit 3) it falls back to plan B (`--milestones 1`). `qa` and `implement` take `--round-child`.
- Pipeline (item 4, `autonomy.pipeline = {releases_ahead: 1, milestone_overlap: true}`): while a release waits for approval, the next release's first milestone runs on `dev-kit/R<n+1>`; while a milestone is in QA, the next milestone's independent tasks (no dependency on it, no file in common, not `shared`) run on `dev-kit/M<n+1>`. `next --json` carries `branch`/`ahead_of`, `start` records them; `DS pipeline status|worktree|integrate`. Nothing ahead reaches the main branch before what it waits for is released or gated; `integrate` rebases (a conflict is a question in Needs you), invalidates the ledger of the files the rebase changed, sends gated milestones back to QA on the delta and fast-forwards. A rejection blocks the work ahead until the release is submitted again; a QA fix that touches a file of a task run ahead sends it back to `todo` (`redo_after`).
- `human_wait_s` is measured: every answer to an item of Needs you (question, permission, checkpoint, release approval) logs a `human_wait` event; `qa/<M>/flow.json` and the new `.dev/releases/R<n>/flow.json` sum it. Not shown on the board.
- Telemetry events `round_run`, `pipeline`, `human_wait`, `migration`; common key `parent_session`.

### Fixed
- `sync-plan` warns "no exit_check" only for milestones still open, and says when the first `exit_check` turns the checks (and the hard floor) on for the whole project, listing the open milestones without one.
- Feedback shows "no data" for the cycle of a milestone closed before 3.0, never zeros, and those milestones no longer cap the `qa` grade.

### Migration
- Run `DS sync-plan` once after updating (any skill that syncs the plan does it), review the release grouping with `/dev-kit:review plan`, then confirm the plan. Tests: `test_v3_migration.py` runs this on three projects written by 2.6.1.

## 3.0.0-alpha.3 — 2026-11-23

Four items added to the 3.0 specification, delivered before phase 3: blocking findings are challenged before they cost a fix round, what agents verify is kept as facts, implementers are fenced to their task's files by a hook, and each role can learn method lessons the user approves.

### Breaking
- With plugin hooks on, a kit agent spawned with a `Slot:` whose slot is open (`DS slot open N --task T-xxx`) cannot Edit/Write outside the task's `files:` (their tests by name, `changelog.d/`, `docs/setup.d/` and the slot's `.dev/` outputs allowed), and no kit agent may run `git commit --no-verify`, `git push --force`, `git rebase` or `git reset --hard` (conventions §17).
- `implement --parallel` runs `DS slot check N --since <base>` before merging a worktree: a changed file outside the task fails the integration.

### Added
- Challenge of blocking findings (item 17, conventions §7): `DS challenger <M> <F-id> [--json]` picks a challenger that is never the author's agent and model (another role covering the dimension, or the same role on another model family); `DS challenge record <M> --from <json>` stores agree / dispute / refine with evidence in `.dev/qa/<M>/challenges.json`, fingerprinted by the cited files. `dev_score.py score|consolidate --challenges` applies it: a disputed finding is not scored, gets no fix task, is listed as **Contested** (new section of the QA report) with both evidences and counts toward the debt cap; refine rewrites the severity. A disputed critical security finding keeps blocking and opens a question ("keep blocking" recommended). Changing the judged files reopens the finding. Prompt `shared/prompts/challenge.md`; qa and release run it before making fix tasks; `DS telemetry report` shows the dispute rate per auditor.
- Verified facts (item 18, conventions §2): `DS fact add --text --evidence --origin [--files --acs --sha]`, `fact stale K-nnn --by --evidence`, `fact list [--files --acs --all --json]`, generating `.dev/facts.md` (ids `K-001`…). No evidence, a secret or personal data is refused; a contradicted fact stays, struck through. `brief` lists up to 10 live facts tagged with the task's files or ACs; qa gives auditors the facts of their files; implementer and auditor outputs gain `facts` (and `facts_contradicted`), recorded by the orchestrator; the release dossier lists the release's facts; the board shows them under Conception › Facts with search.
- File fence (item 19, conventions §17): new hook script `dev_fence.py` (PreToolUse of Edit, Write, MultiEdit, NotebookEdit and Bash); `DS slot open|close|show|check`; the agent hook binds each subagent to the `Slot:` of its prompt (`.dev/run/agent-slots.json`); every denial is a `fence_deny` event, shown in `DS xref` and the telemetry report.
- Lessons per role (item 20, conventions §13): `.dev/lessons/<agent>.md`, at most 8 each; `DS lesson add|rm|show|list|suggest|dismiss` (add and dismiss take `--request P-nnn`). `lesson suggest` proposes one with its evidence for an auditor disputed above 40% in two milestones, 3+ fence denials, 2+ reopened fixes or 3+ escalations; each is a Needs-you item (**Proposed lessons**: approve, possibly edited, or dismiss; board request `lesson_decision`). `brief` includes the implementer's lessons and every skill that spawns a kit agent adds `lesson show <agent>`; `feedback` proposes them and lists them in its report.
- Telemetry events `fence_deny`, `challenge`, `fact`, `lesson`.

### Migration
- Nothing to do: without `slot open` no agent is fenced (only the four git commands are denied for kit agents), projects without challenges score as before, and `facts.md` and `lessons/` appear on first use.

## 3.0.0-alpha.2 — 2026-11-23

Second phase of 3.0 (quality and process gates): an executable exit check, a deterministic floor with CI as the verdict, a cap on deferred debt, the user's confirmation of the PRD and the plan, scope changes that reach the milestone being built, and a size range for milestones.

### Breaking
- `review prd pass` and `review plan pass` open a checkpoint (**Confirm PRD**, **Confirm plan**); with the plan's pending, `next` and `start` refuse every milestone that has not started, and the lifecycle holds architecture until the PRD is confirmed (conventions §19). Confirm with `DS checkpoint confirm <prd|plan>`, the board's Needs you, or the review skill's question.
- In a plan that uses `exit_check` (a 3.0 plan), `sync-plan` refuses a new milestone without one, and `gate <M> passed` refuses unless `scores.json` → `exit` is `pass` (conventions §4, §7).
- `gate <M> passed` refuses a failing hard floor and, when CI is detected and `autonomy.ci.required` (default), anything but a green CI run, whatever the score. `--force` never passes a failing secrets check or a critical dependency.

### Added
- Exit check (item 7): milestone field `exit_check: e2e: <test>; cmd: <command>; acs: AC-n` (release fixes and maintenance milestones exempt). The qa baseline runs it, `spec-tracer` checks it and reports `exit_check`, `dev_score.py` adds the `exit` dimension (pass or fail, never partial) and fails the verdict on it. `plan --annotate-exit` proposes it for older plans; the plan review rates a missing one `high` and one that does not verify the goal `medium`; the release dossier lists each milestone's check and result.
- Hard floor (item 10, `autonomy.quality.hard_floor`, on): `DS hard-floor <M> --from <json>` records tests, lint, type-check, dependency scan, secret scan and axe; each failure becomes one `hard_floor:<check>` fix task (reused while open); `n/a` needs a reason; no tests or no lint is a high finding.
- CI as the verdict (item 10, `autonomy.ci = {provider: auto, required: true, timeout_min: 30}`): `DS ci check <M>` (GitHub through `gh`), `ci record <M> --sha --status`, `ci status`; new pause point `ci_timeout` (park in `unattended`).
- Deferred debt cap (item 10, `autonomy.quality.deferred_cap = {total: 20, medium: 10}`): checked at every gate close; above it Needs you shows **Deferred debt above the cap** with Promote to issues, Accept formally (ADR) and Use the next cool-down (`DS debt status|decide`, board request `debt_decision`). The board shows the total on the gates tab and in Stable.
- Checkpoints (item 11): `DS checkpoint status|confirm|adjust|summary <prd|plan>` with who, when, version and feedback in `checkpoints`; board Needs you **Confirm** / **Ask for changes** with a link that opens the document formatted (`#doc:prd.md`, `#doc:plan.md`) and the review's summary; board request `checkpoint`; continuous mode stops on a pending checkpoint; autopilot parks it in `unattended`.
- Scope change reaches the current milestone (item 8): `DS affected --acs AC-4,AC-7 [--json]` lists the pending tasks that cite them; `issue` offers to pause them (`block T-nnn --blocked-by I-nnn`, uncommitted work to `dev-kit/paused/T-nnn` first); paused tasks do not count for a frozen milestone's gate; a passed `review plan` lists them for the replan to `unblock` or `drop`; `backlog --json` → `paused`.
- Milestone size (item 1b, `autonomy.milestone_size = {min: 5, max: 12}`): `sync-plan` warns when planned tasks + buffer slots + cool-down fall outside it and the milestone has no `size_reason:`; the plan review rates it `medium`.
- Telemetry events `hard_floor`, `ci`, `debt`, `checkpoint`.

### Migration
- Plans without `exit_check` keep working: `sync-plan` warns and the gate does not ask for `exit: pass` until `plan --annotate-exit` adds it. Their gates also do not require a recorded hard floor (a failing one recorded still blocks).
- Projects whose PRD and plan were reviewed before this version have no checkpoint and are not held; the next passed review opens one.
- A project with `.github/workflows` or `.gitlab-ci.yml` now needs a green CI result at the gate: run `DS ci check <M>`, or `DS set autonomy.ci.required false` / `autonomy.ci.provider none`.

## 3.0.0-alpha.1 — 2026-11-23

First phase of 3.0 (foundation: data and cheap rules). The 3.0 line is delivered phase by phase; 3.0.0 closes it.

### Breaking
- Fixes milestone of a rejected release: `M<k>.<i>` (`M5.1`, `M5.2`), right after the release's last milestone `M<k>`, titled `R<n> · Fixes <i>` (was `M<last+1>`). Every parser, sort, regex and the board accept the new form; order is `M5 < M5.1 < M5.2 < M6`. Fixes milestones created before keep their id (conventions §3, §15).
- Board requests are `P-nnn` (were `R-nnn`): `R<n>` is reserved for releases. Request files from before keep their name and are shown and accepted as `P-nnn`. QA rounds on the board read "Round 1", "Round 2" (were `R1`, `R2`).
- Skills no longer log `agent_spawn` / `agent_end` or `duration_s`: the scripts and the plugin hooks do (below). The lint rejects a SKILL.md that asks for them.

### Added
- Reliable telemetry (conventions §13):
  - `shared/telemetry-schema.json` is the allowlist of every event; `DS event` validates against it and a refused key prints the accepted ones.
  - `skill_start` / `skill_end` durations are measured by `dev_state.py` (`.dev/run/skills.json`, a stack per session and skill+scope); any `duration_s` sent is ignored; an end without a start records `duration_s: null` and a `telemetry_gap` event.
  - `agent_spawn` / `agent_end` come from the hooks (new `PreToolUse` hook on the Agent tool, plus `SubagentStart` / `SubagentStop`): agent, agent id, model and effort (kit frontmatter or the call's model), skill, scope (the prompt's `Scope:` line), QA round, duration and tokens from the subagent's transcript. New `agent_result` event for an agent without parsable JSON.
  - `dev_cost.py` attributes each subagent's tokens to the skill it ran under (by agent id), and `telemetry report` takes tokens per stage from the same source as the cost report.
  - Flow per milestone, `.dev/qa/<M>/flow.json` and a `flow` event at the gate: cycle and working time, QA rounds, fix tasks, fixes per task, deferred findings left open, cost and tokens (orchestration and agents apart), cost per task, scope added after the freeze (`human_wait_s` comes with phase 3).
  - Feedback in two readings: for each milestone the period touched, the final state (the gate's score) and the cycle over its whole history, with a cycle grade that caps the `qa` stage grade (formula in §13). The gate's score never changes.
- Scope freeze at QA (§15): `DS freeze <M>` (run by `qa` before the first round; never undone by a replan or a failed gate). `pull-issues`, `cooldown`, `add-task` and `plan-apply` refuse new items in a frozen milestone, except QA fixes, `current`/`expedite` issues, the hotfix lane and confirmed items (`add-task --confirm-frozen`; on the board "Confirm adding to M<n> and send again", which states the cost). Confirmed items are marked `scope_after_freeze`, counted in `flow.json`, and their files' ledger units are dropped when they are done. The board marks a frozen milestone with a lock in the plan view.
- Issue state `parked` (§15): never pulled by the buffer, the cool-down or the queue milestone; leaves only by the user. `issue` offers it for "future / coming soon" items.
- Queue throughput (§15), `autonomy.queue = {limit: 15, limit_pct_remaining: 50, aging_milestones: 3, buffer_floor: 1}` (in `/dev-kit:settings`):
  - above the limit, `status`, `backlog --json` (`needs`) and the board's Needs you offer **Plan the queue milestone** (a draft `M<last+1> — Issues` with the oldest and most severe queued issues, up to 12, sent only by the user);
  - an issue unscheduled after `aging_milestones` closed milestones gets **Schedule in M<n>**, **Park**, **Won't fix** (new plan op `set_issue_status`);
  - `add-issue` refuses `standard` + `low` and `intangible` + `high`/`critical` unless `--force-class "<reason>"`;
  - the issue buffer never drops below `buffer_floor` (a 3-task milestone keeps 1 slot).
- Plan review, mode plan (`requirements-review.md`): a **Releases** section with four rules (complete journey → high; risk ends a release → medium; no phase milestones such as "Release check" → medium; 2–5 milestones → medium). `plan` step 2b says not to plan phase milestones.

### Fixed
- `backlog.hotfix_open` (and the status line and WIP check) no longer counts dropped hotfix tasks, so a discarded hotfix leaves Needs you.

### Migration
- Nothing to run: old `R-nnn` request files are read as `P-nnn`; old fixes milestones keep their ids; milestones already in QA are not frozen until their next `qa` run.

## 2.6.1 — 2026-11-23

### Added
- Dependencies need a reason (conventions §4): the optional plan field `dep_reasons: T-nnn=<text>; …` is parsed, stored and kept by every command that rewrites `plan.md`; `brief` prints it ("needed because") and the board shows it with the dependencies.
- `xref` reports `unjustified_dep` notes (no `consumes`, no common file, not `shared`, no reason) and the `critical_path` of each milestone; both are report-only, so `--strict` is unchanged.
- `next --batch` lists `maybe_false_deps` when the batch is short, and `implement --parallel` tells the model to review each one before waiting.
- A change that only touches `deps` or `dep_reasons` no longer makes review `plan` stale.

## 2.6.0 — 2026-11-23

### Changed
- State changes are now transactional (conventions §20). Every `dev_state.py` command that changes anything runs under an exclusive project lock (`.dev/run/state.lock`) on a freshly loaded state, so concurrent writers no longer overwrite each other and ids are never reused.
- A command writes `state.json` and the files that must agree with it (`plan.md`, `issues.md`, `open-questions.md`, question sidecars, the plan baseline) together: all or none, `state.json` last, with a journal (`run/txn.json`) that the next command rolls forward after a kill. A failed command writes nothing, and log and telemetry lines are written only after the commit. `fix-tasks` is all-or-nothing across its batch.
- Writes are durable and collision-free (unique temp name, fsync); the previous good state is kept as `state.json.bak` and named in the error when `state.json` is corrupt.
- Deterministic: one clock, which `DEV_KIT_NOW` pins (also for telemetry timestamps and the session id), so the same commands give byte-identical artifacts.
- `dev_ui.py` records its settings in a transaction.

## 2.5.0 — 2026-11-21

### Added
- Terminal status pane, a Claude Code function-hooks module (`hooks/status-pane.tsx`), for Claude Code builds that load them. In a dev-kit project it opens beside the chat (when the terminal has room) and stays up to date:
  - the project, phase and step; the current milestone with a progress bar, done/total, gate and QA score
  - the milestone's task cards grouped like the board's kanban: Running (with time since start), Blocked (with the reason), To do (the next task marked, with why) and Done (most recent first, short commit)
  - Needs you: releases waiting for approval, hotfixes, open questions, blocked tasks
  - issues scheduled in the milestone and open issues per class of service; the other milestones one line each; the next command
  - keys: `m` current milestone or all of them, `d` show or hide done tasks, `r` refresh; `/dev-kit-pane` opens or closes it
  - on the desktop app's widget, a one-line summary
- It reads the state through `dev_state.py status --json` after each turn and every 5 s while open, only when `.dev/state.json` or `open-questions.md` changed. Optional: a Claude Code without function hooks ignores it and the existing hooks run as before.

## 2.4.0 — 2026-11-21

### Added
- Board: a **Releases** tab, next to the four phases, once the plan has planned releases. It is a view, not a lifecycle phase: the project's phase never says "releases", and the tab keeps its own red count (releases waiting for your approval).
  - One card per release: status, tasks, milestones closed, QA gates passed, cost, working time and pace (tasks per working hour, parallel work counted once), and for the next release its usability and docs checks.
  - The page of the release picked (linkable as `#release:R2`): its stages, milestones with gate and score, fix tasks (from a rejection or from QA), issues scheduled in it, what holds it back (blocked tasks, QA rounds used up, hotfixes), QA scores against their cut-off, the full gate history (every submission, approval and rejection, with the fixes milestone it created), its documents, and Approve and Reject when it waits for you.
  - Releases waiting for approval in Needs you open the new tab.
- Board data: `release_history`, the full history of each release's gate (`cycle.releases` keeps the last five).

### Changed
- Board: the release stages are built by one function shared by Construction and the Releases tab.

## 2.3.0 — 2026-11-21

### Added
- Board: release planning in the Plan view (Planning tab). When `plan.md` has planned releases, a "Releases" switch next to "Tasks and issues" shows one lane per release with its milestones as cards.
  - Drag a milestone to another release (or use Move…), create the next release (`R<n>`), or remove an empty one. Nothing changes until you send the draft; it goes through the same worker as every plan draft.
  - New plan operations `move_milestone`, `new_release` and `drop_release` in `dev_state.py plan-apply` and in the draft validation. They are checked together and applied all or nothing.
  - Refused: milestones whose gate is not pending, with a task running, or in a release that is in review, approved or released; a release left with fewer than 2 or more than 5 milestones; a dependency that would end up in a later release; a first release in a plan that has none (group with `/dev-kit:plan`).

## 2.2.4 — 2026-11-21

### Changed
- Board: the "Next release" card is gone from Construction. It took the middle of the screen to list closed milestones and checks that rarely asked for anything. Each of its parts already has another place:
  - The count of closed milestones waiting is on the Construction tab (`N to release`).
  - The usability and docs checks are in Stable › Release checks.
  - `/dev-kit:release`, when it is the next step, shows in the milestone card and in the top bar.
  - A planned release's state and milestones are in the release strip and its stages.
  - A release waiting for approval shows in Needs you, with the dossier, Approve and Reject.
- Board: a running `/dev-kit:release` shows in Stable › Releases, and as a "running" tag on the release stage in progress in Construction.

## 2.2.3 — 2026-11-21

### Added
- Board: work that is not a task card shows where it happens, not only in the top bar. Each running skill has a place.
  - Interview, PRD, architecture, UX, UI and plan, and the review of each (`review design` lights UX and UI): the step card gets a "Running now" banner with the command, its time and its agents.
  - `qa`: the QA & fixes stage (as before). `deploy`: the milestone's Deploy stage and Stable › Production.
  - `release`, `usability` and `docs`: the release card in Construction and Stable › Release checks and Releases.
  - `issue`: Planning › Backlog.
  - Orchestrators (autopilot, worker, start…) show only in the top bar; the work they start shows in its place.
- Board: a "● running" tag on the lifecycle tab of each phase where something runs. The running stage of a milestone also gets the tag and an outline.
- Board: an agent with no task or QA gate is shown under the skill that called it. The agent type names the skills that can call it, and of those the run that started latest before the agent owns it; an unknown agent goes to the latest run.

## 2.2.2 — 2026-11-21

### Added
- Board: the top bar always shows what Claude Code is running now, for example `/dev-kit:autopilot › /dev-kit:qa M12` with its agent count and time. It reads the open skill runs and the active agents. A click lists each skill (nested under the one that started it) with its time, and each agent with the task or QA gate it works on. With nothing running it says "Idle" and shows the next step.

### Changed
- Board: the gate badge says what the gate waits for. "Gate pending" is now "◌ Waiting for QA" once every task is done, with how to run it in the tooltip, and "Gate after the build" while tasks are open.
- Board: Requests no longer says "open, not listening" while a skill runs in that session; it says which one, and that requests wait for it.
- Board: the QA & fixes stage says "autopilot runs QA round N next" while autopilot is running, instead of asking you to run it.
- Board: a milestone made only of issue tasks shows "5 issue tasks" instead of "Issue buffer 5/0". Its reserve is computed on planned tasks, which it has none of.

## 2.2.1 — 2026-11-21

### Fixed
- Board: the pinned strips no longer flicker while scrolling. Shrinking them made the page shorter above the content, and the browser lowered the scroll position by that much to keep the content still. With a fixed threshold that drop crossed it back, so the strips switched sizes over and over. Now the compact strip starts only past the height it will lose (measured per phase, plus a margin) and the full one returns only at the very top, so each switch lands on the same side.
- Board: the shrink is smooth.
  - The parts that go away (lifecycle caption, badges, stage notes, QA rounds, running chips, milestone facts, top-bar kicker and "updated") collapse with an animated height or width and fade, instead of disappearing at once.
  - The offsets of the stacked strips follow their height on every frame (ResizeObserver), so construction's strip slides under the lifecycle tabs instead of jumping at the end.
  - The pinned layers are opaque and filter-free: no backdrop blur on the top bar and no drop-shadow filter on the lifecycle tabs, which were repainted on every scrolled frame.

## 2.2.0 — 2026-11-21

The board opens the project's documents in place, lists milestones newest first, and shows how long each milestone took and what it cost.

### Added
- Board: every card that points to a markdown file of `.dev/` opens it, formatted, in a side panel with the same layout as the task details. It is linkable as `#doc:<path>[:<anchor>]`, has Back for documents opened from inside it, and updates while it is open.
  - Conception steps: their files (brief, PRD, architecture, UX flows, UI spec). Planning: `plan.md`.
  - Review rows: the document reviewed and the review report. Gates rows and the QA & fixes stage: `qa/<M>/report.md` and the risk report.
  - Decisions: `decisions.md` at the ADR. Issues and hotfixes: `issues.md` at the issue. Open questions: `open-questions.md` at the question.
  - Release card and Needs you: the dossier. Stable › Releases: the release notes. Release checks: the usability and docs reports.
  - Task details › Origin: the QA report, or the dossier of a rejected release. Activity: the full `log.md`.
  - The renderer builds the page element by element (no HTML from the file is ever inserted). It handles headings, lists and checkboxes, tables, code, quotes, rules, inline code, bold, italic and links. Web links open in a new tab, and links to other `.dev` documents open in the panel.
- `dev_board.py`:
  - `GET /api/doc?path=` serves one `.md` file of `.dev/`, behind the same access check as the rest of the API. It refuses paths outside `.dev` (including through symlinks), other file types and files over 1 MB.
  - `/api/state` gains `docs` (the `.md` files that exist, without `run/` and `costs/`) and `milestone_costs`.
- Board › Velocity: a second chart under the bars, with the same milestones and the same one-axis rule as the dataviz guidance.
  - Two lines: elapsed hours (first task start → gate, or so far) and working hours (time with a task in progress, parallel tasks counted once). The new series colour (`--series-2`, orange) was validated for colour-blind safety in light and dark.
  - Under each milestone: its cost, or its tokens when no cost was measured.
  - The tooltip and the table add both hours and the cost or tokens.
- `dev_cost.py`:
  - Each request is attributed to a milestone (the task in progress at that moment, or the milestone's QA window).
  - `report --by milestone`.
  - `ingest` writes `.dev/costs/milestones.json` over all of the project's usage. Without transcripts, it uses the tokens the skills reported per scope, flagged partial.

### Changed
- Board: milestone lists read newest first: roadmap (releases and their milestones), later milestones, the Plan view's columns, the earlier/later milestone popovers and the velocity table. The chevron strips and the charts keep time order.

## 2.1.2 — 2026-11-21

### Changed
- Docs: the ASCII diagrams of the READMEs are now SVG. Both follow the reader's light or dark theme and show the current model, including planned releases and the approval gate.
  - Repository README: `.github/assets/dev-kit-lifecycle.svg`, the lifecycle with the two levels of construction.
  - Plugin README: `docs/how-it-works.svg`, the steps of each phase.
  - The repository README's lifecycle paragraph now describes planned releases and the approval instead of closed milestones waiting.

## 2.1.1 — 2026-11-21

### Fixed
- Board: the top bar stays pinned again while scrolling. The lifecycle tabs were pinned at the very top and covered it. The three strips now stack: top bar, then the lifecycle tabs under it, then Construction's releases, milestones and stages. Once scrolled, the top bar also slims down (kicker and "updated" hidden, smaller project name).

## 2.1.0 — 2026-11-21

Releases are planned, and approving them is the one human gate of construction. The plan groups milestones into releases (R1, R2…). Milestones still run on their own. When every milestone of a release is closed, `release` audits it, writes an approval dossier and waits. The user then approves it (production deploy, smoke, record) or rejects it with what must change, which becomes a fixes milestone inside the same release. On the board, the Plan view now lives only in Planning, and every chevron stays on screen while scrolling. "Release train" is no longer used anywhere: the term suggests a human-run train, and this kit has none.

### Added
- Planned releases (`conventions.md` §4): `## R<n> — title` headings in `plan.md` group the milestones below them.
  - `sync-plan` records `release_plan` and each milestone's `release`. It warns about a release with no milestone or more than 5, and about milestones outside any release.
  - Milestones follow release order.
  - No milestone of a later release starts while an earlier one is not released. `next` and `start` say why.
- `plan` groups the milestones by three rules: a complete value journey per release, a risky delivery (payments, auth, sensitive migration) ends a release, and 2–5 milestones each. It also explains each cut. The template has an R1 heading, and requirements-reviewer (mode plan) checks the grouping.
- Release gate (`conventions.md` §19): `in_progress → ready_for_review → awaiting_approval → deploying_prod → released`, in `status --json` → `lifecycle.releases` and in `status`, which shows "Needs your approval".
  - `dev_state.py release-submit R --dossier PATH` freezes the candidate.
  - `release-decide R --approve`, `--reject --feedback ITEM…` or `--request R-nnn` (the decision made on the board, read from the request, so the feedback is never retyped into a shell).
  - `release-record --release R` refuses a planned release before its approval.
  - Each step is logged as a `release_gate` telemetry event.
- Rejecting a release adds `M<last+1> — R<n> · Fixes` at the end of that release, with one `fix` task per feedback line (`source: release:R<n>`). This is the one documented exception to "issues never create milestones" (§15).
- `release` runs in two passes for a planned release.
  - Pass 1: checklist, suite, secrets and release audit, then the dossier `.dev/releases/R<n>/dossier.md` (new template `release-dossier.md`), `release-submit`, and stop.
  - Decision: from the board, or in the chat with `--approve` / `--reject "…"` or a question.
  - Pass 2, once approved: version, tag, production deploy and its smoke checks, then `release-record --release`. The approval also confirms `production_deploy` for that commit. Every other pause point is unchanged.
  - `autopilot` stops at the submission and never decides.
- Board request `release_decision` (`dev_worker.py`, `/dev-kit:worker`): approve, or reject with feedback. The server queues it only while the release waits for approval, and only once.
- Board › Construction:
  - Planned releases as chevrons (R1 ✓ › R2 ● › R3 ○) with the stages of the release shown: milestones, dossier, your approval, production, released.
  - The milestone tabs show that release's milestones.
  - A release card shows its milestones, the dossier path, the last rejection, and Approve / Reject when it waits for you.
  - Needs you lists the releases waiting for approval, with the same buttons. The Construction tab says "R1 awaits you".
- Board › Planning: the roadmap is grouped by release, with each release's state.
- Board: the lifecycle tabs, and in Construction the releases, milestones and stages, stay pinned while the page scrolls. They shrink to a compact strip (badges and stage notes hidden). On narrow screens only the stage in progress stays.
- Glossary: "planned release" and "release gate".

### Changed
- Board: the Plan view (drag and draft) lives only in Planning. Construction's tabs are Tasks, Burndown, Velocity and Gates.
- Board: the Construction controls (releases, milestone tabs, milestone stages) are one strip above the milestone card. The separate "Milestone stages" card is gone.
- "Release train" is renamed "next release" in skills, docs, status output and code (`dev_state.pending_release`).
- The fix tasks of a rejected release count as the build of its fixes milestone on the board's stages, not as QA fixes.

## 2.0.0 — 2026-11-21

The board is navigated by lifecycle phase. The four lifecycle chevrons are now the page's tabs, and the panel below shows only what belongs to the phase chosen. That cuts most of the scrolling and leaves room to improve each phase on its own. It opens the 2.x line, which also brings planned releases and a human release gate. The last 1.x is tagged `dev-kit-v1.32.0`.

### Breaking
- Board: the Quality and Backlog tabs are gone. Their parts moved to the phase they belong to.
  - The PRD and design reviews moved to Conception.
  - The plan review, the issue queue, scheduled issues and later milestones moved to Planning.
  - Milestone gates moved to Construction, as the Gates tab.
  - The usability and docs reviews moved to Stable, as release checks.
- Board: the milestone card no longer shows the project's task count and cost. They moved to Stable › Project. The card now shows the milestone's issue buffer and the issues scheduled in it.
- Board: the remembered view key changed (`board-view-v2`), so the first visit opens on Tasks.

### Added
- Board: lifecycle chevrons as tabs (`role=tab`, arrow keys, Home and End).
  - Each tab shows its name, its state and one short badge: steps done, the plan's state, milestones closed and waiting for a release, or the number of releases. The sub-stages are in the tooltip.
  - A "now" tag marks the phase the project is in.
  - A red count shows how many Needs-you items belong to the phase.
  - The board follows the project's phase until you pick another one. The choice is remembered, and "Back to the current phase" returns.
- Board › Conception:
  - One card per step (interview, PRD, architecture, UX, UI) with its state, why it is out of date, its files in `.dev/` and the command that moves it on (▶ when the board takes requests).
  - The PRD and design reviews.
  - The decisions of `decisions.md`, newest first, superseded ones dimmed.
  - The scope-change issues.
- Board › Planning:
  - The plan step and its review.
  - A roadmap of every milestone (goal, done/total, gate). Opening a milestone shows it in Construction.
  - The backlog.
  - The Plan view (drag and draft). It is the same draft as Construction › Plan.
- Board › Construction: a "Next release" card while closed milestones wait for a release. It shows their ids, the usability and docs checks and `/dev-kit:release` when the release is ready.
- Board › Stable:
  - The project's tasks, milestones closed, releases and cost.
  - Production: the commit that runs, the last failed attempt and how far behind the checkout it is.
  - The usability, docs and other reviews.
  - The releases, newest first.
- Board: each Needs-you block, and each open question, has a tag that opens its phase. The phase of a question comes from the skill that raised it.
- `dev_board.py` `/api/state`: `decisions` (id, title, status, date), `releases`, `production` (current and last deploy, drift) and `artifacts` (the files of each step).

## 1.32.0 — 2026-11-20

Model and effort are chosen per task, before it starts, by a deterministic risk rule. A router then learns from the project's own runs which model and effort is cheapest once QA rounds and escaped findings are priced in, and corrects itself when it gets one wrong. The same risk profile sets the round-1 model of the auditors in the gate.

### Added
- Plan risk fields (`conventions.md` §4): `risk`, `complexity`, `uncertainty`, `risk_reasons`, `opportunity` (`downgrade-ok`, `parallel-safe`, `batchable`, `reuse:<module>`), and an override `tier:` that requires a `tier_reason:`. `plan` fills them. `plan --annotate-risk` adds them to tasks already planned without replanning, through the new `dev_state.py set-risk`. `add-task` takes the same flags, and `issue` uses them.
- `dev_risk.py`: the tier rule (`conventions.md` §9 "Tier per task").
  - The score is a base by type plus the weights of objective signals: auth or secrets paths, external send or production, migrations, new or preview API, integration of 2+ tasks, wide change, failed before, reopened or fixing a high finding, plus the planner's `risk: high`, `complexity: high` and `downgrade-ok`.
  - The tier then sets the implementer: `speed` haiku / medium (haiku / low for the fix of a low finding), `balanced` sonnet / medium, `balanced+` sonnet / high, `quality` opus / high.
  - A task that failed before starts at least one tier above its previous attempt.
- `dev_state.py tier T` and a `Tier:`/`Route:` pair in `brief` (for example `Tier: quality (7) → opus / high: auth path +3, integrates T-101, T-118 +2, …`). `start` records the tier and the route in the task and logs a `route` event.
- `dev_router.py` (`route`, `observe`, `learn`, `explain`, `reset`): a model/effort router with two feedback loops over `.dev/router.json` (`conventions.md` §9 "Router").
  - It picks the arm with the lowest expected cost in QA-round units (US$, time, rounds, escapes, failures), weighted by `autonomy.model_policy.router.balance` (`balanced`, `speed`, `cost`, `quality`). An arm needs 3 runs before it can replace the rule.
  - Fast loop: two failures in a row raise a context for the rest of the milestone. A routed downgrade that fails is recorded as a mistake, reverts the context to the rule and blocks downgrades for 5 tasks.
  - Slow loop, at every passed gate: the records are rebuilt, and contexts that keep needing rounds go one tier up. The rule's weights are learned within ±2.
  - Exploration is deterministic. Optional budget per milestone.
  - Floors it never breaks: tasks with auth, send or schema signals never go below their rule tier, security-auditor never below sonnet / high, spec-tracer always opus / high, at most one tier from the rule.
- `dev_state.py risk-report M [--all]`: predicted tier against what happened, per task and per tier. It shows the findings attributed by file, rounds, time and tokens, and the readings `loose_rule`, `maybe_overpaid`, `lacked_effort` and `missed_opportunity`. A passed gate writes it to `.dev/qa/M/risk-report.md` and runs `dev_router.py learn M` by itself.
- `dev_state.py risk-profile M`: the milestone's high-risk tasks, the seams between them and the round-1 model/effort of each auditor. `qa` uses it with `dev_router.py route --audit` and gives every auditor the high-risk tasks to check first.
- `xref` reports `risk_disagrees` when a plan's `risk` contradicts the objective signals, and notes pending tasks without risk fields.
- Telemetry: `tier` and `risk_score` on `task`, `agent_spawn` and `agent_end`, and a new `route` event.

### Changed
- `copy-reviewer` runs on sonnet from round 1 (it was the weakest dimension of every gate on haiku), including the task checks. The §9 ladder gains the `balanced+` row (sonnet / high → opus / medium → opus / high). Effort is raised for lack of care and the model for lack of understanding; `xhigh` is only an escalation and `max` is never used by default.
- `implement`: in sequential mode, tasks routed to `speed` or `quality` go to one implementer with that model. In `--parallel`, every implementer gets its task's route. `fix-tasks` records the `finding_severity` of each fix task. `block` counts attempts.

### Existing projects
- Nothing needs to be replanned. Tasks without risk fields get their tier from the objective signals alone (the brief says so), and old fix tasks take the severity of their source finding. A `state.json` without the new keys uses the defaults.
- The first passed gate (or `dev_router.py learn --backfill`) seeds the router from the history that already exists. Tasks started before this version get a retroactive tier, marked as such in the report.
- The rule applies from this version on, so models change for some work: docs and test tasks can go to haiku, tasks touching auth or external sends to opus, and copy review to sonnet. To go back to the 1.31 models, set `autonomy.model_policy.risk_tiers off` and `autonomy.model_policy.router.mode off` (`/dev-kit:settings`).

## 1.31.0 — 2026-11-20

The board drains requests queued before it started and follows plugin updates.

### Changed
- `/dev-kit:board` runs `dev_worker.py list` after arming and invokes `/dev-kit:worker` at once when a request is pending or answered, instead of waiting for a notification.
- Board: the code identity covers every script and the page assets, not only `dev_board.py`, so an update that changes a sibling module restarts the board on the next `/dev-kit:board`. The running server also checks it every 30 s and stops itself when the kit changed on disk.
- `dev_worker.py watch`: when `plugin.json` changes, the listener prints `the kit was updated; run /dev-kit:board` and exits; the board skill then restarts it.

## 1.30.1 — 2026-11-20

The board's lifecycle bar shows only finite stages and sub-stages.

### Changed
- Board: Construction gets two sub-stages like the other phases, **milestones** and **release**, each with a short count (`milestones 9/12` closed, `release 9` waiting in the train). The current milestone, the ids waiting for the release and the queued issues move to the tooltip. Before, the chevron printed `M10 · 9 of 12 closed · next release: M1, M2, … · 4 issues queued`, which grew with the project and got cut off. Stable shows only its name, and the title says the sub-stage (`Construction · milestones`) instead of a milestone id.
- `dev_state.py`: in `status --json` → `lifecycle.phases`, construction lists `steps` (`milestones`, `release`) with `state`, `count` and `note`. Phase, step, status line and next command are unchanged.

## 1.30.0 — 2026-11-20

The project phase becomes a lifecycle that runs as a cycle: conception → planning → construction → stable. Building and QA belong to each milestone, releases ship a train of closed milestones, and a scope change reopens conception without stopping construction. The phase is derived from `.dev/`, never set by hand.

### Changed
- `dev_state.py`: the phase is derived by `lifecycle()` from the artifacts and `stale`, the reviews, milestones and gates, the issue queue and the releases. The phases are `conception` (steps `interview`, `prd`, `architecture`, `ux`, `ui`), `planning` (`plan`), `construction` (the current milestone, `release` or `issues`) and `stable`. `status`, `status --short`, `status --json` (`phase`, `step`, `reopened`, `lifecycle`), the status line, the session banner and `status --next` all use it. Before, there were 11 phases set by the skills: `implement` and `qa` flipped back and forth on every milestone, `usability`, `docs` and `done` assumed a single launch, and a scope change moved the phase back.
- `dev_state.py`: `set phase` and `init --phase` are gone. Skills move the lifecycle only through the trace they already leave: `artifact mark brief` closes the interview, `review design n/a` skips UX/UI for a product without a UI, `review docs pending` marks regenerated docs, and the new `release-record` closes a release.
- `dev_state.py stale`: once a task is done, only the `plan` review stops being checked against `plan.md` (dev_state.py appends tasks to it). The PRD and design reviews are always checked, so a scope change during construction reopens conception.
- Release train: closed milestones that no release has shipped yet wait in `lifecycle.release`. `release` ships them between milestones, never with one half built, once `usability` (UI products) and `docs` + `review docs` have passed after the last milestone of the train. It then records the release with `dev_state.py release-record --version X.Y.Z` (or `--hotfix T-nnn` for a patch). With nothing open, the project is `stable`.
- `autopilot` and `start` route by phase and step instead of the old 11-phase table. `--until` takes the same step names. `issue` class `change` reopens conception and planning while the current milestone keeps going.
- Board: the "Project phase" bar of 11 chevrons is now "Project lifecycle", four chevrons with what happens inside each: the steps of conception and planning (✓ done, ◐ in progress or waiting for its review, ↻ out of date after a change, crossed out when skipped), the current milestone, closed count, release train and queued issues in construction, and a "reopened" tag when a scope change sends the project back. The cycle is spelled out beside the title. On a phone, the current phase keeps its details and the others shrink to ✓ or their number.
- Docs: new conventions §19 (project lifecycle). Concepts, README, GET_STARTED, getting started, the plugin README, recipes, glossary (lifecycle, release train, stable), troubleshooting, the e2e checklist and the flow diagram now describe the cycle. The README image shows the new board.

### Migration
- A `state.json` written by an earlier kit is converted on load. A finished interview becomes `artifact mark brief`, skipped UX/UI become a `design` review `n/a`, and a `done` project becomes a release record of its closed milestones (version unknown). Nothing else changes: the phase is recalculated from then on.

## 1.29.0 — 2026-11-20

The board's Plan view becomes lanes that scroll sideways at full width, and the task board and the insights share one card.

### Changed
- Board: the task board and the insights are one card with a single row of tabs in two groups, Tasks · Plan and Quality · Burndown · Velocity · Backlog (arrow keys move between them). The last tab is remembered. The separate Insights card is gone, which shortens the page. The task filters show only on Tasks.
- Board: the Plan view shows open milestones as fixed-width lanes side by side that scroll sideways. The issue queue stays pinned on the left, and each lane scrolls inside itself past a maximum height. Done tasks fold into "N tasks done" (the fold stays open across live updates), and card titles are clamped to two lines. While planning, the card takes the full width and Requests and Activity move below it, side by side. Sideways and inside-lane scrolling survive live updates.
- Board: the page uses up to 2400 px of width (was 1560 px).

### Fixed
- Board: in the Plan view, a long milestone title widened its column's track, so cards spilled over the next column and columns over the card. Columns now have a `minmax(0, 1fr)` track and the title is cut with an ellipsis.
- Board: on phones, the Plan columns lost their header, because the kanban rule that hid it also matched them.

## 1.28.0 — 2026-11-20

Running agents land on their task card by an exact link, carry the task id in Claude Code, and keep one color per agent in Claude Code and on the board.

### Added
- Board: a running agent is linked to its task or QA gate by the `Scope: T-xxx|Mn` line of its own prompt, read from the subagent's transcript (`linked_by: "id"`). Time, type, batch and task pairing remain only as fallbacks. The hook now also stores the path of the subagent's transcript in `.dev/run/agents.jsonl`; nothing from the transcript is kept or served.
- `DS brief T-xxx` prints `Scope: T-xxx`. Agent calls use the `description` `<scope> <short title>`, so Claude Code shows `implementer(T-012 login form)` (conventions §13; implement and qa say so where they spawn).
- Every agent declares a `color` (implementer green, architect purple, code-reviewer blue, security-auditor red, test-auditor yellow, traceability and docs cyan, data/deps/ops/performance orange, design/UX pink). Claude Code shows it and the board colors the agent's dot and chip with the same name, in light and dark themes. The lint requires it.

### Fixed
- Board: an `agent_spawn` logged without `scope` no longer leaves the agent under "Running outside this milestone". The time rule ignores spawns without a scope and never reports a link without a node. Implementers whose spawns have no scope are paired with the in-progress tasks, with or without hooks. An `agent_end` without scope closes the matching spawn.
- `DS event agent_spawn|agent_end` without `scope` warns. For an implementer with exactly one task in progress, it fills in that task.

## 1.27.0 — 2026-11-20

### Changed
- Board: Milestone gates list newest milestone first.
- Board: active chevrons, in-progress items and running states (QA round, requests, Claude Code working) pulse; disabled by reduced-motion.

## 1.26.0 — 2026-11-20

Claude Code's permission prompts are answered on the board while it runs a board request.

### Added
- `PermissionRequest` hook: while the session runs a request from the board and a board is up, each permission prompt appears in Needs you with the tool and the command or path (cut to 300 characters), and Allow, **Allow for this session** (only the allow rule Claude Code itself suggests, kept until the session ends, written to no settings file) and Deny, with the time left. No answer in 10 minutes is a denial, and so is a request cancelled meanwhile; the denial tells Claude not to retry. Questions (`AskUserQuestion`) never become permissions. Outside a board request, or with no board, nothing changes: Claude Code's own prompt applies. The hook runs inside subagents too.
- `/dev-kit:worker`: what to do when a permission is denied (no retry, no workaround; go on without it or finish the request as failed).
- `docs/board-autonomy-check.md`: a 15-minute script to check, on your Claude Code version, that the monitor wakes an idle session and permissions are answered from the board, producing a zip for the kit's author. `DEV_KIT_HOOK_TRACE=1` makes the hooks log event names, process ids and payload keys (never values) to `.dev/run/hook-trace.jsonl` for it.

## 1.25.0 — 2026-11-20

The session that opened the board listens: a request on the page starts work in Claude Code with nobody at the console.

### Added
- **Listening session.** `/dev-kit:board` makes its Claude Code session the one that listens (`dev_worker.py arm`). A plugin monitor (`monitors/monitors.json`, started the first time `/dev-kit:board` runs) keeps `dev_worker.py watch` in the background: silent while it waits, it prints one line when a request arrives for that session, which Claude Code delivers as a notification, and `/dev-kit:worker` runs the queue. It speaks only for the armed session it runs under, not while the queue is paused, and not for a request the running queue takes by itself; a request nobody took is announced again after 10 minutes. Waiting costs no tokens. The Requests card shows "Claude Code: listening", "working on R-nnn", "open, not listening", "paused" or "not running"; the board no longer stops by itself while a session listens. Where plugin monitors are not available the board says so and `/dev-kit:worker` still runs the queue by hand.
- **Go on by itself** (off by default), a switch on the Requests card: after each request Claude Code starts the project's next step (`implement`, `qa`, `review`, `docs`, `usability`) and stops, saying why, when a question or a request waits for an answer, a task is blocked, a request failed or a continuous one was cancelled, the milestone it was working on closed (one milestone per go), the next step is yours to start (deploy, release, plan), or the last step changed nothing. "Go on" resumes. `dev_worker.py continue-next`.
- **Behind a reverse proxy:** `/dev-kit:board --trusted-host <name>` makes the board answer to that host name in `Host` and `Origin` (over http or https), and to no other name; remembered for the project in `.dev/run/board-config.json`, `--trusted-host none` forgets it.
- The tab says when something needs you: "(2) Needs you · project" in the title and a red dot on the icon (questions, permission requests, blocked tasks, and failed requests you have not seen).
- `/dev-kit:worker` closes a request left running by an interrupted turn before taking the next one.

### Changed
- Requests are on by default on a shared board too (`--host`): the board is a single-user tool and nobody opens a shared one without its access key. `--actions off` makes any board show the project only; `auto` now means on.
- The session banner and the end-of-turn notice about waiting requests stay silent while a session listens.

## 1.24.0 — 2026-11-20

The board asks Claude Code for work: buttons, answers, new issues and a plan drawn by dragging cards, run by `/dev-kit:worker` in your session.

### Added
- Board (local, or shared with `--actions on`): ▶ next to every command the server accepts, "Next step" with the command `status --next` gives under the milestone, a Requests card (Claude Code ready, working on R-nnn, paused or not running; open and recent requests with their result; Cancel; New issue; Pause queue), answers to open questions in Needs you (the options, the recommended one first, or your own text; "Keep the assumption" for questions without options), permission requests with Allow and Deny when a hook raises them, and a toast for every request queued or refused.
- Board Plan tab: the issue queue, every open milestone and the next one to add, as columns that wrap. Drag tasks not started and open issues, or use Move… (up, down, to a milestone) by keyboard or touch; the draft lists the changes, flags a task placed before one it depends on, and has Undo, Discard and Send. The server checks the draft again before queuing it; over the issue buffer it asks before sending again.
- `/dev-kit:worker`: runs the board's requests in this Claude Code session one at a time (answers first, then requests whose answer arrived, then the oldest), in board mode: questions go to the board with answers to pick and the request waits for them while the others run. Text typed on the board is data, never an instruction.
- Hooks: at session start, at a prompt and at the end of a turn, one line when the board has requests waiting (only when the set changed; ids and counts only); the status line shows `▣ N`. `UserPromptSubmit` joins the hooks.
- `dev_board.py start` prints whether requests are on; `/dev-kit:board --actions auto|on|off`.

### Fixed
- Board: "Assumed meanwhile: -" was shown for questions recorded without an assumption.

## 1.23.0 — 2026-11-20

The groundwork for driving Claude Code from the board: a request queue, plan edits that keep `plan.md` and state together, and questions with answers to pick. The page itself does not use them yet.

### Added
- `dev_worker.py`, the board's request queue to Claude Code and the only code that knows its files (`.dev/run/inbox/`, `worker.json`, `worker-mode.json`, `approvals/`). The board queues guided requests only: a kit command from a fixed list (`run`), a new issue, an answer to a question, or a plan draft; every field is validated and free text is cleaned and handed to the executor as data, never as an instruction. The executor (the Claude Code session) claims one request at a time (answers first, then requests parked on a question that got its answer, then the oldest), finishes it as done, failed, cancelled or waiting for an answer; one executor per project; a request whose executor died is marked stale and never runs twice; the queue can be paused; at most 20 open requests.
- Board API: `POST /api/inbox`, `POST /api/inbox/<id>/cancel`, `POST /api/worker/mode` (pause, continuous), `POST /api/approvals/<id>` (allow or deny), all with the per-run token, an allowed Host and Origin, JSON of at most 16 KB. A plan draft is checked against the current state before it is queued, so the reasons come back at once. `/api/state` gains `inbox` (open and recent requests, executor, approvals waiting), `next.command` and the options of each open question. `dev_board.py start --actions auto|on|off`: requests are on by default only on loopback; a board shared with `--host` takes none unless started with `--actions on`. The server still never writes the project's state, plan or questions.
- `dev_state.py move-task`, `new-milestone`, `reorder` and `plan-apply` (a draft from the board, or `--ops` JSON): every change is checked against the state the earlier ones left (tasks not started only, open milestones only, no task before a task it depends on, the issue buffer unless confirmed, expedite and change issues refused, the next milestone number only, one per draft), then `plan.md` and state are written together, or nothing is; `--dry-run` shows the changes.
- `dev_state.py add-question --options "a|b" --recommended a [--request R-nnn]` and `answer-question Q-nnn --answer … [--ref …]`, which moves the question to Resolved.

### Changed
- `next` follows the order of the tasks in `plan.md` inside a milestone (`sync-plan` records it as `seq`) instead of the task number. For plans never reordered the order is the same.

## 1.22.1 — 2026-11-20

### Fixed
- Board: the implementers of `implement --parallel` showed as "not linked" under "Running outside this milestone" while their tasks sat in Build with no agent. Two agents of the same type starting together matched neither the time rule nor the type rule, so neither was linked. Agents of one type are now paired with the open spawns of that type when the counts match (they look the same on the board, so the pairing cannot mislead); implementers the skill did not log are paired with the in-progress tasks when the counts match; and a spawn whose task is already done, dropped or blocked (its `agent_end` was never logged) no longer blocks the link.

## 1.22.0 — 2026-11-20

The board shows what is actually happening, and a card that exceeds its agreed failure limit goes to Blocked.

### Changed
- No more sprints: the board, docs and tips speak of milestones only (the milestone strip, the task board, "tasks done per milestone", "later milestones"); dev-kit is not Scrum. "Live Scrum board" is now "live board".
- Board: **QA & fixes** is one stage with its rounds as a trail (`R1 ✕ 89 → 1/1 fix ✓ → R2 ●`), the auditors of the running round ("9 of 10 auditors done", the running ones with their role and time), and what to do next (`/dev-kit:qa M2` with a copy button) when no round is running. It replaces the separate QA gate and Fixes stages, whose straight line hid the loop.
- Board: the gate badge says what is going on: "QA round 2 running", "Round 1 failed · copy 50, spec 72 below 75" (the reason, not overall / cut-off), "N QA rounds failed · needs your decision", "Gate passed · 91 in round 2".
- Board: the milestone header shows the stage ("Stage 3 of 4 · QA & fixes") instead of a task percentage, with "All tasks done; the milestone closes after the QA gate"; a milestone whose tasks are all done shows "QA" on its tab.
- Board activity merges skill and agent starts and ends from the session log (e.g. "a11y-auditor started (accessibility audit) · QA gate of M8"), so the feed moves while QA runs.
- `qa` logs `skill_start`/`skill_end` with `scope=<M>`.

### Fixed
- A fix task whose finding is still open after the task was done went silently unnoticed (`fix-tasks` skipped it): it is now reopened, and blocked the second time (`rounds_exhausted`), with the reason on the card.
- A QA round past `max_fix_rounds_per_gate` left its new fix tasks in To do, for `next` to pick: `gate --count-run` now blocks them, with the reason.
- A new QA finding that reused the id of an earlier, closed one got no fix task (it was taken for the old one): it gets its own task under a round-qualified anchor; fix tasks record their QA round.
- Board: an auditor started by a hook minutes after the skill logged it showed as "Also running" with no task; agents are now also linked by type (when every open spawn of that type points to the same task or gate) and, for auditors, by the qa run in progress. Agents left open by a skill that ended no longer count as running.
- Board: "Cost US$ 0.00" when costs were never computed now reads "Cost not computed" with the command to copy.

## 1.21.1 — 2026-11-20

### Changed
- Board: the sprint tabs are a chevron strip like the phase and the stages: "+N earlier", the selected sprint and its neighbours, "+N later", each coloured by its state (gate passed ✓, in progress, not started; the selected one highlighted). On a phone the strip keeps one line with short labels.
- README screenshots show the sprint chevrons.

### Fixed
- Board on a 320 px screen: a running task with two agents no longer pushes the page sideways.

## 1.21.0 — 2026-11-20

### Added
- Board: **milestone stages** below the sprint card, in the order the kit runs them: Plan → Build → QA gate ⇄ Fixes (round n of max) → Smoke test (only with a local preview) → Deploy (only with production per milestone) → Closed. The stage where the milestone is now is wider and holds its running tasks with their agents (QA agents under QA gate) or the next task; a stage with blocked tasks links to "Needs you"; work running outside the shown milestone sits on an "Also running" line. `/api/state` gains `lifecycle` (local preview mode, production `when`, max fix rounds) and `milestones[].deploy` (latest production deploy of that milestone).

- **Claude Code interface** (conventions §15). Every skill ends its report with the next command alone on the last line, so Claude Code's greyed-out prompt suggestion offers it (Tab or Right arrow); `dev_state.py status --next` (and `next_command` in `status --json`) computes it. `dev_ui.py` writes dev-kit spinner tips (the `tips.json` entries marked `spinner`, translated) and a status line (`dev_statusline.py`: phase · milestone progress · running task · blocked · open questions · next command) to the project's `.claude/settings.local.json`, touching only what is the kit's and never replacing the user's own status line. Hooks: session title and one-line banner with the next command on a new session, and a desktop notification (OSC 9) at the end of the turn for gates, blocked tasks and the end of autopilot (`dev_state.py notify`). `start` offers tips, status line and notifications once; `/dev-kit:settings` turns each on or off (`autonomy.ui`).

- Board: every command the user is told to run in Claude Code (`/dev-kit:plan`, `/dev-kit:interview --gaps`, `/dev-kit:deploy`, `/dev-kit:costs`, `/dev-kit:board`, `/dev-kit:board stop`) has a copy button next to it, with a "Copied" confirmation announced to screen readers; on a board shared over plain HTTP, where the browser has no Clipboard API, it copies through a temporary selection.

### Changed
- Board: the project phase is no longer a small button in the top bar but a full-width row of chevrons at the top of the page (done ✓, the current one large and highlighted, the rest numbered); on a phone it shows the previous, current and next phase with "Step n of N". The milestone stages use the same chevrons (pointing down when stacked on narrow screens).
- Board sprint tabs show only the selected milestone and its neighbours (M-1 · M · M+1, the current one by default); the others are in "+N earlier" / "+N later" lists, arrow keys walk all of them, and "Back to current" returns. No more horizontal scrolling.
- Board: the "right now" strip is gone; "Needs you" is a full-width, highlighted strip above the stages that appears only when something waits on the user.
- Board layout: two columns, with sprint board and Insights on the left and Activity on the right, filling their height (60 log lines instead of 25).
- Board Insights: Quality is the first tab and the default (remembered choice reset once).
- Board kanban: at most 3 cards per column, each with "Show all N" / "Show less"; To do lists the next task first, then ready, then waiting ones.

## 1.20.0 — 2026-11-20

Nothing to run by hand: every action a user may need goes through a skill; the scripts are the skills' tools.

### Added
- `/dev-kit:settings`: shows and changes the project's settings in plain words (autonomy level and pause points, quality cut-offs, model escalation, review and fix rounds, incremental reuse and spot checks, task checks, issue buffer and cool-down, local preview, production deploy, permissions, tips on/off/always/reset), validated against the floors, with an ADR for decisions. Replaces the `dev_state.py set …` instructions in the docs.
- `qa --full`: audits everything again without reusing earlier clean reviews; the QA report gains a "Reused work" line per dimension (reviewed, reused, spot-checked, and why).
- `/dev-kit:start` housekeeping on resume: stops processes left by a crashed run and frees expired locks (`cleanup`), records the current documents as the reference for stale tracking in projects created before 1.16 (`artifact mark all`), and fixes a task whose recorded commit was rewritten (after asking).
- `dev_state.py status` shows `Stale:` and `Locks:` lines; `/dev-kit:status` relays them.

### Changed
- Troubleshooting, recipes and glossary point to skills instead of script commands (cleanup, tips, dropped tasks, wrong commit, costs re-read, models per agent, QA tooling, reuse, exclusive resources).
- 24 skills (plus `core`).

## 1.19.0 — 2026-11-20

Specifications that prevent late rework: the second field report traced many late findings to facts nobody wrote down early (what one task hands to another, which texts are fixed, how to reach a screen state, what a data source really covers, which resource cannot be shared).

### Added
- Task contracts in `plan.md`: `contract:` (what a task provides), `consumes: T-nnn` (must also be a dependency; `sync-plan` checks) and `shared: yes` (runs alone in parallel batches). `dev_state.py brief` gives a consumer the producer's contract; `xref` reports `contract_missing`.
- `dev_state.py lock acquire|release|status` for exclusive resources (one holder, `--ttl`, `--wait`, expired locks freed by `cleanup`), the architecture's "Exclusive resources and environment limits" table and an interview question.
- `dev_state.py strings --since <sha>`: user-facing strings added since a commit (templates, UI attributes, message calls, i18n catalogs); `copy-reviewer` gets only those.
- `dev_state.py contrast`: WCAG ratios of the colour token pairs in `ui-spec.md` (text 4.5, large text and UI parts 3.0); `ui` and `design-reviewer` use it instead of computing by hand.
- `[locked]` literals in PRD ACs, a message catalog in `ux-flows.md` §7.1 and a screen → route → states map in `ui-spec.md` (also the input of the ledger's `shot:` units).
- Data: interview question on external sources (coverage, freshness, quotas), the architecture's data sources table, a coverage assumption in data ACs, a data spike when a milestone reads a new source, a versioned data invariants file run by `data-reviewer`.
- Performance scenarios file measured cold and warm against the previous round.
- `"out_of_scope": true` for a problem in shared code the scope did not change (a global component): not scored, registered as an issue.
- Changelog fragments (`changelog.d/T-xxx.md`, `docs/setup.d/T-xxx.md`) merged by `docs`; `release` refuses leftover fragments.
- `dev_detect_stack.py --tools` reports the dependency audit tools per ecosystem and what to install; deferred upgrades become issues.

### Changed
- `pause_policy.paid_services` with `preauthorize` accepts `max_monthly: "unlimited"` only as an explicit value; anything else must be a positive amount.
- `start` creates a minimal state before its first event (events were dropped before the interview's `init`); onboarding runs discovery, document review and the test baseline at the same time.
- `test-pyramid.md`: axe checks in component tests and data invariants per data task; `operations.md`: a runbook rule for manual deploy steps.
- `design-reviewer` flags ad-hoc texts outside the catalog and screens without a map; `architect` verifies data source coverage.

## 1.18.0 — 2026-11-20

Incremental work. A second field report (52 h of activity on 1.14) showed the time going into redoing verified work: implementers running the whole integration suite per task (37% of the time), QA rounds of up to 150 minutes, every auditor running `make check` again, every screen captured again by two agents, whole documents re-read for a changed paragraph. Rule of this release: never redo verified work whose inputs did not change, and never let reuse lower the bar.

### Added
- Work ledger (`dev_state.py ledger`, module `dev_ledger.py`, conventions §18): every verified unit (auditor pass over a file, document section, screen capture, dependency audit, implementation attempt) is recorded with the fingerprint of its own files, its context (checklists, specs) and salt (model tier, kit version). `plan`/`record` for audit dimensions and screens (`unit=file+file`), `sections`/`record-sections` for document reviews, `put`/`check`/`get` for single units, `drop` to invalidate.
- Quality rules: conservative invalidation; findings never close from the cache (units with findings are always reviewed again); every unit reviewed at least once; seeded spot checks (`autonomy.incremental.spot_check_pct`, default 10%, at least one) and a full re-run of the dimension when a spot check finds something; shared files invalidate the whole plan; `release` audits with `--no-cache` (also the last gate with `full_on_last_gate`). `autonomy.incremental.enabled false` turns reuse off.
- `qa`: one shared baseline per round (`.dev/qa/<M>/baseline.json`: suite, lint, type-check, data smoke, one QA harness run for visual and a11y) read by every auditor; `Files to review:` per auditor from the ledger; static auditors start at once, environment auditors after the baseline and after long jobs; a failing data smoke stops the environment auditors for that round.
- `dev_score.py consolidate`: `findings.json` and `findings-round-<n>.json` with stable ids across rounds, deferred and legacy apart, and `same_as` links between dimensions (one fix task).
- `dev_score.py select`: which auditors a re-run needs (open findings or changed files in their dimension); the others keep their result with `"carried": true`.
- Document reviews from round 2 get `Sections to review:` (changed sections, sections citing a changed id, sections with findings, spot sample) instead of the whole document; `review all` runs independent targets in parallel.
- `dev_state.py next --batch N`: ready tasks that can run in parallel; `autopilot` runs in parallel by default when the brief allows it.
- `dev_state.py brief T-xxx`: an implementer's base prompt from state and architecture (languages, §8 commands, verification rule, worktree rules, contracts, previous attempt).
- Failed or blocked attempts keep their branch and notes (`ledger put task:T-xxx --result failed`); the next attempt continues from them.
- `dev_cost.py report --time` and `/dev-kit:costs --time`: share, runs, average and maximum minutes per agent and skill, plus what each ledger plan reused (new `ledger` telemetry event).

### Changed
- Implementers run unit, lint, type-check and only the integration tests their task affects; the full suite runs once per merge in the orchestrator.
- Auditors read the baseline instead of running the suite, lint, type-check or captures: test-auditor confirms assertions, flakiness and coverage, running only the AC tests it needs, in the background and within `Time budget:`; security scans only commits after the last scan and skips an unchanged lockfile's audit; spec-tracer reads test results from the baseline; requirements-reviewer judges merit and leaves form to `xref`; copy-reviewer gets the application and report languages.
- Contract: `partial: true` for a partly fixed finding (stays open), duplicates across dimensions reported and linked, rules for `Baseline:` and `Files to review:`; isolation: long commands in the background, time budgets.
- `fix-tasks` creates one task for findings linked by `same_as`; `autopilot` logs `skill_end` for `implement` per milestone.
- `architecture.md` template: unit-only and data-smoke commands, long jobs in §7.

## 1.17.0 — 2026-11-20

Third release from the field report: gates that confirm instead of discover, and less repeated work (test suites run three times, a deploy per fix batch, auditors reporting fixes made while they read, agents without browsers or dependencies in their worktree).

### Added
- `dev_state.py tests record|lookup`: green suites recorded per commit in `.dev/run/test-runs.jsonl` (`--kind unit|integration|e2e|all`, `--paths`); `lookup` reuses a run on the same commit or when nothing it covers changed since (docs and `.dev/` do not count), never a failing run or a dirty tree, and exits 3 otherwise. `implement` records after each commit, `qa` reuses or records its baseline, and `test-auditor` reads it before running anything (`stats.tests_reused`).
- Checks inside the task: the implementer's self-check (AC ↔ test, copy, static WCAG on what it touched, harness screen entry) and `autonomy.task_checks` (`ui` default, `all`, `off`): `copy-reviewer` and `a11y-auditor` (`Mode: static`) on haiku for UI tasks, into `.dev/qa/T-xxx/precheck/`, blocking findings fixed before the commit.
- `dev_detect_stack.py --tools`: Playwright, Chromium (also from `PLAYWRIGHT_BROWSERS_PATH`), axe, Lighthouse, `node_modules`, virtualenv and the QA harness scripts. `qa` and `plan` use it.
- `shared/templates/qa-harness.md` and a "QA harness" chore task that `plan` adds to the first UI milestone when none exists: Playwright with mocks, every screen × state × viewport (`qa:shots`), axe per screen (`qa:a11y`). `visual-reviewer` and `a11y-auditor` run it when present.
- `architecture.md` §8 template: integration-only command, harness commands, integration paths and **QA access** (a local seed user or read token, by env var name, never production credentials).

### Changed
- `qa` freezes the tree while auditors run and gives them `Audited commit:` (recorded as `sha` in each result); fixes start only after all have returned.
- One deploy per approved gate (conventions §12): fix tasks are one batch, then one `qa` round with at most one local preview; `deploy` never runs mid-round, and `dev_state.py deploy` warns when the milestone's gate is not passed.
- `resource-isolation.md`: worktrees link `node_modules`/`.venv` from the main checkout (with the `git check-ignore` check for symlinks) and never install; QA credentials rule; one simple command per Bash call, Read/Grep/Glob for reading, no heredocs or `cd … &&` chains.
- Troubleshooting: an allowlist for read-only commands, worktree dependencies, static-only visual audits, repeated suites.

## 1.16.0 — 2026-11-19

Second release from the field report: document reviews that converge. Long runs had the PRD in 8 rounds, the plan in 9 and the design in 6, because each round re-read everything, documents drifted apart, and a fix a reviewer suggested became the next round's regression.

### Added
- `dev_state.py artifact mark <brief|prd|architecture|ux|ui|plan|all> [--note]` and `dev_state.py stale [--json] [--strict]`: each planning artifact records the version of its sources; `stale` lists artifacts whose sources changed since (directly or through a stale source) and passed reviews whose artifact changed. Header-only edits (date, status) do not count. `status --short` shows a `stale:` line and `status --json` a `stale` object.
- `review` step 1 runs `stale` and refreshes the target and its upstream (or marks them `no impact`) before spawning a reviewer; `autopilot` never advances past a review that passed on an older version.
- `dev_state.py xref [--json] [--strict]`: deterministic cross-document checks (ACs with no task, tasks citing unknown ACs, screens without a spec, ADRs cited but not recorded, unknown deps).
- `shared/prompts/self-check.md`: prd, architecture, ux, ui and plan run `xref` and the reviewer's own checklist, including the metric ↔ data and route ↔ artifact links, before `artifact mark`; `review` runs it after every revision.
- Real delta for document reviews: `review` keeps a snapshot per round and gives the reviewer `Changes since round <n-1>:` (a diff). New findings carry `in_change`; below critical and outside the change they are deferred (`--kind review` only; gates still score them). A finding with `contradicts: F-nnn` is capped at medium and listed in `conflicts` for an ADR.
- `dev_score.py` reports `convergence` (blocking findings, mediums now versus the previous round, trend, `converged`).
- `autonomy.max_review_rounds` (default 3), separate from `max_fix_rounds_per_gate`; conventions §9 recommends accepting a review that converged two rounds in a row (never for security; policy force still refuses open critical/high).

### Changed
- Stage grades count review rounds against `max_review_rounds`.

## 1.15.0 — 2026-11-19

First of three releases from a field report: most of a long run's cost was rework and orchestration context, not writing code. This one makes the cost measurable and the agents' output reliable and small.

### Added
- `dev_score.py check [--fix] FILE…`: validates auditor results against the output contract and normalises the usual drift (`previous[].status` → `state`, severity synonyms such as `Major`/`nit`/`blocker`, state synonyms such as `fixed`/`still open`, missing or repeated ids, `auditor` from the file name, a JSON block wrapped in prose). What it cannot fix exits 1 with the message to send back to the agent.
- Auditors and reviewers write their result to the `Output file:` given in the prompt and answer in at most 5 lines; the orchestrator no longer copies JSON out of long messages. The 15 scored agents gain `Write`, limited by the contract to that file.
- `dev_state.py fix-tasks --from <findings.json> --milestone M [--include F-…]`: one fix task per blocking finding (file, AC, `F-nnn resolved: …`), idempotent; used by `qa`, `usability` and `release`.
- `autopilot --milestones N`: stop after N approved gates and resume in a fresh session.
- conventions §17 "Lean orchestration".

### Changed
- Every Agent call passes `model` and `effort` explicitly from round 1 (conventions §9): hosts that ignore the frontmatter ran every auditor on the orchestrator's model.
- `dev_score.py score` rejects an unknown severity instead of scoring it silently as `low`, and reads normalised results.

### Fixed
- `dev_cost.py`: a `requestId` of `"unknown"` (or `null`, or an id too long for the store) collapsed a session into a couple of records; ids now fall back to the message id and the line uuid, and odd ids are kept as a short hash. Stores written before are re-read on the next `ingest`.
- `dev_cost.py`: model names with gateway or provider decoration (`system.ai.claude-…`, `us.anthropic.claude-…-v1:0`, `anthropic/…`, `@date`, `[1m]`) are normalised; an unlisted model of a known family is priced as the family's first listed model, with a "priced as" warning.
- `docs/skills.md` was stale after 1.14.0.

## 1.14.0 — 2026-11-19

Board redesigned around one question: what is happening and what needs me, without scrolling.

### Changed
- Board layout: a one-line top bar (phase as a compact progress track, full list on click; Stop server moved to the ⋯ menu); a "right now" strip with what needs you (blocked tasks, open questions, open hotfixes), what is running (tasks with their agents, plus agents not tied to a task) and the next task; one compact sprint card (tabs, goal clamped to two lines, progress, gate, project total and cost, each number shown once); the kanban next to a side column with the attention list and the activity feed; burndown, velocity, quality (reviews and gates, the ones not run yet on one line) and backlog (issue queue, buffer, later sprints per milestone) in remembered tabs.
- Kanban: filter by id or title and by task type; cards say what they wait on ("Waiting on T-007") or that they are ready; Done shows the latest 5 with "Show all"; an empty Blocked column shrinks; on phones one column at a time behind a status switch.
- Task details open in a side panel instead of a centred dialog, linkable as `#T-nnn`; dependencies and what a task unblocks are links to their own details; it refreshes with live updates.
- Task ids in questions and in the activity feed are links to the task.
- Theme: light/dark button in the top bar, plus Auto (follow the system) in the ⋯ menu; the choice is remembered per browser.

### Removed
- The Graph view (execution DAG) and its endpoint `GET /api/graph`. `.dev/plan-baseline.json` is still written by `sync-plan`.

### Fixed
- Status colours of the old graph nodes were blocked by the board's CSP (inline `style` attributes); the new page sets no inline style attributes.

## 1.13.0 — 2026-11-19

### Added
- Board: click a kanban card (or a graph node, Enter/Space from the keyboard) to open a details dialog with the task's acceptance criteria (with the PRD text), test notes, planned files, dependencies and what it unblocks, source issue, commit (subject and changed files) and history. Served on demand by the new `GET /api/task?id=T-nnn`; `/api/state` stays light.

## 1.12.0 — 2026-11-19

Gap review of 1.11.0: places the brownfield change and earlier features did not reach.

### Added
- Existing projects: the onboarding asks for the number of the first milestone (`brownfield.first_milestone`, default 1); `plan` numbers milestones from it.
- Maintenance mode runs real milestones: `M<n> — Maintenance` is filled by `/dev-kit:issue`, gated by `qa M<n>` like any milestone, and the next issue opens `M<n+1>`.
- `dev_state.py drop T --reason` for tasks removed by a replan (status `dropped`, never counted by milestones, `next` or `release`).
- `dev_state.py done T --commit <sha> --force` corrects the SHA of a task already done.
- `qa --scope T-xxx` records review `hotfix-T-xxx` (or `task-T-xxx`) without touching the milestone gate; `release --hotfix` checks it and deploys once.
- `deploy --dry-run` is described and simulates without recording.
- Autonomy level presets are applied by `set autonomy.level` (`cautious` raises the cut-offs; leaving `unattended` restores the supervised policies).
- `.dev/.gitignore` for machine-local folders; "clean tree" means clean outside `.dev/`, and stashes never take `.dev/`.
- Board shows the existing-project mode and pre-existing issues; dropped tasks are hidden.
- Agents get `Project root:` and call `dev_state.py --root` (implementers run in worktrees).
- Templates: as-built section and `existing | changed | new` tags (PRD, UX flows, UI spec), `architecture.md` §8 with the commands every skill runs, QA report sections for delta trend, deferred findings, local deploy and pre-existing findings, `legacy` in the finding contract, `link:` in imported ADRs.
- Docs: kit CHANGELOG, existing-project sections in concepts, getting started and the root guides, board and failure recipes, 11 glossary terms, 3 recipes, updated flow diagram, extended e2e checklist.
- Lint: checks script commands quoted in markdown, `help.json` args against `argument-hint`, counts and section ranges in prose, telemetry stages and feedback areas, `conventions.md §N` references, and skills invoking skills marked `disable-model-invocation`.

### Fixed
- Onboarding registered baseline issues before the state existed (and without `--title`); `init` now runs right after the baseline tag, so onboarding is also logged and costed.
- `unattended` overrode `pause_policy.dirty_tree: ask` in existing projects, allowing the user's own work to be stashed.
- Delta mode re-scored legacy findings from the previous round; backlog listed them as deferred.
- Switching from maintenance to feature left the `n/a` reviews in place, so the new PRD and plan skipped review.
- `set autonomy.a.b` stored a literal dotted key; `set autonomy.quality` replaced the whole object; booleans and integers were not validated (and could crash `telemetry report`); `init --autonomy-json` skipped validation.
- `start` tried to invoke `autopilot`, which only the user can start; it now shows the command.
- Feedback areas such as `docs`, `release`, `review` or `issue` were rejected; review runs were never graded; stages recorded only as `n/a` were graded 100.
- `event` before `init` failed; it is now skipped.
- `status --short` (the line every skill receives) now shows the existing-project mode.
- `backlog --json` lacked issue `origin` and `note`; `issues.md` gained an origin column.
- Stack detection treated repos without a root manifest (only `setup.py`, `Makefile`, plain sources, monorepo subfolders) as new projects.
- The agents hook wrote into any `.dev/` folder; `board stop|status` created `.dev/run/` in projects without state.
- `costs --all` counted Claude Code sessions from before an existing project adopted the kit.
- Tips shown twice by `status`, `issue` and `qa`; wrong brief block numbers (platform, push, maintenance quality); `implement` cited the wrong discovery section; `add-task`/`add-question` commands missing required arguments; `production_deploy` missing from the pause-point table; `code-reviewer`, `docs` and release notes found commits by `[T-xxx]` subjects instead of the recorded SHA.
- Nine agents (security, requirements, architect, data, copy, visual, usability, a11y, performance) and four checklists had no existing-project rules.

## 1.11.0 — 2026-11-19
- Brownfield end to end: every stage adjusted for projects not built with dev-kit (onboarding conventions, entry modes feature / maintenance / import, baseline-scoped audits, legacy findings, review `n/a`, `commit_style`, deploy method `external`).

## 1.10.0 — 2026-11-19
- Board can bind to `0.0.0.0` and share the board on the network with an access link.

## 1.9.0 — 2026-11-19
- `start` adopts an existing project: baseline tag, discovery, test baseline, retroactive ADRs.

## 1.8.0 — 2026-11-19
- Board: running agents as live badges on the graph nodes.

## 1.7.x — 2026-11-19
- 1.7.0: milestone execution graph (DAG) with plan baseline, failure loops and parallel groups.
- 1.7.2: chevron-shaped phases and milestone tabs. 1.7.3: kit version in the header. 1.7.4: opens on the Graph view and remembers the choice.

## 1.6.x — 2026-11-19
- 1.6.0: initial public version (23 skills, 17 agents). 1.6.1: SSH tunnel fix for the board. 1.6.2: Agents panel. 1.6.3: compact Agents strip, hidden when idle.
