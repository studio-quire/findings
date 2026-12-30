"""Gaia DR4's epoch photometry through ASAS-SN Sky Patrol V3, which serves it for the stars it holds (about 0.8 s a star,
against 20-25 s from ESA's archive), written as ESA's DataLink parts so `load.py` reads it unchanged: one row per transit,
the times TCB, and the errors ESA's own (`*_flux_err_raw`; V3's `*_flux_err` is widened 1.5-2 times, Opus 5.6's
review). Opus 5.6 found V3's and ESA's readings the same on two stars; `check` compares more before anything relies on it.

  runs/venv-sky/Scripts/python.exe -I sky/gaia_v3.py fetch IDS_FILE OUT_DIR [--every 1.1]   -> OUT_DIR/part-v3-N.csv (200 stars a part), missing.txt
  runs/venv-sky/Scripts/python.exe -I sky/gaia_v3.py check IDS_FILE ESA_DIR V3_DIR           readings, times, fluxes and errors, star by star

Signed in as asassn_v3.py does (one request a star; a 404 means V3 doesn't hold the star: ESA's archive then).
Resumable: stars in a part already written, or in missing.txt, are skipped. Rowen (Claude Opus 5.5), 2026-12-28."""
import argparse, glob, io, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asassn_v3 import V3

BANDS = ("g", "bp", "rp")
PER_PART = 200


def esa_form(sid, v):
    """V3's CSV (one row per transit) -> ESA DataLink's columns as load.py reads them."""
    out = pd.DataFrame({"source_id": np.full(len(v), sid, dtype=np.int64)})
    for b in BANDS:
        out[f"{b}_obs_time"] = v.get(f"obs_time_tcb_{b}")
        out[f"{b}_flux"] = v.get(f"{b}_flux")
        out[f"{b}_flux_error"] = v.get(f"{b}_flux_err_raw")
    return out


def fetch(a):
    os.makedirs(a.out, exist_ok=True)
    done = set()
    for f in glob.glob(os.path.join(a.out, "part-v3-*.csv")):
        done |= set(pd.read_csv(f, usecols=["source_id"]).source_id.astype(str))
    miss_path = os.path.join(a.out, "missing.txt")
    missing = {l.split()[0] for l in open(miss_path)} if os.path.exists(miss_path) else set()
    todo = [s for s in (l.strip() for l in open(a.ids)) if s and s not in done and s not in missing]
    print(len(todo), "stars to fetch", flush=True)
    v3 = V3(); buf = []; n_part = len(glob.glob(os.path.join(a.out, "part-v3-*.csv")))
    for k, sid in enumerate(todo, 1):
        code, text = v3.get(f"/stars/Gaia%20DR4%20{sid}/gaia/photometry?format=csv", a.every)
        if code == 404:
            open(miss_path, "a").write(f"{sid}\n")
        else:
            buf.append(esa_form(int(sid), pd.read_csv(io.StringIO(text), comment="#")))
        if len(buf) >= PER_PART or (k == len(todo) and buf):
            p = os.path.join(a.out, f"part-v3-{n_part}.csv")
            pd.concat(buf, ignore_index=True).to_csv(p + ".tmp", index=False); os.replace(p + ".tmp", p)
            n_part += 1; buf = []
            print(time.strftime("%m-%d %H:%M"), k, "of", len(todo), flush=True)
    print("done", flush=True)


def check(a):
    from load import part
    ids = [int(l) for l in open(a.ids) if l.strip()]
    E = pd.concat([part(f) for f in sorted(glob.glob(os.path.join(a.esa, "part-*.csv")))]); E = E[E.source_id.isin(ids)]
    V = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(a.v3, "part-v3-*.csv")))]); V = V[V.source_id.isin(ids)]
    rows = []
    for sid in ids:
        e, v = E[E.source_id == sid], V[V.source_id == sid]
        for b in BANDS:
            ok = lambda d: d[np.isfinite(d[f"{b}_obs_time"]) & np.isfinite(d[f"{b}_flux"]) & (d[f"{b}_flux"] > 0)].sort_values(f"{b}_obs_time")
            x, y = ok(e), ok(v)
            m = pd.merge_asof(y[[f"{b}_obs_time", f"{b}_flux", f"{b}_flux_error"]],
                              x[[f"{b}_obs_time", f"{b}_flux", f"{b}_flux_error"]].rename(columns=lambda c: "e_" + c),
                              left_on=f"{b}_obs_time", right_on=f"e_{b}_obs_time", direction="nearest", tolerance=1e-5)
            rows.append(dict(source_id=sid, band=b, esa=len(x), v3=len(y), matched=int(m[f"e_{b}_flux"].notna().sum()),
                             flux_max_rel=float(np.nanmax(np.abs(m[f"{b}_flux"] / m[f"e_{b}_flux"] - 1))) if len(m) else np.nan,
                             err_ratio=float(np.nanmedian(m[f"{b}_flux_error"] / m[f"e_{b}_flux_error"])) if len(m) else np.nan))
    s = pd.DataFrame(rows); pd.set_option("display.width", 200)
    print(s.to_string(index=False))
    same = (s.esa == s.v3) & (s.matched == s.esa) & (s.flux_max_rel < 1e-5) & (np.abs(s.err_ratio - 1) < 1e-5)
    print(f"\n{int(same.sum())} of {len(s)} star-bands the same in count, time, flux and error; stars all the same: "
          f"{int(s.assign(same=same).groupby('source_id').same.all().sum())} of {s.source_id.nunique()}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch"); f.add_argument("ids"); f.add_argument("out"); f.add_argument("--every", type=float, default=1.1)
    c = sub.add_parser("check"); c.add_argument("ids"); c.add_argument("esa"); c.add_argument("v3")
    a = ap.parse_args()
    fetch(a) if a.cmd == "fetch" else check(a)


if __name__ == "__main__":
    main()
