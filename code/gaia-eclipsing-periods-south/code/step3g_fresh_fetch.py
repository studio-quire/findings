"""OGLE's and Gaia's readings for part 5's fresh pools (sky/step3g_fresh_draw.py), as one resumable net job. First OGLE's own
readings of every fresh star (step3g_ogle.fetch, curve3g's fallbacks; marker step3g/ogle-fresh.txt); then Gaia's, as
step3g_fetch.py did for the pools (that file is in the freeze, so this is its copy for the fresh stars): V3's copies for every fresh
star no folder under runs/sky/lc holds, then ESA's DataLink, 20 stars a request, in step3g/fresh_order.ids's seeded
order -> runs/sky/lc/step3g-fresh; the stars a batch lost are asked for once more; marker step3g/fresh-inputs.txt.
Reads no answer and searches nothing.

  python tools/share/runner.py submit --kind net --name step3g-fresh-fetch -- runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_fetch.py

Rowen (Claude Opus 5.5), 2026-12-31."""
import glob, os, sys, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from step3_fetch import run, GAIA

SETS = "runs/sky/step3g"
ESA_OUT = "runs/sky/lc/step3g-fresh"


def need(name):
    have = set()
    for f in glob.glob("runs/sky/lc/*/part-*.csv"):
        try:
            have |= set(pd.read_csv(f, usecols=["source_id"]).source_id.unique())
        except Exception:
            pass
    ids = [int(l) for l in open(f"{SETS}/fresh_order.ids") if l.strip()]
    left = [i for i in ids if i not in have]
    path = f"{SETS}/{name}.ids"
    open(path, "w").write("".join(f"{i}\n" for i in left))
    print(time.strftime("%m-%d %H:%M"), len(left), "of", len(ids), "fresh stars without Gaia's readings:", path, flush=True)
    return path


def main():
    # OGLE's own readings of every fresh star first (the excuse rule's data; a different server, under an hour), as
    # step3g_ogle.py's `pools` stage did for the pools; it works from runs/sky
    root = os.getcwd(); os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
    import step3g_ogle as G
    ids = pd.concat([pd.read_parquet(f"step3g/fresh_{p}.parquet", columns=["ogle_id"]) for p in ("disk", "clouds", "bulge")]).ogle_id.tolist()
    G.fetch(ids, "ogle-fresh.txt")
    os.chdir(root)
    run("sky/gaia_v3.py", "fetch", need("fresh_v3_need"), GAIA, "--every", "1.1")
    print(time.strftime("%m-%d %H:%M"), "stage v3 done", flush=True)
    from rest_gaia import fetch, again
    ids = os.path.abspath(need("fresh_esa_need")); out = os.path.abspath(ESA_OUT)
    os.makedirs(out, exist_ok=True)
    fetch(ids, out, 20)
    again(ids, out)
    need("fresh_esa_left")
    with open(f"{SETS}/fresh-inputs.txt", "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M\n"))
    print(time.strftime("%m-%d %H:%M"), "stage esa done", flush=True)


if __name__ == "__main__":
    main()
