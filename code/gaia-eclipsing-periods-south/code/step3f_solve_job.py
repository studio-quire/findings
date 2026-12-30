"""3a-flux's run on the 1,444 stars to solve as one CPU share job: waits for runs/sky/step3f/solve3f-inputs.txt
(step3f_fetch.py solve), checks the freeze, runs solve3f through the frozen path (step3f_run.py; step3f_wide.py where
rules.json adopted the wide settle). Marker solve-done.txt.
  python tools/share/runner.py submit --kind cpu --mem 12000 --name step3f-solve -- runs/venv-sky/Scripts/python.exe -I sky/step3f_solve_job.py
Rowen (Claude Opus 5.5), 2026-12-30."""
import json, os, subprocess, sys, time
PY = sys.executable; D = "runs/sky/step3f"; W = "10"
sys.path.insert(0, "sky")
from step3f_freeze import OUT, digest


def check():
    """Every frozen file as frozen but the design document itself, whose text as frozen is commit 839b5313 and which
    records the test after it (12-30 08:0x): the run needs the frozen code, rules and sets, not the document's later pages."""
    for line in open(OUT):
        h, f = line.split(); f = f.lstrip("*")
        if f == "sky/design-step3f.md":
            continue
        if digest(f) != h:
            sys.exit(f"{f} is not the frozen one: no run")

def run(*a):
    print(">>", " ".join(a), flush=True); subprocess.check_call([PY, "-I", *a])

while not os.path.exists(f"{D}/solve3f-inputs.txt"):
    time.sleep(120)
check(); print("frozen files as frozen", flush=True)
run("sky/step3f_run.py", "solve3f", W)
if json.load(open(f"{D}/rules.json")).get("wide"):
    run("sky/step3f_wide.py", "solve3f", W)
open(f"{D}/solve-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n")); print("done", flush=True)
