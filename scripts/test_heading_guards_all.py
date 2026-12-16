#!/usr/bin/env python3
"""Run BOTH heading-guard regression suites and the live guard, then report.

Usage:
  /usr/bin/python3 scripts/test_heading_guards_all.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = "/usr/bin/python3"

SUITES = [
    ("vanish", HERE / "test_heading_vanish_regression.py"),
    ("dups", HERE / "test_heading_dups_regression.py"),
]


def main():
    failures = 0
    for label, path in SUITES:
        if not path.exists():
            print("  [SKIP] %-8s (%s not present)" % (label, path.name))
            continue
        res = subprocess.run([PY, str(path)], capture_output=True, text=True)
        status = "OK" if res.returncode == 0 else "FAIL"
        if res.returncode != 0:
            failures += 1
        print("  [%s] %-8s exit=%d" % (status, label, res.returncode))
        for ln in res.stdout.splitlines():
            print("      " + ln)
        if res.stderr.strip():
            for ln in res.stderr.splitlines():
                print("      ERR " + ln)

    # live guard on the real repo
    res = subprocess.run([PY, str(HERE / "check_heading_dups.py")],
                         capture_output=True, text=True)
    status = "OK" if res.returncode == 0 else "FAIL"
    if res.returncode != 0:
        failures += 1
    print("  [%s] %-8s exit=%d (live guard on real repo)" % (status, "live", res.returncode))
    for ln in res.stdout.splitlines():
        print("      " + ln)

    print()
    if failures:
        print("GUARD_SUITE_FAIL %d" % failures)
        return 1
    print("GUARD_SUITE_OK: all heading guards green")
    return 0


if __name__ == "__main__":
    sys.exit(main())