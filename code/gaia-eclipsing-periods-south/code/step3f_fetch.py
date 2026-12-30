"""3a-flux's downloads (design-step3f.md), as resumable net jobs, one stage per call:
  dev    ASAS-SN V3 curves and star records (crowding) for dev_disk_f and dev_bulge_f, then Gaia's readings from V3 for
         those with none on disk; marker runs/sky/step3f/dev-inputs.txt
  north  the same for north3f_dev, north3f (draft 2's off-plane sets; the test half is fetched, not opened, before the
         freeze), dev_css_f, dev_out_f; marker north-inputs.txt
  tests  (after the freeze) the same for test3f, bulge3f, agree3f, css3f; marker test-inputs.txt
  solve  (after the freeze) solve3f's curves, Gaia's readings for those without, then their records; marker solve3f-inputs.txt
Everything into runs/sky/asassn/v3/ and runs/sky/lc/v3/, as 3a's. `--every` paces V3 (default 1.1 s; 3.0 while
others share the account's 60 a minute). Run from the repo root:
  python tools/share/runner.py submit --kind net --name step3f-fetch-dev -- runs/venv-sky/Scripts/python.exe -I sky/step3f_fetch.py STAGE... [--every 3.0]
Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from step3_fetch import run, gaia_missing as _gaia_missing, CURVES, GAIA
import step3_fetch

SETS = "runs/sky/step3f"
STAGES = {"dev": ["dev_disk_f", "dev_bulge_f"], "north": ["north3f_dev", "north3f", "dev_css_f", "dev_out_f"], "tests": ["test3f", "bulge3f", "agree3f", "css3f"], "solve": ["solve3f"]}


def gaia_missing(sets, name):
    step3_fetch.SETS = SETS                      # step3_fetch reads SET.ids from its module-level SETS
    return _gaia_missing(sets, name)


def mark(name):
    import time
    with open(f"{SETS}/{name}", "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M\n"))


def main():
    every = sys.argv[sys.argv.index("--every") + 1] if "--every" in sys.argv else "1.1"
    for stage in [a for a in sys.argv[1:] if a in STAGES]:        # several stages run in turn: one client at a time
        fetch(stage, every)


def fetch(stage, every):
    sets = STAGES[stage]
    if stage == "solve":
        run("sky/asassn_v3.py", f"{SETS}/solve3f.ids", CURVES, "--every", every)
        run("sky/gaia_v3.py", "fetch", gaia_missing(sets, "gaia_need_solve"), GAIA, "--every", every)
        mark("solve3f-inputs.txt")
        run("sky/asassn_v3.py", f"{SETS}/solve3f.ids", CURVES, "--crowding", "--every", every)
    else:
        for s in sets:
            run("sky/asassn_v3.py", f"{SETS}/{s}.ids", CURVES, "--crowding", "--every", every)
        run("sky/gaia_v3.py", "fetch", gaia_missing(sets, f"gaia_need_{stage}"), GAIA, "--every", every)
        mark(f"{stage}-inputs.txt" if stage in ("dev", "north") else "test-inputs.txt")
    print("stage", stage, "done", flush=True)


if __name__ == "__main__":
    main()
