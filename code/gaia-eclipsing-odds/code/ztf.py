"""ZTF's public photometry of single stars (IRSA's light curve service), kept in ztf/<name>.npz: one request at a time.
A star's curve is every public g, r and i measurement within 1.5 arcsec, each object's magnitudes relative to its own median
(one star has several ZTF objects: one per filter, field and quadrant). Rowen (Claude Opus 5.5), 2026-12-20."""
import io, os, sys, time, urllib.parse, urllib.request
import numpy as np, pandas as pd
URL = 'https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?'; KEEP = 'ztf'

LC = 'ipac-irsa-ztf/contributed/dr23/lc/hats/ztf_dr23_lc-hats'; _open = {}

def objects(ra, dec, radius=1.5):
    """Ids of ZTF's objects around a position, from the public light-curve tiles (IRSA's open-data bucket, release 23): four small columns of
    the row group that holds that patch of sky. Asking the service by position takes 10 to 60 s (it searches its object table), by id 2."""
    import pyarrow.parquet as pq
    from pyarrow import fs
    from hpx import ang2pix_nest
    if not _open:
        S = fs.S3FileSystem(anonymous=True, region='us-east-1', connect_timeout=20, request_timeout=60); P = pd.read_csv(S.open_input_stream(LC + '/partition_info.csv')); P['lo'] = P.Npix.astype('int64') * 4 ** (29 - P.Norder); P['hi'] = (P.Npix.astype('int64') + 1) * 4 ** (29 - P.Norder); _open['s3'], _open['tiles'] = S, P.sort_values('lo').reset_index(drop=True)
    S, P = _open['s3'], _open['tiles']; a = np.radians(np.arange(0, 360, 45)); r = radius / 3600; h = ang2pix_nest(np.r_[ra, ra + r * np.cos(a) / np.cos(np.radians(dec))] % 360, np.r_[dec, dec + r * np.sin(a)], order=29); out = []
    for k in np.unique(np.searchsorted(P.lo.to_numpy(), h, side='right') - 1):
        t = P.iloc[k]
        if not ((h >= t.lo) & (h < t.hi)).any(): continue
        path = f'{LC}/dataset/Norder={t.Norder}/Dir={t.Dir}/Npix={t.Npix}/part0.snappy.parquet'
        if path not in _open: _open[path] = pq.ParquetFile(S.open_input_file(path))
        f = _open[path]; m = f.metadata; c = [m.schema.column(i).name for i in range(m.num_columns)].index('_healpix_29')
        for g in range(m.num_row_groups):
            z = m.row_group(g).column(c).statistics
            if ((h >= z.min) & (h <= z.max)).any(): d = f.read_row_group(g, columns=['objectid', 'objra', 'objdec', 'nepochs']).to_pandas(); out.append(d[np.hypot((d.objra.astype(float) - ra) * np.cos(np.radians(dec)), d.objdec.astype(float) - dec) < r])
    return pd.concat(out) if out else pd.DataFrame(columns=['objectid', 'objra', 'objdec', 'nepochs'])

def ask(q, tries, what):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(URL + q, headers={'User-Agent': 'research-script/1.0'}), timeout=60).read().decode()
        except Exception as e: print('retry', what, str(e)[:100], flush=True); time.sleep(min(5 * 2 ** k, 600))      # a hung request is best asked again
    raise RuntimeError('ZTF gave up on ' + str(what))

def fetch(name, ra, dec, radius=1.5, tries=9, pause=1.0):
    """The star's curve as (hjd, dmag, err, object number, filter 0 g, 1 r, 2 i), from the cache if it's there; empty if ZTF has none."""
    path = f'{KEEP}/{name}.npz'
    if os.path.exists(path): return np.load(path)['a']
    D = []
    for i in objects(ra, dec, radius).query('nepochs >= 10').objectid:
        text = ask(urllib.parse.urlencode(dict(ID=int(i), BAD_CATFLAGS_MASK=32768, FORMAT='csv')), tries, name)
        if text.startswith('oid'): D.append(pd.read_csv(io.StringIO(text)))
        time.sleep(.3)
    d = pd.concat(D, ignore_index=True) if D else pd.DataFrame(); a = np.zeros((0, 5))
    if len(d):
        d = d[(d.magerr < 0.3) & np.isfinite(d.mag)]; g = d.groupby('oid'); d = d.assign(dm=d.mag - g.mag.transform('median'), n=g.mag.transform('size'), o=pd.factorize(d.oid)[0], b=d.filtercode.map({'zg': 0, 'zr': 1, 'zi': 2})); d = d[d.n >= 10]
        a = d[['hjd', 'dm', 'magerr', 'o', 'b']].to_numpy(float)
    os.makedirs(KEEP, exist_ok=True); np.savez_compressed(path + '.tmp.npz', a=a); os.replace(path + '.tmp.npz', path); time.sleep(pause); return a
