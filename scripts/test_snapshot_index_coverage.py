#!/usr/bin/env python3
"""Regression test for check_snapshot_index_coverage.py (this KB's port).

FIVE synthetic samples (double-sample discipline, §陷阱 47: a guard that can
never FAIL is as useless as one that is always red):

  case1_good       -> index rows cover every snapshot                => exit 0
  case2_missing    -> range start advanced PAST a snapshot            => exit 1
  case3_gap        -> "+"-split range left a hole between segments    => exit 1
  case4_suffixed   -> a SUFFIXED snapshot (…-assets.md) named in a
                      row must count as covered                      => exit 0
  case5_suffixed_missing -> a suffixed snapshot on disk with NO row   => exit 1

Why the last two exist (2026-12-09):
  The first port of this guard used a date-only regex, so a suffixed
  snapshot could NEVER be covered -> the script reported it as missing
  FOREVER, even when the index row was present.  That is the classic
  "permanently red guard" failure: it gets ignored, so a REAL gap would
  slip through unnoticed.  The sister KB has no suffixed snapshot files,
  so she never saw it -- case4/case5 are what protect this KB.
  case5 additionally proves the guard is not "always green" either.

Usage:
  /usr/bin/python3 scripts/test_snapshot_index_coverage.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "check_snapshot_index_coverage.py"

HEADER = """---
name: sample
version: 1.0.0
---
"""

GOOD = HEADER + """| 文件 | 覆盖内容 |
|---|---|
| **`references/crawl-state-2026-12-01.md`** | 快照 |
| **`references/crawl-state-2026-12-02.md`** ... **`references/crawl-state-2026-12-04.md`** | 快照 |
"""

# The real bug (sister commit 66983e3): the range now starts at 12-02,
# so crawl-state-2026-12-01.md falls outside every range.
MISSING = HEADER + """| 文件 | 覆盖内容 |
|---|---|
| **`references/crawl-state-2026-12-02.md`** ... **`references/crawl-state-2026-12-04.md`** | 快照 |
"""

# "+"-split leaves a hole: 12-01..12-02 plus 12-04 -> 12-03 is inside neither.
GAP = HEADER + """| 文件 | 覆盖内容 |
|---|---|
| **`references/crawl-state-2026-12-01.md`** ... **`references/crawl-state-2026-12-02.md`** + **`references/crawl-state-2026-12-04.md`** | 快照 |
"""

# A SUFFIXED snapshot that IS named in the index -> must be covered (exit 0).
# NB: the plain-date range must still cover 12-01..12-04, otherwise the
# guard would (correctly) report 12-02..12-04 as missing and we would be
# testing the wrong thing.
SUFFIXED_OK = HEADER + """| 文件 | 覆盖内容 |
|---|---|
| **`references/crawl-state-2026-12-01.md`** ... **`references/crawl-state-2026-12-04.md`** | 快照 |
| **`references/crawl-state-2026-11-06-assets.md`** | 带后缀快照 |
"""

# A SUFFIXED snapshot on disk with NO index row -> must be reported (exit 1).
SUFFIXED_MISSING = HEADER + """| 文件 | 覆盖内容 |
|---|---|
| **`references/crawl-state-2026-12-01.md`** ... **`references/crawl-state-2026-12-04.md`** | 快照 |
"""

DATES = ("2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04")


def build(tmp, index_text, extra_files=()):
    """Lay out a fake repo: scripts/ + references/ + the index table.

    The guard reads references/crawl-state-index.md as its index table, so
    the fake repo must provide that file (NOT SKILL.md).
    """
    scripts = tmp / "scripts"
    refs = tmp / "references"
    scripts.mkdir(parents=True)
    refs.mkdir(parents=True)
    shutil.copy(SCRIPT, scripts / SCRIPT.name)
    for d in DATES:
        (refs / ("crawl-state-%s.md" % d)).write_text("snapshot\n", encoding="utf-8")
    for name in extra_files:
        (refs / name).write_text("snapshot\n", encoding="utf-8")
    # the index table itself (must exist, and must NOT count as a snapshot)
    (refs / "crawl-state-index.md").write_text(index_text, encoding="utf-8")
    return scripts / SCRIPT.name


def run(script_path):
    p = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def check(name, text, expect_code, must_name=None, extra_files=()):
    with tempfile.TemporaryDirectory() as d:
        s = build(Path(d) / "repo", text, extra_files)
        code, out = run(s)
        print("=== %s -> exit %d (expect %d) ===" % (name, code, expect_code))
        tail = [l for l in out.strip().split("\n") if l.strip()][-4:]
        for l in tail:
            print("   " + l)
        print()
        if code != expect_code:
            return ["%s expected exit %d, got %d" % (name, expect_code, code)]
        if must_name and must_name not in out:
            return ["%s did not name %s" % (name, must_name)]
        return []


def main():
    failures = []
    failures += check("case1_good", GOOD, 0)
    failures += check("case2_missing", MISSING, 1, "crawl-state-2026-12-01.md")
    failures += check("case3_gap", GAP, 1, "crawl-state-2026-12-03.md")
    failures += check(
        "case4_suffixed_covered", SUFFIXED_OK, 0,
        extra_files=("crawl-state-2026-11-06-assets.md",),
    )
    failures += check(
        "case5_suffixed_missing", SUFFIXED_MISSING, 1,
        "crawl-state-2026-11-06-assets.md",
        extra_files=("crawl-state-2026-11-06-assets.md",),
    )

    if failures:
        for f in failures:
            print("[FAIL] %s" % f)
        print("REGRESSION_FAILED")
        return 1
    print("REGRESSION_OK: case1 exit0 + case2 exit1 + case3 exit1 "
          "+ case4 exit0 + case5 exit1 均为预期")
    return 0


if __name__ == "__main__":
    sys.exit(main())
