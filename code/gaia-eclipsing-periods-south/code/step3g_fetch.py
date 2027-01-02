"""Gaia's readings for part 5's pools (sky/step3g_draw.py), as resumable net jobs, one stage per call:
  v3          V3's copies (about 0.8 s a star) for every pool star with none on disk -> runs/sky/lc/v3, as 3a's; V3 holds
              few stars past G 17.5 (12-30: none of 8 at G 18.4-19.8, 4 of 6 at 17.3-17.5)
  esa JOB_ID  first waits for that share job to end however it ends (ESA's archive gets one request at a time from us:
              rest-gaia holds it now), then ESA's DataLink, 20 stars a request, for the pool stars still without readings,
              in step3g/fetch_order.ids's seeded order -> runs/sky/lc/step3g; the stars a batch lost are asked for once
              more at the end (rest_gaia.again); marker runs/sky/step3g/pools-inputs.txt
Run from the repo root:
  python tools/share/runner.py submit --kind net --name step3g-fetch -- runs/venv-sky/Scripts/python.exe -I sky/step3g_fetch.py v3 esa 20261228-004503-rest-gaia
Rowen (Claude Opus 5.5), 2026-12-30."""
import glob, json, os, sys, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from step3_fetch import run, GAIA

SETS = "runs/sky/step3g"
ESA_OUT = "runs/sky/lc/step3g"


def need(name):
    """The pool stars, in fetch order, that no folder under runs/sky/lc holds yet; written to SETS/name.ids."""
    have = set()
    for f in glob.glob("runs/sky/lc/*/part-*.csv"):
        try:
            have |= set(pd.read_csv(f, usecols=["source_id"]).source_id.unique())
        except Exception:
            pass
    ids = [int(l) for l in open(f"{SETS}/fetch_order.ids") if l.strip()]
    left = [i for i in ids if i not in have]
    path = f"{SETS}/{name}.ids"
    open(path, "w").write("".join(f"{i}\n" for i in left))
    print(time.strftime("%m-%d %H:%M"), len(left), "of", len(ids), "pool stars without Gaia's readings:", path, flush=True)
    return path


def wait_for(job):
    f = os.path.join(ROOT, ".share", "jobs", job + ".json")
    while True:
        try:
            if json.load(open(f, encoding="utf-8")).get("state") in ("done", "failed", "cancelled"):
                return
        except FileNotFoundError:
            return
        except ValueError:
            pass                                            # caught mid-write: look again later
        print(time.strftime("%m-%d %H:%M"), "waiting for", job, flush=True)
        time.sleep(600)


def main():
    args = sys.argv[1:]
    if "v3" in args:
        run("sky/gaia_v3.py", "fetch", need("v3_need"), GAIA, "--every", "1.1")
        print(time.strftime("%m-%d %H:%M"), "stage v3 done", flush=True)
    if "esa" in args:
        wait_for(args[args.index("esa") + 1])
        from rest_gaia import fetch, again
        ids = os.path.abspath(need("esa_need")); out = os.path.abspath(ESA_OUT)
        os.makedirs(out, exist_ok=True)
        fetch(ids, out, 20)
        again(ids, out)
        need("esa_left")
        with open(f"{SETS}/pools-inputs.txt", "w") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M\n"))
        print(time.strftime("%m-%d %H:%M"), "stage esa done", flush=True)


if __name__ == "__main__":
    main()
