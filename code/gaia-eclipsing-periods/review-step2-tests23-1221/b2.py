"""Second test: where the joint shortfall sits (coverage, Gaia's word, set, brightness), with both odds; the witness disagreements listed. Fable 5.2, 12-21."""
import json, numpy as np, pandas as pd
from step2_run import odds
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
O = json.load(open('step2/odds-test.json'))
D = pd.read_parquet('step2/scored-outside-tess-css.parquet'); D['p2t'], D['prt'] = odds(D, O)
print(D[D.route == 'joint'][['nz', 'ztf_n', 'word']].describe(include='all'))
for excl in (True, False):
    C = D[~D.theirs] if excl else D; j = C[C.route == 'joint'].copy(); j['cov'] = np.where(j.nz.fillna(0) < 60, 'no ZTF search', 'ZTF, Gaia ' + j.word.fillna('?').astype(str))
    print('\nexcused left out' if excl else '\nall stars'); print(j.groupby('cov').agg(n=('two', 'size'), frozen=('p_two', 'mean'), tst=('p2t', 'mean'), two=('two', 'mean'), fr_right=('p_right', 'mean'), t_right=('prt', 'mean'), right=('right', 'mean')).round(3))
    z = j[j.nz.fillna(0) >= 60].copy(); print('with a ZTF search:', len(z), 'frozen', round(z.p_two.mean(), 3), 'test-stars', round(z.p2t.mean(), 3), 'found', round(z.two.mean(), 3), 'se', round(np.sqrt((z.p2t * (1 - z.p2t)).sum()) / len(z), 3))
    for q in ('p_two', 'p2t'):
        z['t'] = pd.qcut(z[q].rank(method='first'), 3, labels=False); print(q, z.groupby('t').agg(n=('two', 'size'), lo=(q, 'min'), hi=(q, 'max'), said=(q, 'mean'), two=('two', 'mean')).round(3).to_string())
    for q in ('p_two', 'p2t'):
        j['t'] = pd.qcut(j[q].rank(method='first'), 3, labels=False); print('all joint', q, j.groupby('t').agg(n=('two', 'size'), lo=(q, 'min'), hi=(q, 'max'), said=(q, 'mean'), two=('two', 'mean')).round(3).to_string())
    print('by stated odds (test stars) band:'); print(j.groupby(pd.cut(j.p2t, [0, .5, .8, .9, .95, .971])).agg(n=('two', 'size'), said=('p2t', 'mean'), two=('two', 'mean')).round(3))
    print('by G:'); print(j.groupby(pd.cut(j.g_mag, [12.5, 14, 15, 16, 19])).agg(n=('two', 'size'), said=('p2t', 'mean'), two=('two', 'mean')).round(3))
    print('by margin:'); print(j.groupby(pd.cut(j.margin, [0, 10, 30, 100, 1e9])).agg(n=('two', 'size'), frozen=('p_two', 'mean'), said=('p2t', 'mean'), two=('two', 'mean')).round(3))
w = D[(D.route == 'witness') & ~D.two].copy(); w['r'] = w.period / w.known
print(w[['source_id', 'set', 'g_mag', 'nz', 'period', 'known', 'r', 'ztf', 'said', 'theirs', 'liked', 'share']].round(3).to_string())
jj = D[(D.route == 'joint') & D.theirs]; print(jj[['source_id', 'set', 'period', 'known', 'ztf', 'said', 'word', 'nz']].to_string())
# all-joint overall, and whole-table arithmetic
j = D[(D.route == 'joint') & ~D.theirs]; print('joint overall: frozen', j.p_two.mean().round(3), 'test', j.p2t.mean().round(3), 'found', j.two.mean().round(3), 'n', len(j), 'se', round(np.sqrt((j.p2t * (1 - j.p2t)).sum()) / len(j), 3))
print('share witness', (D.route == 'witness').mean().round(3), 'G joint median', D[D.route == 'joint'].g_mag.median(), 'G>16 joint', int((D[D.route == 'joint'].g_mag > 16).sum()))
