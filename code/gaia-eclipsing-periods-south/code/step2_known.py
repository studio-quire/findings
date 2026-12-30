"""Step 2's proof: the search (newp.py) on the 600 stars whose period OGLE knows and Gaia has wrong (step2_draw.py), with ZTF alone, Gaia alone and both.
Keeps every star's candidates (step2/known-SET.pkl), so that the choice among them can be looked at without searching again; then prints how often it's right.
Run from runs/sky, as a share job: `python step2_known.py ztf|gaia|both [workers]`; `python step2_known.py read SET`. Rowen (Claude Opus 5.5), 2026-12-21."""
import os, pickle, sys, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')      # six workers with a dozen threads each ran out of the job's memory
from multiprocessing import Pool
import numpy as np, pandas as pd
import newp as N

def one(job):
    i, z, g = job; a = N.join(g, z)
    if len(a) < 30: return i, None
    try: return i, N.solve(a)
    except Exception as e: return i, repr(e)

def rel(f, true, span=1900., drift=.25):
    for n, m in ((1, 1), (1, 2), (2, 1), (1, 4), (4, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (4, 3)):
        if abs(f - m / n / true) * span < drift: return f'{n}/{m}'
    return 'other'

def prior():
    """From the 1,940 stars with a known answer that are neither among the 600 nor in the test: wrongly timed by Gaia like the ones to solve, listed by OGLE."""
    from step2_draw import wanted
    T = wanted(pd.read_parquet('table-public.parquet')); T = T[(T.sky == 'ogle') & T.ogle_id.notna() & ~T.ogle_relation.isin(['1/1', '1/2', '2/1', 'alias']) & ~T.source_id.isin(pd.concat([pd.read_parquet(f'step2/{f}.parquet', columns=['source_id']) for f in ('known', 'test')]).source_id)]; L = pd.read_parquet('labels.parquet', columns=['source_id', 'd1', 'd2']).set_index('source_id').loc[T.source_id]; ok = (L.d1 > 0).to_numpy(); return N.make_prior(T.ogle_period.to_numpy()[ok], L.d1.to_numpy()[ok], L.d2.fillna(0).to_numpy()[ok])

def read(name):
    PRI = prior(); K = pd.read_parquet('step2/known.parquet').set_index('source_id'); R = pickle.load(open(f'step2/known-{name}.pkl', 'rb')); rows = []
    for i, S in R.items():
        if isinstance(S, dict): c = N.choose(S, PRI); rows.append(dict(source_id=i, **c, rel=rel(c['freq'], K.ogle_period[i])))
    D = pd.DataFrame(rows).join(K[['ogle_id', 'ogle_period', 'g_mag', 'gaia_class', 'period']], on='source_id'); D['right'] = D.rel == '1/1'; D['two'] = D.rel.isin(['1/1', '1/2', '2/1']); D.to_parquet(f'step2/known-{name}.parquet', index=False); print(name, len(R), 'stars,', len(D), 'searched; right', D.right.mean().round(3), ', up to a factor of two', D.two.mean().round(3), '; errors', sum(isinstance(v, str) for v in R.values())); print(D.rel.value_counts().to_dict())
    show = lambda t, b: print('\n' + t + '\n' + D.groupby(b, observed=True).agg(n=('right', 'size'), right=('right', 'mean'), two=('two', 'mean')).round(3).T.to_string()); show('by margin over the best rival', pd.cut(D.margin, [-1e9, 0, 5, 10, 20, 40, 80, 1e9])); show('by its share', pd.cut(D.share, [0, .3, .5, .7, .9, .97, 1.01], right=False)); show('by drop', pd.cut(D['drop'], [0, 40, 80, 160, 320, 1e9])); show('by readings', pd.cut(D.n, [0, 100, 200, 400, 800, 1e6])); show('by true period', pd.cut(D.ogle_period, [0, 1, 2, 5, 10, 60])); return D

if __name__ == '__main__':
    name = sys.argv[2] if sys.argv[1] == 'read' else sys.argv[1]
    if sys.argv[1] == 'read': read(name); sys.exit()
    from load import load
    K = pd.read_parquet('step2/known.parquet'); L = load('lc/step2') if name in ('gaia', 'both') else {}; out = f'step2/known-{name}.pkl'; R = pickle.load(open(out, 'rb')) if os.path.exists(out) else {}; J = []
    for i in K.source_id:
        z = np.load(f'ztf/{i}.npz')['a'] if name != 'gaia' and os.path.exists(f'ztf/{i}.npz') else None; g = L.get(i)
        if i not in R and (z is not None or name == 'gaia') and (g is not None or name == 'ztf'): J.append((i, z, g))
    t = time.time(); print(len(J), 'to search', flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, (i, S) in enumerate(p.imap_unordered(one, J)):
            R[i] = S
            if k % 50 == 49: pickle.dump(R, open(out + '.tmp', 'wb')); os.replace(out + '.tmp', out); print(k + 1, f'{(time.time() - t) / (k + 1):.2f} s each', flush=True)
    pickle.dump(R, open(out + '.tmp', 'wb')); os.replace(out + '.tmp', out); read(name)
