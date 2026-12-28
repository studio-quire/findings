import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
pd.set_option('display.width', 300); pd.set_option('display.max_columns', 60)
K = known(); R = cands(); P = K2.prior(); S = pd.read_parquet('step2/settle.parquet')
print('settle: rel', S.rel.value_counts().to_dict()); x = S[S.rel != '1/1'].sort_values('dchi', ascending=False); print(x[['ogle_id', 'ogle_period', 'P', 'rel', 'first', 'dchi', 'share', 'd1', 'e1', 'd2', 'e2', 'O1', 'O2', 'epochs', 'n']].round(3).to_string(index=False))
T = S[S.rel.isin(['1/1', '1/2', '2/1'])]; print('\nshare against right (settled, among right up to two):'); print(T.groupby(pd.cut(T.share, [0, .6, .8, .95, .99, .999, 1.01], right=False), observed=True).agg(n=('rel', 'size'), right=('rel', lambda r: (r == '1/1').mean()), mean_share=('share', 'mean')).round(3).to_string())
T = T.assign(q=np.minimum(T.d1, T.d2) / np.maximum(T.d1, T.d2)); print('by depth ratio of the settled orbit:'); print(T.groupby(pd.cut(T.q, [0, .1, .5, .85, 1.01], right=False), observed=True).agg(n=('rel', 'size'), right=('rel', lambda r: (r == '1/1').mean()), half=('rel', lambda r: (r == '1/2').sum()), double=('rel', lambda r: (r == '2/1').sum())).round(3).to_string()); print('  (1/2: found is twice OGLE; 2/1: found is half OGLE)' )
# ZTF alone: the same
D = pd.read_parquet('step2/known-ztf.parquet'); T = D[D.two]; print('\nZTF alone, share against right among right up to two:'); print(T.groupby(pd.cut(T.share, [0, .6, .8, .95, .99, .999, 1.01], right=False), observed=True).agg(n=('rel', 'size'), right=('right', 'mean'), mean_share=('share', 'mean')).round(3).to_string())
# the depth errors and the 4-sigma switch are on the raw scale, the misfits on the rescaled one: redo the choice with the errors widened by sqrt(scale)
import newp
def choose2(S_):
    C = S_['cand'].copy(); dof = max(S_['n'] - 10, 10); sc = max(C[:, 0].min() / dof, 1.); C[:, 11:13] *= np.sqrt(sc); return N.choose(dict(S_, cand=C), P)
rows = []
for i, S_ in R.items():
    if not isinstance(S_, dict): continue
    a, b = N.choose(S_, P), choose2(S_); o = K.ogle_period[i]; rows.append(dict(source_id=i, chi=a['chi'], r1=K2.rel(a['freq'], o), r2=K2.rel(b['freq'], o), m1=a['margin'], m2=b['margin'], s1=a['share'], s2=b['share']))
V = pd.DataFrame(rows); print('\nerrors widened by sqrt(scale): answers that change', (V.r1 != V.r2).sum()); print(pd.crosstab(V.r1, V.r2)); print('right', (V.r1 == '1/1').sum(), '->', (V.r2 == '1/1').sum(), '; up to two', V.r1.isin(['1/1', '1/2', '2/1']).sum(), '->', V.r2.isin(['1/1', '1/2', '2/1']).sum()); print(V[V.r1 != V.r2].round(2).to_string())
# does the margin mean the same for every kind of star?
D['lm'] = np.log10(np.clip(D.margin, 1, 1e4)); print('\nright up to two by margin and readings:'); print(pd.crosstab([pd.cut(D.margin, [-1e9, 5, 20, 80, 1e9]), pd.cut(D.n, [0, 300, 800, 1e5])], D.two).to_string()); print('by margin and G:'); print(pd.crosstab([pd.cut(D.margin, [-1e9, 5, 20, 80, 1e9]), pd.cut(D.g_mag, [0, 16, 18, 20])], D.two).to_string()); print('by margin and OGLE period:'); print(pd.crosstab([pd.cut(D.margin, [-1e9, 5, 20, 80, 1e9]), pd.cut(D.ogle_period, [0, 2, 8, 100])], D.two).to_string())
print('by margin and chi:'); print(pd.crosstab([pd.cut(D.margin, [-1e9, 5, 20, 80, 1e9]), pd.cut(D.chi, [0, 1.5, 3, 100])], D.two).to_string())
# comparative witness
W = pd.read_parquet(f'{OUT}/witness-tries.parquet'); O = W[W.tag == 'own'].set_index('source_id'); C = W[W.tag == 'cand'].copy(); C['kin'] = False
for i, g in C.groupby('source_id'):
    f0 = O.freq[i]; C.loc[g.index, 'kin'] = [any(abs(f - f0 * m) < 1.5 / 2300 for m in (1, .5, 2, .25, 4)) for f in g.freq]
top = C[~C.kin].groupby('source_id')['corr'].max(); O['rival_corr'] = top; O['two'] = O.rel.isin(['1/1', '1/2', '2/1']); O['yes'] = (O.ratio > 1.1) & (O['corr'] > .15); O['lead'] = O['corr'] - O.rival_corr
print('\nyes stars: Gaia likes a rival (not kin) more than the chosen orbit:'); print(pd.crosstab(O[O.yes].lead < 0, O[O.yes].two)); print(O[O.yes & ~O.two][['rel', 'ratio', 'corr', 'rival_corr', 'lead']].round(3).to_string()); print('lead quantiles, yes and right:', O[O.yes & O.two].lead.quantile([.01, .05, .25, .5]).round(3).tolist())
