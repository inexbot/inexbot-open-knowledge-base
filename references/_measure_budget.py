#!/usr/bin/env python3
"""One-shot: report SKILL.md character budget (see scripts/measure_skill_md_chars.py).

Kept under references/ so it can be run with a plain file path (policy blocks
`python3 -c`, and cron has nobody to approve a prompt).
"""
from pathlib import Path

LIMIT = 100000
SAFETY_LINE = 1000
SKILL = Path(__file__).resolve().parent.parent / "SKILL.md"

text = SKILL.read_text(encoding="utf-8")
chars = len(text)
headroom = LIMIT - chars
print("characters : %d / %d" % (chars, LIMIT))
print("headroom   : %d" % headroom)
print("verdict    :", "THIN -- slim before any net-growing patch" if headroom < SAFETY_LINE else "OK")
