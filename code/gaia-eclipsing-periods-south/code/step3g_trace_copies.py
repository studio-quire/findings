"""Fable's A2 (page review, 01-01): the test's run and the table's `restg` run differ for 14 of 76 edge-pool stars brighter
than G 17 with the same reading counts. For given stars, load Gaia's readings from ESA's copy (lc/rest) and from V3's
(lc/v3) the way step3_run.gaia_for does, compare them value by value, and run step 2's frozen star() on each.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_trace_copies.py ID[,ID...]      (light: one part file per copy)
Rowen (Claude Opus 5.5), 2027-01-01."""
import glob, os, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky
import step2_run as S2
from load import BANDS
from step2_known import prior


def load(folder, sid):
    files = [f for f in sorted(glob.glob(f"{folder}/part-*.csv")) if str(sid) in open(f).read()]
    d = pd.concat([pd.read_csv(f) for f in files]); d = d[d.source_id == sid]
    P = []
    for k, b in enumerate(BANDS):
        t, fl, e = (d[f"{b}_{c}"].to_numpy(float) for c in ("obs_time", "flux", "flux_error"))
        ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(e) & (fl > 0) & (e > 0)
        if ok.sum() < 5: continue
        m = -2.5 * np.log10(fl[ok]); P.append(np.c_[t[ok], m - np.median(m), 1.0857 * e[ok] / fl[ok], np.full(ok.sum(), k)])
    return np.concatenate(P), files


R = prior()
for sid in [int(x) for x in sys.argv[1].split(",")]:
    a, fa = load("lc/rest", sid); b, fb = load("lc/v3", sid)
    print(f"{sid}: ESA {len(a)} readings ({fa}), V3 {len(b)} ({fb})")
    for k in range(3):
        x, y = a[a[:, 3] == k], b[b[:, 3] == k]
        if len(x) != len(y): print(f"  band {k}: {len(x)} against {len(y)}"); continue
        ox, oy = np.argsort(x[:, 0]), np.argsort(y[:, 0]); x, y = x[ox], y[oy]
        print(f"  band {k}: {len(x)}; times differ by up to {np.abs(x[:, 0] - y[:, 0]).max():.3g} d (median {np.median(x[:, 0] - y[:, 0]):.6g}); mags by {np.abs(x[:, 1] - y[:, 1]).max():.3g}; errors by {np.abs(x[:, 2] - y[:, 2]).max():.3g}")
    for name, g in (("ESA", a), ("V3", b)):
        o = S2.star((sid, None, g, R))
        print(f"  star() on {name}: route {o['route']}, period {o.get('period', np.nan):.6f}, margin {o.get('margin', np.nan):.3f}, n {o.get('n')}, chi {o.get('chi', np.nan):.4f}")
    o = S2.star((sid, None, a[np.lexsort((a[:, 0], a[:, 3]))], R)); print(f"  star() on ESA sorted by band then time: period {o.get('period', np.nan):.6f}, margin {o.get('margin', np.nan):.3f}")


def order_and_digits(sid):
    """Is the search's answer a function of the readings' values alone? Rerun star() on ESA's copy in V3's row order, on
    V3's values in ESA's order, and on ESA's with 1e-7 mag of noise (five seeds)."""
    a, _ = load("lc/rest", sid); b, _ = load("lc/v3", sid)
    key = lambda x: np.round(x[:, 0], 6) * 10 + x[:, 3]
    ia, ib = np.argsort(key(a), kind="stable"), np.argsort(key(b), kind="stable")
    assert np.allclose(a[ia][:, [0, 3]], b[ib][:, [0, 3]], atol=1e-6)
    a_in_b = np.empty_like(a); a_in_b[ib] = a[ia]          # ESA's values, V3's row order
    b_in_a = np.empty_like(b); b_in_a[ia] = b[ib]          # V3's values, ESA's row order
    for name, g in (("ESA's values in V3's order", a_in_b), ("V3's values in ESA's order", b_in_a)):
        o = S2.star((sid, None, g, R)); print(f"  {name}: period {o.get('period', np.nan):.6f}, margin {o.get('margin', np.nan):.3f}")
    for s in range(5):
        g = a.copy(); g[:, 1] += np.random.default_rng(s).normal(0, 1e-7, len(g))
        o = S2.star((sid, None, g, R)); print(f"  ESA + 1e-7 mag noise, seed {s}: period {o.get('period', np.nan):.6f}, margin {o.get('margin', np.nan):.3f}")


if len(sys.argv) > 2 and sys.argv[2] == "order":
    for sid in [int(x) for x in sys.argv[1].split(",")]:
        print(sid); order_and_digits(sid)
