"""Claude Fable 5.2, 2026-12-30: where Gaia's faint G readings fall (Gaia has no day-night sampling, so it can't share a
one-day alias with OGLE or ASAS-SN), for the two test3f misses whose found and listed periods are one-day aliases.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/fable/gaia_faint.py > sky/review-step3ftests-1230/fable/gaia_faint.txt"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath("sky")); os.chdir("runs/sky")
from step3_run import gaia_for
IDS = {6016842297997365120: (2.794743, 6.967185), 5825335753603277440: (9.472451, 3.444811)}
G, _ = gaia_for(list(IDS))
def spread(ph):
    """smallest total width of two phase windows that hold all the faint readings (cycles)"""
    ph = np.sort(ph); n = len(ph); best = 1.
    gaps = np.diff(np.r_[ph, ph[0] + 1]); o = np.argsort(gaps)[::-1]
    return 1 - gaps[o[0]] - gaps[o[1]] if n > 2 else 0.
rng = np.random.default_rng(2)
for i, (pf, pk) in IDS.items():
    g = G[i]; m = g[:, 3] == 0; t, y, e = g[m, 0], g[m, 1], g[m, 2]
    y = y - np.median(y); faint = (y > 5 * np.maximum(e, .004)) & (y > .04)
    print(i, "G readings", m.sum(), "faint", int(faint.sum()), "depths", np.round(y[faint], 3), "span", round(np.ptp(t)), "d")
    for lab, p in (("found", pf), ("OGLE", pk), ("OGLE/2", pk / 2), ("found/2", pf / 2)):
        # best within a quarter cycle over the span
        f0 = 1 / p; h = .25 / np.ptp(t); s = min((spread((t[faint] * f) % 1), f) for f in np.linspace(f0 - h, f0 + h, 101))
        ph = np.sort(((t[faint] - t[faint][0]) * s[1]) % 1)
        print(f"   at {lab:8s} {1 / s[1]:9.5f}: two windows hold them in {s[0]:.3f} of a cycle; phases " + " ".join(f"{x:.2f}" for x in ph))
    # chance: the same statistic at random periods between 1 and 10 d
    r = [min(spread((t[faint] * f) % 1) for f in np.linspace(f0 - h, f0 + h, 101)) for f0 in 1 / rng.uniform(1, 10, 300)]
    print("   random periods 1-10 d: quantiles 5%, 25%, 50% of that width:", np.round(np.quantile(r, [.05, .25, .5]), 3))
    r = np.array([min(spread((t[faint] * f) % 1) for f in np.linspace(f0 - h, f0 + h, 101)) for f0 in 1 / rng.uniform(1, 10, 2000)])
    f0 = 1 / pf; s = min(spread((t[faint] * f) % 1) for f in np.linspace(f0 - h, f0 + h, 101))
    print(f"   of 2,000 random periods, {int((r <= s).sum())} gather them as tightly as the found period does ({s:.3f})")
