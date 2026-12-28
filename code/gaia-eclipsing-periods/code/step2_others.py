"""Who had these stars' periods already? The stars of a set looked up (within 2 arcsec) in the big lists of variable stars that give periods, at VizieR's Harvard mirror, and each list's period put beside the found one.
  vsx (B/vsx: the AAVSO's index, which takes in most surveys), atlas (Heinze et al. 2018, J/AJ/156/241), ztf (Chen et al. 2020, J/ApJS/249/18), asassn (II/366), gaiadr3 (I/358/veb, DR3's eclipsing binaries)
  python step2_others.py get SET     step2/others/SET-LIST-N.tsv, 400 stars a request, resumable (only positions of catalogue stars go out)
  python step2_others.py SET         what they say beside run-SET.parquet, all together, for stars whose p_two is over 0.9
Run from runs/sky; `get` as a net job. Not part of the method or its tests: nothing here goes back into either. Rowen (Claude Opus 5.5), 2026-12-21."""
import glob, os, sys, time, urllib.request
import numpy as np, pandas as pd
LISTS = {'vsx': ('B/vsx/vsx', ['Name', 'Type', 'Period']), 'atlas': ('J/AJ/156/241/table4', ['Class', 'fp-lngfitper', 'fp-period', 'ls-Pday']), 'ztf': ('J/ApJS/249/18/table2', ['Type', 'Per']), 'asassn': ('II/366/catv2021', ['Type', 'Per']), 'gaiadr3': ('I/358/veb', ['ModelType', 'Freq'])}

def ask(src, pos, cols):
    b = '\n'.join([f'-source={src}', '-c.rs=2', '-out.max=unlimited', *(f'-out={c}' for c in cols), '-out.add=_q,_r', '-c=<<====End', *(f'{r:010.6f} {d:+010.6f}' for r, d in pos), '====End', ''])
    with urllib.request.urlopen(urllib.request.Request('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', b.encode(), {'User-Agent': 'research-script/1.0'}), timeout=300) as r: return r.read().decode('utf-8', 'replace')

def get(name, step=400):
    A = pd.read_parquet(f'step2/{name}.parquet', columns=['source_id', 'ra', 'dec']); os.makedirs('step2/others', exist_ok=True); t = time.time()
    for k, (src, cols) in LISTS.items():
        for a in range(0, len(A), step):
            f = f'step2/others/{name}-{k}-{a}.tsv'; B = A.iloc[a:a + step]
            if os.path.exists(f): continue
            for n in range(6):
                try:
                    s = ask(src, list(zip(B.ra, B.dec)), cols)
                    if s.startswith('#') and '#INFO' in s or '#Column' in s: break
                    raise ValueError(s[:80])
                except Exception as e: print('waiting', repr(e)[:100], flush=True); time.sleep(20 * 2 ** n)
            else: sys.exit('gave up: the service is unwell')
            R = [l.rstrip('\r').split('\t')[:2 + len(cols)] for l in s.split('\n') if l.split('\t')[0].strip().isdigit()]; D = pd.DataFrame(R, columns=['q', 'sep', *cols]) if R else pd.DataFrame(columns=['q', 'sep', *cols]); D['source_id'] = B.source_id.to_numpy()[D.q.astype(int).to_numpy() - 1] if len(D) else []
            D.drop(columns='q').to_csv(f + '.tmp', sep='\t', index=False); os.replace(f + '.tmp', f); time.sleep(1)
        print(time.strftime('%H:%M'), k, 'done,', round(time.time() - t), 's', flush=True)

def periods(name):
    """One row a star and list: the list's period (ATLAS gives several: its short-period Fourier fit's, else the long one's, else Lomb-Scargle's) and its type."""
    out = []
    for k in LISTS:
        F = glob.glob(f'step2/others/{name}-{k}-*.tsv')
        if not F: continue
        D = pd.concat([pd.read_csv(f, sep='\t', dtype=str) for f in F], ignore_index=True); D['source_id'] = D.source_id.astype('int64'); num = lambda c: pd.to_numeric(D[c].str.strip(), errors='coerce')
        P = {'vsx': lambda: num('Period'), 'atlas': lambda: num('fp-period').fillna(num('fp-lngfitper')).fillna(num('ls-Pday')), 'ztf': lambda: num('Per'), 'asassn': lambda: num('Per'), 'gaiadr3': lambda: 1 / num('Freq')}[k]()
        out.append(pd.DataFrame(dict(source_id=D.source_id, list=k, sep=pd.to_numeric(D.sep, errors='coerce'), period=P, type=(D[LISTS[k][1][0]] if k != 'gaiadr3' else D.ModelType).astype(str).str.strip() if k != 'vsx' else D.Type.astype(str).str.strip())))
    return pd.concat(out, ignore_index=True)

if __name__ == '__main__':
    if sys.argv[1] == 'get': get(sys.argv[2]); sys.exit()
    import json
    from step2_run import odds
    name = sys.argv[1]; O = periods(name)
    if name == 'solve': D = pd.read_parquet('step2/table.parquet'); D = D[D.answer.isin(['witness', 'joint'])].reset_index(drop=True)        # the table: these and the second test's stars, with its odds
    else: D = pd.read_parquet(f'step2/run-{name}.parquet'); D = D[D.route.isin(['witness', 'joint'])].reset_index(drop=True); D['p_two'], D['p_right'] = odds(D, json.load(open('step2/odds-test.json')))   # the table's odds, as the rule fixed 12-21 15:20 says
    D = D[D.p_two > .9]; M = O[O.period > 0].merge(D[['source_id', 'period']].rename(columns={'period': 'found'}), on='source_id')
    r = M.period / M.found; M['same'] = np.abs(r - 1) < .002; M['two'] = M.same | (np.abs(r * 2 - 1) < .002) | (np.abs(r / 2 - 1) < .002)
    def say(D, M, head):
        print(len(D), 'stars with p_two over 0.9:', head)
        for k, v in M.groupby('list'): g = v.groupby('source_id')[['same', 'two']].any(); print(f'  {k:8s} has a period for {len(g):6d}; the found one for {g.same.sum():6d}, up to a factor of two for {g.two.sum():6d}')
        g = M.groupby('source_id')[['same', 'two']].any(); print(f'  any of them: a period for {len(g)}, the found one for {g.same.sum()}, up to two for {g.two.sum()}; nobody had it, up to two: {len(D) - g.two.sum()}')
    say(D, M, 'all')
    if 'found_in' in D:          # the second test's stars were drawn because another survey had them: apart, so they don't count for "nobody had it"
        for head, k in (('the stars to solve alone', D.found_in == 'solve'), ("the second test's (drawn because another survey had them)", D.found_in != 'solve')):
            say(D[k], M[M.source_id.isin(D.source_id[k])], head)
