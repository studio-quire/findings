"""Step 1's test 5: the sky OGLE never saw, by ZTF's own photometry (design-step1.md). Run from runs/sky:
  python ztf_test.py draw           ztf_sample.parquet: 400 disk stars OGLE has judged (training cells, D = 1), to learn the
                                    judge's own errors, and 2,400 random table stars outside OGLE's fields (seed 2)
  python ztf_test.py draw_new       adds a set 'new': stars new in DR4 in OGLE's training cells, mostly ones it doesn't list
  python ztf_test.py draw_more      sets 'shallow', 'deep' and 'dr3': more of the stars OGLE leaves out, by kind and odds
  python ztf_test.py draw_fresh     set 'fresh': a second random sample (seed 3), for the corrected table
  python ztf_test.py fetch [sets]   (a+b: the two mixed, so that a part is a fair sample of both; a@7: in another order, for a second connection) their ZTF curves, one request at a time (about 14 s each); resumable
  python ztf_test.py judge SET      the outcomes, SET being 'known' or 'random': ztf_SET.parquet
The rules in decide() were fixed on 24 Kepler binaries and on scrambled pairs, before any star of either set was read.
Rowen (Claude Opus 5.5), 2026-12-20."""
import os, sys, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd, pyarrow.dataset as ds
import footprint as fp, ztf, ztf_judge as J
BAR = 1.4                       # times the best of 200 meaningless frequencies: 552 scrambled pairs pass 1.02 1% of the time and 1.3 once; 18 real periods score 2.25 and up
GB, BB = [0, 16, 17.5, 18.5, 19.5], [0, 10, 30, 91]

def latitude(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825)); return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))

def decide(d):
    """One word for a star: right, half, right or half, alias, nothing (though it would show), can't say; and why."""
    if d.get('n', 0) < 60 or 'rho' not in d: return "can't say", 'few readings'
    if d['ratio'] < BAR or d['rho'] < 0.08: return ('nothing', 'a real curve would show') if d['see'] >= .5 else ("can't say", 'a real curve might not show')
    if d['alias'] > d['rho']: return 'alias', 'a daily alias fits better'
    there = [k for k in ('1', '2') if d.get('z' + k, 0) > 4 and .25 < d.get('a' + k, 0) < 3]; uneven = [k for k in there if abs(d['zd' + k]) > 4 and abs(d['odd' + k] - d['even' + k]) > .25 * (d['odd' + k] + d['even' + k]) / 2]
    if uneven: return 'half', 'alternate eclipses differ'
    if len(there) == 2: return 'right', 'both dips there, alternate ones alike'
    if d.get('zc', 0) > 4 and .25 < d['ac'] < 3: return 'right', 'two humps an orbit'
    return 'right or half', 'one dip there' if there else 'the curve as a whole only'

def draw():
    from truth26 import gaia
    G = gaia(); G = G[G.ra.notna()].reset_index(drop=True); B = pd.concat([pd.read_parquet(f'eb_more/B{k:03d}.parquet', columns=['source_id', 'dr3_frequency']) for k in range(60)]); G = G.merge(B, on='source_id'); G['D'] = G.dr3_frequency.notna(); north = G.dec > -28
    L = pd.read_parquet('labels.parquet'); L = L[L.covered & L.inrange & ~L.near & ~L.rot & (L.part == 'train') & (L.dec > -20) & (L.g_median < 19.5)].merge(G[['source_id', 'D']], on='source_id'); L = L[L.D & (L.S > 20)]
    groups = dict(unlisted=(L[~L.listed], 220), right=(L[L.listed & (L.rel == '1/1')], 80), half=(L[L.listed & (L.rel == '1/2')], 60), other=(L[L.listed & ~L.rel.isin(['1/1', '1/2'])], 40))
    print('known set, drawn of available:', {k: f'{min(n, len(d))} of {len(d)}' for k, (d, n) in groups.items()}, flush=True)      # a group short of its number is taken whole (same draw otherwise)
    K = pd.concat([d.sample(min(n, len(d)), random_state=2) for d, n in groups.values()]); K = K.assign(set='known', weight=1.0)
    N = G[north & (G.g_median < 19.5)].reset_index(drop=True); N['inside'], _ = fp.cover(N.ra.to_numpy(), N.dec.to_numpy(), np.load('ogle_fields/footprint.npz')); N = N[N.inside < -300]; N['b'] = latitude(N.ra, N.dec); N['bb'] = pd.cut(N.b.abs(), BB, labels=False); N['gb'] = pd.cut(N.g_median, GB, labels=False); R = []
    for k, d in N.groupby(['bb', 'gb', 'D']): q = d.sample(min(100, len(d)), random_state=2); R.append(q.assign(set='random', weight=len(d) / len(q)))
    R = pd.concat(R); c = ['source_id', 'ra', 'dec', 'g_median', 'sample_classification', 'set', 'weight', 'D']; A = pd.concat([K.reindex(columns=c + ['listed', 'rel', 'S']), R[c + ['b', 'bb', 'gb']]], ignore_index=True)
    A.to_parquet('ztf_sample.parquet', index=False); print(len(N), 'table stars in ZTF\'s sky outside OGLE\'s fields, G < 19.5;', A.set.value_counts().to_dict()); print(A[A.set == 'random'].groupby(['bb', 'gb', 'D']).weight.agg(['size', 'first']).round(0).unstack().to_string())

def draw_new(model='all'):
    """A third set, 'new' (12-21): stars new in DR4 inside OGLE's well-covered training cells, where OGLE's silence isn't a person's no. Up to
    50 it doesn't list and 20 it does, in each of six bins of the first model's p_binary: does ZTF see Gaia's curve in the ones OGLE left out?"""
    import train as tr
    A = pd.read_parquet('ztf_sample.parquet'); assert not (A.set == 'new').any(); L, X = tr.data(use=('train',)); Q = tr.predict(model, X).reset_index(drop=True); L['p'], L['p_right'] = Q.p_binary, Q.p_right
    d = L[tr.clear(L, 60) & (L.covered & L.inrange & ~L.near & ~L.rot & ~L.not_kind & ~L.D & (L.dec > -22) & (L.g_median < 19.5)).to_numpy()].copy(); d['pb'] = pd.cut(d.p, [0, .5, .8, .9, .95, .98, 1.001], right=False, labels=False); R = []
    for (b, l), g in d.groupby(['pb', 'listed']): q = g.sample(min(20 if l else 50, len(g)), random_state=6); R.append(q.assign(set='new', weight=len(g) / len(q)))
    R = pd.concat(R); print('new set, drawn (weight):', {k: (len(g), round(g.weight.iloc[0], 1)) for k, g in R.groupby(['pb', 'listed'])}); pd.concat([A, R[['source_id', 'ra', 'dec', 'g_median', 'sample_classification', 'set', 'weight', 'D', 'listed', 'rel', 'S', 'p', 'p_right', 'pb']]], ignore_index=True).to_parquet('ztf_sample.parquet', index=False)

def draw_more():
    """Three more sets (12-21 04:4x), after the first look: of the stars OGLE leaves out though it saw them well (S over 60, 150 readings, training
    cells, not in the classifier's training set), how many does ZTF see? By kind of curve (broad: close pairs; narrow: dips) and the blind odds z.
      shallow  stars new in DR4, shallow fields (dec > -22): up to 45 in each of 2 x 6 groups, none of the set 'new' again
      deep     stars new in DR4, deep fields ZTF still reaches (dec > -28.5): up to 25 a group, and 40 listed ones to see how well ZTF does there
      dr3      stars that were in DR3 (somebody at OGLE looked): all there are, up to 60 a group"""
    import train as tr
    A = pd.read_parquet('ztf_sample.parquet'); A = A[~A.set.isin(['shallow', 'deep', 'dr3'])]; L, X = tr.data(use=('train',), dr3=True); L['z'] = tr.sureness(X); L['broad'] = L.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B']); ok = tr.clear(L, 60, tr.READ) & (~L.not_kind & (L.g_median < 19.5)).to_numpy(); L['zb'] = pd.cut(L.z, [-9, 1, 2, 3, 4, 5, 20], labels=False); R = []
    for name, d, n in (('shallow', L[ok & (L.popn & ~L.deep & (L.dec > -22) & ~L.listed & ~L.source_id.isin(A.source_id)).to_numpy()], 45), ('deep', L[ok & (L.popn & L.deep & (L.dec > -28.5) & ~L.listed).to_numpy()], 25), ('dr3', L[ok & (L.popb & (L.dec > -28.5) & ~L.listed & ~L.source_id.isin(A.source_id)).to_numpy()], 60)):
        g = [q.sample(min(n, len(q)), random_state=11).assign(set=name, weight=len(q) / min(n, len(q))) for _, q in d.groupby(['broad', 'zb'])]; R += g; print(name, len(d), 'there, drawn', sum(map(len, g)), {k: len(q) for k, q in d.groupby(['broad', 'zb'])})
    d = L[ok & (L.popn & L.deep & (L.dec > -28.5) & L.listed & L.rel.isin(['1/1', '1/2'])).to_numpy()]; R.append(d.sample(40, random_state=11).assign(set='deep', weight=len(d) / 40)); R = pd.concat(R); pd.concat([A, R[['source_id', 'ra', 'dec', 'g_median', 'sample_classification', 'set', 'weight', 'D', 'listed', 'rel', 'S', 'z', 'broad', 'zb']]], ignore_index=True).to_parquet('ztf_sample.parquet', index=False)

def draw_fresh():
    """Set 'fresh' (12-21 06:5x): a second random sample outside OGLE's fields, drawn like 'random' (which failed the first model, cautious) with seed 3 and
    none of its stars, to judge the corrected table."""
    A = pd.read_parquet('ztf_sample.parquet'); A = A[A.set != 'fresh']; from truth26 import gaia
    G = gaia(); G = G[G.ra.notna()].reset_index(drop=True); B = pd.concat([pd.read_parquet(f'eb_more/B{k:03d}.parquet', columns=['source_id', 'dr3_frequency']) for k in range(60)]); G = G.merge(B, on='source_id'); G['D'] = G.dr3_frequency.notna(); N = G[(G.dec > -28) & (G.g_median < 19.5)].reset_index(drop=True); N['inside'], _ = fp.cover(N.ra.to_numpy(), N.dec.to_numpy(), np.load('ogle_fields/footprint.npz')); N = N[N.inside < -300]; N['b'] = latitude(N.ra, N.dec); N['bb'] = pd.cut(N.b.abs(), BB, labels=False); N['gb'] = pd.cut(N.g_median, GB, labels=False); R = []
    for k, d in N.groupby(['bb', 'gb', 'D']): q = d[~d.source_id.isin(A.source_id)].sample(100, random_state=3); R.append(q.assign(set='fresh', weight=len(d) / 100))
    R = pd.concat(R); print(len(R), 'fresh stars; in common with earlier sets', int(R.source_id.isin(A.source_id).sum())); pd.concat([A, R[['source_id', 'ra', 'dec', 'g_median', 'sample_classification', 'set', 'weight', 'D', 'b', 'bb', 'gb']]], ignore_index=True).to_parquet('ztf_sample.parquet', index=False)

def fetch(which=None, order=9):
    A = pd.read_parquet('ztf_sample.parquet'); A = A[A.set.isin(which.split('+'))] if which else A; t = time.time(); n = 0
    for k, r in enumerate(A.sample(frac=1, random_state=order).itertuples()):
        if os.path.exists(f'ztf/{r.source_id}.npz'): continue
        ztf.fetch(r.source_id, r.ra, r.dec); n += 1
        if n % 20 == 0: print(time.strftime('%H:%M'), n, 'fetched of', len(A), round((time.time() - t) / n, 1), 's each', flush=True)
    print('all fetched', flush=True)

def one(job):
    sid, m, path = job; d = J.judge(np.load(path)['a'], m); s = d.pop('star', None); d['see'] = s.see(BAR) if s is not None else 0.0; w, y = decide(d); return dict(source_id=sid, outcome=w, why=y, **d)

def judge(which, workers=6):
    from multiprocessing import Pool
    A = pd.read_parquet('ztf_sample.parquet'); A = A[A.set == which]; T = ds.dataset('eb/data', format='parquet').to_table(filter=ds.field('source_id').isin(A.source_id.tolist())).to_pandas().set_index('source_id'); jobs = [(i, T.loc[i], f'ztf/{i}.npz') for i in A.source_id if os.path.exists(f'ztf/{i}.npz')]; print(which, len(jobs), 'of', len(A), 'stars have a curve file', flush=True)
    with Pool(workers) as p: R = pd.DataFrame(list(p.imap_unordered(one, jobs, 4)))
    R = A.merge(R, on='source_id'); R.to_parquet(f'ztf_{which}.parquet', index=False); return R

if __name__ == '__main__':
    if sys.argv[1] == 'draw': draw()
    elif sys.argv[1] == 'draw_new': draw_new()
    elif sys.argv[1] == 'draw_more': draw_more()
    elif sys.argv[1] == 'draw_fresh': draw_fresh()
    elif sys.argv[1] == 'fetch':
        for w in sys.argv[2:] or [None]: w, _, o = (w or '').partition('@'); print(time.strftime('%m-%d %H:%M'), 'set', w or 'all', flush=True); fetch(w or None, int(o or 9))
    elif sys.argv[1] == 'judge': print(judge(sys.argv[2], *map(int, sys.argv[3:4])).outcome.value_counts().to_string())
