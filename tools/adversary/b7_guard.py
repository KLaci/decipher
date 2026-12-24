"""Adversary batch 7: the "is the commit pushed" test of tools/score_locked.py (git branch -r
--contains), tried in a throwaway repository. A commit that was never pushed to main is still
contained in a branch of origin once a snapshot of the working tree, made with HEAD as its parent,
has been pushed to another branch, which is what the hourly snapshot of this machine does.
Touches nothing outside a temporary folder.

--files: every file of the repository that a plumbing run (--data split:1, never the locked run)
opens, and whether the guard of main() covers it (git status on tools/ and locked/scoring.md) or
the report head pins it.

Usage: .venv/bin/python -I tools/adversary/b7_guard.py [--files]
"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def git(cwd, *args, env=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True, env=env).stdout.strip()


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        git(tmp, "init", "-q", "--bare", "origin.git")
        git(tmp, "clone", "-q", "origin.git", "work")
        w = tmp / "work"
        for k, v in (("user.email", "a@b.c"), ("user.name", "t")):
            git(w, "config", k, v)
        git(w, "checkout", "-q", "-b", "main")
        (w / "f").write_text("1\n")
        git(w, "add", "f")
        git(w, "commit", "-q", "-m", "pushed")
        git(w, "push", "-q", "origin", "main")
        (w / "f").write_text("2\n")
        git(w, "commit", "-q", "-am", "local, never pushed to main")
        (w / "scratch.txt").write_text("x\n")
        head = git(w, "rev-parse", "HEAD")
        env = dict(os.environ, GIT_INDEX_FILE=str(tmp / "idx"))
        git(w, "read-tree", "HEAD", env=env)
        git(w, "add", "-A", env=env)
        tree = git(w, "write-tree", env=env)
        snap = subprocess.run(["git", "commit-tree", tree, "-p", head], cwd=w, input="snapshot\n", capture_output=True, text=True, check=True).stdout.strip()
        git(w, "update-ref", "refs/wip/devserver", snap)
        git(w, "push", "-q", "origin", "refs/wip/devserver:refs/heads/wip/devserver")
        print(f"git branch -r --contains HEAD: {git(w, 'branch', '-r', '--contains', head).split()}")
        on_main = subprocess.run(["git", "merge-base", "--is-ancestor", head, "origin/main"], cwd=w).returncode == 0
        print(f"HEAD is on origin/main: {on_main}")


def files():
    opened = set()

    def hook(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            opened.add(os.path.abspath(os.fsdecode(args[0])))

    sys.addaudithook(hook)
    sys.path.insert(0, str(ROOT / "tools"))
    import score_locked as S
    sys.argv = ["score_locked.py", "--data", "split:1", "--scale", "0.02"]
    err = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(err):
        S.main()
    lines = out.getvalue().splitlines()
    print(f"plumbing run: {len(lines)} lines on stdout, first: {lines[0][:60]!r}; stderr: {len(err.getvalue())} characters")
    rel = sorted(os.path.relpath(f, ROOT) for f in opened if f.startswith(str(ROOT) + os.sep) and os.path.isfile(f))
    rel = [f for f in rel if not f.startswith((".venv" + os.sep, ".git" + os.sep))]
    groups = {}
    for f in rel:
        ignored = subprocess.run(["git", "check-ignore", "-q", f], cwd=ROOT).returncode == 0
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=ROOT, capture_output=True).returncode == 0
        if f.endswith(".pyc"):
            g = "bytecode, ignored by git, used when date and size of the source match"
        elif f.startswith("tools" + os.sep) or f == os.path.join("locked", "scoring.md"):
            g = "under tools/: covered by the git status test" + ("" if tracked else " (untracked: the test refuses)")
        elif ignored:
            g = "IGNORED BY GIT, no hash in the report head"
        elif tracked:
            g = "TRACKED, outside the paths of the git status test"
        else:
            g = "untracked, outside the paths of the git status test"
        groups.setdefault(g, []).append(f)
    for g, fs in groups.items():
        print(f"{g}: {len(fs)}")
        if not g.startswith(("bytecode", "under tools/: covered by the git status test")) or "untracked" in g:
            for f in fs:
                print(f"   {f}")


if __name__ == "__main__":
    files() if "--files" in sys.argv[1:] else main()
