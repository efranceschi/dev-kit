# Architecture — {{project_name}}

> Purpose: the technical shape of the system so tasks can be implemented without re-deciding. Derived from `brief.md`, `prd.md` and stack detection on {{date}}. Status: draft | approved.

## 1. Stack decision
| Layer | Choice | Version | Why (ADR) |
|---|---|---|---|
| Language | | | ADR-001 |
| Framework | | | |
| Database / ORM | | | |
| Auth | | | |
| Testing | | | |
| Lint / format | | | |
| Package manager / runtime | | | |
| Hosting / CI | | | |

Detected from: {{detected_from}} (or "greenfield, chosen"). Existing projects: mark each row `as-built` (link the `source: discovered` ADR) or `planned` (new, its own ADR); if the project already has an architecture document, link it here and record only what changes.

## 2. System context (C4 level 1–2)
```mermaid
flowchart LR
  user([User]) --> web[Web app]
  web --> api[API]
  api --> db[(Database)]
  api --> ext[External service]
```

## 3. Repository structure
```
src/
  ...
tests/
```
Module boundaries and what may import what.

## 4. Data model
```mermaid
erDiagram
  USER ||--o{ ITEM : owns
```
Per entity: fields, types, constraints, indexes, soft-delete/retention rules (from brief block 4).

### Data sources
| source | what it provides | coverage (regions, period, share of the universe) | latency / freshness | quotas | how verified |
|---|---|---|---|---|---|

Data invariants: `{{checks.sql or tests/data_invariants.*}}` holds the checks the data ACs promise (row counts, sums, no orphans), maintained by the tasks that load data and run by `data-reviewer`.

## 5. Contracts
- API style (REST/GraphQL/RPC), versioning, error format, pagination.
- Endpoint or operation inventory (method, path, auth, request/response summary, ACs served).
- Events/jobs, if any.

## 6. Cross-cutting concerns
Auth & permissions model · validation strategy · error handling & logging · configuration & secrets (env var names) · i18n · accessibility baseline · performance budget · security controls (OWASP mapping).

## 7. Environments and deployment
dev / staging / prod, how each is run, migrations strategy, CI pipeline steps.
Production (if `production.when` is not `none`): method and host · install command (with dry-run if any) · migrate command · rollback command · backup location · smoke checks · prerequisites (name → how it is provided; never the value).
Local preview (if `local_deploy` is on): build + start command, port, bind address `127.0.0.1`, smoke check (URL or example command), stop command.

### Exclusive resources and environment limits
| resource | why exclusive (one user at a time, quota, single session) | lock name (`dev_state.py lock`) | limits (parallelism, rate, latency) |
|---|---|---|---|

Agents take the lock before using a listed resource and release it after; `implement --parallel` never runs two tasks that need the same one at once.

Performance scenarios: `{{.dev/qa/perf-scenarios.md}}` lists the fixed queries, endpoints and parameters `performance-auditor` measures each round (cold and warm), with their targets.

Long jobs (backfills, imports, pipelines) with how to tell they finished: QA starts the environment auditors only after them (`qa` §2).

## 8. Testing strategy and commands (summary; details in `qa/test-plan.md`)
Pyramid per layer, tools, what must be e2e, coverage target.

Each Command cell holds one command in backticks, or `n/a`; any reason (no type checker, stdlib only) goes in this paragraph, never in the cell: the kit runs the cells (`dev_state.py arch-verify` checks them). Run them with the project's own interpreter or tool runner when it has one (`.venv/bin/python -m pytest`, `npx`, `poetry run`), never the system `python3` that lacks the package; the `e2e` cell is the runner alone (the milestone's `exit_check` adds the test).

| Purpose | Command |
|---|---|
| install dependencies | |
| run (dev) | |
| test (full suite) | |
| lint / format check | |
| type-check | |
| build | |
| e2e | |
| test (unit only) | |
| test (integration only), if separate | |
| data smoke (new tables have rows, jobs report ok), if the product loads data | |
| QA screenshots (`qa:shots`, `shared/templates/qa-harness.md`) | |
| QA accessibility scan (`qa:a11y`) | |

Integration paths (what invalidates a recorded integration run, for `dev_state.py tests lookup --paths`): e.g. `src/db,migrations,src/api`.

**QA access** (how visual, a11y and usability auditors see screens behind a login, never with production credentials): seed user or local read token created by `<command>`, read from env var `<NAME>` in the local `.env` (the name only, never the value, goes into prompts and docs); or "mocks only" when the harness serves every screen with mocked data.

Skills and agents run exactly these commands (`implement`, `qa`, `test`, `release`, `resource-isolation.md`). Existing projects: copy them from `discovery.md` §3–4.

## 9. Open points
Items delegated to implementation time (category + where the decision will be logged).
