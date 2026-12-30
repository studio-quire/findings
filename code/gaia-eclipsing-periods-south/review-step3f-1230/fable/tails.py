"""Amounts only (no period, no fold): how many real ASAS-SN visits sit at fluxes no eclipse can give, i.e. significantly
below zero, which 3a's reader dropped (its 2 sigma cut) and the flux reader keeps as very deep 'dips'. Pilot curves only
(spent development stars and the pilot's stars to solve). Claude Fable 5.2, 2026-12-30.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3f-1230/fable/tails.py"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "sky")); os.chdir(os.path.join(ROOT, "runs", "sky"))
import numpy as np, pandas as pd
from scipy.stats import norm
from asassn_read import visits
rows = []
for name, f in (("dev", "step3f/pilot-summary.csv"), ("target", "step3f/pilot-target-summary.csv")):
    s = pd.read_csv(f); s = s[s.visits.notna()]
    for _, r in s.iterrows():
        v = visits(pd.read_csv(f"asassn/v3/{int(r.source_id)}.csv", comment="#")); n = 0; neg3 = neg4 = neg5 = 0; kept = 0; deep = 0; hi5 = 0
        for _, g in v.groupby(["camera", "band"], sort=True):
            med = np.median(g.f)
            if med <= 0: continue
            err = 1.0857 * g.e / med; ok = err < .4
            if ok.sum() < 20: continue
            z = (g.f / g.e)[ok]; n += ok.sum(); neg3 += (z < -3).sum(); neg4 += (z < -4).sum(); neg5 += (z < -5).sum()
            y = -1.0857 * (g.f / med - 1)[ok]; deep += (y > 1.0857 + 3 * err[ok]).sum()        # fainter than a total eclipse by over 3 sigma
            hi5 += (((g.f - med) / g.e)[ok] > 5).sum()
        rows.append(dict(set=name, source_id=int(r.source_id), G=r.G, sn_g=r.sn_g, excess=r.excess, n=n, neg3=neg3, neg4=neg4, neg5=neg5, deep=deep, hi5=hi5))
D = pd.DataFrame(rows); D.to_csv(os.path.join(ROOT, "sky/review-step3f-1230/fable/tails.csv"), index=False)
print(D.to_string(index=False))
print("all:", D.n.sum(), "visits kept by the flux reader; under -3 sigma of zero", D.neg3.sum(), "(Gaussian noise about zero flux at most", round(D.n.sum() * norm.cdf(-3), 1),
      "if every visit were at zero flux); under -4:", D.neg4.sum(), "; under -5:", D.neg5.sum(), "; fainter than total eclipse + 3 sigma:", D.deep.sum(), "; stars with any:", int((D.deep > 0).sum()), "of", len(D))
