"""Adversary batch 7, second pass: the guard of locked_run() in tools/score_locked.py and the dry run
tools/score_locked_dry.py, tried in a scratch copy of the repository under a temporary folder.

The scratch copy is a bare clone of this repository (it plays origin) and a working clone of that,
with data/corpus/open.json and lb.json copied in. A part of the open split plays the locked file, as
in the dry run of the plan. Nothing is run with --data locked, no locked document is read and
nothing is written into this repository.

Usage: .venv/bin/python -I tools/adversary/b7_guard2.py
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
PY = str(REPO / ".venv" / "bin" / "python")
SECRET = "ZZSECRET"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def drive(work, tmp, mode="start"):
    """One start of locked_run in the scratch copy; returns what it printed."""
    r = subprocess.run([PY, "-I", __file__, "--drive", str(work), str(tmp), mode], capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def driver(work, tmp, mode):
    sys.path.insert(0, str(Path(work) / "tools"))
    import corpus as C
    import score_locked as S

    class Stand(type(Path())):
        def relative_to(self, *_):
            return self.name

    tmp = Path(tmp)
    S.LOCKED_FILE, S.REPORT = tmp / "locked.json", Stand(tmp / "report.txt")
    rest, part = S.split(C.load("open"), 1)

    def scan(text):
        """Ids, words of 2+ signs, raw strings and field values of the stand-in that stand in a text."""
        fixed = {"KU-RO", "SA-RA2", "KI-RO"}
        ids = {r["id"] for r in part} | {r["doc"] for r in part}
        words = {"-".join(t["signs"]) for r in part for t in r["tokens"]
                 if t["t"] == "W" and len(t["signs"]) >= 2 and all(t["signs"])} - fixed
        raws = {t["raw"] for r in part for t in r["tokens"] if len(t.get("raw") or "") >= 3} - fixed
        other = {r[k] for r in part for k in ("scribe", "findspot", "context", "support") if len(r.get(k) or "") >= 3}
        sites = {r["site"] for r in part} - {S.HT}
        pools = (("ids", ids), ("words of 2+ signs", words), ("raw strings", raws), ("sites", sites), ("other fields", other))

        def found(x, where):
            return re.search(r"(?<![A-Za-z0-9*-])" + re.escape(x) + r"(?![A-Za-z0-9-])", where)

        # the report of an empty unseen part holds the fixed text of the script and nothing of the stand-in
        fixed_text = "\n".join(S.report(*S.run(rest, [], 0.01, 1), []))
        hit = {name: sum(1 for x in pool if found(x, text)) for name, pool in pools}
        mine = {name: sum(1 for x in pool if found(x, text) and not found(x, fixed_text)) for name, pool in pools}
        return (f"searched for {', '.join(f'{len(pool)} {name}' for name, pool in pools)} of the stand-in: found {hit}; "
                f"of these not also in the fixed text of the script (the report of an empty unseen part): {mine}")

    if mode == "scan":
        lines = S.locked_run(rest)
        print(f"stand-in run, {len(lines)} lines of the report: " + scan("\n".join(lines) + "\n" + S.REPORT.read_text(encoding="utf-8")))
        return
    if mode == "scantext":
        print(scan(sys.stdin.read()))
        return
    try:
        lines = S.locked_run(rest)
        print(f"RAN: {len(lines)} lines, first {lines[0]!r}")
    except SystemExit as e:
        print(f"EXIT: {e.code}")


def stand_in(work, tmp, breaker=None):
    """Part 1 of the open split as the locked file of the scratch run."""
    sys.path.insert(0, str(REPO / "tools"))
    import corpus as C
    import score_locked as S
    part = S.split(C.load("open"), 1)[1]
    if breaker == "fraction":
        part = [dict(r, tokens=[dict(t, v=SECRET) if t["t"] == "F" else t for t in r["tokens"]]) for r in part]
    elif breaker == "number":
        part = [dict(r, tokens=[dict(t, v=SECRET) if t["t"] == "N" else t for t in r["tokens"]]) for r in part]
    elif breaker == "signs":
        part = [dict(r, tokens=[dict(t, signs={SECRET: 1}) if t["t"] == "W" else t for t in r["tokens"]]) for r in part]
    elif breaker == "notjson":
        (Path(tmp) / "locked.json").write_bytes(b'{"records": [{"id": "' + SECRET.encode() + b'\xff"}]}')
        return
    (Path(tmp) / "locked.json").write_text(json.dumps({"records": part}, ensure_ascii=False), encoding="utf-8")


def main():
    before = git(REPO, "status", "--porcelain")
    with tempfile.TemporaryDirectory(prefix="b7g-") as top:
        top = Path(top)
        git(top, "clone", "-q", "--bare", str(REPO), "origin.git")
        git(top, "clone", "-q", "origin.git", "work")
        work = top / "work"
        for k, v in (("user.email", "a@b.c"), ("user.name", "t")):
            git(work, "config", k, v)
        (work / "data" / "corpus").mkdir(parents=True)
        for name in ("open.json", "lb.json"):
            shutil.copy(REPO / "data" / "corpus" / name, work / "data" / "corpus" / name)
        head = git(work, "rev-parse", "HEAD")
        print(f"scratch copy at commit {head[:7]}, clean: {not git(work, 'status', '--porcelain')}")

        def fresh():
            d = Path(tempfile.mkdtemp(dir=top))
            return d

        late = "--late" in sys.argv
        # 1. the dry run of the plan, in the clean scratch copy
        r = subprocess.run([PY, "-I", str(work / "tools" / "score_locked_dry.py"), "1"], capture_output=True, text=True)
        print("1. tools/score_locked_dry.py 1 in the scratch copy:")
        for line in (r.stdout + r.stderr).strip().split("\n"):
            print("      " + line[:230])
        if late:
            sections_7_8(top, work, fresh)
            return
        # 2. the tree
        tmp = fresh()
        print(f"2. clean tree, no locked file: {drive(work, tmp)}")
        (work / "tools" / "new_file.py").write_text("x = 1\n")
        print(f"   untracked file in tools/: {drive(work, tmp)}")
        (work / "tools" / "new_file.py").unlink()
        with (work / "tools" / "lab.py").open("a") as f:
            f.write("# x\n")
        print(f"   tracked file of tools/ changed: {drive(work, tmp)}")
        git(work, "add", "tools/lab.py")
        print(f"   the same change staged: {drive(work, tmp)}")
        git(work, "reset", "-q", "--hard", "HEAD")
        with (work / "locked" / "scoring.md").open("a") as f:
            f.write("x\n")
        print(f"   locked/scoring.md changed: {drive(work, tmp)}")
        git(work, "reset", "-q", "--hard", "HEAD")
        with (work / "locked" / "ids.txt").open("a") as f:
            f.write("x\n")
        print(f"   locked/ids.txt changed (outside the paths that are tested): {drive(work, tmp)}")
        git(work, "reset", "-q", "--hard", "HEAD")
        # 3. the commit
        git(work, "commit", "-q", "--allow-empty", "-m", "local only")
        print(f"3. a commit that was never pushed: {drive(work, tmp)}")
        git(work, "push", "-q", "origin", "HEAD:refs/heads/wip/devserver")
        print(f"   the same commit pushed to another branch of origin (git branch -r --contains: "
              f"{git(work, 'branch', '-r', '--contains', 'HEAD').split()}): {drive(work, tmp)}")
        git(work, "push", "-q", "origin", "HEAD:refs/heads/main")
        print(f"   the same commit pushed to main: {drive(work, tmp)}")
        git(work, "checkout", "-q", "--detach", head)
        print(f"   an older commit of main checked out: {drive(work, tmp)}")
        git(work, "checkout", "-q", "main")
        # 4. the two pinned files
        for name in ("open.json", "lb.json"):
            p = work / "data" / "corpus" / name
            with p.open("a") as f:
                f.write(" ")
            print(f"4. one space added to data/corpus/{name}: {drive(work, tmp)}")
            shutil.copy(REPO / "data" / "corpus" / name, p)
        # 5. the marker and a second start
        tmp = fresh()
        stand_in(work, tmp)
        print(f"5. stand-in as the locked file: {drive(work, tmp)[:120]}")
        print(f"   second start: {drive(work, tmp)}")
        # 6. errors whose message would quote the text
        for breaker in ("fraction", "number", "signs", "notjson"):
            tmp = fresh()
            stand_in(work, tmp, breaker)
            out = drive(work, tmp)
            marker = (tmp / "report.txt").read_text(encoding="utf-8").strip() if (tmp / "report.txt").exists() else "(no file)"
            print(f"6. stand-in with {SECRET} as every {breaker}: {out}")
            print(f"   the made-up string in what was printed: {SECRET in out}; marker: {marker!r}; start after the stop: {drive(work, tmp)}")
        sections_7_8(top, work, fresh)
    after = git(REPO, "status", "--porcelain")
    print(f"this repository: git status before and after equal: {before == after}; locked/texts exists: {(REPO / 'locked' / 'texts').exists()}; "
          f"ledger/reports/locked-score.txt exists: {(REPO / 'ledger' / 'reports' / 'locked-score.txt').exists()}")


def sections_7_8(top, work, fresh):
    if True:
        # 7. a run that is killed
        tmp = fresh()
        stand_in(work, tmp)
        p = subprocess.Popen([PY, "-I", __file__, "--drive", str(work), str(tmp), "start"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for _ in range(200):
            if (tmp / "report.txt").exists():
                break
            time.sleep(0.05)
        time.sleep(1.0)
        p.send_signal(signal.SIGKILL)
        out = p.communicate()[0]
        marker = (tmp / "report.txt").read_text(encoding="utf-8").strip() if (tmp / "report.txt").exists() else "(no file)"
        print(f"7. a run killed after one second: printed {out.strip()!r}; marker: {marker!r}; next start: {drive(work, tmp)}")
        tmp = fresh()
        stand_in(work, tmp)
        p = subprocess.Popen([PY, "-I", __file__, "--drive", str(work), str(tmp), "start"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for _ in range(200):
            if (tmp / "report.txt").exists():
                break
            time.sleep(0.05)
        time.sleep(1.0)
        p.send_signal(signal.SIGINT)
        out = p.communicate()[0]
        marker = (tmp / "report.txt").read_text(encoding="utf-8").strip() if (tmp / "report.txt").exists() else "(no file)"
        last = out.strip().split("\n")[-1] if out.strip() else ""
        r = subprocess.run([PY, "-I", __file__, "--drive", str(work), str(fresh()), "scantext"], input=out, capture_output=True, text=True)
        print(f"   a run interrupted from the keyboard: last line printed {last!r}; lines printed {len(out.strip().splitlines())} "
              f"(a traceback: file, line, function and source line of each frame); {r.stdout.strip()}; marker: {marker!r}")
        # 8. does the report of a run hold anything of the stand-in?
        tmp = fresh()
        stand_in(work, tmp)
        print("8. " + drive(work, tmp, "scan"))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--drive":
        driver(*sys.argv[2:5])
    else:
        main()
