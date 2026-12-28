"""ZTF light curves of single stars from the SNAD team's public database of ZTF's data releases (Malanchev et al. 2023, arXiv:2211.07605; db.ztf.snad.space/api/v3/help):
0.2 MB a star where the release's own tiles cost 20 (ztf_tiles.py), so this is the way for thousands of stars from a shared house line. Their service is a gift: one
request at a time, a pause after each, longer waits when it's unwell, and their name in the credits.
  python snad.py fetch FILE.parquet [--pause 1]     stars with source_id, ra, dec -> ztf/ID.npz, the form ztf_tiles.py keeps; resumable
  python snad.py same N                             N stars already there from the tiles: the same readings?
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np, pandas as pd
URL = 'https://db.ztf.snad.space/api/v3/data/dr23/circle/full/json?'; KEEP = 'ztf'; FILTER = {'zg': 0, 'zr': 1, 'zi': 2, 1: 0, 2: 1, 3: 2}

def ask(ra, dec, radius=1.5):
    r = urllib.request.Request(URL + urllib.parse.urlencode(dict(ra=f'{ra:.6f}', dec=f'{dec:.6f}', radius_arcsec=radius)), headers={'User-Agent': 'research-script/1.0', 'Accept-Encoding': 'gzip'})
    with urllib.request.urlopen(r, timeout=90) as f: b = f.read(); n = len(b); return json.loads(gzip.decompress(b) if f.headers.get('Content-Encoding') == 'gzip' else b), n

def curve(J, least=10):
    """hjd, magnitude about the object's median, error, object number, filter (0 g, 1 r, 2 i): as ztf_tiles.curve."""
    out = []
    for o in J.values():
        L = o['lc']; a = np.array([[x['mjd'] + 2400000.5, x['mag'], x['magerr']] for x in L], float).reshape(-1, 3); a = a[(a[:, 2] < .3) & np.isfinite(a[:, 1])]
        if len(a) >= least: out.append(np.c_[a[:, 0], a[:, 1] - np.median(a[:, 1]), a[:, 2], np.full(len(a), len(out)), np.full(len(a), FILTER[o['meta']['filter']])])
    return np.concatenate(out) if out else np.zeros((0, 5))

def fetch(path, pause):
    A = pd.read_parquet(path); A = A[~np.array([os.path.exists(f'{KEEP}/{i}.npz') for i in A.source_id], bool)]; t = time.time(); got = bad = size = 0; print(time.strftime('%m-%d %H:%M'), len(A), 'stars to fetch', flush=True)
    for r in A.itertuples():
        for k in range(8):
            try: J, n = ask(r.ra, r.dec); break
            except urllib.error.HTTPError as e:
                if e.code == 404: J, n = {}, 0; break              # nothing there
                print('waiting', e.code, flush=True); time.sleep(20 * 2 ** k)
            except Exception as e: print('waiting', type(e).__name__, str(e)[:80], flush=True); time.sleep(20 * 2 ** k)
        else: sys.exit('gave up: the service is unwell')
        size += n; np.savez_compressed(f'{KEEP}/{r.source_id}.tmp.npz', a=curve(J)); os.replace(f'{KEEP}/{r.source_id}.tmp.npz', f'{KEEP}/{r.source_id}.npz'); got += 1; time.sleep(pause)
        if got % 100 == 0: print(time.strftime('%H:%M'), got, 'fetched,', round((time.time() - t) / got, 1), 's and', round(size / got / 1e6, 2), 'MB each', flush=True)
    print(time.strftime('%m-%d %H:%M'), 'done:', got, flush=True)

def same(n):
    K = pd.read_parquet('step2/known.parquet'); K = K[[os.path.exists(f'{KEEP}/{i}.npz') and len(np.load(f'{KEEP}/{i}.npz')['a']) > 100 for i in K.source_id]].sample(n, random_state=3)
    for r in K.itertuples():
        t = time.time(); J, size = ask(r.ra, r.dec); s = time.time() - t; a = curve(J); b = np.load(f'{KEEP}/{r.source_id}.npz')['a']; key = lambda x: set(zip(np.round(x[:, 0], 4), x[:, 4].astype(int), np.round(x[:, 2], 4))); A, B = key(a), key(b); print(r.source_id, f'{s:.1f} s, {size / 1e3:.0f} kB; readings here {len(a)}, from the tiles {len(b)}, in both {len(A & B)}, only here {len(A - B)}, only in the tiles {len(B - A)}', flush=True); time.sleep(1)

if __name__ == '__main__': same(int(sys.argv[2])) if sys.argv[1] == 'same' else fetch(sys.argv[2], float(sys.argv[sys.argv.index('--pause') + 1]) if '--pause' in sys.argv else 1.)
