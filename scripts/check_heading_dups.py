#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Heading-count duplicate guard: for each markdown heading, compare
occurrence count in the working tree vs git HEAD. N > M => duplicate block."""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/ecs-user/.hermes/skills/productivity/inexbot-open-knowledge-base")
FILES = ["SKILL.md", "references/cron-completion-discipline.md"]

HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")

def headings(text):
    counts = {}
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            key = (len(m.group(1)), m.group(2).strip())
            counts[key] = counts.get(key, 0) + 1
    return counts

rc = 0
for f in FILES:
    p = REPO / f
    if not p.exists():
        print("SKIP (missing):", f)
        continue
    wt = headings(p.read_text(encoding="utf-8", errors="replace"))
    try:
        head_txt = subprocess.check_output(
            ["git", "-C", str(REPO), "show", "HEAD:" + f],
            stderr=subprocess.DEVNULL).decode("utf-8", "replace")
    except subprocess.CalledProcessError:
        print("SKIP (not in HEAD):", f)
        continue
    hd = headings(head_txt)
    # A true duplicate = the SAME heading appears more than once in the worktree.
    # head=0 with worktree=1 is simply a NEW heading (legitimate addition).
    true_dups = []
    repeated = []
    for key, n in sorted(wt.items()):
        m = hd.get(key, 0)
        if n > 1:
            true_dups.append((key, m, n))
        elif n > m and m > 0:
            repeated.append((key, m, n))
    new_count = sum(1 for k, n in wt.items() if hd.get(k, 0) == 0)
    print("=== %s ===" % f)
    print("  worktree headings: %d   HEAD headings: %d   new: %d"
          % (len(wt), len(hd), new_count))
    if true_dups:
        rc = 1
        for key, m, n in true_dups:
            print("  [DUPLICATE] '%s'  worktree=%d head=%d" % (key[1][:90], n, m))
    elif repeated:
        rc = 1
        for key, m, n in repeated:
            print("  [REPEATED] '%s'  worktree=%d head=%d" % (key[1][:90], n, m))
    else:
        print("  [OK] no heading repeated in worktree (new headings: %d)" % new_count)
sys.exit(rc)
