#!/usr/bin/env python3
"""Print the inferred chain of parent branches for the current branch, plus an
ancestry graph between them.

Usage: branch_parents.py [repo-path] [base-branch]
  repo-path    optional; passed to git via -C. Defaults to the current directory
               (pass "" to skip it when you only want to set base-branch).
  base-branch  optional; defaults to "main". Branches with no commits ahead of
               it are ignored, except the base branch itself.

Git does not store which branch a branch was created from, so this infers it:
every local branch whose tip is an ancestor of the current branch is a
candidate (this includes branches that were merged into it).

The graph has an edge P -> C when P is an ancestor of C, drawn only for DIRECT
links (a transitive reduction). Branches pointing at the same commit are merged
into one node, labelled "A = B".

Set GRAPH_FORMAT=dot for Graphviz output; the default is Mermaid.
"""

import os
import subprocess
import sys


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else os.getcwd()
    base = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else "main"
    graph_format = os.environ.get("GRAPH_FORMAT", "mermaid")

    def git(*args: str, ok: tuple = (0,)) -> subprocess.CompletedProcess:
        """Run `git -C <path> <args>`; exit with git's own error unless the
        return code is in `ok`."""
        proc = subprocess.run(
            ["git", "-C", path, *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if proc.returncode not in ok:
            sys.stderr.write(proc.stderr)
            sys.exit(1)
        return proc

    def is_ancestor(a: str, b: str) -> bool:
        # exit code 0 = ancestor, 1 = not an ancestor, anything else = error
        return git("merge-base", "--is-ancestor", a, b, ok=(0, 1)).returncode == 0

    def count(rev_range: str) -> int:
        return int(git("rev-list", "--count", rev_range).stdout.strip())

    git("rev-parse", "--git-dir")
    if git("rev-parse", "--verify", "--quiet", f"refs/heads/{base}", ok=(0, 1)).returncode != 0:
        sys.stderr.write(f"Base branch '{base}' not found\n")
        return 1

    head = git("symbolic-ref", "--short", "-q", "HEAD", ok=(0, 1))
    if head.returncode != 0:
        sys.stderr.write("Not on a branch (detached HEAD)\n")
        return 1
    current = head.stdout.strip()

    rows = [("BRANCH", "COUNT_PULL_FROM", "COUNT_AHEAD"), ("", "", "")]
    dep_branches = []

    branches = git("for-each-ref", "--format=%(refname:short)", "refs/heads/").stdout.split()
    for branch in branches:
        if branch == current:
            continue
        # Skip branches with no commits ahead of the base (e.g. already merged
        # into it, or pointing at the same commit). The base itself is kept.
        if branch != base and count(f"{base}..{branch}") == 0:
            continue
        if not is_ancestor(branch, current):
            continue
        dep_branches.append(branch)
        rows.append((branch, str(count(f"{current}..{branch}")), str(count(f"{branch}..{current}"))))

    # Table, aligned like `column -t -s ","` (columns separated by two spaces)
    widths = [max(len(r[i]) for r in rows) for i in range(3)]
    for r in rows:
        print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(r)).rstrip())

    # ----- Ancestry graph between dep_branches (plus the current branch) -----
    shas = []      # unique tips, in first-seen order
    labels = {}    # sha -> "A = B" label
    for b in [current, *dep_branches]:
        sha = git("rev-parse", f"refs/heads/{b}").stdout.strip()
        if sha not in labels:
            shas.append(sha)
            labels[sha] = b
        else:
            labels[sha] += f" = {b}"

    # anc[(x, y)] is true when commit x is a strict ancestor of commit y
    anc = {(x, y): is_ancestor(x, y) for x in shas for y in shas if x != y}

    ids = {sha: f"n{i}" for i, sha in enumerate(shas)}
    edges = []
    for x in shas:
        for y in shas:
            if not anc.get((x, y)):
                continue
            # direct unless some z sits between x and y
            if not any(anc.get((x, z)) and anc.get((z, y)) for z in shas):
                edges.append((x, y))

    print()
    if graph_format == "dot":
        print("digraph branches {")
        print("  rankdir=LR;")
        for sha in shas:
            print(f'  {ids[sha]} [label="{labels[sha]}"];')
        for x, y in edges:
            print(f"  {ids[x]} -> {ids[y]};")
        print("}")
    else:
        print("graph LR")
        for sha in shas:
            print(f'  {ids[sha]}["{labels[sha]}"]')
        for x, y in edges:
            print(f"  {ids[x]} --> {ids[y]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
