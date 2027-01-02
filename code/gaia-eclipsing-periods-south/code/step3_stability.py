"""Does the instability part 5's page review found (sky/step3g_stability.py: the frozen search's answer moving under 1e-7 mag
of noise for some bright stars) reach step 3a's published answers? For a seeded sample of 3a's answers (the table's
`part` 3a, `witness` and `joint`), 3a's frozen star() (step3_run: ASAS-SN V3's visits with Gaia's readings as the witness)
on the readings as they are ("run 0") and on three copies with Gaussian noise of 1e-7 mag added to both telescopes'
readings (seeds 1-3). A look after publication, not a test; nothing here changes the published table by itself.
  runs/venv-sky/Scripts/python.exe -I sky/step3_stability.py [workers] [n]      (a CPU share job; n 600 by default)
-> runs/sky/step3/stability-3a.parquet. Rowen (Claude Opus 5.5), 2027-01-01."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky; gaia_for, read_asassn, LONG lifted
import step2_run as S2
from step2_known import prior

NOISE, SEEDS, OUT = 1e-7, (1, 2, 3), "step3/stability-3a.parquet"
KEEP = ("route", "period", "margin", "share", "word", "ratio", "corr", "n")


def job(j):
    sid, z, g, R = j
    o = dict(source_id=sid)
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
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    T = pd.read_parquet("step3/public-v2.parquet")
    A = T[(T.part == "3a") & T.answer.isin(["witness", "joint"])].sample(n, random_state=3311)
    old = pd.read_parquet(OUT) if os.path.exists(OUT) else pd.DataFrame(dict(source_id=np.array([], np.int64)))
    todo = [int(i) for i in A.source_id if i not in set(old.source_id)]
    print(time.strftime("%m-%d %H:%M"), "3a sample", n, "stars,", len(todo), "to do", flush=True)
    G, _ = R3.gaia_for(todo); R = prior(); jobs = []
    for i in todo:
        csv = f"{R3.CURVES}/{i}.csv"
        z = R3.read_asassn(csv)[0] if os.path.exists(csv) else None
        jobs.append((i, z, G.get(i), R))
    new, t = [], time.time()

    def keep():
        D = pd.concat([old, pd.DataFrame(new)], ignore_index=True)
        D.to_parquet(OUT + ".tmp", index=False); os.replace(OUT + ".tmp", OUT)

    with Pool(workers) as p:
        for k, r in enumerate(p.imap_unordered(job, jobs)):
            new.append(r)
            if k % 50 == 49:
                keep(); print(k + 1, f"{(time.time() - t) / (k + 1):.2f} s a star", flush=True)
    keep(); print(time.strftime("%m-%d %H:%M"), "done", flush=True)
    open("step3/stability-3a-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n"))


if __name__ == "__main__":
    main()
