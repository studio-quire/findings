"""Step 2's whole path, the same for every set of stars (design-step2.md). For each: ZTF's readings searched alone; Gaia asked whether it bears the orbit out; if it does (and the period is
under 20 days) the orbit is settled between period, half and double with both telescopes: route 'witness'. If not, both telescopes' readings are searched together: route 'joint', with nobody
left to ask. Then the odds, by a function fitted on the development stars alone (`fit`, step2/odds.json).
  python step2_run.py SET [workers]    known, test, outside, tess, css, agree, sure or solve: step2/run-SET.parquet, resumable; stars whose curves aren't there yet are left for the next time and counted
  python step2_run.py fit              the odds from step2/run-known.parquet
Run from runs/sky, as a share job. Rowen (Claude Opus 5.5), 2026-12-21."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import json, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd
import newp as N
from step2_known import prior, rel
LONG, BAR, CAP2, CAP1 = 20., 1.1, .98, .96; BRIGHT = 12.5          # brighter stars saturate in ZTF: left out everywhere

def star(job):
    i, z, g, R = job; o = dict(source_id=i, nz=0 if z is None else len(z), ng=0 if g is None else int((g[:, 3] == 0).sum()), route='none')
    try:
        c = w = None
        if z is not None and len(z) >= 60:
            a = N.join(None, z)
            if len(a) >= 40: S = N.solve(a); c = N.choose(S, R); o.update(ztf_period=1 / c['freq'], ztf_margin=c['margin'], ztf_chi=c['chi'], ztf_n=c['n'])
        if c is not None and g is not None: w = N.witness(c, g, bar=BAR); o.update(word=w['word'], ratio=w['ratio'], see=w['see'], corr=w['corr'], inside=w['inside'], liked=N.liked(S, c, g))
        if w is not None and w['word'] == 'yes' and 1 / c['freq'] < LONG: s, _ = N.settle(c, g, z, R); o['route'] = 'witness'
        else:
            a = N.join(g, z)
            if g is None or len(a) < 40: return o
            s = N.choose(N.solve(a), R); o['route'] = 'joint'
        o.update(period=1 / s['freq'], share=s['share'], half=s['half'], double=s['double'], margin=s['margin'], chi=s['chi'], n=s['n'], drop=s['drop'], depth1=s['d1'], depth2=s['d2'], depth1_error=s['e1'], depth2_error=s['e2'], sigma1=s['s1'], sigma2=s['s2'], gap=(s['c2'] - s['c1']) % 1, t0=s['start'] + s['c1'] / s['freq'])
    except Exception as e: o.update(route='error', error=repr(e)[:200])
    return o

def features(D): m = np.log(np.clip(D.margin.to_numpy(float), 1, 2000)); return np.column_stack([np.ones(len(D)), m, D.period > 8, D.chi > 3, D.period < .5])
def logit(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))
def expit(x): return 1 / (1 + np.exp(-np.clip(x, -30, 30)))
def fitted(X, y, hold):
    """Logistic regression held near nothing by a mild prior on all but the level."""
    b = np.zeros(X.shape[1]); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)])
    for _ in range(60): p = expit(X @ b); A = X.T @ (X * (p * (1 - p))[:, None]) + H; b = b + np.linalg.solve(A, X.T @ (y - p) - H @ b)
    return b

def features1(D):
    """For the period itself against its half and double: its share, whether Gaia was asked and said yes, and whether both dips are seen by themselves (with one dip only, twice the period is always open)."""
    seen = np.minimum(D.depth1 / D.depth1_error, D.depth2 / D.depth2_error).to_numpy(float) > 4; return np.column_stack([np.ones(len(D)), logit(np.clip(D.share.to_numpy(float), .3, .999)), (D.route == 'joint').to_numpy(), seen])

def odds(D, O=None):
    """p_two: the period is the orbital one, its half or its double; p_right: the orbital one itself. Nothing for stars without an answer."""
    O = O or json.load(open('step2/odds.json')); w = (D.route == 'witness').to_numpy(); j = (D.route == 'joint').to_numpy(); two = np.full(len(D), np.nan); two[w] = CAP2
    if j.any(): two[j] = np.minimum(expit(features(D[j]) @ np.array(O['joint'])), .97)
    return two, two * np.minimum(expit(features1(D) @ np.array(O['share'])), CAP1)

def curves(name):
    from load import part
    import glob
    A = pd.read_parquet(f'step2/{name}.parquet'); A = A[A.g_mag >= BRIGHT]; A = A[~A.source_id.isin(pd.concat([pd.read_parquet(f'step2/{t}.parquet').source_id for t in ('outside', 'tess', 'css')]))] if name == 'solve' else A; f = 'lc/step2' if name == 'known' else f'lc/step2-{name}'; F = sorted(glob.glob(f + '/part-*.csv')); return A, F, part

if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        D = pd.read_parquet('step2/run-known.parquet').merge(pd.read_parquet('step2/known.parquet')[['source_id', 'ogle_period', 'ogle_id', 'g_mag']], on='source_id'); D = D[D.route.isin(['witness', 'joint']) & (D.g_mag >= BRIGHT)]; r = np.array([rel(1 / p, o) for p, o in zip(D.period, D.ogle_period)]); two, one = np.isin(r, ['1/1', '1/2', '2/1']), r == '1/1'; j = (D.route == 'joint').to_numpy()
        O = dict(joint=fitted(features(D[j]), two[j].astype(float), 2.).tolist(), share=fitted(features1(D[two]), one[two].astype(float), 2.).tolist(), n_joint=int(j.sum()), n_two=int(two.sum())); json.dump(O, open('step2/odds.json', 'w'), indent=1); print(O)
        a, b = odds(D, O); D = D.assign(rel=r, two=two, one=one, p_two=a, p_right=b); D.to_parquet('step2/fit-known.parquet', index=False); print(D.groupby('route').agg(n=('two', 'size'), said_two=('p_two', 'mean'), two=('two', 'mean'), said=('p_right', 'mean'), right=('one', 'mean')).round(3).to_string())
        J = D[j]; print(J.groupby(pd.qcut(J.p_two.rank(method='first'), 5, labels=False)).agg(n=('two', 'size'), said_two=('p_two', 'mean'), two=('two', 'mean'), said=('p_right', 'mean'), right=('one', 'mean')).round(3).to_string()); T = D[D.two]; print(T.groupby(pd.cut(T.share, [0, .6, .8, .95, .999, 1.01], right=False), observed=True).one.agg(['size', 'mean']).round(3).T.to_string()); sys.exit()
    name = sys.argv[1]; out = f'step2/run-{name}.parquet'; A, F, part = curves(name); old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64))); R = prior(); t = time.time(); have = set(old.source_id); G = {}
    from load import load, BANDS
    if F: G = load(os.path.dirname(F[0]))
    asked = {int(x) for x in open(os.path.dirname(F[0]) + '/done.txt').read().split()} if F else set(); left = 0
    J = []
    for i in A.source_id:
        f = f'ztf/{i}.npz'
        if i in have: continue
        if not (i in G or i in asked) or not os.path.exists(f): left += 1; continue          # both must have been asked for; a star ZTF never saw has an empty file, one the archive has no readings of gets a row without an answer
        J.append((i, np.load(f)['a'], G.get(i), R))
    print(time.strftime('%m-%d %H:%M'), name, len(A), 'stars,', len(have), 'done,', len(J), 'to do now,', left, 'not fetched yet', flush=True); new = []
    def keep(): D = pd.concat([old, pd.DataFrame(new)], ignore_index=True); D.to_parquet(out + '.tmp', index=False); os.replace(out + '.tmp', out); return D
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, r in enumerate(p.imap_unordered(star, J)):
            new.append(r)
            if k % 200 == 199: keep(); print(k + 1, f'{(time.time() - t) / (k + 1):.2f} s each', flush=True)
    D = keep() if new else old; print(time.strftime('%m-%d %H:%M'), 'done:', D.route.value_counts().to_dict() if len(D) else 0, flush=True)
