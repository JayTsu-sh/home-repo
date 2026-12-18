"""Read-only branch inventory. Evidence describes a local snapshot, never deletion permission."""
import argparse
import json
import re
import subprocess

from worktree_audit import git, inventory


def github_prs(repo, base):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or ".." in repo:
        raise ValueError("expected OWNER/REPO")
    try:
        output = subprocess.check_output([
            "gh", "pr", "list", "--repo", repo, "--base", base, "--state", "all",
            "--limit", "1000", "--json",
            "number,url,state,headRefName,headRefOid,isCrossRepository,mergedAt"
        ], timeout=60, stdin=subprocess.DEVNULL, text=True)
        return [p for p in json.loads(output) if p["isCrossRepository"] is False]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return None


def changed_paths(repo, left, right):
    raw = git(repo, "diff", "--no-relative", "--ignore-submodules=none", "--no-renames",
              "--name-only", "-z", left, right, "--")
    return set(raw.split("\0")) - {""}


def compare(repo, base, ref, tip, history):
    ahead, behind = map(int, git(repo, "rev-list", "--left-right", "--count",
                                 tip + "..." + base).split())
    row = dict(name=ref[len("refs/heads/"):], tip=tip, ahead=ahead, behind=behind)
    if not ahead:
        row["evidence"] = "ancestor"
        return row
    tree = git(repo, "rev-parse", tip + "^{tree}").strip()
    if tree in history:
        row["matching_tree_commit"] = history[tree]
    try:
        bases = git(repo, "merge-base", "--all", base, tip).splitlines()
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 1:
            raise
        bases = []
    if len(bases) != 1:
        row["evidence"] = "ambiguous_or_unrelated"
        return row
    row["fork"] = bases[0]
    paths = changed_paths(repo, bases[0], tip)
    different = changed_paths(repo, base, tip)
    row["changed_paths"] = sorted(paths)
    row["different_paths"] = sorted(paths & different)
    patches = git(repo, "cherry", base, tip).splitlines()
    row["unmatched_patches"] = [x[2:] for x in patches if x.startswith("+ ")]
    row["equivalent_patches"] = [x[2:] for x in patches if x.startswith("- ")]
    row["merge_commits"] = git(repo, "rev-list", "--merges", base + ".." + tip).splitlines()
    if tree in history:
        row["evidence"] = "historical_tree"
    elif not row["different_paths"]:
        row["evidence"] = "same_changed_paths"
    elif patches and not row["unmatched_patches"] and not row["merge_commits"]:
        row["evidence"] = "patch_equivalent"
    else:
        row["evidence"] = "review"
    return row


def audit(repo, base_ref, github=None):
    base = git(repo, "rev-parse", "--verify", "--end-of-options",
               base_ref + "^{commit}").strip()
    result = inventory(repo)
    result.update(base_ref=base_ref, base=base, branches=[],
                  shallow=git(repo, "rev-parse", "--is-shallow-repository").strip() == "true")
    history = {}
    for line in git(repo, "log", "--first-parent", "--format=%T %H", base).splitlines():
        tree, commit = line.split()
        history.setdefault(tree, commit)
    prs = None
    result["pr_lookup"] = "not_requested"
    if github:
        if not base_ref.startswith("refs/remotes/"):
            raise ValueError("--github requires --base refs/remotes/REMOTE/BRANCH")
        prs = github_prs(github, base_ref.split("/", 3)[3])
        result["pr_lookup"] = "unavailable" if prs is None else "up_to_1000_same_repo"
    refs = git(repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads/")
    for line in refs.splitlines():
        ref, tip = line.split()
        row = compare(repo, base, ref, tip, history)
        row["worktrees"] = [w["worktree"] for w in result["worktrees"] if w.get("branch") == ref]
        if prs is not None:
            row["prs"] = [dict(p, exact_head=p["headRefOid"] == tip) for p in prs
                          if p["headRefName"] == row["name"]]
        result["branches"].append(row)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--base", default="refs/remotes/origin/main")
    parser.add_argument("--github", metavar="OWNER/REPO", help="Query PRs using authenticated gh")
    args = parser.parse_args()
    print(json.dumps(audit(args.repo, args.base, args.github), indent=2))
