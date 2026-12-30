"""3a-flux's path (design-step3f.md): 3a's (step3_run.py, frozen with 3a) with ASAS-SN's visits read in flux
(asassn_flux.py) and nothing else changed: step 2's frozen star() and newp, Gaia's readings in magnitudes from the folders
on disk (step3_run.gaia_for), 3a's lifted 20-day limit (set by importing step3_run, which the pool's spawned workers
do too, since they import this module afresh).

  runs/venv-sky/Scripts/python.exe -I sky/step3f_run.py SET [workers] [--reader 3a] [--gaia-alone]
      SET: runs/sky/step3f/SET.ids -> runs/sky/step3f/run-SET.parquet; with --reader 3a, 3a's reader on the same stars
      (run3a-SET.parquet: what the flux reader buys, development only); with --gaia-alone, no second telescope
      (gaia-SET.parquet: the baseline). Resumable; stars whose curves or readings aren't in yet are left and counted.

Run from the repo root as a CPU share job. Rowen (Claude Opus 5.5), 2026-12-30."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as S3                     # chdir to runs/sky; S2.LONG lifted; gaia_for, asked_gaia
S2 = S3.S2
from asassn_flux import read as read_flux
from asassn_read import read as read_3a

SETS = "step3f"


def main():
    name = sys.argv[1]; alone = "--gaia-alone" in sys.argv
    reader = sys.argv[sys.argv.index("--reader") + 1] if "--reader" in sys.argv else "flux"
    assert reader in ("flux", "3a")
    args = [a for a in sys.argv[2:] if not a.startswith("--") and a not in ("flux", "3a")]; workers = int(args[0]) if args else 6
    out = f"{SETS}/{'gaia' if alone else 'run' if reader == 'flux' else 'run3a'}-{name}.parquet"
    read = read_flux if reader == "flux" else read_3a
    ids = [int(l) for l in open(f"{SETS}/{name}.ids") if l.strip()]
    old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64)))
    have = set(old.source_id)
    G, got = S3.gaia_for([i for i in ids if i not in have]); asked = S3.asked_gaia() | got
    um = f"{S3.CURVES}/unmatched.txt"
    unmatched = {int(l.split()[0]) for l in open(um)} if os.path.exists(um) else set()
    R = S2.prior(); J, left, info = [], 0, {}
    for i in ids:
        if i in have:
            continue
        csv = f"{S3.CURVES}/{i}.csv"
        if i not in asked or (not alone and not (os.path.exists(csv) or i in unmatched)):
            left += 1; continue
        z = None
        if not alone and os.path.exists(csv):
            z, inf = read(csv); info[i] = inf
        J.append((i, z, G.get(i), R))
    print(time.strftime("%m-%d %H:%M"), name, "gaia alone" if alone else f"asas-sn ({reader} reader) + gaia", len(ids), "stars,",
          len(have), "done,", len(J), "to do now,", left, "not fetched yet", flush=True)
    new, t = [], time.time()

    def keep():
        D = pd.concat([old, pd.DataFrame(new)], ignore_index=True)
        D.to_parquet(out + ".tmp", index=False); os.replace(out + ".tmp", out); return D

    with Pool(workers) as p:
        for k, r in enumerate(p.imap_unordered(S2.star, J)):
            r.update({f"a_{k}": v for k, v in info.get(r["source_id"], {}).items()}); new.append(r)
            if k % 100 == 99:
                keep(); print(k + 1, f"{(time.time() - t) / (k + 1):.2f} s each", flush=True)
    D = keep() if new else old
    print(time.strftime("%m-%d %H:%M"), "done:", D.route.value_counts().to_dict() if len(D) else 0, flush=True)


if __name__ == "__main__":
    main()
