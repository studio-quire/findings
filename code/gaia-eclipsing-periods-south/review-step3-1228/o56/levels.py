"""ASAS-SN V3 on 30 + 7 pilot stars: amounts, levels, scatter. Nothing folded or searched. Run from the repo root. Claude Opus 5.6, 2026-12-28.
`excess`: how much brighter ASAS-SN's own g is than V3's catalogue g for the star (header `mag`), i.e. other stars' light in the aperture, or saturation. `quiet`: robust scatter of the brighter 80% (medians by camera)."""
import glob, json, numpy as np, pandas as pd, os
R = pd.read_parquet('runs/sky/rest/rest.parquet').set_index('source_id'); rows = []
for f in glob.glob('runs/sky/asassn/pilot/*.csv') + glob.glob('runs/sky/asassn/o56-1228/*.csv'):
    i = int(os.path.basename(f)[:-4]); h = [l for l in open(f, encoding='utf-8') if l.startswith('# object:')][0]; o = json.loads(h.split('object:', 1)[1]); d = pd.read_csv(f, comment='#'); q = d[d.quality == 0]; g = q[(q.band == 'g')]; u = g[g.detected == 1]; med = u.groupby('camera').mag.median()
    y = (u.mag - u.camera.map(med)).to_numpy(); b = y[y < np.percentile(y, 80)] if len(y) > 20 else y; far = med[u.camera.value_counts().reindex(med.index) > 100]
    rows.append(dict(source_id=i, G=R.g_mag[i], cat_g=o['mag'], V3_g=round(u.mag.median(), 2), rows=len(d), q0=len(q), g0=len(g), nondet=round(1 - len(u) / max(len(g), 1), 3), err=round(u.mag_err.median(), 3), quiet=round(1.4826 * np.median(np.abs(b - np.median(b))), 3) if len(b) else np.nan, cams=len(far), cam_spread=round(far.max() - far.min(), 2) if len(far) else np.nan, keep=round(len(q) / len(d), 2)))
D = pd.DataFrame(rows).sort_values('G'); D['excess'] = (D.cat_g - D.V3_g).round(2); D.to_csv('sky/review-step3-1228/o56/levels.csv', index=False); print(D.to_string(index=False))
