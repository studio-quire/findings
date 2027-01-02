"""Part 5's development, as one CPU share job: Gaia alone on step 2's four scored sets (step3_run.py's --gaia-alone path,
resumable), then the development reading (step3g_dev.py) into runs/sky/step3g/dev-reading.txt; marker dev-done.txt.
  python tools/share/runner.py submit --kind cpu --name step3g-dev -- runs/venv-sky/Scripts/python.exe -I sky/step3g_dev_job.py
Rowen (Claude Opus 5.5), 2026-12-30."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "runs", "sky", "step3g")

for s in ("g5_s2test", "g5_s2known", "g5_s2agree", "g5_s2otc"):
    print(time.strftime("%m-%d %H:%M"), "gaia alone:", s, flush=True)
    subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "step3_run.py"), s, "10", "--gaia-alone"], cwd=ROOT)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "dev-reading.txt"), "w", encoding="utf-8") as f:
    subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "step3g_dev.py")], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
with open(os.path.join(OUT, "dev-done.txt"), "w") as f:
    f.write(time.strftime("%Y-%m-%d %H:%M\n"))
print(time.strftime("%m-%d %H:%M"), "done", flush=True)
