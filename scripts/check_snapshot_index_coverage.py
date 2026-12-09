#!/usr/bin/env python3
"""Snapshot-index coverage guard for THIS KB (the "5th question").

PORTED from the sister KB `inexbot-knowledge-base`
(scripts/check_snapshot_index_coverage.py, 2026-12-07) and ADAPTED:

  - The sister version scans **SKILL.md**.  This KB keeps the snapshot index
    table in **references/crawl-state-index.md** (SKILL.md only holds a
    pointer since 11-18), so the index FILE is the right target here.
    Copying the sister version verbatim would scan the wrong file and the
    criterion would be meaningless.
  - The sister version's range semantics ("A ... B" = inclusive range,
    "+" separates independent groups) are kept verbatim -- a future
    compressed row may use that form.

WHY THIS GUARD EXISTS (a real failure in the sister KB; it applies here):

  A snapshot file can still exist on disk while having LOST its index row.
  Then every "is the file still there / is the row well-formed / does every
  referenced file exist" check stays GREEN, yet the snapshot has no entry
  point any more -- so nothing ever links to it and it silently drops out of
  the knowledge base's history.

  It really happened: sister commit 66983e3 (2026-12-02 round) compressed
  the historical rows and silently dropped
  `references/crawl-state-2026-12-01.md` from the table.

  2026-12-08 (this repo): the same check found FOUR snapshots on disk with
  no index row -- crawl-state-2026-11-06-assets.md, crawl-state-2026-11-11.md,
  crawl-state-2026-12-07.md, crawl-state-2026-12-08.md.

⚠️ 2026-12-09: TWO BUGS in the first port of this script were found and fixed
   (§陷阱 47 "permanently red" / "permanently green" are both useless):

  BUG 1 -- SUFFIXED STEMS COULD NEVER BE COVERED (permanent RED).
    `SNAP_RE` only matches a plain date stem, so a snapshot whose file name
    carries a suffix -- `crawl-state-2026-11-06-assets.md`,
    `crawl-state-2026-11-23-skill-updates.md` -- could never be added to the
    covered set, no matter what the index table said.  The script therefore
    reported them as "NO index row" FOREVER, even after the rows were added
    (they were: the index text contains both file names).  => A guard that is
    permanently red gets ignored, which is worse than no guard at all.
    FIX: match the FULL file name (with suffix) first, then fall back to the
    date-stem regex for the range semantics.
    NB: this bug does NOT manifest in the sister KB -- it has no suffixed
    snapshot files (verified 2026-12-09) -- so it must be fixed HERE, not
    "upstream".

  BUG 2 -- THE INDEX FILE ITSELF WAS COUNTED AS A SNAPSHOT.
    The glob `crawl-state-*.md` matches `references/crawl-state-index.md`
    (this very index table).  It is not a snapshot, and it has no row for
    itself => guaranteed permanent RED for one bogus entry.
    FIX: exclude the index file's own stem from the snapshot set.

Exit codes:
  0 = every snapshot on disk has an index row
  1 = at least one snapshot has no index row (a real regression)
  2 = cannot judge (index file or references/ missing)

Usage (DO NOT PIPE -- `| tail` swallows this script's exit code):

  /usr/bin/python3 scripts/check_snapshot_index_coverage.py > /tmp/cov.txt 2>&1
  echo "REAL EXIT=$?"        # <- the script's exit code, not tail's
  cat /tmp/cov.txt
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INDEX = REPO / "references" / "crawl-state-index.md"
REFS_DIR = REPO / "references"

# A plain date stem, e.g. crawl-state-2026-12-01 (range endpoints).
SNAP_RE = re.compile(r"(crawl-state-\d{4}-\d{2}-\d{2})")

# A FULL file name, with or without a suffix, e.g.
#   crawl-state-2026-12-01
#   crawl-state-2026-11-06-assets
# The character class deliberately excludes markdown punctuation (backtick,
# `*`, `|`, whitespace) so that a cell naming two files yields two matches.
FULL_RE = re.compile(r"(crawl-state-[A-Za-z0-9._-]+?)\.md")


def covered_snaps(text, snaps):
    """Snapshots reachable from the index table.

    Range semantics (the part that is easy to get wrong):
      - The label cell holds file names joined by "..." (U+2026) and "+".
      - "+" separates independent RANGE GROUPS: "A ... B + C ... D" means
        the inclusive range A..B plus the inclusive range C..D.
      - Within a group, the FIRST and LAST date are the range endpoints and
        every snapshot between them is covered, even if never named literally:
        "A ... D" covers A, A+1, ..., D.
      - A group naming a single date covers just that date.

    So a snapshot is missing when no range spans it -- e.g. when the range
    start moved forward past it, or when a "+" split left a gap.

    2026-12-09: a SUFFIXED file name counts as covered when it appears
    literally anywhere in a table row (BUG 1 fix above).
    """
    cov = set()
    for line in text.split("\n"):
        if "crawl-state-" not in line or not line.strip().startswith("|"):
            continue

        # (a) FULL file names (covers suffixed snapshots) -- explicit mention.
        for name in FULL_RE.findall(line):
            if name in snaps:
                cov.add(name)

        # (b) date-stem range semantics over the plain-date snapshots.
        cells = line.split("|")
        groups = re.split(r"\s*\+\s*", cells[1])
        plain = [s for s in snaps if SNAP_RE.fullmatch(s)]
        for grp in groups:
            ds = SNAP_RE.findall(grp)
            if not ds:
                continue
            if len(ds) >= 2 and ds[0] in plain and ds[-1] in plain:
                i, j = plain.index(ds[0]), plain.index(ds[-1])
                if i <= j:
                    cov |= set(plain[i:j + 1])
                else:
                    cov |= {ds[0], ds[-1]}
            else:
                cov |= set(d for d in ds if d in plain)
        # dates named in the row body count as explicit mentions
        for d in SNAP_RE.findall("".join(cells[2:])):
            if d in plain:
                cov.add(d)
    return cov


def main():
    if not INDEX.exists():
        print("[FAIL] index file not found: %s" % INDEX)
        return 2
    if not REFS_DIR.is_dir():
        print("[FAIL] references/ not found: %s" % REFS_DIR)
        return 2

    all_snaps = sorted(p.stem for p in REFS_DIR.glob("crawl-state-*.md"))
    if not all_snaps:
        print("[FAIL] no crawl-state-*.md in references/")
        return 2

    # BUG 2 fix: the index table itself is not a snapshot.
    snaps = [s for s in all_snaps if s != INDEX.stem]
    if not snaps:
        print("[FAIL] no snapshots (besides the index file) in references/")
        return 2

    text = INDEX.read_text(encoding="utf-8")
    cov = covered_snaps(text, snaps)
    missing = [s for s in snaps if s not in cov]

    print("=" * 62)
    print("snapshot-index coverage guard (inexbot-open)")
    print("=" * 62)
    print("index file              : references/crawl-state-index.md")
    print("snapshot files on disk  : %d" % len(snaps))
    print("covered by index rows   : %d" % len(cov))
    print()

    if missing:
        print("[FAIL] %d snapshot(s) have NO index row:" % len(missing))
        for s in missing:
            print("  - references/%s.md" % s)
        print()
        print("=> Fix: add the file name into references/crawl-state-index.md")
        print("   (keep range endpoints contiguous when using \"A ... B\" rows).")
        print("   NB: some snapshots carry a suffix (e.g. ...-assets.md);")
        print("       the index row must use the FULL file name.")
        return 1

    print("[OK] every crawl-state-*.md has an index row")
    print("     (this is the '5th question' -- not covered by the count check)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
