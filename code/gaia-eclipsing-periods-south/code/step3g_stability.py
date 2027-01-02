"""Is the Gaia-alone search's answer a function of the readings? (Fable's page review, A2, 01-01: the test's run and the
table's `restg` run gave different periods for 14 of 76 edge-pool stars brighter than G 17 on two copies of the same
readings; sky/step3g_trace_copies.py showed the copies equal to 1e-9 d and 5e-7 mag and 1e-7 mag of noise moving one
star's answer among 37.30, 37.27, 4.14 and 18.62 d.) For each star: step 2's frozen star() with no second telescope on
its readings as gaia_for gives them now ("run 0"), and on three copies with Gaussian noise of 1e-7 mag added (seeds 1-3),
far under any reading's error. A look after the tests, not a test: nothing here changes an answer by itself.

Sets, in this order (each resumable, written every 100 stars):
  stale   the 21 target stars whose column row has no readings (ng 0: their ESA readings came after the column's first
          pass, which kept the empty row; Fable's A1)
  bright  every target star brighter than G 17 (731)
  faint   1,000 target stars at G 17 and fainter, a seeded draw (seed 3310)
  fresh   every star of the fresh test (3,165), whose truth lets stability be set beside being right; highest said
          odds first (scored-fresh.parquet's p_two), so a partial set already holds the top
  table   every other target star with an answer (the table's 9,552 less those the sets above hold when it starts), for
          the table's stability column (step3g_stable_column.py)
Each set writes step3g/stability-SET-done.txt when it ends; the run writes stability-done.txt at its end.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_stability.py [workers] [SET ...]      (a CPU share job; all four
          sets in the order above by default; 01-01 15:2x resubmitted as `8 fresh faint` to read the fresh stars first)
-> runs/sky/step3g/stability-SET.parquet. Rowen (Claude Opus 5.5), 2027-01-01."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky; gaia_for, LONG lifted
import step2_run as S2
from step2_known import prior

NOISE, SEEDS, OUT = 1e-7, (1, 2, 3), "step3g/stability-{}.parquet"
KEEP = ("route", "period", "margin", "share", "half", "double", "chi", "n")


def job(j):
    sid, g, R = j
    o = dict(source_id=sid, ng=0 if g is None else int((g[:, 3] == 0).sum()))
    for k in (0,) + SEEDS:
        x = g
        if g is not None and k:
            x = g.copy(); x[:, 1] += np.random.default_rng(k).normal(0, NOISE, len(x))
        r = S2.star((sid, None, x, R))
        for c in KEEP:
            o[f"{c}_{k}"] = r.get(c, np.nan)
    return o


def sets():
    T = pd.read_parquet("step3g/table.parquet")
    stale = T.source_id[T.ng == 0].tolist()
    bright = T.source_id[T.g_mag < 17].tolist()
    faint = T[T.g_mag >= 17].sample(1000, random_state=3310).source_id.tolist()
    fresh = [int(l) for n in ("fresh_disk", "fresh_clouds", "fresh_bulge") for l in open(f"step3g/{n}.ids") if l.strip()]
    said = pd.read_parquet("step3g/scored-fresh.parquet").set_index("source_id").p_two
    fresh = sorted(fresh, key=lambda i: -np.nan_to_num(said.get(i, np.nan), nan=-1.0))
    return dict(stale=stale, bright=bright, faint=faint, fresh=fresh, table=None)


def table_set():
    """The table's answers not yet in a target set's output (computed when the set starts, after the sets before it)."""
    T = pd.read_parquet("step3g/table.parquet")
    have = set()
    for n in ("stale", "bright", "faint"):
        f = OUT.format(n)
        if os.path.exists(f):
            have |= set(pd.read_parquet(f).source_id)
    return [int(i) for i in T.source_id[T.answer.fillna(False).astype(bool)] if int(i) not in have]


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    R = prior(); S = sets()
    for name in (sys.argv[2:] or list(S)):
        ids = S[name] if S[name] is not None else table_set()
        out = OUT.format(name)
        old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64)))
        todo = [i for i in ids if i not in set(old.source_id)]
        print(time.strftime("%m-%d %H:%M"), name, len(ids), "stars,", len(todo), "to do", flush=True)
        if not todo:
            continue
        G, _ = R3.gaia_for(todo)
        new, t = [], time.time()

        def keep():
            D = pd.concat([old, pd.DataFrame(new)], ignore_index=True)
            D.to_parquet(out + ".tmp", index=False); os.replace(out + ".tmp", out)

        with Pool(workers) as p:
            for k, r in enumerate(p.imap_unordered(job, [(i, G.get(i), R) for i in todo])):
                new.append(r)
                if k % 100 == 99:
                    keep(); print(k + 1, f"{(time.time() - t) / (k + 1):.2f} s a star", flush=True)
        keep(); print(time.strftime("%m-%d %H:%M"), name, "done", flush=True)
        open(f"step3g/stability-{name}-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n"))
    open("step3g/stability-done.txt", "w").write(time.strftime("%Y-%m-%d %H:%M\n"))


if __name__ == "__main__":
    main()
