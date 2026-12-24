"""Adversary batch 4, P4 follow-up: false passes of tools/acct_words.py on accounts with no arithmetic
(acct-null:<seed>, random numbers), by number of shuffles. A valid family-wise p under 0.05 should pass
at most one corpus in twenty.

Usage: .venv/bin/python -I tools/adversary/b4_p4c.py [--seeds 20] [--perms 200,1000]
"""
import argparse
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import acct_words as AW  # noqa: E402


def run(corpus, perms):
    old = sys.argv
    sys.argv = ["acct_words.py", "--corpus", corpus, "--perms", str(perms), "--seed", "1"]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            AW.main()
    finally:
        sys.argv = old
    return buf.getvalue().splitlines()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--perms", default="200,1000")
    a = ap.parse_args()
    for perms in (int(x) for x in a.perms.split(",")):
        with_pass, pairs, least, live = 0, 0, 0, []
        for sd in range(1, a.seeds + 1):
            lines = run(f"acct-null:{sd}", perms)
            live.append(int(lines[0].split(" tests, ")[1].split(" ")[0]))
            rows = [ln.split("\t") for ln in lines[2:] if "\t" in ln]
            passed = [r for r in rows if len(r) > 8 and r[8].startswith("PASS")]
            floor = [r for r in rows if abs(float(r[7]) - 1 / (perms + 1)) < 1e-4]
            with_pass += bool(passed)
            pairs += len(passed)
            least += len(floor)
            for r in passed:
                print(f"   shuffles {perms}, acct-null:{sd}: " + " ".join(r[:8]), flush=True)
        print(f"shuffles {perms}: corpora with a passing pair {with_pass} of {a.seeds}; passing pairs {pairs}; "
              f"rows at the smallest family-wise p (hits rule aside) {least}; tests that can occur per corpus about {sum(live) / len(live):.0f}; "
              f"tests / (shuffles + 1) = {sum(live) / len(live) / (perms + 1):.2f}", flush=True)


if __name__ == "__main__":
    main()
