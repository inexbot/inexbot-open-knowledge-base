#!/usr/bin/env python3
"""Measure SKILL.md character budget against the skill_manage patch limit.

The limit that matters is CHARACTERS (100,000), NOT bytes -- `wc -c` reports
bytes and CJK characters are ~3 bytes each, so byte counts look 3x worse than
they are.  Run this BEFORE any net-growing patch to SKILL.md:

    /usr/bin/python3 scripts/measure_skill_md_chars.py

Exit codes:
    0 = headroom >= 1000 characters (safe)
    1 = headroom < 1000 characters (THIN -- slim down BEFORE writing)
"""
import sys
from pathlib import Path

LIMIT = 100_000
SAFETY = 1_000

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_DIR / "SKILL.md"


def main() -> int:
    if not SKILL_MD.exists():
        print("[FAIL] SKILL.md not found at %s" % SKILL_MD)
        return 2

    text = SKILL_MD.read_text(encoding="utf-8")
    chars = len(text)
    headroom = LIMIT - chars

    print("=" * 62)
    print("SKILL.md character budget  (limit = %d CHARACTERS)" % LIMIT)
    print("=" * 62)
    print("file              : %s" % SKILL_MD)
    print("characters        : %d   <- THE LIMIT APPLIES HERE" % chars)
    print("bytes             : %d   <- `wc -c`; NOT the limit (CJK = 3B/char)"
          % SKILL_MD.stat().st_size)
    print("headroom          : %d characters" % headroom)

    if chars > LIMIT:
        print("\n[OVER LIMIT] %d characters -- `skill_manage patch` WILL BE REJECTED."
              % chars)
        print("              Slim down BEFORE any write.")
        return 1

    if headroom < SAFETY:
        print("\n[THIN] %d characters of headroom -- BELOW the %d safety line."
              % (headroom, SAFETY))
        print("       Slim down BEFORE any net-growing patch.")
        print("       Method: references/skill-md-char-budget-governance.md")
        return 1

    print("\n[OK] %d characters of headroom -- safe to write." % headroom)
    return 0


if __name__ == "__main__":
    sys.exit(main())
