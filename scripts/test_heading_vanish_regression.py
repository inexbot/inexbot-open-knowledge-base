#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression test for the VANISHED-heading detection in check_heading_dups.py.

WHY THIS FILE EXISTS (2026-12-15):
  The guard's pre-2026-12-15 version only detected headings appearing MORE
  than once. It was BLIND to the third member of the "bad document that
  still commits and pushes cleanly" family:

      a patch whose old_string matched a HEADING LINE overwrote that
      heading, leaving the old section's BODY orphaned in the file
      (content present, but unreachable via a heading index).

  Per pitfall 47 ("恒绿与恒红同样无用" -- a permanently-green guard is as
  useless as a permanently-red one), a new check must be proven able to
  FAIL. This file builds synthetic git repos and asserts the exact
  exit code for each case.

CASES:
  1. clean repo, no change                -> exit 0  (not a false alarm)
  2. heading OVERWRITTEN, body orphaned   -> exit 1  (the bug we must catch)
  3. heading + body both deleted on purpose-> exit 0  (legitimate deletion)
  4. duplicate heading introduced         -> exit 1  (the original criterion)
  5. brand new heading added              -> exit 0  (legitimate addition)

Usage:
  /usr/bin/python3 scripts/test_heading_vanish_regression.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GUARD = Path(__file__).resolve().parent / "check_heading_dups.py"

BASE = """# Probe Title

## Alpha

Alpha body line one.
Alpha body line two.

## Beta

Beta body line one.
Beta body line two.
"""


def build_repo(worktree_content):
    """Create a git repo with BASE committed, then overwrite with worktree_content."""
    d = Path(tempfile.mkdtemp(prefix="heading_vanish_"))
    skill = d / "SKILL.md"
    skill.write_text(BASE, encoding="utf-8")
    subprocess.run(["git", "-C", str(d), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(d), "config", "user.email", "p@example.com"], check=True)
    subprocess.run(["git", "-C", str(d), "config", "user.name", "p"], check=True)
    subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(d), "commit", "-q", "-m", "baseline"], check=True)
    skill.write_text(worktree_content, encoding="utf-8")
    return d


def run_guard(repo_dir):
    res = subprocess.run(
        ["/usr/bin/python3", str(GUARD), "--repo", str(repo_dir), "--files", "SKILL.md"],
        capture_output=True, text=True)
    return res.returncode, res.stdout + res.stderr


CASES = []


def case(name, content, expect_rc, expect_marker=None):
    CASES.append((name, content, expect_rc, expect_marker))


# 1. clean: identical to HEAD
case("clean_no_change", BASE, 0, None)

# 2. THE BUG: "## Alpha" overwritten by "## Gamma"; Alpha's body survives orphaned
case(
    "overwritten_heading_orphans_body",
    """# Probe Title

## Gamma

Alpha body line one.
Alpha body line two.

## Beta

Beta body line one.
Beta body two.
""",
    1, "[VANISHED]")

# 3. legitimate deletion: "## Alpha" AND its body both removed
case(
    "clean_section_deletion",
    """# Probe Title

## Beta

Beta body line one.
Beta body line two.
""",
    0, None)

# 4. duplicate heading introduced (the ORIGINAL criterion must still work)
case(
    "duplicate_heading",
    """# Probe Title

## Alpha

Alpha body line one.
Alpha body line two.

## Alpha

Alpha body line one.
Alpha body line two.

## Beta

Beta body line one.
Beta body line two.
""",
    1, "[DUPLICATE]")

# 5. legitimate addition of a brand new heading
case(
    "legit_new_heading",
    """# Probe Title

## Alpha

Alpha body line one.
Alpha body line two.

## Beta

Beta body line one.
Beta body line two.

## Gamma

Gamma body line one.
""",
    0, None)


def main():
    failures = 0
    for name, content, expect_rc, expect_marker in CASES:
        d = build_repo(content)
        try:
            rc, out = run_guard(d)
            ok = (rc == expect_rc)
            if expect_marker and expect_marker not in out:
                ok = False
            if ok:
                print("  [OK  ] %-34s exit=%d" % (name, rc))
            else:
                failures += 1
                print("  [FAIL] %-34s exit=%d (expected %d, marker=%r)"
                      % (name, rc, expect_rc, expect_marker))
                print("        --- guard output ---")
                for ln in out.splitlines():
                    print("        " + ln)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    total = len(CASES)
    if failures:
        print()
        print("REGRESSION_FAIL %d/%d" % (failures, total))
        return 1
    print()
    print("REGRESSION_OK: %d/%d cases as expected" % (total, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())