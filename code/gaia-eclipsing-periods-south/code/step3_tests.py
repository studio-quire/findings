"""Step 3a's tests, each once, after the freeze (design-step3.md > The tests), as one CPU share job:
  1. waits for the fetch's marker runs/sky/step3/test-inputs.txt (the test curves with crowding, and Gaia's readings);
  2. asks ESA's archive for the Gaia readings of test stars V3 doesn't hold (runs/sky/lc/v3/missing.txt; `step3_run.py`
     counts a star there as asked, so without this it would have no answer), into runs/sky/lc/v3-esa;
  3. for each test, in order (test3 with tess3, the judged pair; agree3; css3; bulge3, shown): checks the frozen
     fingerprints (step3_freeze.check), runs step3_run.py on its sets, checks again, and runs step3_test.py once, its
     output kept in sky/logs3/test-NAME.txt. A test whose log exists has been had and isn't run again;
  4. writes runs/sky/step3/tests-done.txt (a `sup todo when-file` wakes a session).
Gaia alone is not run on the test stars: part 5's tests of it are to be designed on these stars unseen.

  python tools/share/runner.py submit --kind cpu --mem 6000 --name step3-tests -- runs/venv-sky/Scripts/python.exe -I sky/step3_tests.py

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-28, before any test star was searched."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from step3_freeze import check

PY = sys.executable
SKY = os.path.join(ROOT, "runs", "sky")
TESTS = [("test3", "tess3"), ("agree3",), ("css3",), ("bulge3",)]
SETS = sorted({s for g in TESTS for s in g})


def have_gaia():
    """Stars with Gaia readings in any runs/sky/lc folder (source_id column only)."""
    import glob
    import pandas as pd
    have = set()
    for f in glob.glob(os.path.join(SKY, "lc", "*", "part-*.csv")):
        try:
            have |= set(pd.read_csv(f, usecols=["source_id"]).source_id.unique())
        except Exception:
            pass
    return have


def esa_for_missing():
    miss = os.path.join(SKY, "lc", "v3", "missing.txt")
    if not os.path.exists(miss):
        return
    v3_missing = {int(l.split()[0]) for l in open(miss) if l.strip()}
    want = [int(l) for s in SETS for l in open(os.path.join(SKY, "step3", f"{s}.ids")) if l.strip()]
    have = have_gaia()
    need = sorted({i for i in want if i in v3_missing and i not in have})
    print(time.strftime("%m-%d %H:%M"), len(need), "test stars V3 holds no Gaia readings for: asking ESA", flush=True)
    if need:
        ids = os.path.join(SKY, "step3", "gaia_need_test_esa.ids")
        open(ids, "w").write("".join(f"{i}\n" for i in need))
        r = subprocess.run([PY, "-I", os.path.join(HERE, "lightcurves.py"), ids, os.path.join(SKY, "lc", "v3-esa"), "--batch", "20"])
        if r.returncode:
            sys.exit(f"lightcurves.py exit {r.returncode}: no test run")


def main():
    marker = os.path.join(SKY, "step3", "test-inputs.txt")
    while not os.path.exists(marker):
        print(time.strftime("%m-%d %H:%M"), "waiting for", marker, flush=True)
        time.sleep(300)
    check()
    esa_for_missing()
    os.makedirs(os.path.join(HERE, "logs3"), exist_ok=True)
    for g in TESTS:
        log = os.path.join(HERE, "logs3", f"test-{g[0]}.txt")
        if os.path.exists(log):
            print(*g, "had its test", flush=True); continue
        check(); print(time.strftime("%m-%d %H:%M"), *g, ": frozen files checked", flush=True)
        for s in g:
            r = subprocess.run([PY, "-I", os.path.join(HERE, "step3_run.py"), s, "6"]).returncode
            if r:
                sys.exit(f"step3_run.py {s}: exit {r}")      # nothing has been scored: mend and submit again
        check()
        r = subprocess.run([PY, "-I", os.path.join(HERE, "step3_test.py"), *g], capture_output=True, text=True,
                           encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, cwd=ROOT)
        print(r.stderr[-3000:], "exit", r.returncode, flush=True)
        if r.returncode:
            print(r.stdout[:600]); sys.exit(f"step3_test.py {g} stopped")
        open(log, "w", encoding="utf-8", newline="\n").write(r.stdout)
        open(os.path.join(SKY, "step3", f"ready-test-{g[0]}.txt"), "w").write(f"sky/logs3/test-{g[0]}.txt\n")
        print(time.strftime("%m-%d %H:%M"), *g, "scored:", log, flush=True)
    open(os.path.join(SKY, "step3", "tests-done.txt"), "w").write(time.strftime("%Y-%m-%d %H:%M\n"))
    print("all tests done", flush=True)


if __name__ == "__main__":
    main()
