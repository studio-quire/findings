"""A contact sheet of unlisted stars that ZTF sees: ZTF's readings folded at Gaia's period (two cycles, medians in 40 bins over them), with Gaia's
published curve. For my own eyes, training cells only. Run from runs/sky: `python sheet.py OUT.png new|known|shallow|deep|dr3 narrow|broad N [Pmin-Pmax]`.
Rowen (Claude Opus 5.5), 2026-12-21."""
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd, pyarrow.dataset as ds
import ztf_judge as J
out, which, kind, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); lo, hi = map(float, sys.argv[5].split('-')) if len(sys.argv) > 5 else (0, 1e9); R = pd.read_parquet(f'ztf_{which}.parquet'); L = pd.read_parquet('labels.parquet', columns=['source_id', 'I', 'S', 'epochs', 'P', 'phot_bp_mean_mag', 'phot_rp_mean_mag']); R = R.drop(columns=['S', 'P'], errors='ignore').merge(L, on='source_id')
broad = R.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B']); R = R[R.P.between(lo, hi) & ~R.listed.astype(bool) & R.outcome.isin(['right', 'half', 'right or half']) & (R.S > (45 if which == 'known' else 60)) & (R.see >= .5) & (broad == (kind == 'broad'))]; R = R.sample(min(n, len(R)), random_state=3); T = ds.dataset('eb/data', format='parquet').to_table(filter=ds.field('source_id').isin(R.source_id.tolist())).to_pandas().set_index('source_id')
k = 5; f, ax = plt.subplots(int(np.ceil(len(R) / k)), k, figsize=(4 * k, 2.5 * int(np.ceil(len(R) / k))), squeeze=False)
for a, r in zip(ax.flat, R.itertuples()):
    m = T.loc[r.source_id]; s = J.Star(np.load(f'ztf/{r.source_id}.npz')['a'], m); ph = (s.x * m.frequency + r.shift) % 1; y = s.Y; b = np.floor(ph * 40).astype(int); md = np.array([np.median(y[b == i]) if (b == i).sum() > 3 else np.nan for i in range(40)]); lim = np.nanpercentile(np.abs(y), 96)
    for c in (0, 1): a.plot(ph + c, y, ',', color='#9aa7b5'); a.plot((np.arange(40) + .5) / 40 + c, md, 'o', ms=3, color='#1f4e79')
    g = np.linspace(0, 2, 800); t = J.template(m); v = t[((g % 1) * len(t)).astype(int)]; a.plot(g, v - np.average(s.m[(ph * len(s.m)).astype(int) % len(s.m)], weights=s.w), color='#c0392b', lw=1); a.set_ylim(lim * 1.3, -lim * 1.1); a.set_xticks([]); a.tick_params(labelsize=7); a.set_title(f'{r.sample_classification} P {1 / m.frequency:.3f} d G {r.g_median:.1f} BP-RP {r.phot_bp_mean_mag - r.phot_rp_mean_mag:.1f} S {r.S:.0f} r {r.rho:.2f}', fontsize=8)
for a in ax.flat[len(R):]: a.axis('off')
f.tight_layout(); f.savefig(out, dpi=75)
