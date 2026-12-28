"""For my own eyes: chosen stars of a scored test, ZTF's and Gaia's readings folded at the found period and at the other survey's (one cycle; points, and medians in 50 bins).
  python step2_fold.py SCORED OUT.png which      SCORED e.g. outside-tess-css; which: theirs (the excused), wrong (the kept wrong), or source ids joined by commas
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from load import load
name, out, which = sys.argv[1:4]
D = pd.read_parquet(f'step2/scored-{name}.parquet')
S = D[D.theirs] if which == 'theirs' else D[~D.two & ~D.theirs & (D.p_two > .8)] if which == 'wrong' else D[D.source_id.isin([int(x) for x in which.split(',')])]
G = {s: load(f'lc/step2-{s}') for s in S.set.unique()}
f, ax = plt.subplots(len(S), 4, figsize=(17, 2.3 * len(S)), squeeze=False)

def show(a, t, y, c, P, t0, title):
    ph = ((t - t0) / P) % 1; a.scatter(ph, y, s=3, c=c, alpha=.5, lw=0); b = np.floor(ph * 50).astype(int)
    md = np.array([np.median(y[b == i]) if (b == i).sum() > 2 else np.nan for i in range(50)]); a.plot((np.arange(50) + .5) / 50, md, 'k-', lw=1)
    lim = np.nanpercentile(y, [1, 99.5]) if len(y) else (0, 1); a.set_ylim(lim[1] + .05, lim[0] - .05); a.set_xlim(0, 1); a.set_title(title, fontsize=8); a.tick_params(labelsize=6)

for row, r in zip(ax, S.itertuples()):
    z = np.load(f'ztf/{r.source_id}.npz')['a']; g = G[r.set].get(r.source_id); tz = z[:, 0] - 2455197.5; cz = np.where(z[:, 4] == 1, 'tab:green', np.where(z[:, 4] == 2, 'tab:red', 'tab:brown'))
    tg, yg, cg = (g[:, 0], g[:, 1], np.array(['tab:gray', 'tab:blue', 'tab:red'])[g[:, 3].astype(int)]) if g is not None else (np.zeros(0),) * 3
    ratio = r.period / r.known
    for k, (P, lab) in enumerate(((r.period, 'found'), (r.known, 'theirs'))):
        t0 = r.t0 if lab == 'found' else 0.
        show(row[k], tz, z[:, 1], cz, P, t0, f'{r.set} {r.source_id} G {r.g_mag:.1f} {r.route}: ZTF at {lab} {P:.4f} d' + (f' (x{ratio:.3f})' if lab == 'found' else f'  ztf lead {r.ztf:.0f}'))
        show(row[k + 2], tg, yg, cg, P, t0, f'Gaia at {lab} {P:.4f} d, Gaia said {r.said}')
plt.tight_layout(); plt.savefig(out, dpi=70); print(out, len(S), 'stars')
