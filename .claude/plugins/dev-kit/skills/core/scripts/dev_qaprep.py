"""Deterministic preparation of a QA round (qa §1-§2), used by dev_state.py `qa-plan`, `audit-brief`, `qa-baseline`
and `hard-floor run`: which auditors run and why (the selection table of the qa skill), the checklist and context
files of each one's ledger plan (conventions.md §18), the commands of architecture.md §8 a baseline runs, the secret
scan of checklists/security-secrets.md and the dependency audit of the hard floor (conventions.md §7).

Standard library only; no state is written here (dev_state.py records everything)."""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script dir
import dev_score as score  # noqa: E402

KIT = Path(__file__).resolve().parents[1]

ALWAYS = ("code-reviewer", "security-auditor", "test-auditor", "spec-tracer", "ops-reviewer")
OPTIONAL = ("data-reviewer", "deps-auditor", "performance-auditor", "a11y-auditor", "visual-reviewer", "copy-reviewer")
UI_AUDITORS = ("a11y-auditor", "visual-reviewer", "copy-reviewer")
# the release audit (release §4): the full sweep of the next release, in this order
RELEASE_AUDITORS = ("spec-tracer", "security-auditor", "ops-reviewer", "deps-auditor", "data-reviewer", "performance-auditor",
                    "docs-reviewer")
HEAVY = frozenset({"test-auditor", "a11y-auditor", "visual-reviewer", "performance-auditor"})
# the environment auditors start after the baseline (they read its runs); the static ones start at once (qa §2)
ENVIRONMENT = frozenset({"test-auditor", "performance-auditor", "visual-reviewer", "a11y-auditor", "data-reviewer"})
ALIASES = {"code": "code-reviewer", "security": "security-auditor", "tests": "test-auditor", "spec": "spec-tracer",
           "ops": "ops-reviewer", "data": "data-reviewer", "deps": "deps-auditor", "perf": "performance-auditor",
           "a11y": "a11y-auditor", "visual": "visual-reviewer", "copy": "copy-reviewer"}
CHECKLISTS = {"code-reviewer": ["code-review.md"], "security-auditor": ["owasp-top10.md", "security-secrets.md"],
              "test-auditor": ["test-pyramid.md"], "spec-tracer": [], "ops-reviewer": ["operations.md"],
              "data-reviewer": ["data-review.md"], "deps-auditor": ["dependencies.md"],
              "performance-auditor": ["performance.md"], "a11y-auditor": ["wcag-2.2-aa.md"],
              "visual-reviewer": ["visual-review.md"], "copy-reviewer": ["copy-review.md"]}
# conventions.md §18 table: the context of an auditor pass over a file, besides its checklist
CONTEXT = {"code-reviewer": [".dev/architecture.md"], "data-reviewer": [".dev/architecture.md"],
           "ops-reviewer": [".dev/architecture.md"], "spec-tracer": [".dev/prd.md", ".dev/plan.md"],
           "test-auditor": [".dev/prd.md", ".dev/plan.md"], "a11y-auditor": [".dev/ui-spec.md", ".dev/ux-flows.md"],
           "visual-reviewer": [".dev/ui-spec.md", ".dev/ux-flows.md"], "copy-reviewer": [".dev/ui-spec.md", ".dev/ux-flows.md"]}

PERF_FILE = re.compile(r"(^|/)(api|routes?|controllers?|handlers?|endpoints?|pages|views|queries|jobs?|workers?|cron|"
                       r"resolvers?|graphql|services?)/|\.(sql|graphql)$")
PERF_TARGET = re.compile(r"(?i)\b(p9[59]|latency|throughput|ttfb|lcp|inp|response time|requests? per second|rps|"
                         r"performance (target|budget|requirement)s?)\b")
DB_TEXT = re.compile(r"(?i)\b(postgres(ql)?|mysql|mariadb|sqlite|mongo(db)?|redis|dynamodb|prisma|sqlalchemy|"
                     r"alembic|migrations?|database|orm)\b")


def auditor_name(x: str) -> str | None:
    x = x.strip()
    return ALIASES.get(x) or (x if x in ALWAYS + OPTIONAL else None)


def select(changed: list[str], *, first_new: bool, brownfield: bool, has_db: bool, has_ui: bool, perf_targets: bool,
           only: list[str] | None = None) -> tuple[list[dict], list[dict]]:
    """(selected, skipped): each {"agent", "why"}. The table of qa §1.3, evaluated on the changed files."""
    def hits(dim: str) -> list[str]:
        pat = score.DIMENSION_FILES.get(dim)
        return [c for c in changed if pat and re.search(pat, c)]

    if only:
        want = []
        for x in only:
            n = auditor_name(x)
            if n is None:
                raise ValueError(f"unknown auditor {x!r} in --only (use {', '.join(sorted(ALIASES))})")
            want.append(n)
        want = list(dict.fromkeys(want))
        return ([{"agent": n, "why": "--only"} for n in want],
                [{"agent": n, "why": "not in --only"} for n in ALWAYS + OPTIONAL if n not in want])
    sel = [{"agent": n, "why": "always"} for n in ALWAYS]
    if first_new:
        sel[-1]["why"] = "always (light: first milestone of a new project)"
    skipped = []
    first = first_new and not brownfield
    data = hits("data")
    if not has_db:
        skipped.append({"agent": "data-reviewer", "why": "no database in the project"})
    elif data or first:
        sel.append({"agent": "data-reviewer", "why": f"{len(data)} schema, migration, model or query file(s) changed" if data
                    else "first milestone of a new project"})
    else:
        skipped.append({"agent": "data-reviewer", "why": "no schema, migration, model or query file changed"})
    deps = hits("dependencies")
    if deps or first:
        sel.append({"agent": "deps-auditor", "why": f"{len(deps)} manifest or lockfile(s) changed" if deps
                    else "first milestone of a new project"})
    else:
        skipped.append({"agent": "deps-auditor", "why": "no manifest or lockfile changed"})
    perf = [c for c in changed if PERF_FILE.search(c)]
    if perf or perf_targets:
        sel.append({"agent": "performance-auditor", "why": f"{len(perf)} endpoint, page, query or job file(s) changed" if perf
                    else "the brief or PRD has performance targets"})
    else:
        skipped.append({"agent": "performance-auditor", "why": "no endpoint, page, query or job changed and no performance target"})
    for n, dim in (("a11y-auditor", "a11y"), ("visual-reviewer", "visual"), ("copy-reviewer", "copy")):
        h = hits(dim)
        if not has_ui:
            skipped.append({"agent": n, "why": "the product has no UI"})
        elif h:
            sel.append({"agent": n, "why": f"{len(h)} UI file(s) changed"})
        else:
            skipped.append({"agent": n, "why": "no UI file changed"})
    return sel, skipped


def checklist_paths(agent: str) -> list[str]:
    return [str(KIT / "shared" / "checklists" / c) for c in CHECKLISTS.get(agent, [])]


def has_ui(root: Path, tracked: list[str]) -> bool:
    if (root / ".dev" / "ui-spec.md").exists():
        return True
    pat = re.compile(score.DIMENSION_FILES["visual"])
    return any(pat.search(f) for f in tracked if not f.startswith(".dev/"))


def has_db(root: Path, tracked: list[str]) -> bool:
    arch = root / ".dev" / "architecture.md"
    if arch.exists() and DB_TEXT.search(arch.read_text(encoding="utf-8", errors="replace")):
        return True
    pat = re.compile(score.DIMENSION_FILES["data"])
    return any(pat.search(f) for f in tracked if not f.startswith(".dev/"))


def perf_targets(root: Path) -> bool:
    for name in ("brief.md", "prd.md"):
        p = root / ".dev" / name
        if p.exists() and PERF_TARGET.search(p.read_text(encoding="utf-8", errors="replace")):
            return True
    return False


NA_CELL = re.compile(r"(n/?a|none|-|—|–)(?:$|[\s(:;,.—–-].*)", re.I | re.S)


def is_na_cell(cell: str) -> bool:
    """A §8 cell that means "no command": empty, or n/a, none or a dash, alone or followed by a reason
    (`n/a (no type checker)`, `none — stdlib only`). Such a cell is never run (3.32.0)."""
    c = str(cell or "").strip().strip("`").strip()
    return not c or bool(NA_CELL.fullmatch(c))


def cell_command(cell: str) -> str:
    """The command of a §8 cell: the first backticked part when the cell has one (a note may follow it), else the
    cell itself unquoted (3.32.0: `sh smoke.sh` (AC-8) used to run with the note glued on)."""
    c = str(cell or "").strip()
    m = re.search(r"`([^`]+)`", c)
    return (m.group(1) if m and not is_na_cell(c) else c.strip("`")).strip()


def arch_rows(root: Path) -> list[tuple[str, str]]:
    """(purpose, command) rows of architecture.md §8, commands unquoted; empty/n-a rows left out."""
    p = root / ".dev" / "architecture.md"
    text = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    m = re.search(r"^## 8\b.*$", text, flags=re.M)
    if not m:
        return []
    body = text[m.end():]
    nxt = re.search(r"^## ", body, flags=re.M)
    body = body[:nxt.start()] if nxt else body
    out = []
    for ln in body.splitlines():
        if not ln.strip().startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[1] or set(cells[1]) <= set("-: ") or cells[0].lower() == "purpose":
            continue
        cmd = cell_command(cells[1])
        if not is_na_cell(cells[1]) and cmd:
            out.append((cells[0], cmd))
    return out


def arch_command(root: Path, kind: str) -> str | None:
    """The first §8 command whose purpose names the kind: test (the full suite), e2e, smoke."""
    pats = {"test": r"^(full\s+)?(test|tests|test suite|suite)\b(?!.*\be2e\b)", "e2e": r"\be2e\b|end[- ]to[- ]end",
            "smoke": r"\bsmoke\b"}
    for k, v in arch_rows(root):
        if re.search(pats[kind], k, re.I):
            return v
    return None


GRACE_S = 30  # SIGTERM first, SIGKILL this long after: the command's traps run and remove their locks (3.41.0)
BEAT_S = 60  # a running command reports itself this often, so a job's log is never silent for hours
TAIL_LINES = 60


def run(cmd: str, cwd: Path, timeout: float | None, log: Path | None = None, beat=None, env: dict | None = None) -> dict:
    """Run one shell command in its own process group: {"status": pass|fail|timeout, "exit", "tail" (last lines),
    "command", "duration_s"[, "log"]}. Its whole output goes to `log` when given (kept), else to a scratch file.
    Past `timeout` the group gets SIGTERM, then SIGKILL GRACE_S later: subprocess.run's SIGKILL of the shell alone
    skipped its traps and left a mkdir lock behind that every later command waited on (3.41.0). `beat(elapsed_s)` is
    called every BEAT_S while it runs."""
    own = log is None
    if own:
        fd, lp = tempfile.mkstemp(prefix="dev-kit-run-", suffix=".log")
        os.close(fd)
        log = Path(lp)
    else:
        log.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    timed_out = False
    try:
        with open(log, "wb") as out:
            proc = subprocess.Popen(["sh", "-c", cmd], cwd=str(cwd), stdout=out, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, start_new_session=True, env=env)
            next_beat = BEAT_S
            while True:
                try:
                    proc.wait(timeout=1.0)
                    break
                except subprocess.TimeoutExpired:
                    pass
                el = time.monotonic() - t0
                if beat and el >= next_beat:
                    next_beat += BEAT_S
                    try:
                        beat(el)
                    except Exception:  # noqa: BLE001 - a report never stops the command
                        pass
                if timeout and el >= timeout:
                    timed_out = True
                    with contextlib.suppress(OSError):
                        os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(timeout=GRACE_S)
                    except subprocess.TimeoutExpired:
                        with contextlib.suppress(OSError):
                            os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
                    break
    except OSError as e:
        return {"status": "fail", "exit": None, "command": cmd[:300], "tail": str(e)[:2000], "duration_s": 0}
    dur = round(time.monotonic() - t0, 1)
    try:
        lines = log.read_text(encoding="utf-8", errors="replace").strip().splitlines()
    except OSError:
        lines = []
    if own:
        with contextlib.suppress(OSError):
            log.unlink()
    tail = "\n".join(lines[-TAIL_LINES:])[-6000:]
    if timed_out:
        res = {"status": "timeout", "exit": None, "command": cmd[:300], "duration_s": dur,
               "tail": (tail + "\n" if tail else "") + f"passed {timeout}s: SIGTERM to its process group, SIGKILL {GRACE_S}s later"}
    else:
        res = {"status": "pass" if proc.returncode == 0 else "fail", "exit": proc.returncode, "command": cmd[:300],
               "tail": tail, "duration_s": dur}
    if not own:
        res["log"] = str(log)
    return res


# --------------------------------------------------------------------------- secret scan (checklists/security-secrets.md)

SECRET_PATTERNS = [
    ("aws access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP |DSA )?PRIVATE KEY-----")),
    ("stripe live key", re.compile(r"sk_live_[0-9a-zA-Z]{10,}")),
    ("api key (sk-)", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("github token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36}")),
    ("slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
]
# hints for security-auditor, never a hard-floor failure: a literal assigned to a secret-looking name
SECRET_HINT = re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']")
SKIP_FILE = re.compile(r"(^|/)(node_modules|vendor|\.git|\.dev|dist|build|\.venv|venv)/|\.(lock|min\.js|map|png|jpe?g|gif|"
                       r"ico|pdf|woff2?|ttf|zip|gz)$|(^|/)\.env\.example$")


def secret_scan(root: Path, files: list[str], changed: set[str] | None) -> dict:
    """Scan tracked files for the high-signal patterns. `changed` (existing projects: files changed since the
    baseline) splits hits into new ones (the check fails) and legacy ones (security-auditor reports them as legacy).
    Returns {"hits": [{"file", "line", "kind"}], "legacy": [...], "hints": n, "history": n, "env_committed": [...]}."""
    hits, legacy, hints = [], [], 0
    for rel in files:
        if SKIP_FILE.search(rel):
            continue
        p = root / rel
        try:
            if not p.is_file() or p.is_symlink() or p.stat().st_size > 1_000_000:
                continue
            data = p.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:4096]:
            continue
        text = data.decode("utf-8", errors="replace")
        for i, ln in enumerate(text.splitlines(), 1):
            for kind, pat in SECRET_PATTERNS:
                if pat.search(ln):
                    rec = {"file": rel, "line": i, "kind": kind}
                    (legacy if changed is not None and rel not in changed else hits).append(rec)
                    break
            else:
                if SECRET_HINT.search(ln):
                    hints += 1
    hist = 0
    try:
        r = subprocess.run(["git", "-C", str(root), "log", "--all", "--format=%H", "-S", "PRIVATE KEY", "--", "."],
                           capture_output=True, text=True, timeout=120)
        hist = len([x for x in r.stdout.splitlines() if x.strip()]) if r.returncode == 0 else 0
    except (OSError, subprocess.TimeoutExpired):
        pass
    env = [f for f in files if re.search(r"(^|/)\.env(\.[^/]*)?$", f) and not f.endswith((".example", ".sample", ".template"))]
    return {"hits": hits, "legacy": legacy, "hints": hints, "history": hist, "env_committed": env}


# --------------------------------------------------------------------------- dependency audit

LOCKFILES = {"node": ["package-lock.json", "pnpm-lock.yaml", "yarn.lock", "package.json"],
             "python": ["poetry.lock", "uv.lock", "Pipfile.lock", "requirements.txt", "pyproject.toml"],
             "rust": ["Cargo.lock", "Cargo.toml"], "go": ["go.sum", "go.mod"], "ruby": ["Gemfile.lock", "Gemfile"],
             "php": ["composer.lock", "composer.json"]}
AUDIT_COMMAND = {"npm audit": "npm audit --json", "pnpm audit": "pnpm audit --json", "yarn npm audit": "yarn npm audit --json",
                 "pip-audit": "pip-audit -f json", "safety": "safety check --json", "cargo audit": "cargo audit --json",
                 "govulncheck": "govulncheck ./...", "bundle audit": "bundle audit check", "composer audit": "composer audit --format=json"}
SEV_ORDER = ("critical", "high", "medium", "moderate", "low", "info")


def parse_audit(tool: str, res: dict, out_text: str) -> dict:
    """{"status": pass|fail, "severity", "detail"} from one dependency auditor's output; a tool that gives no
    severity fails as high when it reports any advisory (its exit code)."""
    counts: dict = {}
    try:
        data = json.loads(out_text) if out_text.strip().startswith(("{", "[")) else None
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict) and isinstance((data.get("metadata") or {}).get("vulnerabilities"), dict):  # npm, pnpm
        counts = {k: v for k, v in data["metadata"]["vulnerabilities"].items() if isinstance(v, int) and v and k != "total"}
    elif tool == "pip-audit" and isinstance(data, dict):
        n = sum(len(d.get("vulns") or []) for d in data.get("dependencies") or [] if isinstance(d, dict))
        counts = {"high": n} if n else {}
    elif tool == "cargo audit" and isinstance(data, dict):
        n = int((data.get("vulnerabilities") or {}).get("count") or 0)
        counts = {"high": n} if n else {}
    elif res["status"] == "fail":
        counts = {"high": 1}
    top = next((s for s in SEV_ORDER if counts.get(s)), None)
    detail = ", ".join(f"{counts[s]} {s}" for s in SEV_ORDER if counts.get(s))
    if top in ("critical", "high"):
        return {"status": "fail", "severity": top, "detail": f"{tool}: {detail}", "tool": tool}
    return {"status": "pass", "detail": f"{tool}: {detail}" if detail else f"{tool}: no advisory", "tool": tool}


def ecosystems(audit: dict) -> list[tuple[str, str | None, str | None]]:
    """(ecosystem, tool to run or None, suggestion) from dev_detect_stack.py --tools `audit`."""
    return [(eco, (v.get("available") or [None])[0], v.get("suggest")) for eco, v in sorted(audit.items())]


def lockfiles(root: Path, eco: str) -> list[str]:
    return [f for f in LOCKFILES.get(eco, []) if (root / f).exists()]


def which(cmd: str) -> bool:
    return bool(shutil.which(cmd.split()[0]))
