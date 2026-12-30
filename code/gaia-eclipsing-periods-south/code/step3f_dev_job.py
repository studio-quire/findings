"""3a-flux's development run as one CPU share job (design-step3f.md, draft 2 > Development): waits for the inputs
(runs/sky/step3f/dev-inputs.txt and north-inputs.txt, written by step3f_fetch.py), then for each development set the
flux reader's path, 3a's reader and Gaia alone (step3f_run.py), the ratio column (step3f_wide.py), and the reading
(step3f_dev.py) into runs/sky/step3f/dev-reading.txt; marker dev-done.txt.
  python tools/share/runner.py submit --kind cpu --mem 12000 --name step3f-dev -- runs/venv-sky/Scripts/python.exe -I sky/step3f_dev_job.py
Rowen (Claude Opus 5.5), 2026-12-30."""
import os, subprocess, sys, time
PY = sys.executable; D = "runs/sky/step3f"
SETS = ["dev_disk_f", "north3f_dev", "dev_css_f", "dev_out_f", "dev_bulge_f"]
W = "8"

def run(*a):
    print(">>", " ".join(a), flush=True); subprocess.check_call([PY, "-I", *a])

while not all(os.path.exists(f"{D}/{m}") for m in ("dev-inputs.txt", "north-inputs.txt")):
    time.sleep(120)
for s in SETS:
    run("sky/step3f_run.py", s, W)
for s in SETS[:2]:
    run("sky/step3f_wide.py", s, W)
for s in SETS:
    run("sky/step3f_run.py", s, W, "--gaia-alone")
for s in SETS:
    run("sky/step3f_run.py", s, W, "--reader", "3a")
for s in SETS[2:]:
    run("sky/step3f_wide.py", s, W)
with open(f"{D}/dev-reading.txt", "w", encoding="utf-8") as f:
    subprocess.check_call([PY, "-I", "sky/step3f_dev.py"], stdout=f)
open(f"{D}/dev-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n")); print("done", flush=True)
