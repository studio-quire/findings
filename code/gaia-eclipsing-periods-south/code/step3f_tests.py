"""3a-flux's tests as one CPU share job (design-step3f.md > The tests): waits for runs/sky/step3f/test-inputs.txt
(step3f_fetch.py tests), checks the freeze (step3f_freeze.check), runs every test set through the frozen path
(step3f_run.py; and step3f_wide.py where rules.json adopted the wide settle), then scores each once (step3f_test.py)
into sky/logs3f/test-NAME.txt: THE TEST (test3f with north3f) first, then bulge3f, agree3f, css3f. Marker tests-done.txt.
  python tools/share/runner.py submit --kind cpu --mem 12000 --name step3f-tests -- runs/venv-sky/Scripts/python.exe -I sky/step3f_tests.py
Rowen (Claude Opus 5.5), 2026-12-30."""
import json, os, subprocess, sys, time
PY = sys.executable; D = "runs/sky/step3f"; W = "8"
sys.path.insert(0, "sky")
from step3f_freeze import check

def run(*a):
    print(">>", " ".join(a), flush=True); subprocess.check_call([PY, "-I", *a])

while not os.path.exists(f"{D}/test-inputs.txt"):
    time.sleep(120)
check(); print("frozen files as frozen", flush=True)
R = json.load(open(f"{D}/rules.json"))
for s in ("test3f", "north3f", "bulge3f", "agree3f", "css3f"):
    run("sky/step3f_run.py", s, W)
    if R.get("wide"):
        run("sky/step3f_wide.py", s, W)
for names in (["test3f", "north3f"], ["bulge3f"], ["agree3f"], ["css3f"]):
    check()
    with open(f"sky/logs3f/test-{'-'.join(names)}.txt", "w", encoding="utf-8") as f:
        subprocess.check_call([PY, "-I", "sky/step3f_test.py", *names], stdout=f, stderr=subprocess.STDOUT)
    print("scored", names, flush=True)
open(f"{D}/tests-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n")); print("done", flush=True)
