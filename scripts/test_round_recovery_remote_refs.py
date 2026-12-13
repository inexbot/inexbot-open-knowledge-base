#!/usr/bin/env python3
"""Regression test for check_round_recovery.py's remote-tracking-ref check.

Why this exists
---------------
On 2026-12-12 the guard reported

    [WARN] working tree clean but HEAD is NOT in the remote.   (exit 1)

on a repo whose push had SUCCEEDED.  Cause: the script only consulted
`refs/remotes/sshcheck/main`, which is refreshed solely by an explicit
`git fetch <ssh-url> main:refs/remotes/sshcheck/main`.  A push over HTTPS
(`git push origin main`) updates `refs/remotes/origin/main` and leaves
`sshcheck/main` stale -- so the guard cried wolf on a healthy repo.

That is the "恒红 / 假阳性 generator" failure class of SKILL.md trap 47:
a guard that always reports a problem is as useless as one that never does.

Per references/guard-script-verification.md, a guard's green is only
meaningful if we have also PROVEN it can go red, and that it does not go
red on a legal sample.  So this test asserts BOTH directions.

Cases
-----
1. HEAD contained in `origin/main` only (sshcheck absent)
   -> must be exit 0   (the 2026-12-12 false-positive case)
2. HEAD contained in `sshcheck/main` only
   -> must be exit 0   (the classic SSH-push case)
3. remote-tracking refs BEHIND HEAD (real "not pushed")
   -> must be exit 1   (the guard must still be able to go red)
4. uncommitted file in the worktree
   -> must be exit 1   (the primary "not committed" signal still works)
5. NO remote-tracking ref at all
   -> must be exit 0, but must NOT claim "in the remote"
      (unknown != "not pushed"; honesty of the message is the point)

Usage
-----
  /usr/bin/python3 scripts/test_round_recovery_remote_refs.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_round_recovery.py"
# NOTE: these are git CONFIG options, not a sub-command -- they must NOT
# contain a leading "git".  (The first version of this file had
# GIT = ["git", "-c", ...] and passed it to `git -C <repo> ...` => git saw
# "git" as a sub-command and every commit failed with
#     git: 'git' is not a git command.
# which made every synthetic repo have NO commits => every case failed.)
GIT_CFG = ["-c", "user.email=t@t", "-c", "user.name=t"]


def _run(*args, cwd):
    return subprocess.run(["git", "-C", str(cwd), *args],
                          capture_output=True, text=True)


def _commit(repo, msg):
    r = subprocess.run(["git", "-C", str(repo), *GIT_CFG, "commit", "-qm", msg],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("commit failed: %s" % r.stderr.strip()[:300])


def make_repo(tmp: Path) -> Path:
    """A git repo with one commit on `main` and a tracked file."""
    repo = tmp / "repo"
    repo.mkdir()
    _run("init", "-q", "-b", "main", cwd=repo)
    (repo / "doc.md").write_text("hello\n", encoding="utf-8")
    _run("add", "-A", cwd=repo)
    _commit(repo, "init")
    return repo


def install_guard(repo: Path) -> Path:
    """Copy the guard into <repo>/scripts/ and TRACK it.

    The guard derives its repo root from its own location
    (`Path(__file__).resolve().parent.parent`), so running it from the
    synthetic repo is what makes it testable at all.

    Tracking matters: if the copied file were left untracked, `git status
    --porcelain` would ALWAYS report it as dirty => the guard would
    always exit 1 => every "must be exit 0" case would fail for a reason
    that has nothing to do with the remote-ref logic.
    """
    scripts = repo / "scripts"
    scripts.mkdir(exist_ok=True)
    target = scripts / "check_round_recovery.py"
    target.write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    _run("add", "-A", cwd=repo)
    _commit(repo, "add guard under test")
    return target


def set_ref(repo: Path, ref: str, sha: str) -> None:
    _run("update-ref", ref, sha, cwd=repo)


def head_sha(repo: Path) -> str:
    return _run("rev-parse", "HEAD", cwd=repo).stdout.strip()


def prev_sha(repo: Path) -> str:
    return _run("rev-parse", "HEAD~1", cwd=repo).stdout.strip()


def run_guard(repo: Path):
    """Run the guard with its repo root pointed at our synthetic repo."""
    target = repo / "scripts" / "check_round_recovery.py"
    r = subprocess.run(["/usr/bin/python3", str(target)],
                       capture_output=True, text=True)
    return r.returncode, r.stdout


def case(name, fn):
    ok = fn()
    print(f"  [{'OK' if ok else 'FAIL'}] {name}")
    return ok


def main() -> int:
    results = []

    # --- case 1: HEAD only in origin/main (sshcheck absent) ---------------
    def c1():
        with tempfile.TemporaryDirectory() as td:
            repo = make_repo(Path(td))
            install_guard(repo)
            set_ref(repo, "refs/remotes/origin/main", head_sha(repo))
            # deliberately NO sshcheck ref -> the 2026-12-12 false positive
            code, out = run_guard(repo)
            if code != 0:
                print("      expected exit 0, got", code)
                print("      ---output---")
                print(out)
                return False
            return "HEAD in remote    : True" in out
    results.append(case("origin/main only (stale/absent sshcheck) -> exit 0", c1))

    # --- case 2: HEAD only in sshcheck/main --------------------------------
    def c2():
        with tempfile.TemporaryDirectory() as td:
            repo = make_repo(Path(td))
            install_guard(repo)
            set_ref(repo, "refs/remotes/sshcheck/main", head_sha(repo))
            code, out = run_guard(repo)
            if code != 0:
                print("      expected exit 0, got", code)
                print("      ---output---")
                print(out)
                return False
            return "HEAD in remote    : True" in out
    results.append(case("sshcheck/main only -> exit 0", c2))

    # --- case 3: remote refs BEHIND HEAD -> guard must go red -------------
    def c3():
        with tempfile.TemporaryDirectory() as td:
            repo = make_repo(Path(td))
            install_guard(repo)
            # a second commit => HEAD is ahead of every remote ref
            (repo / "doc.md").write_text("v2\n", encoding="utf-8")
            _run("add", "-A", cwd=repo)
            _commit(repo, "second")
            set_ref(repo, "refs/remotes/origin/main", prev_sha(repo))
            set_ref(repo, "refs/remotes/sshcheck/main", prev_sha(repo))
            code, out = run_guard(repo)
            if code != 1:
                print("      expected exit 1, got", code)
                print("      ---output---")
                print(out)
                return False
            return "NOT in the remote" in out
    results.append(case("remote refs behind HEAD -> exit 1", c3))

    # --- case 4: uncommitted work still reported ---------------------------
    def c4():
        with tempfile.TemporaryDirectory() as td:
            repo = make_repo(Path(td))
            install_guard(repo)
            set_ref(repo, "refs/remotes/origin/main", head_sha(repo))
            (repo / "doc.md").write_text("changed\n", encoding="utf-8")
            code, out = run_guard(repo)
            if code != 1:
                print("      expected exit 1, got", code)
                print("      ---output---")
                print(out)
                return False
            return "uncommitted work found" in out
    results.append(case("uncommitted work -> exit 1", c4))

    # --- case 5: no remote-tracking ref at all -----------------------------
    # Unknown push state must NOT be reported as "in the remote" (that is
    # an overclaim), and must NOT be reported as a failure either (that
    # would be a false positive on a fresh clone).
    def c5():
        with tempfile.TemporaryDirectory() as td:
            repo = make_repo(Path(td))
            install_guard(repo)
            code, out = run_guard(repo)
            if code != 0:
                print("      expected exit 0, got", code)
                print("      ---output---")
                print(out)
                return False
            if "in the remote" in out:
                print("      overclaimed remote state: guard says 'in the remote'")
                print(out)
                return False
            return "unknown" in out.lower()
    results.append(case("no remote-tracking ref -> exit 0, remote state unknown", c5))

    passed = sum(1 for r in results if r)
    total = len(results)
    print()
    if passed == total:
        print(f"REGRESSION_OK: {passed}/{total} cases as expected")
        return 0
    print(f"REGRESSION_FAIL: {passed}/{total} cases as expected")
    return 1


if __name__ == "__main__":
    sys.exit(main())
