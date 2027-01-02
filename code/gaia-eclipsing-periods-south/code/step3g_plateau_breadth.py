"""The plateau's breadth check (step3g_plateau_check.py read three stars): on a seeded draw of fresh test stars, 20 whose
answer the reruns moved and 20 they kept (step3g_stability.py's fresh set, all said 0.5 or more), how flat is the scan
(the share of trial frequencies within 0.01 of its best score, and of its 99th percentile), and at five frequencies on
its 99th-percentile level, how many separate visits (readings over half a day apart) the best box holds?
  runs/venv-sky/Scripts/python.exe -I sky/step3g_plateau_breadth.py      (light: one process, a few minutes)
-> sky/logs3g/probe-plateau-breadth.txt. Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky
import step2_run as S2
N = S2.N


def visits(ts):
    ts = np.sort(ts); return 1 + int((np.diff(ts) > .5).sum()) if len(ts) else 0


def best_box(t, w, yc, f, A, rmin):
    ph = (t * f) % 1; b = (ph * N.NB).astype(int); best = (-1, None)
    for q in N.QS:
        for j in range(N.NB):
            inb = ((b - j) % N.NB) < q
            r = w[inb].sum(); s = max((w[inb] * yc[inb]).sum(), 0.)
            z = s * s / (max(r, rmin) * (1 - r / A) + 1e-6)
            if z > best[0]: best = (z, inb)
    return best


F = pd.read_parquet("step3g/scored-fresh.parquet"); F = F[F.answer & ~F.theirs & (F.p_two >= .5)][["source_id", "period", "p_two", "two"]]
S = pd.read_parquet("step3g/stability-fresh.parquet").merge(F, on="source_id")
same = lambda p, q: np.isfinite(p) & np.isfinite(q) & (np.abs(p / q - 1) < 1e-3)
S["stable"] = np.all([same(S[f"period_{k}"].to_numpy(float), S.period.to_numpy(float)) for k in (1, 2, 3)], axis=0)
pick = pd.concat([S[~S.stable].sample(20, random_state=3314), S[S.stable].sample(20, random_state=3315)])
G, _ = R3.gaia_for(pick.source_id.tolist()); rng = np.random.default_rng(3316); rows = []
for _, r in pick.iterrows():
    a = N.pack(N.join(G[int(r.source_id)], None)); w = a['w']; yc = a['yc']; t = a['t']; A = w.sum(); rmin = 3 * np.median(w)
    f = N.grid(max(a['span'], 3000.)); v = N.scan(t, w * yc, w, f, N.QS, N.NB, rmin)
    top, p99 = v.max(), np.percentile(v, 99)
    on = np.flatnonzero(np.abs(v - p99) < .01); nv = []
    for k in rng.choice(on, min(5, len(on)), replace=False) if len(on) else []:
        z, inb = best_box(t, w, yc, f[k], A, rmin); nv.append(visits(t[inb]))
    i0 = np.argmin(np.abs(f - 1 / r.period))
    rows.append(dict(source_id=int(r.source_id), stable=bool(r.stable), right=bool(r.two), n=len(w), at_top=(np.abs(v - top) < .01).mean(),
                     at_p99=(np.abs(v - p99) < .01).mean(), visits_p99=np.median(nv) if nv else np.nan,
                     answer_rank=int((v > v[max(i0 - 2, 0):i0 + 3].max()).sum())))
    print(rows[-1], flush=True)
D = pd.DataFrame(rows)
print("\nby stable (medians; share with the 99th-percentile level reached at over 0.5% of frequencies; its best box from one visit):")
print(D.groupby("stable").agg(stars=("n", "size"), readings=("n", "median"), at_top=("at_top", "median"), at_p99=("at_p99", "median"),
                              flat=("at_p99", lambda x: (x > .005).mean()), one_visit=("visits_p99", lambda x: (x == 1).mean()),
                              two_visits=("visits_p99", lambda x: (x == 2).mean()), answer_rank=("answer_rank", "median")).round(4).to_string())
