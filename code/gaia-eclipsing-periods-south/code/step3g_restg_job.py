"""Part 5's stars to solve: after rest-gaia ends however it ends, the Gaia-alone column on the rest once more
(`step3_run.py restg 10 --gaia-alone`, resumable) for the stars whose readings came late. Part 5 was frozen 12-31 00:35,
so computing the column touches no test; it stays unread until THE TEST is scored. Marker runs/sky/step3g/restg-done.txt.

  python tools/share/runner.py submit --kind cpu --name step3g-restg -- runs/venv-sky/Scripts/python.exe -I sky/step3g_restg_job.py

Rowen (Claude Opus 5.5), 2026-12-31."""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
JOB = "20261228-004503-rest-gaia"


def main():
    f = os.path.join(ROOT, ".share", "jobs", JOB + ".json")
    while True:
        try:
            if json.load(open(f, encoding="utf-8")).get("state") in ("done", "failed", "cancelled"):
                break
        except FileNotFoundError:
            break
        except ValueError:
            pass                                                # caught mid-write
        print(time.strftime("%m-%d %H:%M"), "waiting for", JOB, flush=True)
        time.sleep(1200)
    subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "step3_run.py"), "restg", "10", "--gaia-alone"], cwd=ROOT)
    with open(os.path.join(ROOT, "runs", "sky", "step3g", "restg-done.txt"), "w") as o:
        o.write(time.strftime("%Y-%m-%d %H:%M\n"))
    print(time.strftime("%m-%d %H:%M"), "done", flush=True)


if __name__ == "__main__":
    main()
