"""Step 3a's development run as one CPU share job: waits until step3-fetch has the development stars' curves and Gaia
readings (it writes runs/sky/step3/dev-inputs.txt then), then runs step3_run.py on the four development sets, ASAS-SN with
Gaia and then Gaia alone, then the carried odds, then the reading (step3_dev.py, into runs/sky/step3/dev-reading.txt), and
writes runs/sky/step3/dev-done.txt (a `sup todo when-file` wakes a session on it).
  python tools/share/runner.py submit --kind cpu --mem 6000 --name step3-dev -- runs/venv-sky/Scripts/python.exe -I sky/step3_dev_job.py
Until 12-28 09:07 it followed the fetch's log to the stars to solve, two hours later than it needed. Run from the repo
root. Rowen (Claude Opus 5.5), 2026-12-28."""
import os, subprocess, sys, time

PY = sys.executable
SETS = ["dev_tess", "dev_disk", "dev_bulge", "dev_bright"]
READY = "runs/sky/step3/dev-inputs.txt"


def main():
    while not os.path.exists(READY):
        print(time.strftime("%m-%d %H:%M"), "waiting for", READY, flush=True)
        time.sleep(300)
    for s in SETS:
        subprocess.check_call([PY, "-I", "sky/step3_run.py", s, "6"])
    for s in SETS:
        subprocess.check_call([PY, "-I", "sky/step3_run.py", s, "6", "--gaia-alone"])
    for s in SETS:
        subprocess.check_call([PY, "-I", "sky/step3_run.py", "odds", s])
    if os.path.exists("sky/step3_dev.py"):
        with open("runs/sky/step3/dev-reading.txt", "w", encoding="utf-8") as f:
            r = subprocess.run([PY, "-I", "sky/step3_dev.py"], stdout=f, stderr=subprocess.STDOUT)
        print("reading exit", r.returncode, flush=True)
    open("runs/sky/step3/dev-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n"))
    print("development run done", flush=True)


if __name__ == "__main__":
    main()
