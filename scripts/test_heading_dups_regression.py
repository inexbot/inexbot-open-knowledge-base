#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression test for scripts/check_heading_dups.py.

Three directions (per skill trap 47 -- "always green" is as useless as
"always red"; a guard that can never fail is worthless):

  case 1: intact repo               -> exit 0
  case 2: duplicated heading injected -> exit 1  (must CATCH a real duplicate)
  case 3: brand-new heading added   -> exit 0  (must NOT flag legitimate new
                                                  headings -- the 12-06 bug)

Usage:
  /usr/bin/python3 scripts/test_heading_dups_regression.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/ecs-user/.hermes/skills/productivity/inexbot-open-knowledge-base")
SCRIPT = REPO / "scripts" / "check_heading_dups.py"

rc = 0


def run(repo, files):
    p = subprocess.run(["/usr/bin/python3", str(SCRIPT), "--repo", str(repo),
                        "--files"] + files,
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def make_repo(tmp, body):
    subprocess.check_call(["git", "-C", str(tmp), "init", "-q"])
    (tmp / "doc.md").write_text(body, encoding="utf-8")
    subprocess.check_call(["git", "-C", str(tmp), "add", "-A"])
    subprocess.check_call(["git", "-C", str(tmp), "-c", "user.email=t@t",
                           "-c", "user.name=t", "commit", "-qm", "init"])


# --- case 1: real repo, intact -> exit 0 -----------------------------------
code, out = run(REPO, ["SKILL.md", "references/cron-completion-discipline.md"])
print("=== case 1: real repo (intact) ===")
print("  exit =", code)
if code != 0:
    rc = 1
    print("  [FAIL] expected exit 0")
    print(out)
else:
    print("  [OK] intact repo exits 0")

# --- case 2: duplicated heading -> must exit 1 ------------------------------
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    body = "# Title A\n\ntext a\n\n## Section X\n\nbody x\n\n# Title B\n\ntext b\n"
    make_repo(tmp, body)
    (tmp / "doc.md").write_text(body + "# Title A\n\ntext a dup\n", encoding="utf-8")
    code, out = run(tmp, ["doc.md"])
    print("=== case 2: duplicated heading injected ===")
    print("  exit =", code)
    if code != 1:
        rc = 1
        print("  [FAIL] expected exit 1 (guard did not catch the duplicate)")
        print(out)
    else:
        print("  [OK] corrupted file exits 1")

# --- case 3: brand-new heading -> must exit 0 (false-positive guard) --------
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    body = "# Title A\n\ntext a\n"
    make_repo(tmp, body)
    (tmp / "doc.md").write_text(
        body + "\n# Brand New Section\n\nnew text\n", encoding="utf-8")
    code, out = run(tmp, ["doc.md"])
    print("=== case 3: brand-new heading added (false-positive guard) ===")
    print("  exit =", code)
    if code != 0:
        rc = 1
        print("  [FAIL] new heading wrongly flagged as duplicate (12-06 bug)")
        print(out)
    else:
        print("  [OK] new heading not flagged as duplicate")

# --- case 4: heading inside a fenced code block must be ignored ------------
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    body = "# Title A\n\ntext a\n"
    make_repo(tmp, body)
    (tmp / "doc.md").write_text(
        body + "\n```bash\n# a shell comment\nfind . -printf 'x\\n'\n```\n",
        encoding="utf-8")
    code, out = run(tmp, ["doc.md"])
    print("=== case 4: '#' inside fenced code block ignored ===")
    print("  exit =", code)
    if code != 0:
        rc = 1
        print("  [FAIL] fenced '#' wrongly counted as a heading")
        print(out)
    else:
        print("  [OK] fenced comment ignored")

print()
if rc == 0:
    print("PASS: guard catches duplicates, ignores new headings and fenced comments")
else:
    print("FAIL: regression detected")
sys.exit(rc)
