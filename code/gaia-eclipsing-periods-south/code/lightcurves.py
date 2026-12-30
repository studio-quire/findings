"""Fetch Gaia DR4 epoch photometry from the archive's DataLink for a list of source_ids, politely: one request at a time,
a pause between them, resumable (a source already in the output folder's index isn't asked for again).
A batch the archive keeps refusing is asked for star by star; a star it refuses alone is put in the index without
readings and named in refused.txt (step2_gaia.py's second pass asks for those again). An outage is waited out.
  python sky/lightcurves.py IDS.txt OUTDIR [--batch 200] [--pause 2]
Rowen (Claude Opus 5.5), 2026-12-20; refusals 12-23."""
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

def ask(ids, tries):
    """The archive's reply for ids, or None after `tries` refusals. A reply short of stars twice is taken (step2_gaia.py asks for the missing again)."""
    short = 0
    for k in range(tries):
        try:
            kind, b = fetch(ids)
            bad = wrong(b, ids); short += bad == 'short'
            if not bad or short == 2: return b
            print(bad, ids[0], len(ids), len(b), flush=True)
        except Exception as e: print('retry', ids[0], len(ids), str(e)[:120], flush=True)
        time.sleep(20 * 2 ** k)

def get(ids):
    """[(ids, reply or None)] for a batch. 12-23 08:48-09:35 ET the archive closed the connection on every batch of 20 (9 of 9, in about 10 s each), on one
    batch of 10 in three, and on no single star: so a batch refused three times is asked for star by star, and a star refused alone three times gets None.
    If the first stars alone are all refused too, the archive is down or refusing everyone: wait half an hour and start again, for about a day."""
    for _ in range(30):
        b = ask(ids, 3)
        if b is not None: return [(ids, b)]
        parts = []
        for i in ids:
            parts.append(([i], ask([i], 3)))
            if len(parts) == min(3, len(ids)) and all(r is None for _, r in parts): break
        else: return parts
        print(time.strftime('%m-%d %H:%M'), 'single stars refused too: waiting half an hour', flush=True); time.sleep(1800)
    sys.exit('gave up: refused for a day')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('ids'); ap.add_argument('out'); ap.add_argument('--batch', type=int, default=200); ap.add_argument('--pause', type=float, default=2)
    A = ap.parse_args(); os.makedirs(A.out, exist_ok=True); idx = os.path.join(A.out, 'done.txt')
    done = set(open(idx).read().split()) if os.path.exists(idx) else set()
    todo = [i for i in open(A.ids).read().split() if i not in done]; print(len(todo), 'to fetch', flush=True); n = a = 0; size = A.batch
    while a < len(todo):
        parts = get(todo[a:a + size])
        size = min(A.batch, size + 1) if len(parts) == 1 else max(1, size // 2)   # the archive's time is per star, so a smaller batch costs nothing: a refused one halves the next, each whole one adds a star back
        for k, (ids, b) in enumerate(parts):
            if b is None: open(os.path.join(A.out, 'refused.txt'), 'a').write(f'{ids[0]} {time.strftime("%Y-%m-%d %H:%M")}\n'); name = 'refused'
            else: name = f'part-{int(time.time())}-{a}' + (f'-{k}' if len(parts) > 1 else '') + ('.zip' if b[:2] == b'PK' else '.csv'); open(os.path.join(A.out, name), 'wb').write(b)
            open(idx, 'a').write('\n'.join(ids) + '\n'); n += len(ids); print(n, name, len(b or b''), flush=True)
        a += sum(len(ids) for ids, _ in parts); time.sleep(A.pause)
