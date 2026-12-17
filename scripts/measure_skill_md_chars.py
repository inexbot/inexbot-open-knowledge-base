#!/usr/bin/env python3
"""Report the SKILL.md character budget.

The `skill_manage patch` hard limit is 100,000 CHARACTERS (not bytes).
CJK characters are 3 bytes each, so `wc -c` massively overstates usage --
measure with len(text), not os.path.getsize().

Usage:
  /usr/bin/python3 scripts/measure_skill_md_chars.py
"""
from pathlib import Path

LIMIT = 100000
SAFETY_LINE = 1000  # below this, slim down before any net-growing patch
SKILL = Path(__file__).resolve().parent.parent / "SKILL.md"


def main():
    text = SKILL.read_text(encoding="utf-8")
    chars = len(text)
    bytes_ = len(text.encode("utf-8"))
    headroom = LIMIT - chars

    print("=" * 62)
    print("SKILL.md character budget  (limit = %d CHARACTERS)" % LIMIT)
    print("=" * 62)
    print("file              : %s" % SKILL)
    print("characters        : %d   <- THE LIMIT APPLIES HERE" % chars)
    print("bytes             : %d   <- `wc -c`; NOT the limit (CJK = 3B/char)" % bytes_)
    print("headroom          : %d characters" % headroom)
    print()

    if headroom < SAFETY_LINE:
        print("[THIN] %d characters of headroom -- BELOW the %d safety line." % (headroom, SAFETY_LINE))
        print("       Slim down BEFORE any net-growing patch.")
        print("       Method: references/skill-md-char-budget-governance.md")
        raise SystemExit(1)

    print("[OK] %d characters of headroom." % headroom)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
