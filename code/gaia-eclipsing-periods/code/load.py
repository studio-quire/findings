"""Read DataLink epoch photometry (DATAMODEL_GAIA csv parts) into {source_id: (t, mag, err, band)}: one row per good flux,
band 0 G, 1 BP, 2 RP, times in days (TCB, the table's own zero), magnitudes relative to the band's median."""
import glob, os
import numpy as np, pandas as pd
BANDS = ('g', 'bp', 'rp')

def part(f):
    """One part. A reply can end in a web server's error page (12-21): pandas then makes the ids floats, and rounds them. So such a part is refused."""
    d = pd.read_csv(f)
    if d.source_id.dtype != np.int64: raise ValueError(f'{f} is cut short: take its ids out of done.txt, delete it, fetch again')
    return d

def load(folder):
    D = pd.concat([part(f) for f in sorted(glob.glob(os.path.join(folder, 'part-*.csv')))], ignore_index=True)
    out = {}
    for sid, d in D.groupby('source_id'):
        P = []
        for k, b in enumerate(BANDS):
            t, f, e = (d[f'{b}_{c}'].to_numpy(float) for c in (('obs_time', 'flux', 'flux_error')))
            ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0)
            if ok.sum() < 5: continue
            m = -2.5 * np.log10(f[ok]); P.append(np.c_[t[ok], m - np.median(m), 1.0857 * e[ok] / f[ok], np.full(ok.sum(), k)])
        if P: out[int(sid)] = np.concatenate(P)
    return out
