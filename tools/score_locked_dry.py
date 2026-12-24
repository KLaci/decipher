"""Dry run of the `--data locked` branch of tools/score_locked.py on a stand-in.

Part <seed> of the open split is written to a temporary file that plays
locked/texts/locked.json, and the rest of the open split plays the open part. The real guard
runs (clean tree, commit on origin/main, pinned input files); only the two paths are moved to
a temporary folder. Reads no locked document and writes nothing into the repository.

Checks: the report equals the one of `--data split:<seed>` below its head; the report file is
there after the run and a second start is refused; a stand-in that breaks a test stops the run
with the kind of error only, leaves the started-marker, and a new start is refused.

Usage: .venv/bin/python -I tools/score_locked_dry.py [seed]
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus as C  # noqa: E402
import score_locked as S  # noqa: E402


class Stand(type(Path())):
    """A report path outside the repository: messages name it by its file name."""

    def relative_to(self, *_):
        return self.name


def attempt(open_recs):
    try:
        return S.locked_run(open_recs), None
    except SystemExit as e:
        return None, str(e.code)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    rest, part = S.split(C.load("open"), seed)
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        S.LOCKED_FILE, S.REPORT = tmp / "locked.json", Stand(tmp / "report.txt")

        lines, stop = attempt(rest)
        print(f"no stand-in file yet: {stop}")
        ok &= lines is None and not S.REPORT.exists()
        if "run tools/build_corpus.py --locked first" not in (stop or ""):
            print("the guard refused before the run; nothing else is checked")
            return 1

        S.LOCKED_FILE.write_text(json.dumps({"records": part}, ensure_ascii=False), encoding="utf-8")
        lines, stop = attempt(rest)
        if lines is None:
            print(f"the run on the stand-in stopped: {stop}")
            return 1
        c, results = S.run(rest, part, 1.0, 1)
        same = lines[6:] == S.report(c, results, [])
        written = S.REPORT.read_text(encoding="utf-8") == "\n".join(lines) + "\n"
        print(f"stand-in run: {len(lines)} lines, head {lines[:2]}; equal to the split run below the head: {same}; "
              f"report file written: {written}")
        ok &= same and written
        lines, stop = attempt(rest)
        print(f"second start: {stop}")
        ok &= lines is None

        S.REPORT.unlink()
        broken = [dict(r) for r in part]
        del broken[0]["tokens"]
        S.LOCKED_FILE.write_text(json.dumps({"records": broken}, ensure_ascii=False), encoding="utf-8")
        lines, stop = attempt(rest)
        marker = S.REPORT.read_text(encoding="utf-8") if S.REPORT.exists() else ""
        print(f"broken stand-in: {stop}")
        print(f"marker left: {marker.strip()!r}")
        ok &= lines is None and "not finished" in marker and "KeyError" in (stop or "")
        lines, stop = attempt(rest)
        print(f"start after a stop: {stop}")
        ok &= lines is None
    print("DRY RUN PASSED" if ok else "DRY RUN FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
