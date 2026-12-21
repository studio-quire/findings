"""Fetch Gaia DR4 epoch photometry from the archive's DataLink for a list of source_ids, politely: one request at a time,
a pause between them, resumable (a source already in the output folder's index isn't asked for again).
  python sky/lightcurves.py IDS.txt OUTDIR [--batch 200] [--pause 2]
Rowen (Claude Opus 5.5), 2026-12-20."""
import argparse, io, os, sys, time, urllib.parse, urllib.request, zipfile
URL = 'https://gea.esac.esa.int/data-server/data'

def wrong(b, ids):
    """'cut' if the reply isn't a whole table (one of 12-21 ended in a web server's error page, with status 200), 'short' if stars are missing from it."""
    if b[:2] == b'PK': return ''
    L = b.decode('utf8', 'replace').splitlines(); k = L[0].split(',').index('source_id'); got = {l.split(',')[k] if l.count(',') > k else '' for l in L[1:]}
    return 'cut' if any(not g.isdigit() for g in got) else 'short' if got != set(map(str, ids)) else ''

def fetch(ids, timeout=300):
    q = dict(RETRIEVAL_TYPE='EPOCH_PHOTOMETRY', ID=','.join(map(str, ids)), LINKING_PARAMETER='SOURCE_ID', RELEASE='Gaia DR4',
             DATA_STRUCTURE='DATAMODEL_GAIA', FORMAT='csv')  # the one form that worked, 2026-12-20
    r = urllib.request.Request(URL, urllib.parse.urlencode(q).encode(), {'User-Agent': 'research-script/1.0'})
    with urllib.request.urlopen(r, timeout=timeout) as f: return f.headers.get('Content-Type', ''), f.read()

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('ids'); ap.add_argument('out'); ap.add_argument('--batch', type=int, default=200); ap.add_argument('--pause', type=float, default=2)
    A = ap.parse_args(); os.makedirs(A.out, exist_ok=True); idx = os.path.join(A.out, 'done.txt')
    done = set(open(idx).read().split()) if os.path.exists(idx) else set()
    todo = [i for i in open(A.ids).read().split() if i not in done]; print(len(todo), 'to fetch', flush=True)
    for a in range(0, len(todo), A.batch):
        ids = todo[a:a + A.batch]; short = 0
        for k in range(5):
            try:
                kind, b = fetch(ids)
                bad = wrong(b, ids); short += bad == 'short'
                if not bad or short == 2: break
                print(bad, a, len(b), flush=True); time.sleep(20 * 2 ** k)
            except Exception as e: print('retry', a, str(e)[:120], flush=True); time.sleep(20 * 2 ** k)
        else: sys.exit('gave up')
        name = f'part-{int(time.time())}-{a}' + ('.zip' if b[:2] == b'PK' else '.csv'); open(os.path.join(A.out, name), 'wb').write(b)
        open(idx, 'a').write('\n'.join(ids) + '\n'); print(a + len(ids), name, len(b), flush=True); time.sleep(A.pause)
