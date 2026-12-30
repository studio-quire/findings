"""Who had step 3a's periods already: step2_others.py's lookups (VSX, ATLAS's variables, ZTF's periodic variables,
ASAS-SN's catalogue, Gaia DR3's eclipsing binaries; within 2 arcsec at VizieR's Harvard mirror) for a step 3 set, the
positions from step 1's table; only positions of catalogue stars go out. Not part of the method or its tests.
ASAS-SN's catalogue periods come from ASAS-SN's own readings, as 3a's do, so they are no independent judge here
(step 2 set ZTF's list apart in the same way).
  python step3_others.py get SET       -> step3/others/SET-LIST-N.tsv, 400 stars a request (resumable; a net job)
  python step3_others.py get SET R LISTS   the same at a match radius of R arcseconds for the comma-separated LISTS -> SET-rR-LIST-N.tsv
  python step3_others.py get SET --dir step3f   a set of another folder (3a-flux's solve3f, 12-30) -> step3f/others/...
Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-29."""
import glob, os, sys, time, urllib.request
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
from step2_others import LISTS


HARVARD, CHINA = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', 'http://vizier.china-vo.org/viz-bin/asu-tsv'
IDIA = 'https://vizier.idia.ac.za/viz-bin/asu-tsv'
# Harvard first, as step 2's. VSX changes with time and the mirrors hold different versions (12-29: Harvard's 2026-10-18; China-VO's 2025-12-14),
# so VSX comes from Harvard alone; China-VO holds neither ATLAS's list nor ASAS-SN's (tried 12-29 with the controls), so it stands in for ZTF's
# list and DR3's eclipsing binaries only, which are fixed catalogues.
# 12-30: from 09:03 Harvard's mirror answered every request with a redirect to itself, and CDS's own asu-tsv gave 404. IDIA's mirror (South
# Africa, listed on CDS's front page) returned every list's control rows exactly, VSX as version 2026-10-18 (Harvard's), so it stands in
# for all five, slowly (about a second a position, hence its longer timeout). Each batch's mirror and version go into the sources log.
SOURCES = {k: (HARVARD, CHINA, IDIA) if k in ('ztf', 'gaiadr3') else (HARVARD, IDIA) for k in LISTS}
N_CONTROL = 100


def ask_at(url, src, pos, cols, rs=2):
    """step2_others.ask at a given mirror (rs: the match radius in arcseconds)."""
    b = '\n'.join([f'-source={src}', f'-c.rs={rs}', '-out.max=unlimited', *(f'-out={c}' for c in cols), '-out.add=_q,_r', '-c=<<====End', *(f'{r:010.6f} {d:+010.6f}' for r, d in pos), '====End', ''])
    with urllib.request.urlopen(urllib.request.Request(url, b.encode(), {'User-Agent': 'research-script/1.0'}), timeout=1800 if url == IDIA else 300) as r: return r.read().decode('utf-8', 'replace')


def whole(s, src):
    """Not an error page: step2_others' test ('#' first and an #INFO line) passes VizieR's error pages too ("The database is not currently
    reachable", Harvard 12-29, some with a few rows in them)."""
    return s.startswith('#') and 'QUERY_STATUS=ERROR' not in s and '#INFO\tError' not in s and f'#Name: {src}' in s


def control(k):
    """Control stars for list k, sent in every request after the batch's own: N_CONTROL stars of step 2's batch with the most rows for k (fetched
    12-27 at Harvard, when it was well), those with a match first; and the rows step 2 got for them. Harvard was failing quietly on 12-29 (an
    answer that passed `whole` with no rows for 400 stars where China-VO's had 224 to 250), and for lists where nothing is a likely answer (ZTF's
    and ATLAS's in the south) an empty answer can't be told from a failure by itself; the control's rows coming back exactly can."""
    F = glob.glob(f'step2/others/solve-{k}-*.tsv'); n = {f: sum(1 for _ in open(f)) - 1 for f in F}; f = max(n, key=n.get)
    a = int(os.path.basename(f)[:-4].rsplit('-', 1)[1]); S = pd.read_parquet('step2/solve.parquet', columns=['source_id', 'ra', 'dec']).iloc[a:a + 400]
    got = pd.read_csv(f, sep='\t', dtype=str).source_id.astype('int64'); S = S.assign(m=S.source_id.isin(set(got))).sort_values('m', ascending=False, kind='stable').head(N_CONTROL)
    return S, int(got.isin(set(S.source_id)).sum())


def get(name, step=400, rs=2, only=None, folder='step3'):
    ids = pd.read_parquet(f'{folder}/{name}.parquet', columns=['source_id'])
    A = ids.merge(pd.read_parquet('table-public.parquet', columns=['source_id', 'ra', 'dec']), on='source_id', how='left')
    print(len(A), 'stars,', int(A.ra.isna().sum()), 'without a position (left out)', flush=True); A = A[A.ra.notna()].reset_index(drop=True)
    tag = name if rs == 2 else f'{name}-r{rs}'      # a wider radius (Fable's sensitivity check) keeps its own files
    os.makedirs(f'{folder}/others', exist_ok=True); t = time.time(); log = open(f'{folder}/others/{tag}-sources.txt', 'a')
    for k in sorted(only or LISTS, key=lambda k: k == 'vsx'):            # VSX last: it waits for Harvard
        src, cols = LISTS[k]; Cs, want = control(k); print(k, 'control:', len(Cs), 'stars,', want, "rows in step 2's answer", flush=True)
        for a in range(0, len(A), step):
            f = f'{folder}/others/{tag}-{k}-{a}.tsv'; B = A.iloc[a:a + step]
            if os.path.exists(f): continue
            for n in range(40):
                url = SOURCES[k][n % len(SOURCES[k])]
                try:
                    s = ask_at(url, src, list(zip(B.ra, B.dec)) + list(zip(Cs.ra, Cs.dec)), cols, rs)
                    q = [int(l.split('\t')[0]) for l in s.split('\n') if l.split('\t')[0].strip().isdigit()]; c = sum(x > len(B) for x in q)
                    if whole(s, src) and (c == want if rs == 2 else c >= want): break      # at a wider radius the controls can only gain rows
                    raise ValueError(' '.join(l for l in s.split('\n') if 'Error=' in l)[:100] or f'control {c} rows of {want}')
                except Exception as e: print(time.strftime('%H:%M'), 'waiting', url.split('/')[2], k, a, repr(e)[:100], flush=True); time.sleep(min(20 * 2 ** (n // 2), 900))
            else: sys.exit('gave up: the service is unwell')
            title = next((l for l in s.split('\n') if l.startswith('#Title') and 'Version' in l), next((l for l in s.split('\n') if l.startswith('#Title')), ''))
            R = [l.rstrip('\r').split('\t')[:2 + len(cols)] for l in s.split('\n') if l.split('\t')[0].strip().isdigit()]
            D = pd.DataFrame(R, columns=['q', 'sep', *cols]) if R else pd.DataFrame(columns=['q', 'sep', *cols]); D = D[D.q.astype(int) <= len(B)]
            D['source_id'] = B.source_id.to_numpy()[D.q.astype(int).to_numpy() - 1] if len(D) else []
            D.drop(columns='q').to_csv(f + '.tmp', sep='\t', index=False); os.replace(f + '.tmp', f)
            log.write(f"{time.strftime('%Y-%m-%d %H:%M')}\t{k}\t{a}\t{url.split('/')[2]}\t{len(D)} rows, control {want} of {want}\t{title}\n"); log.flush(); time.sleep(1)
        print(time.strftime('%H:%M'), k, 'done,', round(time.time() - t), 's', flush=True)


def periods(name, folder='step3'):
    """step2_others.periods for step 3's folder (or `folder`): one row a star and list, the list's period and its type."""
    out = []
    for k in LISTS:
        F = glob.glob(f'{folder}/others/{name}-{k}-*.tsv')
        if not F: continue
        D = pd.concat([pd.read_csv(f, sep='\t', dtype=str) for f in F], ignore_index=True)
        if not len(D): continue
        D['source_id'] = D.source_id.astype('int64'); num = lambda c: pd.to_numeric(D[c].str.strip(), errors='coerce')
        P = {'vsx': lambda: num('Period'), 'atlas': lambda: num('fp-period').fillna(num('fp-lngfitper')).fillna(num('ls-Pday')), 'ztf': lambda: num('Per'), 'asassn': lambda: num('Per'), 'gaiadr3': lambda: 1 / num('Freq')}[k]()
        typ = D.Type if k == 'vsx' else (D.ModelType if k == 'gaiadr3' else D[LISTS[k][1][0]])
        out.append(pd.DataFrame(dict(source_id=D.source_id, list=k, sep=pd.to_numeric(D.sep, errors='coerce'), period=P, type=typ.astype(str).str.strip(),
                                     name=D.Name.astype(str).str.strip() if k == 'vsx' else '')))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=['source_id', 'list', 'sep', 'period', 'type', 'name'])


if __name__ == '__main__':
    folder = sys.argv.pop(sys.argv.index('--dir') + 1) if '--dir' in sys.argv else 'step3'
    if '--dir' in sys.argv: sys.argv.remove('--dir')
    if sys.argv[1] == 'get': get(sys.argv[2], rs=float(sys.argv[3]) if len(sys.argv) > 3 else 2, only=sys.argv[4].split(',') if len(sys.argv) > 4 else None, folder=folder)
