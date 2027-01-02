"""Part 5's fresh freeze (design-step3g.md, "The table's odds after the failure"), as step3g_freeze.py froze THE TEST: the
design, every local module the fresh test's entry points reach (imports walked from the source), the data the search,
the odds and the scorer read, the shape refit's fitted numbers (step3g/odds-shape.json) and the recipe's
(odds-refit.json), the false-failure rates (fresh-sim.json), the pools' scored rows the shape refit was fitted on, and
the fresh pools; writes sky/step3g-fresh-frozen.sha256. `check()` is what the fresh job runs before searching and again
before scoring. Scripts hashed with LF line ends.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_freeze.py          write the list (refuses to redo a freeze)
  runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_freeze.py check    compare
  runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_freeze.py list     print what would be frozen

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_freeze as F0                   # its import walk and digest; its own list and file are THE TEST's

ROOT = F0.ROOT
OUT = os.path.join(F0.SKYPY, "step3g-fresh-frozen.sha256")
ENTRY = ["step3g_fresh_job", "step3g_fresh_test", "step3g_shape", "step3g_refit", "step3g_fresh_draw", "step3g_fresh_fetch",
         "step3g_fresh_freeze", "step3g_fresh_sim", "step3g_fold"]
POOLS = "pool_disk-pool_clouds-pool_edge"
DATA = (F0.DATA + ["runs/sky/step3g/odds-shape.json", "runs/sky/step3g/odds-refit.json", "runs/sky/step3g/fresh-sim.json",
                   f"runs/sky/step3g/scored-{POOLS}.parquet", f"runs/sky/step3g/scored-{POOLS}-apart.parquet"]
        + [f"runs/sky/step3g/fresh_{p}.{x}" for p in ("disk", "clouds", "bulge") for x in ("parquet", "ids")]
        + ["runs/sky/step3g/fresh_order.ids"])
RUN_BY_PATH = ["sky/gaia_v3.py", "sky/lightcurves.py"]       # the fetch runs these as scripts: no import reaches them


def files():
    saved = F0.ENTRY
    try:
        F0.ENTRY = ENTRY; mods = F0.modules()
    finally:
        F0.ENTRY = saved
    return ["sky/design-step3g.md"] + [f"sky/{m}.py" for m in mods] + [f for f in RUN_BY_PATH if f[4:-3] not in mods] + DATA


def check():
    if not os.path.exists(OUT):
        sys.exit("no sky/step3g-fresh-frozen.sha256: freeze first")
    for line in open(OUT):
        h, f = line.split(); f = f.lstrip("*")
        if F0.digest(f) != h:
            sys.exit(f"{f} is not the frozen one: no fresh test")


def freeze():
    if os.path.exists(OUT):
        sys.exit("already frozen: sky/step3g-fresh-frozen.sha256 exists")
    F = files()
    missing = [f for f in F if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        sys.exit(f"missing: {missing}")
    with open(OUT, "w", newline="\n") as o:
        for f in F:
            o.write(f"{F0.digest(f)} *{f}\n")
    print(f"frozen: {len(F)} files -> {OUT}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["check"]:
        check(); print("the fresh test's files are as frozen")
    elif a == ["list"]:
        F = files(); print(len(F), "files:"); print("\n".join(F))
    else:
        freeze()
