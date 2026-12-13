#!/usr/bin/env python3
"""Round-0-step verifier for the inexbot-open KB cron.

Answers ONE question: "did the previous round's work actually get committed?"

Why this exists
---------------
The "report says no leftovers but the work was never committed" failure has
recurred 7+ rounds in a row (11-21 .. 11-27).  Two things make it stubborn:

  1. `git add -u` / `git commit -a` stage only TRACKED files' modifications --
     untracked (`??`) additions are systematically dropped every single round.
  2. There is NO external signal telling you to check.  A previous round that
     finished with `ok` can still have uncommitted work; a previous round that
     died with `error: HTTP 429` can have ALREADY committed everything.
     Only `git status` can tell them apart.

So this script runs the three unconditional checks (plus the push-state check)
and prints a single verdict line.  Run it FIRST, every round, before deciding
what to do -- not "if the previous round looks suspicious".

Usage
-----
  /usr/bin/python3 scripts/check_round_recovery.py            # human-readable
  /usr/bin/python3 scripts/check_round_recovery.py --json     # machine-readable

Exit codes
----------
  0 = clean: previous round's work IS committed (nothing to redo)
  1 = uncommitted work found: re-commit it (do NOT rewrite the content --
      see references/cron-round-recovery-playbook.md)
  2 = could not determine (e.g. not a git repo / git missing)
"""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def git(*args, check=True):
    try:
        r = subprocess.run(["git", "-C", str(REPO), *args],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None if check else ""
    if check and r.returncode != 0:
        return None
    return r.stdout.strip()


def main() -> int:
    if not (REPO / ".git").exists():
        print(f"[FAIL] not a git repo: {REPO}")
        return 2

    status = git("status", "--porcelain") or ""
    dirty = [ln for ln in status.splitlines() if ln.strip()]
    untracked = git("ls-files", "--others", "--exclude-standard") or ""
    untracked_list = [ln for ln in untracked.splitlines() if ln.strip()]

    log = git("log", "--oneline", "-3") or ""
    head = git("rev-parse", "HEAD") or ""

    # ---- remote check: try EVERY known remote-tracking ref --------------
    #
    # 2026-12-12: this used to look at `refs/remotes/sshcheck/main` ONLY.
    # That ref is only refreshed by an explicit `git fetch <ssh-url> main:...`.
    # When the previous round pushed over HTTPS (`git push origin main`), the
    # push updated `refs/remotes/origin/main` but left `sshcheck/main` at its
    # old value => this script reported
    #     [WARN] working tree clean but HEAD is NOT in the remote.  (exit 1)
    # even though the push had succeeded and `merge-base` against
    # `origin/main` said YES.  A FALSE POSITIVE on a guard is exactly the
    # failure class of SKILL.md trap 47 -- it cries wolf on a healthy repo.
    #
    # Fix: consider every remote-tracking ref we know about and report the
    # FIRST one that contains HEAD.  Only if NONE contains HEAD do we warn.
    remote_refs = [
        "refs/remotes/sshcheck/main",
        "refs/remotes/origin/main",
        "refs/remotes/upstream/main",
    ]
    remote_head = ""
    in_remote = None
    matched_ref = None
    checked = []
    for ref in remote_refs:
        ref_head = git("rev-parse", ref) or ""
        if not ref_head:
            continue
        checked.append((ref, ref_head))
        if head and subprocess.run(
            ["git", "-C", str(REPO), "merge-base", "--is-ancestor", head, ref],
            capture_output=True, timeout=60).returncode == 0:
            in_remote = True
            remote_head = ref_head
            matched_ref = ref
            break
    else:
        # No ref contained HEAD.
        #
        # If we saw at least one remote-tracking ref, we KNOW the answer:
        # HEAD is genuinely not in any of them -> real "not pushed".
        # If we saw NONE, the push state is simply UNKNOWN (fresh clone /
        # no fetch yet).  Reporting that as "not in the remote" would be a
        # false positive (trap 47 again), and reporting it as "in the
        # remote" would be an overclaim.  -> "unknown".
        if checked:
            remote_head = checked[0][1]
            in_remote = False
        else:
            in_remote = None
            unknown_remote = True
    if not checked and in_remote is None:
        unknown_remote = True
    else:
        unknown_remote = False

    out = {
        "head": head,
        "remote_head": remote_head,
        "matched_ref": matched_ref,
        "refs_checked": [r for r, _ in checked],
        "head_in_remote": in_remote,
        "dirty_count": len(dirty),
        "dirty": dirty,
        "untracked": untracked_list,
        "recent_log": log.splitlines(),
    }

    if "--json" in sys.argv:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=== round-0 recovery check ===")
        print(f"  HEAD              : {head[:12] or '(unknown)'}")
        print(f"  remote (matched)  : {remote_head[:12] or '(unknown)'}"
              + (f"  via {matched_ref}" if matched_ref else ""))
        if len(checked) > 1:
            others = ", ".join(f"{r.split('/')[2]}@{h[:8]}" for r, h in checked
                               if r != matched_ref)
            print(f"  other refs        : {others}")
        print(f"  HEAD in remote    : {in_remote if not unknown_remote else 'unknown'}")
        print(f"  dirty entries     : {len(dirty)}")
        for ln in dirty:
            print(f"      {ln}")
        print(f"  untracked files   : {len(untracked_list)}")
        for ln in untracked_list:
            print(f"      {ln}")
        print("  recent commits:")
        for ln in out["recent_log"]:
            print(f"      {ln}")

    # ---- verdict -------------------------------------------------------
    if not status:
        # `git status --porcelain` failing (git missing / not a repo) returns
        # None -> "" -> indistinguishable from "clean".  Guard against it so a
        # broken environment can never masquerade as "nothing to do".
        probe = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain"],
                               capture_output=True, text=True, timeout=60)
        if probe.returncode != 0:
            print(f"[FAIL] git status failed: {probe.stderr.strip()[:200]}")
            return 2

    if dirty:
        print()
        print("[FAIL] uncommitted work found from a previous round.")
        print("  -> Do NOT rewrite the content. Inspect each entry:")
        print("     valid artifacts  -> `git add -A` + commit + push")
        print("     half-finished    -> fix the half, THEN commit + push")
        print("     script needs a run -> RUN IT FIRST (a script that was")
        print("     committed without ever being executed is still unverified).")
        print("  -> See references/cron-round-recovery-playbook.md")
        return 1

    print()
    if in_remote is False:
        print("[WARN] working tree clean but HEAD is NOT in the remote.")
        print("       push is required (push failure != work not committed).")
        print("       -> If you already pushed, this may be a STALE remote-tracking")
        print("          ref: `sshcheck/main` is only refreshed by an explicit")
        print("          `git fetch <ssh-url> main:refs/remotes/sshcheck/main`.")
        print("          Refresh it, then re-run. See")
        print("          references/git-push-transport-recovery.md")
        return 1
    if in_remote is None:
        # Unknown push state (no remote-tracking ref available).  Not a
        # failure: the work IS committed locally, which is what this guard
        # primarily asks.  Say so honestly instead of crying wolf.
        print("[OK] previous round's work is committed (push state UNKNOWN:")
        print("     no remote-tracking ref available to verify against).")
        print("     -> nothing to redo this round; continue with the standard sequence.")
        return 0
    print("[OK] previous round's work is committed and in the remote.")
    print("     -> nothing to redo this round; continue with the standard sequence.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
