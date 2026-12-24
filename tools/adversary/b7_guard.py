"""Adversary batch 7: the "is the commit pushed" test of tools/score_locked.py (git branch -r
--contains), tried in a throwaway repository. A commit that was never pushed to main is still
contained in a branch of origin once a snapshot of the working tree, made with HEAD as its parent,
has been pushed to another branch, which is what the hourly snapshot of this machine does.
Touches nothing outside a temporary folder.

Usage: .venv/bin/python -I tools/adversary/b7_guard.py
"""
import os
import subprocess
import tempfile
from pathlib import Path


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


if __name__ == "__main__":
    main()
