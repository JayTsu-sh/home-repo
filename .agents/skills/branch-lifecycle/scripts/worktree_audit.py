"""Collect worktree and stash evidence without changing the checkout."""
import argparse
import json
import os
import subprocess


def git(repo, *args):
    # Hooks may export another worktree's index or object database.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
    cmd = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", os.fspath(repo), *args]
    return os.fsdecode(subprocess.check_output(cmd, stdin=subprocess.DEVNULL, env=env))


def inspect_tree(tree):
    if "bare" in tree or "prunable" in tree:
        return
    try:
        path = tree["worktree"]
        top = git(path, "rev-parse", "--show-toplevel").rstrip("\n")
        if not os.path.samefile(top, path):
            tree["error"] = "worktree root mismatch"
            return
        entries = iter(git(path, "status", "--porcelain=v1", "-z", "--untracked-files=all",
                           "--ignored=matching", "--ignore-submodules=none").split("\0"))
        changes = {"tracked": [], "untracked": [], "ignored": []}
        for entry in entries:
            if not entry:
                continue
            code = entry[:2]
            group = {"??": "untracked", "!!": "ignored"}.get(code, "tracked")
            changes[group].append(entry[3:])
            if "R" in code or "C" in code:
                changes[group].append(next(entries))
        tree.update(changes)
    except (OSError, subprocess.CalledProcessError, StopIteration):
        tree["error"] = "status unavailable, retain worktree"


def inventory(repo):
    trees = []
    for record in git(repo, "worktree", "list", "--porcelain", "-z").split("\0\0"):
        if not record:
            continue
        tree = {}
        for field in record.split("\0"):
            key, _, value = field.partition(" ")
            tree[key] = value
        tree["primary"] = not trees
        inspect_tree(tree)
        trees.append(tree)
    stashes = git(repo, "stash", "list", "--format=%gd %H").splitlines()
    return {"worktrees": trees, "stashes": stashes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    print(json.dumps(inventory(parser.parse_args().repo), indent=2))
