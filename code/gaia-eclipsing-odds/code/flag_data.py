"""Download what the reliability flag is trained and tested on; resumable. Run from runs/sky as a share job.
1. OGLE's human-verified eclipsing and ellipsoidal binaries in the bulge and disk (Soszynski+ 2026, arXiv:2611.25024).
2. Positions, parallaxes, magnitudes and quality numbers for every star in Gaia DR4's eclipsing binary table, by ranges of
   source_id: the archive caps an anonymous result (the whole table came back cut at 50000 rows, with no error), so each
   piece is checked against the number of table rows in its range. About 1 table star in 750 has no row in gaia_source
   (53 of the first 40,000): the outer join keeps it, blank. Downloads are held to about 4 MB/s: the house shares its line.
Rowen (Claude Opus 5.5), 2026-12-20."""
import os, re, sys, time, urllib.parse, urllib.request
import numpy as np, pyarrow.parquet as pq
OGLE = 'https://www.astrouw.edu.pl/ogle/ogle4/OCVS/'; TAP = 'https://gea.esac.esa.int/tap-server/tap/async'
COLS = 'ra dec pmra pmdec parallax parallax_error phot_g_mean_mag phot_bp_mean_mag phot_rp_mean_mag phot_g_n_obs ruwe ipd_frac_multi_peak'.split()
QUERY = 'SELECT e.source_id, ' + ', '.join('g.' + c for c in COLS) + ' FROM gaiadr4.vari_eclipsing_binary AS e LEFT JOIN gaiadr4.gaia_source AS g ON g.source_id = e.source_id WHERE e.source_id BETWEEN {} AND {}'
STEP = 40000

def call(url, data=None, timeout=300):
    return urllib.request.urlopen(urllib.request.Request(url, urllib.parse.urlencode(data).encode() if data else None, {'User-Agent': 'research-script/1.0'}), timeout=timeout)

def patient(f, what, tries=8):
    for k in range(tries):
        try: return f()
        except Exception as e: print('retry', what, str(e)[:120], flush=True); time.sleep(30 * 2 ** k)
    sys.exit('gave up: ' + what)

def save(url, path, least=1):
    if os.path.exists(path): return
    def go():
        t = time.time(); n = 0
        with call(url) as r, open(path + '.tmp', 'wb') as f:
            while b := r.read(1 << 20):
                f.write(b); n += len(b); time.sleep(max(0, n / 4e6 - (time.time() - t)))
        size = int(r.headers.get('Content-Length') or n); assert n == size and n >= least, (n, size)
        os.replace(path + '.tmp', path); print(path, round(n / 1e6, 1), 'MB', flush=True)
    patient(go, path)

if __name__ == '__main__':
    os.makedirs('ogle26', exist_ok=True)
    for d in ('blg', 'gd'):
        for f in ('README', 'ident.dat', 'ecl.dat', 'ell.dat', 'remarks.txt'): save(f'{OGLE}{d}/ecl/{f}', f'ogle26/{d}-{f}')
    ids = np.sort(pq.read_table('eb_core.parquet', columns=['source_id'])['source_id'].to_numpy()); os.makedirs('eb_gaia', exist_ok=True)
    for k in range(0, len(ids), STEP):
        path = f'eb_gaia/{k // STEP:03d}.csv'; part = ids[k:k + STEP]
        if os.path.exists(path): continue
        def go():
            r = call(TAP, dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', PHASE='RUN', QUERY=QUERY.format(part[0], part[-1])))
            url = r.geturl().rstrip('/'); body = r.read().decode('utf8', 'replace')
            if not re.search(r'/async/[\w-]+$', url): url = TAP + '/' + re.search(r'<(?:uws:)?jobId>(?:<!\[CDATA\[)?([\w-]+)', body).group(1)
            t = time.time()
            while (phase := call(url + '/phase', timeout=60).read().decode().strip()) in ('QUEUED', 'EXECUTING', 'PENDING', 'RUN'):
                if time.time() - t > 3600: raise TimeoutError('an hour in ' + phase)
                time.sleep(10)
            assert phase == 'COMPLETED', phase
            text = call(url + '/results/result').read(); n = text.count(b'\n') - 1; assert n == len(part), (n, len(part))
            open(path + '.tmp', 'wb').write(text); os.replace(path + '.tmp', path)
            if k // STEP % 5 == 0: print(time.strftime('%H:%M'), path, n, 'rows', flush=True)
        patient(go, path); time.sleep(3)
    n = sum(sum(1 for _ in open(f'eb_gaia/{f}')) - 1 for f in os.listdir('eb_gaia') if f.endswith('.csv'))
    assert n == len(ids), (n, len(ids)); print(n, 'rows, every table star once: all done', flush=True)
