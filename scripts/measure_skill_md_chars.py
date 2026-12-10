#!/usr/bin/env python3
"""Measure SKILL.md's CHARACTER budget (NOT byte count).

WHY THIS EXISTS (2026-12-09):
  `skill_manage patch` has a hard 100,000-CHARACTER limit on SKILL.md.
  But the obvious command -- `wc -c SKILL.md` -- reports BYTES.
  For a CJK document those differ by ~3x:
      bytes  = 162,075   <- looks like it blew past the limit long ago
      chars  =  99,122   <- the real number the limit applies to
  2026-12-09 measured the byte count first, concluded the file was
  hopelessly over budget, and nearly did a pointless emergency slimming.

USAGE (do NOT use `python3 -c` -- the local security policy blocks it,
see the skill's pitfall 56; cron has nobody to approve the prompt):

  /usr/bin/python3 scripts/measure_skill_md_chars.py
  /usr/bin/python3 scripts/measure_skill_md_chars.py --repo /path/to/other/skill

EXIT CODES:
  0 = within budget (headroom >= 1000 chars)
  1 = headroom < 1000 chars  -> slim down BEFORE writing anything else
  2 = SKILL.md not found
"""
import sys
from pathlib import Path

LIMIT = 100_000
THIN = 1_000  # below this headroom, slim down first (see references/)


def main():
    if "--repo" in sys.argv:
        i = sys.argv.index("--repo")
        repo = Path(sys.argv[i + 1])
    else:
        repo = Path(__file__).resolve().parent.parent
    skill = repo / "SKILL.md"

    if not skill.exists():
        print("[FAIL] SKILL.md not found: %s" % skill)
        return 2

    text = skill.read_text(encoding="utf-8")
    chars = len(text)
    bytes_ = len(text.encode("utf-8"))
    headroom = LIMIT - chars

    print("=" * 62)
    print("SKILL.md character budget  (limit = %d CHARACTERS)" % LIMIT)
    print("=" * 62)
    print("file              : %s" % skill)
    print("characters        : %d   <- THE LIMIT APPLIES HERE" % chars)
    print("bytes             : %d   <- `wc -c`; NOT the limit (CJK = 3B/char)" % bytes_)
    print("headroom          : %d characters" % headroom)
    print()

    if headroom < 0:
        print("[OVER] already %d chars OVER the limit." % -headroom)
        print("       `skill_manage patch` will be REJECTED -> move content into references/.")
        return 1
    if headroom < THIN:
        print("[THIN] headroom %d < %d -> SLIM DOWN BEFORE WRITING ANYTHING ELSE." % (headroom, THIN))
        print("        A patch that nets positive will be rejected (pitfall 53).")
        print("        Method: references/skill-md-char-budget-governance.md")
        return 1

    print("[OK] %d characters of headroom." % headroom)
    return 0


if __name__ == "__main__":
    sys.exit(main())
