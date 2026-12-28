"""When Gaia's period and OGLE's disagree, who is right? (design-step1.md, "OGLE's own errors") Run from runs/sky:
`python ogle_fold.py` draws 400 disagreeing stars (seed 1, by class, training and calibration cells), fetches OGLE's public
I-band light curve of each, and asks of it both questions: does Gaia's published curve say when the star was faint (the same
judge as for ZTF), and how much of the light curve repeats at OGLE's period and at Gaia's (a flexible shape: 12 harmonics).
Rowen (Claude Opus 5.5), 2026-12-20."""
import io, os, sys, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import numpy as np, pandas as pd, pyarrow.dataset as ds
import ztf_judge as J
from flag_data import OGLE, call, patient

def curve(i):
    """OGLE's I-band light curve as ztf.fetch would give it: hjd, magnitude about the median, error, one object, filter 2."""
    path = f'ogle_lc/{i}.npy'
    if not os.path.exists(path):
        r = i.split('-')[1].lower(); b = patient(lambda: call(f"{OGLE}{r}/ecl/{'phot_ogle4' if r in ('blg', 'gd') else 'phot'}/I/{i}.dat", timeout=60).read(), i, tries=4); a = np.loadtxt(io.BytesIO(b), ndmin=2) if b.strip() else np.zeros((0, 3)); os.makedirs('ogle_lc', exist_ok=True); np.save(path, a.astype(float)); time.sleep(.3)
    a = np.load(path); a = a[:, :3]; a[:, 0] += 2450000 if len(a) and a[0, 0] < 100000 else 0; return np.c_[a[:, 0], a[:, 1] - np.median(a[:, 1]), a[:, 2], np.zeros(len(a)), np.full(len(a), 2)] if len(a) else np.zeros((0, 5))

def repeats(a, f, K=12):
    """Share of the variance a smooth shape of K harmonics explains at frequency f, less what it explains at nearby meaningless ones."""
    t, y, w = a[:, 0] - a[:, 0].mean(), a[:, 1], 1 / (a[:, 2] ** 2 + 1e-4); T = np.ptp(t); y = y - np.average(y, weights=w); s = np.sum(w * y * y); q = np.sqrt(w)
    def r(g): X = np.column_stack([np.ones(len(t)), *(h(2 * np.pi * k * g * t) for k in range(1, K + 1) for h in (np.cos, np.sin))]); c = np.linalg.lstsq(X * q[:, None], y * q, rcond=None)[0]; return 1 - np.sum(w * (y - X @ c) ** 2) / s
    k = min(K, len(t) // 8); K = max(k, 1); return r(f), np.median([r(f + d * 2.3 / T) for d in (-9, -8, -7, -6, -5, 5, 6, 7, 8, 9)])

if __name__ == '__main__':
    L = pd.read_parquet('labels.parquet'); L = L[L.listed & (L.rel != '1/1') & (L.part != 'test') & L.covered & L.per.notna()]; L['what'] = L.rel.where(L.rel.isin(['1/2', '2/1']), 'other'); L['close'] = L.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B'])
    S = pd.concat([d.sample(min(len(d), 67), random_state=1) for _, d in L.groupby(['what', 'close'])]).head(400); print(len(S), 'disagreeing stars:', S.groupby(['what', 'close']).size().to_dict(), flush=True)
    T = ds.dataset('eb/data', format='parquet').to_table(filter=ds.field('source_id').isin(S.source_id.tolist())).to_pandas(); S = S[['source_id', 'id', 'per', 'what', 'close', 'S', 'I', 'kind']].merge(T, on='source_id'); R = []
    for r in S.itertuples():
        a = curve(r.id)
        if len(a) < 40: continue
        d = J.judge(a, r, full=False); d.pop('star', None); g, g0 = repeats(a, r.frequency); o, o0 = repeats(a, 1 / r.per); R.append(dict(source_id=r.source_id, id=r.id, cls=r.sample_classification, what=r.what, close=r.close, P=1 / r.frequency, per=r.per, n=len(a), rho=d.get('rho'), ratio=d.get('ratio'), gaia=g, gaia0=g0, ogle=o, ogle0=o0))
        if len(R) % 50 == 0: print(len(R), 'read', flush=True)
    R = pd.DataFrame(R); R.to_parquet('ogle_fold.parquet'); R['winner'] = np.select([(R.ogle > R.gaia + .05), (R.gaia > R.ogle + .05)], ['ogle', 'gaia'], 'neither'); print(pd.crosstab([R.what, R.close], R.winner).to_string()); print('\nGaia\'s curve borne out by OGLE\'s data (ratio over 1.2):', R.groupby('what').ratio.apply(lambda v: (v > 1.2).mean().round(3)).to_dict())
