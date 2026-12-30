"""Step 3a's downloads, in the order they're needed (design-step3.md, draft 3), as one resumable net job:
  1. ASAS-SN V3 curves of the development sets (tess first), without crowding (the free `excess` stands in)
  2. Gaia's readings from V3 for development stars that have none on disk (V3 = ESA's, checked 12-28 on 20 stars), then
     runs/sky/step3/dev-inputs.txt, on which step3_dev_job.py starts (this step was after 3 until 12-28 09:07, which
     kept the development run waiting two hours on the test curves)
  3. the test sets' curves, with each star's V3 record (crowding), then their Gaia readings; marker test-inputs.txt
  4. the stars to solve: curves, then Gaia's readings for those without (marker solve3a-inputs.txt), then their V3
     records (crowding: a shown column), which within the day's allowance can wait for the UTC reset
Everything into runs/sky/asassn/v3/ (curves, records) and runs/sky/lc/v3/ (Gaia, as ESA's parts). The account allows
10,000 requests a UTC day; past it the scripts wait out the server's Retry-After. Run from the repo root:
  python tools/share/runner.py submit --kind net --name step3-fetch -- runs/venv-sky/Scripts/python.exe -I sky/step3_fetch.py
Rowen (Claude Opus 5.5), 2026-12-28."""
import glob, os, subprocess, sys, time
import pandas as pd

PY = sys.executable
SETS = "runs/sky/step3"
CURVES, GAIA = "runs/sky/asassn/v3", "runs/sky/lc/v3"


def run(*args):
    print(">>", " ".join(args), flush=True)
    subprocess.check_call([PY, "-I", *args])


def gaia_missing(sets, name):
    have = set()
    for f in glob.glob("runs/sky/lc/*/part-*.csv"):
        try:
            have |= set(pd.read_csv(f, usecols=["source_id"]).source_id.unique())
        except Exception:
            pass
    ids = [int(l) for s in sets for l in open(f"{SETS}/{s}.ids") if l.strip()]
    need = list(dict.fromkeys(i for i in ids if i not in have))
    path = f"{SETS}/{name}.ids"
    open(path, "w").write("".join(f"{i}\n" for i in need))
    print(len(need), "of", len(ids), "need Gaia's readings:", path, flush=True)
    return path


def main():
    dev = ["dev_tess", "dev_disk", "dev_bulge", "dev_bright"]
    tests = ["test3", "bulge3", "tess3", "agree3", "css3"]
    for s in dev:
        run("sky/asassn_v3.py", f"{SETS}/{s}.ids", CURVES)
    run("sky/gaia_v3.py", "fetch", gaia_missing(dev, "gaia_need_dev"), GAIA)
    mark("dev-inputs.txt")                                # step3_dev_job.py starts on this
    for s in tests:
        run("sky/asassn_v3.py", f"{SETS}/{s}.ids", CURVES, "--crowding")
    run("sky/gaia_v3.py", "fetch", gaia_missing(tests, "gaia_need_test"), GAIA)
    mark("test-inputs.txt")
    # solve3a's crowding records (a shown column; star() doesn't read them) come last, so that within the day's 10,000
    # requests the run's inputs (curves, then Gaia) are in first (order changed 12-28 09:4x; the records were second)
    run("sky/asassn_v3.py", f"{SETS}/solve3a.ids", CURVES)
    run("sky/gaia_v3.py", "fetch", gaia_missing(["solve3a"], "gaia_need_solve"), GAIA)
    mark("solve3a-inputs.txt")
    run("sky/asassn_v3.py", f"{SETS}/solve3a.ids", CURVES, "--crowding")
    print("all done", flush=True)


def mark(name):
    """A marker in runs/sky/step3 that a stage's inputs are all in (a job or `sup todo when-file` can start on it)."""
    with open(f"{SETS}/{name}", "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M\n"))


if __name__ == "__main__":
    main()
