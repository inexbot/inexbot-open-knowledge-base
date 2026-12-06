#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Duplicate-heading guard: compare heading counts in the working tree vs git HEAD.

WHY (2026-12-05 / 12-06):
  A `patch` that INSERTS an expanded section instead of REPLACING it leaves the
  same heading twice in the working tree. `git diff --stat` stays balanced
  (32 added / 32 removed) and looks like a normal rewrite, so diff shape cannot
  reveal duplication.

CRITERION (corrected 2026-12-06 -- the naive form was wrong):
  The original wording was "worktree N > HEAD M  =>  duplicate block".
  That flags EVERY newly added heading (a new heading naturally has N=1 > M=0),
  producing false positives. The correct test is:

      worktree N > 1  (and the heading already exists in HEAD)  =>  REAL duplicate
      worktree N = 1, HEAD M = 0                                =>  legitimate new heading
      worktree N = 1, HEAD M >= 1                               =>  fine

  Heading scan skips fenced code blocks (a '#' inside a fence is a shell comment).

Exit codes:
  0 = no repeated heading in the working tree
  1 = duplicate heading found
  2 = cannot evaluate (not a git repo / file missing)

Usage:
  /usr/bin/python3 scripts/check_heading_dups.py
  /usr/bin/python3 scripts/check_heading_dups.py --repo /path/to/repo --files a.md b.md
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_FILES = ["SKILL.md", "references/cron-completion-discipline.md"]
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


def headings(text):
    """Count headings, skipping fenced code blocks."""
    counts = {}
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            key = (len(m.group(1)), m.group(2).strip())
            counts[key] = counts.get(key, 0) + 1
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=None, help="repo root (default: this script's repo)")
    ap.add_argument("--files", nargs="*", default=None, help="files to check")
    args = ap.parse_args()

    if args.repo:
        repo = Path(args.repo).resolve()
    else:
        repo = Path(__file__).resolve().parent.parent
    files = args.files if args.files is not None else DEFAULT_FILES

    rc = 0
    for f in files:
        p = repo / f
        if not p.exists():
            print("SKIP (missing):", f)
            continue
        wt = headings(p.read_text(encoding="utf-8", errors="replace"))
        try:
            head_txt = subprocess.check_output(
                ["git", "-C", str(repo), "show", "HEAD:" + f],
                stderr=subprocess.DEVNULL).decode("utf-8", "replace")
        except subprocess.CalledProcessError:
            print("SKIP (not in HEAD):", f)
            continue
        hd = headings(head_txt)

        true_dups = []
        repeated = []
        for key, n in sorted(wt.items()):
            m = hd.get(key, 0)
            if n > 1:
                true_dups.append((key, m, n))
            elif n > m and m > 0:
                repeated.append((key, m, n))
        new_count = sum(1 for k in wt if hd.get(k, 0) == 0)

        print("=== %s ===" % f)
        print("  worktree headings: %d   HEAD headings: %d   new: %d"
              % (len(wt), len(hd), new_count))
        if true_dups:
            rc = 1
            for key, m, n in true_dups:
                print("  [DUPLICATE] '%s'  worktree=%d head=%d"
                      % (key[1][:90], n, m))
        elif repeated:
            rc = 1
            for key, m, n in repeated:
                print("  [REPEATED] '%s'  worktree=%d head=%d"
                      % (key[1][:90], n, m))
        else:
            print("  [OK] no heading repeated in worktree (new headings: %d)" % new_count)
    return rc


if __name__ == "__main__":
    sys.exit(main())
