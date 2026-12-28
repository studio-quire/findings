import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
pd.set_option('display.width', 250)
D = pd.read_parquet(f'{OUT}/witness-tries.parquet'); D['yes'] = (D.ratio > 1.1) & (D['corr'] > .15); D['two'] = D.rel.isin(['1/1', '1/2', '2/1'])
O = D[D.tag == 'own']; print('own: by old/new'); print(pd.crosstab([O.old, O.yes], O.two))
print('new stars, wrong:'); print(O[~O.old & ~O.two][['source_id', 'rel', 'ratio', 'corr', 'margin', 'inside', 'see']].round(3).to_string())
print('all wrong with ratio > .8:'); print(O[~O.two & (O.ratio > .8)][['source_id', 'old', 'rel', 'ratio', 'corr', 'margin', 'inside', 'see']].round(3).to_string())
print('right but not yes:', (O.two & ~O.yes).sum(), 'of', O.two.sum(), '; with margin>20:', (O.two & ~O.yes & (O.margin > 20)).sum(), 'of', (O.two & (O.margin > 20)).sum())
X = D[D.tag == 'cross']; print('cross: n', len(X), 'yes', X.yes.sum(), 'ratio>1.1', (X.ratio > 1.1).sum(), 'ratio>1.0', (X.ratio > 1).sum(), 'quantiles', X.ratio.quantile([.5, .9, .99, .999, 1]).round(3).tolist())
C = D[(D.tag == 'cand') & D.chosen_rel.isin(['1/1', '1/2', '2/1'])].copy(); C['own_yes'] = C.source_id.map(O.set_index('source_id').yes); C['kind'] = C.rel.where(~C.rel.str.startswith('alias'), 'alias')
print('rival candidates of stars whose chosen orbit is right up to two: yes rate by relation to the truth')
print(C.groupby('kind').agg(n=('yes', 'size'), yes=('yes', 'sum'), rate=('yes', 'mean'), med_ratio=('ratio', 'median'), q90=('ratio', lambda x: x.quantile(.9))).round(3).sort_values('n', ascending=False).to_string())
print('the same, only where the chosen orbit itself gets a yes:'); C2 = C[C.own_yes]
print(C2.groupby('kind').agg(n=('yes', 'size'), yes=('yes', 'sum'), rate=('yes', 'mean'), med_ratio=('ratio', 'median')).round(3).sort_values('n', ascending=False).to_string())
print('by bar, yes rate among 3/2+3/1+2/3+1/3 rivals where own is yes:'); T = C2[C2.kind.isin(['3/2', '3/1', '2/3', '1/3', '3/4', '4/3'])]
for b in (1.1, 1.3, 1.5, 2., 3.): print(b, round(((T.ratio > b) & (T['corr'] > .15)).mean(), 3), ' own right kept:', round(((O.ratio > b) & (O['corr'] > .15))[O.two].mean(), 3))
# ratio of rival's ratio to the chosen one's
T = T.assign(own_ratio=T.source_id.map(O.set_index('source_id').ratio), own_corr=T.source_id.map(O.set_index('source_id')['corr'])); print('rival corr / own corr quantiles (3-family, own yes):', (T['corr'] / T.own_corr).quantile([.1, .5, .9, .99]).round(2).tolist(), '; rival beats own in corr:', (T['corr'] > T.own_corr).mean().round(3))
