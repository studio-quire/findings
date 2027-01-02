"""The target's rows whose inputs changed after the column made them (Fable's page review, A1 and A2, 01-01): the 21 stars
whose first pass (12-30) met them before their ESA readings came and kept an empty `none` row, and every target star
brighter than G 17 (731), which that pass read from V3's copy of Gaia's readings where the test's runs and everything
since read ESA's (equal to 1e-9 d and 5e-7 mag; the frozen search isn't a function of the readings at that level, so
the two copies can give different answers). Each gets step 2's frozen star() with no second telescope on its readings
as gaia_for gives them now, the same path and copy as step3g_stability.py's run 0, so the table's row for every star is
what that search gives on the readings a reader would fetch from ESA's archive. The column's file is left as it was;
step3g_table.py solve takes these rows in its place.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_rerun.py [workers]      (a CPU share job, a few minutes)
-> runs/sky/step3/gaia-rerun.parquet, with `readings` (the folder each star's readings came from).
Rowen (Claude Opus 5.5), 2027-01-01."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import glob, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky; gaia_for
import step2_run as S2
from step2_known import prior

OUT = "step3/gaia-rerun.parquet"


def where(ids):
    """The folder gaia_for takes each star from (the first in its order that holds it)."""
    want, out = set(ids), {}
    for folder in R3.LC_ORDER + sorted(set(glob.glob("lc/*")) - set(R3.LC_ORDER)):
        need = want - set(out)
        if not need:
            break
        for f in sorted(glob.glob(os.path.join(folder, "part-*.csv"))):
            try:
                d = pd.read_csv(f, usecols=["source_id"])
            except Exception:
                continue
            if d.source_id.dtype != np.int64:
                continue
            for i in set(d.source_id) & need:
                out[int(i)] = folder
    return out


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    T = pd.read_parquet("step3g/table.parquet")
    ids = sorted(set(T.source_id[T.g_mag < 17]) | set(T.source_id[T.ng == 0]))
    print(time.strftime("%m-%d %H:%M"), len(ids), "stars:", int((T.g_mag < 17).sum()), "brighter than G 17,",
          int((T.ng == 0).sum()), "with an empty row", flush=True)
    G, _ = R3.gaia_for(ids); R = prior(); src = where(ids)
    with Pool(workers) as p:
        rows = p.map(S2.star, [(i, None, G.get(i), R) for i in ids])
    D = pd.DataFrame(rows); D["readings"] = D.source_id.map(src).fillna("")
    D.to_parquet(OUT + ".tmp", index=False); os.replace(OUT + ".tmp", OUT)
    print(time.strftime("%m-%d %H:%M"), OUT, len(D), "rows; routes", D.route.value_counts().to_dict(),
          "; readings from", D.readings.value_counts().to_dict(), flush=True)


if __name__ == "__main__":
    main()
