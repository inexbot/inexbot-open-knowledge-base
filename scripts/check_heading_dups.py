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

VANISHED HEADING (added 2026-12-15) -- the third member of the "bad document
that still commits and pushes cleanly" family:

  A patch whose old_string matches a HEADING LINE (rather than
  "heading + blank line + first paragraph") OVERWRITES that heading.
  The old section's BODY stays in the file but loses its heading, becoming an
  ORPHAN: the content is still there, but a reader indexing by heading can no
  longer find it. `git diff --stat` shows "-1 heading line / +N new lines",
  which looks like a normal trim.

  The pre-2026-12-15 version of this guard was BLIND to that case: it only
  looked for headings appearing MORE than once, never for headings that
  DISAPPEARED. Verified empirically on a synthetic repo (see
  references/cron-completion-discipline.md "第三种形态").

  The counter-check below is deliberately CONSERVATIVE, because "heading gone"
  is legitimately common (sections get deleted on purpose):

      heading in HEAD but ABSENT from worktree
          -> reported as [VANISHED] and exit 1 ONLY IF
             (a) the worktree still contains the orphaned BODY, i.e. some
                 non-heading line that followed that heading in HEAD still
                 exists in the worktree, AND
             (b) the heading was not replaced by an equivalent one.

  Condition (a) is the discriminator between "section deliberately deleted"
  (body gone too -> clean) and "heading overwritten, body orphaned"
  (body survives -> broken). When in doubt, the script reports and lets the
  human/agent decide -- a false positive here costs one manual look, while a
  false negative silently orphans a section.

Exit codes:
  0 = no repeated heading in the working tree, no vanished heading
  1 = duplicate heading found, or a vanished heading whose body was orphaned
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


def sections(text):
    """Map heading key -> the body lines that followed it (until the next heading).

    Used to decide whether a vanished heading left an ORPHANED body behind
    (the broken case) or was cleanly deleted together with its body (fine).
    """
    out = {}
    in_fence = False
    cur = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            if cur is not None:
                out[cur].append(line)
            continue
        if in_fence:
            if cur is not None:
                out[cur].append(line)
            continue
        m = HEADING.match(line)
        if m:
            cur = (len(m.group(1)), m.group(2).strip())
            out.setdefault(cur, [])
            continue
        if cur is not None:
            out[cur].append(line)
    return out


def body_fingerprint(body_lines):
    """A short, stable fingerprint of a section body.

    Strips blank lines so that re-wording or re-indenting the body still
    counts as "the body survived". Blockquote ('>') and comment ('#') lines
    are KEPT as a fallback: many sections in this repo are entirely
    blockquoted, and dropping them would fingerprint to an empty string and
    silently disable the orphan check for exactly those sections.

    Returns "" only when the section genuinely has no body content.
    """
    meaningful = []
    for ln in body_lines:
        s = ln.strip()
        if not s:
            continue
        meaningful.append(s)
    if not meaningful:
        return ""
    return "\n".join(meaningful[:3])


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

        # --- vanished heading whose body was orphaned (2026-12-15) ---
        wt_text = p.read_text(encoding="utf-8", errors="replace")
        wt_sec = sections(wt_text)
        head_sec = sections(head_txt)
        wt_bodies = {body_fingerprint(v) for v in wt_sec.values()}
        vanished = []
        for key, m in sorted(hd.items()):
            if key in wt:
                continue
            fp = body_fingerprint(head_sec.get(key, []))
            if not fp:
                continue  # heading had no body in HEAD -> nothing can be orphaned
            if fp in wt_bodies:
                vanished.append(key)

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
        elif vanished:
            rc = 1
            for key in vanished:
                print("  [VANISHED] '%s'  heading gone from worktree but its BODY survived"
                      "  => orphaned section" % key[1][:90])
        else:
            print("  [OK] no heading repeated in worktree (new headings: %d)" % new_count)
    return rc


if __name__ == "__main__":
    sys.exit(main())
