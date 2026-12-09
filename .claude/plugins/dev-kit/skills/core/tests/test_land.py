"""dev-kit 3.30: `land` integrates a delegated task in one command, `slot open --worktree` links the installed
dependencies, `selfcheck` lists the ACs no test names. Run: python3 -I -m unittest discover -s tests -p test_land.py"""
from __future__ import annotations

from pathlib import Path

from test_worktree_isolation import Base

ARCH = """# Architecture

## 8. Commands
| Purpose | Command |
|---|---|
| lint | `sh -c 'test -f src/a.py'` |
| type-check | `{typecheck}` |
"""


class TestLand(Base):
    def arch(self, typecheck: str = "true") -> None:
        (self.dev / "architecture.md").write_text(ARCH.format(typecheck=typecheck), encoding="utf-8")

    def delegate(self) -> Path:
        self.ds("start", "T-001")
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        wt = Path(self.slot(1)["worktree"])
        (wt / "src" / "a.py").write_text("a = 2  # AC-1\n", encoding="utf-8")
        return wt

    def test_lands_a_task_in_one_command_and_is_safe_to_run_again(self) -> None:
        self.arch(typecheck="false")
        wt = self.delegate()
        out = self.ds("land", "T-001", "--summary", "step one", expect=3).stdout   # the type-check fails: nothing committed
        self.assertIn("typecheck failed", out)
        self.assertEqual(self.state()["tasks"]["T-001"]["status"], "in_progress")
        self.arch(typecheck="true")
        self.git("add", "-A", "--", ".dev")
        out = self.ds("land", "T-001", "--summary", "step one", "--body", "AC-1 covered").stdout
        self.assertIn("lint: ok", out)
        self.assertIn("typecheck: ok", out)
        self.assertIn("[T-001] feat: step one", out)
        self.assertIn("T-001: done", out)
        self.assertIn("full suite", out)
        t = self.state()["tasks"]["T-001"]
        self.assertEqual(t["status"], "done")
        self.assertEqual(t["commit"], self.git("rev-parse", "HEAD"))
        self.assertEqual((self.root / "src" / "a.py").read_text(encoding="utf-8"), "a = 2  # AC-1\n")
        self.assertFalse(wt.exists())                                                  # integrated: worktree removed
        self.ds("land", "T-001", expect=1)                                              # already done

    def test_refuses_an_edit_to_the_shared_changelog(self) -> None:
        self.arch()
        (self.root / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
        self.git("add", "CHANGELOG.md")
        self.git("commit", "-qm", "changelog")
        self.ds("start", "T-001")
        rec = self.ds("slot", "open", "1", "--task", "T-001", "--worktree", "--allow", "CHANGELOG.md").stdout
        self.assertIn("worktree", rec)
        wt = Path(self.slot(1)["worktree"])
        (wt / "CHANGELOG.md").write_text("# Changelog\n- T-001\n", encoding="utf-8")
        out = self.ds("land", "T-001", expect=6).stdout
        self.assertIn("changelog.d/T-001.md", out)


    def test_holds_while_the_suite_is_red_or_running(self) -> None:
        self.arch()
        self.delegate()
        self.ds("tests", "record", "--kind", "all", "--passed", "3", "--failed", "2", "--command", "pytest")
        self.assertIn("is red with 2 failing", self.ds("land", "T-001", expect=9).stdout)
        self.assertIn("red", self.state()["tasks"]["T-001"]["land_held"]["reason"])           # the board shows it waiting
        self.ds("tests", "record", "--kind", "all", "--passed", "5", "--failed", "0", "--command", "pytest")
        self.git("add", "-A", "--", ".dev")
        self.assertIn("T-001: done", self.ds("land", "T-001", "--summary", "step one").stdout)
        self.assertNotIn("land_held", self.state()["tasks"]["T-001"])

class TestWorktreeDeps(Base):
    def test_links_installed_dependencies_when_ignored(self) -> None:
        (self.root / "node_modules").mkdir()
        (self.root / ".gitignore").write_text("node_modules\n", encoding="utf-8")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore")
        self.ds("start", "T-001")
        out = self.ds("slot", "open", "1", "--task", "T-001", "--worktree").stdout
        self.assertIn("node_modules linked from the Project root", out)
        self.assertTrue((Path(self.slot(1)["worktree"]) / "node_modules").is_symlink())

    def test_a_slash_rule_gets_the_link_ignored_through_info_exclude(self) -> None:
        (self.root / "node_modules").mkdir()
        (self.root / ".gitignore").write_text("node_modules/\n", encoding="utf-8")   # a trailing slash misses a symlink
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore")
        self.ds("start", "T-001")
        out = self.ds("slot", "open", "1", "--task", "T-001", "--worktree").stdout
        wt = Path(self.slot(1)["worktree"])
        self.assertIn("node_modules linked", out)                                     # 3.41.0: made ignored, not dropped
        self.assertTrue((wt / "node_modules").is_symlink())
        self.assertEqual(self.git("status", "--porcelain", cwd=wt), "")

    def test_does_not_link_what_git_would_commit(self) -> None:
        (self.root / "node_modules").mkdir()
        (self.root / ".gitignore").write_text("!node_modules\n", encoding="utf-8")   # the project wants it tracked
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore")
        self.ds("start", "T-001")
        out = self.ds("slot", "open", "1", "--task", "T-001", "--worktree").stdout
        self.assertIn("git would commit a link", out)
        self.assertFalse((Path(self.slot(1)["worktree"]) / "node_modules").exists())


class TestSelfcheck(Base):
    def test_lists_the_acs_no_test_names(self) -> None:
        self.ds("start", "T-001")
        self.ds("slot", "open", "1", "--task", "T-001", "--worktree")
        wt = Path(self.slot(1)["worktree"])
        out = self.ds("selfcheck", "T-001", expect=1).stdout
        self.assertIn("missing AC-1", out)
        (wt / "tests").mkdir()
        (wt / "tests" / "test_a.py").write_text("def test_ac_1_step_one_works():  # AC-1\n    pass\n", encoding="utf-8")
        out = self.ds("selfcheck", "T-001").stdout
        self.assertIn("1 of 1 AC(s) named in a test", out)
