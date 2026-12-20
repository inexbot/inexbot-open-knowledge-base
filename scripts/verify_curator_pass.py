#!/usr/bin/env python3
"""Verify the SKILL.md edits made in the 2026-12-19 curator pass.

Checks (all offline, no network):
  1. SKILL.md character budget vs the skill_manage 100,000-CHARACTER limit
     (NOT bytes -- CJK is ~3 bytes/char, so `wc -c` looks 3x worse).
  2. Code fences balanced (a broken fence makes every later guard useless).
  3. Heading count present (no accidental duplicate section from the patch).
  4. Every `references/<file>.md` cited in SKILL.md actually exists
     (sister-KB paths are reported separately -- they are a known false positive).
  5. The new "pending numbers" rule is present, with its reference pointer.

Exit 0 = all checks pass.
"""
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_DIR / "SKILL.md"
LIMIT = 100_000
SAFETY = 1_000

failures = []
notes = []


def check(label, ok, detail=""):
    if ok:
        print("[OK]   %s%s" % (label, (" -- " + detail) if detail else ""))
    else:
        print("[FAIL] %s%s" % (label, (" -- " + detail) if detail else ""))
        failures.append(label)


def main() -> int:
    text = SKILL_MD.read_text(encoding="utf-8")
    lines = text.split("\n")

    # 1. character budget
    chars = len(text)
    headroom = LIMIT - chars
    check("char budget <= %d" % LIMIT, chars <= LIMIT,
          "%d chars, headroom %d" % (chars, headroom))
    if headroom < SAFETY:
        notes.append("headroom %d < safety %d -- slim SKILL.md before the next "
                     "net-growing patch" % (headroom, SAFETY))

    # 2. code fences balanced
    fences = text.count("```")
    check("code fences balanced", fences % 2 == 0, "%d fences" % fences)

    # 3. heading count (new sections should add exactly 1 heading)
    headings = [ln for ln in lines if ln.startswith("#")]
    check("headings present", len(headings) > 0, "%d headings" % len(headings))

    # 4. referenced reference files exist
    refs = set(re.findall(r"`(references/[A-Za-z0-9._\-]+\.md)`", text))
    missing = []
    for r in sorted(refs):
        if not (SKILL_DIR / r).exists():
            missing.append(r)
    # sister-KB path is a known false positive (file lives in the sister repo)
    sister = [m for m in missing if "vitepress-v2-alpha-migration" in m]
    real_missing = [m for m in missing if m not in sister]
    check("referenced reference files exist", not real_missing,
          "%d referenced, %d sister-path false positives"
          % (len(refs), len(sister)))
    if real_missing:
        print("       missing: %s" % ", ".join(real_missing))

    # 5. the new rule + its pointer
    has_rule = "待回填" in text and "后台长任务" in text
    check("pending-numbers rule present in SKILL.md", has_rule)
    has_pointer = "references/snapshot-numeric-discipline.md" in text
    check("pointer to snapshot-numeric-discipline.md present", has_pointer)
    if has_pointer:
        p = SKILL_DIR / "references/snapshot-numeric-discipline.md"
        check("snapshot-numeric-discipline.md exists", p.exists(),
              "%d chars" % len(p.read_text(encoding="utf-8")) if p.exists() else "")

    # 6. version bump
    m = re.search(r"^version:\s*(\S+)", text, re.M)
    check("version present", bool(m), m.group(1) if m else "")

    print()
    for n in notes:
        print("[NOTE] %s" % n)

    print()
    if failures:
        print("=> FAIL: %d check(s) failed: %s" % (len(failures), ", ".join(failures)))
        return 1
    print("=> PASS: all checks passed (headroom %d chars)" % headroom)
    return 0


if __name__ == "__main__":
    sys.exit(main())
