"""Step 3a's run on the stars to solve (solve3a, 2,816), as one CPU share job, with the frozen path: waits for the
fetch's marker runs/sky/step3/solve3a-inputs.txt (curves and Gaia's readings), asks ESA's archive for the stars V3 holds
no Gaia readings for (as step3_tests.py does for the tests), checks the frozen files (step3_freeze.check), runs
step3_run.py solve3a, then the carried odds (step3_run.py odds solve3a), and writes runs/sky/step3/solve-done.txt.
The search doesn't wait for the tests: a failed test changes the odds (taken from the test stars), not the answers.
  python tools/share/runner.py submit --kind cpu --mem 6000 --name step3-solve -- runs/venv-sky/Scripts/python.exe -I sky/step3_solve_job.py
Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-28, after the freeze."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from step3_freeze import check
from step3_tests import have_gaia

PY = sys.executable
SKY = os.path.join(ROOT, "runs", "sky")


def esa_for_missing():
    miss = os.path.join(SKY, "lc", "v3", "missing.txt")
    if not os.path.exists(miss):
        return
    v3_missing = {int(l.split()[0]) for l in open(miss) if l.strip()}
    want = [int(l) for l in open(os.path.join(SKY, "step3", "solve3a.ids")) if l.strip()]
    have = have_gaia()
    need = sorted({i for i in want if i in v3_missing and i not in have})
    print(time.strftime("%m-%d %H:%M"), len(need), "stars to solve V3 holds no Gaia readings for: asking ESA", flush=True)
    if need:
        ids = os.path.join(SKY, "step3", "gaia_need_solve_esa.ids")
        open(ids, "w").write("".join(f"{i}\n" for i in need))
        r = subprocess.run([PY, "-I", os.path.join(HERE, "lightcurves.py"), ids, os.path.join(SKY, "lc", "v3-esa"), "--batch", "20"])
        if r.returncode:
            sys.exit(f"lightcurves.py exit {r.returncode}: no run")


def main():
    marker = os.path.join(SKY, "step3", "solve3a-inputs.txt")
    while not os.path.exists(marker):
        print(time.strftime("%m-%d %H:%M"), "waiting for", marker, flush=True)
        time.sleep(600)
    check()
    esa_for_missing()
    check()
    for args in (["solve3a", "6"], ["odds", "solve3a"]):
        r = subprocess.run([PY, "-I", os.path.join(HERE, "step3_run.py"), *args]).returncode
        if r:
            sys.exit(f"step3_run.py {' '.join(args)}: exit {r}")
    open(os.path.join(SKY, "step3", "solve-done.txt"), "w").write(time.strftime("%Y-%m-%d %H:%M\n"))
    print("the run on the stars to solve is done", flush=True)


if __name__ == "__main__":
    main()
