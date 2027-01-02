"""Does the instability part 5's page review found (the frozen search's answer moving under 1e-7 mag of noise) reach the
published answers of step 2 and 3a-flux? 3a's own check is step3_stability.py (same method). For a seeded sample of a
part's published `witness` and `joint` answers: the part's frozen star() on the readings as they are ("run 0") and on three
copies with Gaussian noise of 1e-7 mag added to both telescopes' readings (seeds 1-3). A look after publication, not a
test; nothing here changes a published table by itself.
  step2    ZTF's readings (ztf/ID.npz) with Gaia's, step 2's 20-day limit for `witness` (reset below after importing
           step3_run, which lifts it, at the top level so the pool's spawned workers get it too)
  3a-flux  ASAS-SN V3's visits read in flux (asassn_flux.py) with Gaia's, the limit lifted as in 3a
Gaia's readings from the first folder that holds the star (step3_run.gaia_for; for step 2 the step 2 folders come first).
  runs/venv-sky/Scripts/python.exe -I sky/published_stability.py PART [workers] [n]     (a CPU share job; n 300)
-> runs/sky/stability/PART.parquet. Rowen (Claude Opus 5.5), 2027-01-01."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky; gaia_for; sets S2.LONG = inf
import step2_run as S2
from step2_known import prior
from asassn_flux import read as read_flux

PART = sys.argv[1] if len(sys.argv) > 1 else ""
if PART == "step2":
    S2.LONG = 20.                # step 2's own limit (step2_run.py), which importing step3_run had lifted
NOISE, SEEDS = 1e-7, (1, 2, 3)
KEEP = ("route", "period", "margin", "share", "word", "ratio", "corr", "n", "nz", "ng")
TABLES = dict(step2=("step2/table.parquet", None, 3312), **{"3a-flux": ("step3/public-v2.parquet", "3a-flux", 3313)})


def job(j):
    sid, z, g, R = j
    o = dict(source_id=sid, long=S2.LONG)
    for k in (0,) + SEEDS:
        zz, gg = z, g
        if k:
            rng = np.random.default_rng(k)
            if z is not None: zz = z.copy(); zz[:, 1] += rng.normal(0, NOISE, len(zz))
            if g is not None: gg = g.copy(); gg[:, 1] += rng.normal(0, NOISE, len(gg))
        r = S2.star((sid, zz, gg, R))
        for c in KEEP:
            o[f"{c}_{k}"] = r.get(c, np.nan)
    return o


def main():
    assert PART in TABLES, PART
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    table, part, seed = TABLES[PART]
    T = pd.read_parquet(table)
    if part:
        T = T[T.part == part]
    A = T[T.answer.isin(["witness", "joint"])].sample(n, random_state=seed)
    os.makedirs("stability", exist_ok=True); out = f"stability/{PART}.parquet"
    old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64)))
    todo = [int(i) for i in A.source_id if i not in set(old.source_id)]
    print(time.strftime("%m-%d %H:%M"), PART, "sample", n, "stars,", len(todo), "to do; LONG", S2.LONG, flush=True)
    G, _ = R3.gaia_for(todo); R = prior(); jobs = []
    for i in todo:
        if PART == "step2":
            f = f"ztf/{i}.npz"; z = np.load(f)["a"] if os.path.exists(f) else None
        else:
            csv = f"{R3.CURVES}/{i}.csv"; z = read_flux(csv)[0] if os.path.exists(csv) else None
        jobs.append((i, z, G.get(i), R))
    new, t = [], time.time()

    def keep():
        D = pd.concat([old, pd.DataFrame(new)], ignore_index=True)
        D.to_parquet(out + ".tmp", index=False); os.replace(out + ".tmp", out)

    with Pool(workers) as p:
        for k, r in enumerate(p.imap_unordered(job, jobs)):
            new.append(r)
            if k % 50 == 49:
                keep(); print(k + 1, f"{(time.time() - t) / (k + 1):.2f} s a star", flush=True)
    keep(); print(time.strftime("%m-%d %H:%M"), PART, "done", flush=True)
    open(f"stability/{PART}-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n"))


if __name__ == "__main__":
    main()
