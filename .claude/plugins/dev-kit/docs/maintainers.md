# Maintainers

How the plugin is built, tested and documented. Users do not need this page.

## Layout

```
.claude/plugins/dev-kit/
  .claude-plugin/plugin.json     name, version, description
  README.md                      landing page
  docs/                          user docs (four of them generated, see below), e2e checklist, flow diagram
  CHANGELOG.md                   kit versions (bump .claude-plugin/plugin.json and add an entry for every change)
  agents/*.md                    17 agents (model + effort + color in the frontmatter, conventions §9 and §13)
  hooks/hooks.json               optional SessionStart / UserPromptSubmit / PreToolUse / PermissionRequest / PostToolUse /
                                 Notification / SubagentStart / SubagentStop / SessionEnd / Stop hooks: board's live agents,
                                 what each session is doing (for spog), session title and banner, desktop notifications;
                                 its `modules` names the status pane below
  hooks/status-pane.tsx          optional terminal status pane (a Claude Code function-hooks module, TypeScript), with
                                 status-pane-model.ts (pure snapshot logic) and status-pane.test.tsx (claude plugin test)
  types/index.d.ts               the pane's $.state contract, named as "types" in plugin.json
  skills/*/SKILL.md              27 skills, invoked as /dev-kit:<name>
  skills/core/                   support skill, not invocable
    SKILL.md                     marker (disable-model-invocation: true, user-invocable: false)
    scripts/dev_ids.py           the one definition of every id (patterns, canonical forms, order, next free number;
                                 conventions §3): every script and the board use it, the lint refuses id patterns elsewhere
    scripts/dev_state.py         state: init, sync-plan, ids, next, start, done, block, unblock, drop, add-task, add-question,
                                 qa-plan, audit-brief, qa-baseline, hard-floor run (a QA round prepared with no model),
                                 qa-challenges (challenges as each auditor delivers), qa-close (a QA round's bookkeeping in one command; scope `release` for the release audit), drive (autopilot's next move), release-check, arch-verify, slot list, get (one field of status --json), adhoc, land (integrate a delegated task), selfcheck, fix-tasks, conventions (print sections, --index), freeze, affected, hard-floor, ci, debt, gate, review, checkpoint, artifact, stale, xref, tests, ledger, brief, tier, set-risk, risk-profile,
                                 risk-report, lock, qa-watch, job (long commands under a supervisor), progress (stage and keep-alive of long work), strings, contrast, set, status, issues (add-issue, issue, pull-issues, cooldown, backlog),
                                 preview, deploy, cleanup, event, feedback, telemetry, tip, tips, notify,
                                 plan edits (move-task, new-milestone, reorder, plan-apply --ops, maintenance), answer-question, release-record;
                                 lifecycle() derives the project phase (conventions §19) for status, next command,
                                 status line, banner and board: never stored except as a cache in state.json
    scripts/dev_perms.py         the permissions an unattended run needs: the kit's safe set for audits (read-only inspection,
                                 sizes, scanners, timed .dev/tmp/ scripts), show / apply to .claude/settings*.json, and the
                                 permissions denied while nobody answered (Needs you); rm_scratch_paths judges a plain rm
                                 of .dev/tmp|preview paths; used by the PermissionRequest hook and `tmp clean`
    scripts/dev_risk.py          risk tier of a task (signals, weights, floors) and risk profile of a milestone, predicted ×
                                 real rows (imported by dev_state.py and dev_router.py; no command line)
    scripts/dev_router.py        model/effort router with feedback loops over .dev/router.json: route, observe, learn, explain,
                                 untune, reset, with auto-tune from escalations (conventions §9 "Router"); dev_state.py calls it on start, done, block, reopen and gate
    scripts/dev_score.py         0–100 score per dimension (low cap, dedupe, delta mode, legacy findings ignored)
    scripts/dev_qaprep.py        QA round preparation used by qa-plan, qa-baseline and hard-floor run: auditor selection on
                                 the changed files, checklists and ledger context per auditor, architecture.md §8 commands,
                                 the secret scan and the dependency audit (imported by dev_state.py; no command line)
    scripts/dev_ledger.py        work ledger: fingerprints of verified work, incremental plans, spot checks (conventions §18)
    scripts/dev_telemetry.py     allowlisted session log, stage grades (imported by the other scripts)
    scripts/dev_cost.py          token usage and estimated cost from Claude Code transcripts
    scripts/dev_docs.py          generated docs and /dev-kit:help answers
    scripts/dev_detect_stack.py  stack detection (manifests, manifests in subfolders, source files); --tools: QA tooling
    scripts/dev_board.py         local board server for /dev-kit:board (page in shared/board/); `pane` feeds the status pane
    scripts/dev_spog.py          /dev-kit:spog: the machine-wide list of projects (~/.dev-kit/projects.json, filled by
                                 `dev_board.py start` and the skill) and the read-only page of every project (page in
                                 shared/board/spog.*): start, stop, status, list, register, forget
    scripts/dev_fence.py         PreToolUse hook: the file fence of a slotted kit agent (edits outside its task's files) and
                                 the git commands no kit agent may run (conventions §17); `dev_state.py slot` opens the slot;
                                 in a headless round it also denies applying a worktree by hand and records the round's
                                 last action (.dev/run/round-activity.json) for the board
    scripts/dev_journey.py       the board's Journey tab: every step of the project rebuilt from .dev/log.md, telemetry.jsonl and
                                 state.json (read-only, deterministic; `build --json`), served on demand at /api/journey
    scripts/dev_debug.py         /dev-kit:debug: state-vs-git checks and a debug dump in .dev/run/debug/ (read-only;
                                 codes only, no names or secrets; --share also anonymises paths)
    scripts/dev_diagram.py       /dev-kit:diagram: checks the model docs/diagrams/architecture.json and draws it as an SVG
                                 in draw.io's style and a .drawio file (no draw.io needed); check: current or out of date
    scripts/dev_agent_hook.py    hook handler: board's live agents (.dev/run/agents.jsonl), what each session is doing
                                 (.dev/run/sessions/, for spog), session title, notifications, and the kind of every
                                 improvised Bash script (.dev/run/adhoc.jsonl, never its text; `dev_state.py adhoc`)
    scripts/dev_ui.py            Claude Code interface: spinner tips and status line in .claude/settings.local.json
    scripts/dev_statusline.py    the status line itself (read-only, one line, silent outside a dev-kit project)
    shared/conventions.md        the rules every skill and agent follows (§0–§21)
    shared/onboarding.md         adoption of an existing codebase (run by start)
    shared/help.json             catalog for help and the generated docs (English only)
    shared/tips.json             contextual tips (English only)
    shared/board/                index.html, board.js, board.css, favicon of the board (and its "needs you" variant);
                                 spog.html, spog.js, spog.css: the page of every project (it loads board.css too)
    shared/board/i18n/           the text catalogs of the board and the spog page: en.json (every key) and pt-BR.json
    shared/interview/ templates/ checklists/ prompts/   interview script, artifact templates, review checklists, output and isolation contracts
    tests/                       lint_suite.py, test_dev_state.py, test_dev_state_gaps.py, test_dev_board.py,
                                 test_dev_cost.py, test_dev_docs.py, test_dev_score.py, test_dev_ledger.py, test_dev_spec.py,
                                 test_dev_ui.py, test_dev_router.py, test_dev_spog.py, test_dev_journey.py, test_ids.py,
                                 test_v3_foundation.py, test_v3_quality.py, test_v3_roles.py, test_v3_flow.py, test_v3_board.py, test_v3_ops.py, test_v3_cross.py (3.0 acceptance criteria, one file
                                 per phase), test_v3_migration.py on fixtures/v2.6.1/ (2.6.1 projects written by the 2.6.1
                                 scripts; fixtures/v2.6.1/build_fixture_261.py rebuilds them)
```

Requirements: Python 3.10+ (standard library only) on Linux or macOS. Process checks (`cleanup`, board liveness) read `/proc` and are best effort on macOS; the board server uses `fcntl` and does not run on native Windows (use WSL).

## How the kit finds its own files

- Skills reference support files as `${CLAUDE_SKILL_DIR}/../core/...`; install `core` together with the other skills (`start` warns if it is missing).
- Agents and shared files get no variable substitution: they use `<KIT>`, and the skill that spawns an agent passes `Kit root: <absolute path>` in the prompt.
- State commands use `${CLAUDE_PROJECT_DIR}` so they keep pointing at the project.
- Scripts run with `python3 -I`; modules next to them are imported by inserting the script folder into `sys.path` explicitly.
- One optional hook set (`hooks/hooks.json`: SessionStart, PreToolUse of the Agent tool, SubagentStart, SubagentStop, Stop) writes the session log's `agent_spawn`/`agent_end` events (agent, model, effort, skill, scope, round, duration, tokens; conventions §13) and feeds the board's live Agents panel through `dev_agent_hook.py`, which stores only ids, the agent type and the path of the subagent's own transcript in `.dev/run/agents.jsonl`; the board reads the `Scope:` line of the agent's prompt from that transcript to put it on its task card (conventions §13). It writes only inside a dev-kit project (`.dev/state.json` exists). Nothing breaks without it: where the environment does not run plugin hooks, no agent event is logged (since 3.0 the skills no longer log them), the board shows no live agent badges, and the session evaluation has skill durations but no agent durations or tokens per agent. The same handler sets the session title and a one-line banner with the next command on a new session (`autonomy.ui.title`), and at the end of each turn shows the notices `dev_state.py` queued in `.dev/run/notify.jsonl` (`autonomy.ui.notify`) as a chat line and an OSC 9 desktop notification.
- The status pane (`hooks/status-pane.tsx`, listed under `modules` in `hooks/hooks.json`) is a Claude Code function-hooks module: in a build that loads them it opens a pane beside the chat, at the start of a session inside a dev-kit project and only when the terminal has room, showing the phase, the current milestone's progress and gate, the Autopilot (whether `/dev-kit:autopilot` runs, since when, its round), the agents at work and the task or milestone each works on, its tasks grouped as Running (with their agents), Blocked, To do and Done, what needs the user (releases, hotfixes, questions, blocked tasks), issues, the other milestones and the next command. It never reads `.dev/` itself: it runs `dev_state.py --root <project> status --json --quiet-if-missing` and `dev_board.py --root <project> pane --json` (what runs now: ids only, never the board's token) through `$.process.run`, at session start, after each turn and every 5 s while the pane is open; the first only when the mtime or size of `state.json` or `open-questions.md` changed, the second when one of the run files it reads changed, or every 30 s (a process can end with no file changing). Keys in the pane: `m` current milestone or all, `d` show or hide done tasks, `a` show or hide the agents, `r` refresh; `/dev-kit-pane` opens or closes it. Nothing depends on it: a Claude Code without function hooks ignores `modules`, and the command hooks in the same file run as before. `.ts`/`.tsx` files are outside the lint's English check (`TEXT_SUFFIXES`), so keep the pane's strings in English by hand. Check it with `claude plugin validate`, `claude plugin test` and `tsc` (the tsconfig is in the header of the engine's `claude-code.d.ts`).
- The board is read-only: `dev_board.py serve` reads `.dev/` and writes only its own files in `.dev/run/` (`board.json`, `board.lock`, `board.log`, `board-config.json`); its only POST is `/api/shutdown` (token checked). It never starts Claude Code and records no decision: every Needs-you item shows the command that settles it in a session. After a plugin update the running server keeps the old code: it hashes every script and page asset (`code_id()`) and stops itself when they change on disk; `/dev-kit:board` then starts it again. The production health check is not run by the board: `autopilot` runs `dev_state.py prod-check --due` at the start of each milestone and `/dev-kit:status` when its interval passed (results in `.dev/run/prod-health.json`).
- The spog page (`/dev-kit:spog`, `dev_spog.py`) is the board's read-only server for every project at once. Its list is `~/.dev-kit/projects.json` (`DEV_KIT_HOME` moves `~/.dev-kit`; the tests that start a board set it to a throwaway folder so they never touch the real list): `dev_board.py start` registers the project (and never fails because of it), so does the skill when it runs inside a project, and only `forget` removes one. For each project it builds the board's own state (`build_state`, cached by the board's file signature and at most 30 s old) and derives the state of its card: **waiting** when anything needs the user (the same rules as the board's Needs you, plus a session waiting on a permission or a question), **running** when a skill run has no end, an agent works, a headless round runs or a session works on a turn, **idle** otherwise, each with since when. Sessions come from `.dev/run/sessions/<session>.json`, written by `dev_agent_hook.py` on UserPromptSubmit, PostToolUse, Notification (`permission_prompt`, `elicitation_dialog`), PermissionRequest, PreToolUse of AskUserQuestion, the subagent events, Stop and SessionEnd; a session with no event for 12 h counts as closed, and a round child writes none. It listens on 127.0.0.1 only, its only POST is `/api/shutdown`, and it stops itself after a kit update like the board.
- A plugin cannot ship `settings.json`, so the spinner tips and the status line are written by `dev_ui.py` to the project's `.claude/settings.local.json` (added to `.git/info/exclude` when git does not ignore it yet). Ownership is by marker: tips starting with `dev-kit: ` and a `statusLine` whose command runs `dev_statusline.py`; nothing else in the file is touched, and a status line of the user's own is never replaced. The command holds the absolute script path (settings do not expand `${CLAUDE_PLUGIN_ROOT}`); `start` runs `dev_ui.py repair` so a plugin update does not leave it pointing at an old version. Project and local settings accept only plain-string spinner tips (no id, cooldown or label), which is why the prefix marks them.
- State changes are transactional (conventions §20): `main()` runs every command listed in `MUTATING` (dev_state.py) inside `Store.transaction()` — an `fcntl` lock on `.dev/run/state.lock`, a fresh load, edits staged with `Store.stage()` / read back with `Store.read_text()`, and a commit that writes temp files, a `run/txn.json` journal, then the renames (`state.json` last). A new mutating command must be added to `MUTATING`; a new writer of an artifact that must agree with the state must use `store.stage()`, never `write_text`. `store.log()` and `store.event()` are queued until the commit. Tests pin the clock with `DEV_KIT_NOW`.
- The project phase is derived, not stored: `dev_state.lifecycle()` reads artifacts and `stale_report()`, reviews, milestones and gates, the issue queue and `state.releases`, and returns the phase, the step, each phase's state and the next release. `next_command()` and the board build on it; `Store.save()` caches `phase`/`step`/`reopened` for readers that load `state.json` directly; `migrate_legacy_phase()` converts the straight-line phases of kits before 1.30 on load. A skill moves the lifecycle only by leaving its normal trace (`artifact mark`, `review`, `gate`, `release-record`), so there is no phase to forget or set wrong.
- Claude Code's prompt suggestion (greyed-out, Tab or Right arrow) cannot be set by a plugin; it is predicted from the conversation. Every skill ends its report with the next command on the last line (conventions §15); in an interactive run that the user started, it first asks "Do you want to start <command>?" (Yes runs it, No leaves the line), never in autopilot, a round child or `claude -p`. And `dev_state.py status --next` computes it the same way for the status line and the banner.

## Frontmatter

Skills use `argument-hint` and `disable-model-invocation`, which Claude Code accepts. Uploads to claude.ai and to the API accept only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`; for such uploads remove the other two fields (write-oriented skills may then be triggered automatically). Agents must declare `model` (haiku | sonnet | opus), `effort` and `color` (red | blue | green | yellow | purple | orange | pink | cyan: Claude Code shows it, and the board uses the same color for the agent).

## Language

Every file of the kit is in English. Skills translate at display time into the user's language (tips, help, reports). The lint rejects non-English text; the only exceptions are listed in `ALLOW_NON_ENGLISH` in `lint_suite.py` (language examples, the Portuguese e2e scenario and the board's pt-BR catalog).

The board is the one part that ships translated text. Its catalogs are `shared/board/i18n/<language>.json` (`{"language", "strings", "plurals"}`), keyed by the English text with `{name}` values (`"{n} tasks left"`). In `board.js`, every visible string goes through `tr("English text", {vars})`; a string defined at module level (a map of labels) is marked `N_("...")` and read through `tmap(...)`, which translates on access; counted nouns use `plural(n, "task")` with the noun's `one`/`other` forms under `plurals`. In `index.html`, static text carries `data-i18n` (or `data-i18n-title`, `data-i18n-aria-label`, `data-i18n-placeholder`). Adding text means adding its key to `en.json` (the value equals the key) and to every other catalog; `test_v3_board.py` (TestBoardText) fails on any visible string outside `tr()`/`N_()`, on a key missing from `en.json`, and on a key of `en.json` missing from another catalog. The board picks the project's `language` on first load, and the menu's Language entry overrides it per browser.

## Documentation

- Hand-written: `README.md`, `docs/getting-started.md`, `docs/stages.md`, `docs/concepts.md`, `docs/troubleshooting.md`, this page, `docs/e2e-checklist.md`.
- Generated from `skills/core/shared/help.json` and the frontmatter: `docs/skills.md`, `docs/agents.md`, `docs/recipes.md`, `docs/glossary.md`. Never edit them by hand.
- Adding or changing a skill: add or update its entry in `help.json` (category, one_line, when, args, examples, produces, related), then:

```bash
python3 -I skills/core/scripts/dev_docs.py build
```

The lint runs `dev_docs.py check`, which fails if a skill has no catalog entry, the catalog names a skill that does not exist, an example does not use its own skill, or a generated doc is stale.

- Flow diagram: `docs/dev-kit-flow.svg` is plain SVG edited by hand: a `viewBox` and no fixed size, text as `<text>`, no embedded image, colours as CSS classes with a dark variant in its `<style>` (the test `test_v3_docs.py` checks this). Keep it in step with the lifecycle in `concepts.md`.
- Board screenshots (`.github/assets/dev-kit-board*.png`, `docs/images/board-*.png`) come from the real board fed by a fictional project, Larder, with made-up data. To refresh them: `python3 -I docs/demo/build_demo.py /tmp/demo/larder` (builds the project through `dev_state.py` commands), show its Autopilot as running with `python3 -I docs/demo/autopilot_running.py /tmp/demo/larder`, start the board on it with `python3 -I skills/core/scripts/dev_board.py --root /tmp/demo/larder start --no-open --port 0`, then `node docs/demo/capture.js <url> <out dir>` with the `url` from `/tmp/demo/larder/.dev/run/board.json` (Playwright, 1440×1000 at 2×), and copy the PNGs into place (`board-construction*.png` become `.github/assets/dev-kit-board*.png`; the others go to `docs/images/`, and each must be embedded in `GET_STARTED.md`, `docs/getting-started.md` or `docs/stages.md`). Stop the board with `dev_board.py --root /tmp/demo/larder stop`.
- The Journey tab's screenshots need the session history a real project has: after `build_demo.py`, run `python3 -I docs/demo/journey_history.py /tmp/demo/larder` (skill runs, agents and a cost per milestone at the times of its log lines).
- Stress the board before a change to how it lays out lists, selectors or charts: `python3 -I docs/demo/stress/build_stress.py huge /tmp/stress/huge` builds a project with far more of everything (`onerel`: one release of 20 milestones; `huge`: 20 releases, 60 milestones, about 1,200 tasks, 60 questions, 120 issues, 16 implementers at work; `text`: very long names, unbroken words, emoji and CJK). Serve the board on it with `python3 -I skills/core/scripts/dev_board.py --root /tmp/stress/huge serve --port 47002 --idle-min 0` (the server stops by itself when a kit file changes on disk: start it again after an edit), then `node docs/demo/stress/stress.js http://127.0.0.1:47002/ /tmp/stress/out huge --full --root /tmp/stress/huge`. It screenshots every screen at 1440, 1280 (dark), 1024 and 390 pixels wide and writes `huge-report.json`: the screens that scroll sideways, what spills out of its box, page errors, the size of `/api/state`, and the main-thread time of five live updates. The 3.14.0 targets: no sideways scroll at 1024 and up, no spill, no error, `/api/state` under 200 KB compressed and updates near 50 ms of main-thread time on `huge` (3.14.0 measured 35 KB and 55–75 ms). Corner badges (absolutely positioned) are left out of the spill check.

## Verification

Run from `.claude/plugins/dev-kit/`:

```bash
python3 -I skills/core/tests/lint_suite.py
python3 -I -m unittest discover -s skills/core/tests -v
```

The lint checks frontmatter, references to support files, `<KIT>` use in agents, agent models, the reviewer ↔ score dimension mapping, English-only text and the generated docs, plus (since 1.12.0) that every script command quoted in the markdown exists with its flags, that `help.json` args match each `argument-hint`, that counts and section ranges in the prose are right, that every skill has a telemetry stage and the feedback areas listed in conventions §13 match the script, that `conventions.md §N` references exist, and that no skill tells the model to invoke a skill marked `disable-model-invocation`. One test copies only `skills/` and `agents/` elsewhere and runs the commands embedded in the skills. Manual end-to-end script: [e2e-checklist](e2e-checklist.md).
