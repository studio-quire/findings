"""3a-flux's ratio column (design-step3f.md, draft 2, "A guard for simple ratios"): every `witness` answer of a run settled
again the wide way, among the orbit ASAS-SN found alone and its 1/2, 2, 2/3, 3/2, 1/3 and 3 (step 2's settle tries the
first three), from both telescopes' readings as the run had them. Opus 5.6's settle_wide.py is the pattern (its review,
section 7). A column only: development decides from it whether the wide settle is adopted.

  runs/venv-sky/Scripts/python.exe -I sky/step3f_wide.py SET [workers]   -> runs/sky/step3f/wide-SET.parquet

Rowen (Claude Opus 5.5), 2026-12-30."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as S3                     # chdir to runs/sky; gaia_for
import newp as N
from asassn_flux import read as read_flux

WIDE = np.array([1, 1 / 2, 2, 2 / 3, 3 / 2, 1 / 3, 3.])


def one(job):
    i, f0, g, z, R = job
    old = N.FAMILY
    try:
        N.FAMILY = WIDE
        s, _ = N.settle(dict(freq=f0), g, z, R)
        return dict(source_id=i, wide_period=1 / s["freq"])
    except Exception as e:
        return dict(source_id=i, wide_period=np.nan, wide_error=repr(e)[:200])
    finally:
        N.FAMILY = old


def main():
    name = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    D = pd.read_parquet(f"step3f/run-{name}.parquet")
    W = D[(D.route == "witness") & D.ztf_period.notna()]
    G, _ = S3.gaia_for(list(W.source_id)); R = S3.S2.prior()
    J = [(int(i), 1 / p, G.get(int(i)), read_flux(f"{S3.CURVES}/{int(i)}.csv")[0], R) for i, p in zip(W.source_id, W.ztf_period)]
    t = time.time()
    with Pool(workers) as p:
        rows = list(p.imap_unordered(one, J))
    out = pd.DataFrame(rows) if rows else pd.DataFrame(columns=["source_id", "wide_period"])
    out.to_parquet(f"step3f/wide-{name}.parquet", index=False)
    print(time.strftime("%m-%d %H:%M"), name, len(out), "witness answers settled wide,", f"{time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    main()
