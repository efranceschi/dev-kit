"""Tests for dev_state.py qa-close (3.29.0): one deterministic command closes a QA round. Run: python3 -I -m unittest discover -s tests"""
from __future__ import annotations

import json
import unittest

from test_dev_state import Base


def raw(**kw) -> dict:
    return {"verdict": "fail", "findings": [], **kw}


class TestQaClose(Base):
    def setUp(self) -> None:
        super().setUp()
        self.init_with_plan()
        self.qa = self.root / ".dev" / "qa" / "M1"
        (self.qa / "raw").mkdir(parents=True)
        (self.root / "src" / "auth").mkdir(parents=True)
        for f in ("validate.ts", "LoginForm.tsx", "session.ts"):
            (self.root / "src" / "auth" / f).write_text(f"// {f}\n", encoding="utf-8")

    def put(self, name: str, data: dict) -> None:
        (self.qa / "raw" / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")

    def close(self, *extra: str, expect: int | None = None) -> dict:
        proc = self.run_state("qa-close", "M1", "--round", "1", "--json", *extra, expect=expect)
        return json.loads(proc.stdout)

    def round_one(self) -> None:
        self.put("code-reviewer", raw(auditor="code-reviewer", findings=[
            {"id": "F-001", "severity": "high", "title": "Empty password accepted", "file": "src/auth/validate.ts", "line": 4,
             "evidence": "validate('') returns true", "verify_by": "npm test -- -t empty_password"}],
            facts=[{"text": "validate.ts is pure", "evidence": "src/auth/validate.ts:1", "files": ["src/auth/validate.ts"]}]))
        self.put("test-auditor", raw(auditor="test-auditor", verdict="pass", findings=[
            {"id": "F-001", "severity": "medium", "title": f"Weak assertion {i}", "file": "src/auth/LoginForm.tsx", "line": i,
             "effort": "L" if i == 1 else "S", "verify_by": "npm test"} for i in range(1, 4)]))
        self.put("security-auditor", raw(auditor="security-auditor", verdict="pass", findings=[
            {"id": "F-001", "severity": "high", "title": "Old token in history", "file": "src/auth/session.ts", "legacy": True}]))
        self.put("spec-tracer", raw(auditor="spec-tracer", verdict="pass"))

    def test_stops_for_invalid_results_then_records_a_placeholder(self) -> None:
        self.put("code-reviewer", {"auditor": "code-reviewer"})
        out = self.close(expect=2)
        self.assertEqual(out["invalid"][0]["file"], "code-reviewer.json")
        out = self.close("--placeholder-invalid", "--no-challenges", expect=1)
        self.assertEqual(out["placeholders"], ["code-reviewer.json"])
        self.assertTrue(any("no parsable result" in b for b in out["blocking"]))

    def test_stops_for_challenges_owed(self) -> None:
        self.round_one()
        out = self.close(expect=4)
        self.assertEqual(out["challenge"], ["F-001"])
        self.assertNotIn("fix_tasks", out)

    def test_closes_the_round_idempotently(self) -> None:
        self.round_one()
        (self.qa / "plans").mkdir()
        self.run_state("ledger", "plan", "--prefix", "audit:code", "--files", "src/auth/validate.ts,src/auth/LoginForm.tsx",
                       "--save", ".dev/qa/M1/plans/audit-code.json", "--json")
        out = self.close("--no-challenges", expect=1)
        self.assertEqual(out["verdict"], "fail")
        self.assertEqual(len(out["facts"]["added"]), 1)
        self.assertEqual(len(out["legacy_issues"]), 1)
        self.assertTrue(any("security problem" in x for x in out["alerts"]))
        # tests is 76 < 80 with three mediums and no blocker: the cheapest one lifts it to 84
        self.assertEqual(len(out["fix_tasks"]["mediums_included"]), 1)
        self.assertEqual(len(out["fix_tasks"]["created"]), 2)
        self.assertEqual(out["ledger"], [{"prefix": "audit:code", "review": 2, "spot": 0, "reuse": 0}])
        rec = lambda f: json.loads(self.run_state("ledger", "get", f"audit:code:{f}").stdout)["result"]  # noqa: E731
        self.assertEqual(rec("src/auth/validate.ts"), "findings")                     # the high finding is there
        self.assertEqual(rec("src/auth/LoginForm.tsx"), "ok")
        tables = (self.qa / "report-tables.md").read_text(encoding="utf-8")
        self.assertIn("## Nota de qualidade", tables)                                  # the project is in pt-BR
        self.assertIn("npm test -- -t empty_password", tables)
        self.assertIn("Old token in history", tables)
        again = self.close("--no-challenges", expect=1)                                 # nothing twice
        self.assertEqual(again["facts"]["added"], [])
        self.assertEqual(again["fix_tasks"]["created"], [])
        self.assertEqual(again["legacy_issues"], out["legacy_issues"])
        st = self.state()
        self.assertEqual(sum(1 for t in st["tasks"].values() if t.get("type") == "fix"), 2)


    def test_challenges_start_per_auditor_before_the_round_closes(self) -> None:
        self.round_one()
        out = json.loads(self.run_state("qa-challenges", "M1", "--auditor", "code-reviewer", "--json").stdout)
        self.assertEqual([o["finding"] for o in out["owed"]], ["code-reviewer:F-001"])
        self.assertEqual(json.loads(self.run_state("qa-challenges", "M1", "--auditor", "security-auditor", "--json").stdout)["owed"], [])
        ch = self.qa / "challenges" / "code-reviewer-F-001.json"
        ch.parent.mkdir(parents=True)
        ch.write_text(json.dumps({"finding": "code-reviewer:F-001", "verdict": "agree", "challenger": "test-auditor",
                                  "model": "sonnet", "evidence": "ran validate('') and it returned true"}), encoding="utf-8")
        self.run_state("challenge", "record", "M1", "--from", str(ch))
        self.assertEqual(json.loads(self.run_state("qa-challenges", "M1", "--auditor", "code-reviewer", "--json").stdout)["owed"], [])
        out = self.close(expect=1)                                                      # nothing owed: the round closes
        self.assertNotIn("challenge", out)
        self.assertEqual(len(out["fix_tasks"]["created"]), 2)

if __name__ == "__main__":
    unittest.main()
