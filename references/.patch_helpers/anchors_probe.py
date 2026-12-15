#!/usr/bin/env python3
"""Print exact anchor lines from SKILL.md so patches can quote them verbatim.

Usage: /usr/bin/python3 references/.patch_helpers/anchors_probe.py "<needle>"
Prints the matching line(s) with repr() so CJK punctuation differences are visible.
"""
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "SKILL.md"
text = SKILL.read_text(encoding="utf-8")
needle = sys.argv[1] if len(sys.argv) > 1 else ""

print(f"SKILL.md chars: {len(text)}  headroom: {100000 - len(text)}")
if not needle:
    sys.exit(0)

for i, line in enumerate(text.splitlines(), 1):
    if needle in line:
        print(f"L{i}: {repr(line)}")
