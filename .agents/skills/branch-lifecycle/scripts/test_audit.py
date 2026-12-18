"""Run with python3 -B test_audit.py. No GitHub or existing repository required."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from branch_audit import audit, github_prs
from worktree_audit import inventory


class AuditTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        isolated = {key: val for key, val in os.environ.items() if not key.startswith("GIT_")}
        isolated.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        env = patch.dict(os.environ, isolated, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.run_git("init", "-q", "-b", "main")
        self.run_git("config", "user.name", "Test")
        self.run_git("config", "user.email", "test@example.invalid")
        self.commit(".gitignore", "cache/\n")

    def run_git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def commit(self, name, content):
        (self.repo / name).write_text(content)
        self.run_git("add", "--", name)
        self.run_git("commit", "-qm", content.strip())

    def test_squash_and_followup(self):
        self.run_git("switch", "-qc", "topic")
        self.commit("one", "first")
        self.commit("two", "second")
        self.run_git("switch", "-q", "main")
        self.run_git("merge", "-q", "--squash", "topic")
        self.run_git("commit", "-qm", "squash")
        self.commit("three", "later")
        self.run_git("update-ref", "refs/remotes/origin/main", "HEAD")
        base = "refs/remotes/origin/main"
        result = {r["name"]: r for r in audit(self.repo, base)["branches"]}
        self.assertEqual(result["main"]["evidence"], "ancestor")
        self.assertEqual(result["topic"]["evidence"], "historical_tree")
        pr = {"headRefName": "topic", "headRefOid": result["topic"]["tip"], "state": "MERGED"}
        self.run_git("switch", "-q", "topic")
        self.commit("more work", "unique")
        before = self.run_git("show-ref")
        with patch("branch_audit.github_prs", return_value=[pr]):
            report = audit(self.repo, base, "owner/repo")
        row = next(r for r in report["branches"] if r["name"] == "topic")
        self.assertFalse(row["prs"][0]["exact_head"])
        self.assertEqual(row["different_paths"], ["more work"])
        self.assertEqual(row["evidence"], "review")
        self.assertEqual(before, self.run_git("show-ref"))

    def test_worktree_and_stash(self):
        path = self.root / "other tree"
        self.run_git("worktree", "add", "-q", "-b", "topic", path)
        self.run_git("worktree", "lock", path)
        (path / "cache").mkdir()
        (path / "cache/file").write_text("local")
        (path / "note\nfile").write_text("keep")
        (path / ".gitignore").write_text("cache/\nother\n")
        (self.repo / ".gitignore").write_text("cache/\nscratch\n")
        self.run_git("stash", "push", "-q")
        report = inventory(self.repo)
        self.assertEqual(len(report["stashes"]), 1)
        tree = report["worktrees"][1]
        self.assertIn("locked", tree)
        self.assertEqual(tree["ignored"], ["cache/"])
        self.assertEqual(tree["untracked"], ["note\nfile"])
        self.assertEqual(tree["tracked"], [".gitignore"])
        self.assertTrue((path / "cache/file").exists())

    def test_unavailable_pr_lookup(self):
        self.run_git("update-ref", "refs/remotes/origin/main", "HEAD")
        with patch("branch_audit.subprocess.check_output", side_effect=FileNotFoundError):
            self.assertIsNone(github_prs("owner/repo", "main"))
        with patch("branch_audit.github_prs", return_value=None):
            report = audit(self.repo, "refs/remotes/origin/main", "owner/repo")
        self.assertEqual(report["pr_lookup"], "unavailable")

    def test_rebased_patch_after_main_evolves(self):
        self.run_git("switch", "-qc", "topic")
        self.commit("feature", "before")
        self.run_git("switch", "-q", "main")
        self.commit("unrelated", "side")
        self.run_git("cherry-pick", "topic")
        self.commit("feature", "replacement")
        result = audit(self.repo, "main")
        row = next(r for r in result["branches"] if r["name"] == "topic")
        self.assertEqual(row["evidence"], "patch_equivalent")
        self.assertEqual(row["different_paths"], ["feature"])
        self.assertEqual(row["equivalent_patches"], [row["tip"]])

    def test_side_branch_tree_discarded_by_merge(self):
        self.run_git("switch", "-qc", "side")
        self.commit("file", "discarded")
        other = self.run_git("commit-tree", "HEAD^{tree}", "-p", "main", "-m", "independent")
        self.run_git("branch", "topic", other)
        self.run_git("switch", "-q", "main")
        self.run_git("merge", "-s", "ours", "--no-ff", "-m", "keep main", "side")
        row = next(r for r in audit(self.repo, "main")["branches"] if r["name"] == "topic")
        self.assertNotIn("matching_tree_commit", row)
        self.assertEqual(row["different_paths"], ["file"])

    def test_relative_diff_config_cannot_hide_change(self):
        self.run_git("config", "diff.relative", "true")
        self.run_git("switch", "-qc", "topic")
        self.commit("outside", "unique")
        subdir = self.repo / "nested"
        subdir.mkdir()
        row = next(r for r in audit(subdir, "main")["branches"] if r["name"] == "topic")
        self.assertEqual(row["different_paths"], ["outside"])

    def test_exported_git_variables_do_not_redirect_inventory(self):
        with patch.dict(os.environ, {"GIT_DIR": str(self.root / "missing"),
                                    "GIT_WORK_TREE": str(self.root / "other"),
                                    "GIT_INDEX_FILE": str(self.root / "wrong-index")}):
            tree = inventory(self.repo)["worktrees"][0]
        self.assertEqual(tree["tracked"], [])
        self.assertTrue(self.repo.samefile(tree["worktree"]))


if __name__ == "__main__":
    unittest.main()
