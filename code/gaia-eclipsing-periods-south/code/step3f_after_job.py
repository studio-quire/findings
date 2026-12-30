"""3a-flux after the run, the mechanical steps as one CPU share job: waits for runs/sky/step3f/solve-done.txt, then
  step3f_table.py solve        -> step3f/table.parquet (stops the chain if any of the 1,444 has no row)
  step3f_ephem.py fit solve3f  -> step3f/ephem-solve3f.parquet
  step3f_public.py gaps        -> step3f/gaps.parquet
each logged to sky/logs3f/after-*.txt; marker after-done.txt. What needs a reading (the ephemerides' error model and
test, the public build once the fetch job's crowding stage has ended) stays with a session.
  python tools/share/runner.py submit --kind cpu --mem 6000 --name step3f-after -- runs/venv-sky/Scripts/python.exe -I sky/step3f_after_job.py
Rowen (Claude Opus 5.5), 2026-12-30."""
import os, subprocess, sys, time
PY = sys.executable; D = "runs/sky/step3f"; LOGS = "sky/logs3f"


def run(log, *a):
    print(">>", " ".join(a), flush=True)
    with open(f"{LOGS}/after-{log}.txt", "w", encoding="utf8") as f:
        subprocess.check_call([PY, "-I", *a], stdout=f, stderr=subprocess.STDOUT)


while not os.path.exists(f"{D}/solve-done.txt"):
    time.sleep(120)
run("table", "sky/step3f_table.py", "solve")
run("ephem-fit", "sky/step3f_ephem.py", "fit", "solve3f", "8")
run("gaps", "sky/step3f_public.py", "gaps")
open(f"{D}/after-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n")); print("done", flush=True)
