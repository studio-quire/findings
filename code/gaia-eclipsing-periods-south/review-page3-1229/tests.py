"""Fable: the page's test numbers from the scored rows (words `two`/`right`/`theirs` from the scorer, which I recomputed 12-28); the rest mine."""
import numpy as np, pandas as pd
from scipy.stats import beta, binom
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
S='runs/sky/step3/'
def load(n):
    a=pd.read_parquet(S+f'scored-{n}.parquet'); b=pd.read_parquet(S+f'scored-{n}-apart.parquet'); a['listed_apart']=False; b['listed_apart']=True
    return pd.concat([a,b],ignore_index=True)
Z=pd.concat([load(n) for n in ('test3-tess3','agree3','css3','bulge3')],ignore_index=True)
print(Z.groupby(['set','listed_apart']).size().unstack(fill_value=0))
Z['theirs']=Z.theirs.fillna(False).astype(bool)
A=Z[~Z.listed_apart]
out=A[(A.set!='bulge3')&((A.set!='css3')|(A.g_mag<16))]
print('css3 rows', (A.set=='css3').sum(), 'under 16', ((A.set=='css3')&(A.g_mag<16)).sum())
w=out[out.route=='witness']
print('witness by set: raw'); print(w.groupby('set').two.agg(['sum','size']), '\n excused:', w.groupby('set').theirs.sum().to_dict())
wb=A[(A.set=='bulge3')&(A.route=='witness')]; print('bulge witness', wb.two.sum(), len(wb), 'theirs', wb.theirs.sum())
p=w[w.set.isin(['test3','tess3'])]; k,n=int(p.two.sum()),len(p); print('pooled',k,n,k/n,'CP 95%',beta.ppf(.025,k,n-k+1),beta.ppf(.975,k+1,n-k))
print('four sets', int(w.two.sum()), len(w), '| duplicates of source_id among witness rows:', w.source_id.duplicated().sum(), '| misses excused?', w[~w.two].theirs.value_counts().to_dict())
print('crowd>50:', w[w.crowd>50].two.agg(['sum','size']).tolist(), '| |b|>=10:', w[w.b.abs()>=10].two.agg(['sum','size']).tolist(), '|b|<10', w[w.b.abs()<10].two.agg(['sum','size']).tolist(), '| G range', w.g_mag.min(), w.g_mag.max())
for lim in (20,40): x=w[w.period>lim]; print(f'witness period>{lim}:', len(x), 'right raw', int(x.two.sum()), '| by asassn period:', (w.ztf_period>lim).sum())
print('witness under a day (4 sets):', (w.period<1).sum(), '| in judged:', (p.period<1).sum(), '| under .5:', (w.period<.5).sum())
t3=w[w.set=='test3']; print('test3 witness exact: said', t3.p_right.mean(), 'found', t3.right.mean(), int(t3.right.sum()), len(t3))
ts=w[w.set=='tess3']; print('tess3 witness words', ts.word_.value_counts().to_dict())
tb=Z[(Z.set=='tess3')&(Z.g_mag<12.5)]; ta=pd.read_parquet(S+'tess3.parquet'); print('tess3 bright: drawn', (ta.g_mag<12.5).sum(), 'scored rows', len(tb), 'answers (not apart)', (~tb.listed_apart).sum(), 'witness', tb[(tb.route=="witness")&~tb.listed_apart].two.agg(['sum','size']).tolist(), 'joint', ((tb.route=="joint")&~tb.listed_apart).sum())
# joint
j=out[out.route=='joint'].copy(); print('\njoint outside bulge:', len(j), j.groupby('set').size().to_dict(), 'dups', j.source_id.duplicated().sum())
print('  all 60: two', int(j.two.sum()), 'right', int(j.right.sum()), 'said two', j.p_two.mean(), 'said right', j.p_right.mean())
j['few']=j.nz<200; print('  under 200 visits:', j.few.sum(), j[j.few][['set','g_mag','nz','p_two','two','right']].to_string())
k=j[~j.few]; cap=k.p_two>=.97-1e-9
print('  56?', len(k), '| at cap', cap.sum(), 'two', int(k[cap].two.sum()), 'right', int(k[cap].right.sum()), 'said right', k[cap].p_right.mean(), '| below', (~cap).sum(), 'two', int(k[~cap].two.sum()), 'right', int(k[~cap].right.sum()), 'said two', k[~cap].p_two.mean(), 'said right', k[~cap].p_right.mean())
r=(k.period/k.ztf_period).to_numpy(float); ag=(np.abs(r-1)<.005)|(np.abs(r-.5)<.0025)|(np.abs(r-2)<.01)
print('  agrees:', int(k[ag].two.sum()), ag.sum(), '| differs:', int(k[~ag].two.sum()), (~ag).sum(), '| below cap & differs:', int(k[~cap&~ag].two.sum()), (~cap&~ag).sum(), '| below cap & agrees', int(k[~cap&ag].two.sum()), (~cap&ag).sum(), '| at cap & differs', int(k[cap&~ag].two.sum()), (cap&~ag).sum())
# poisson-binomial tail for 45 judged
def pb_tail(ps,kobs):
    d=np.array([1.]); 
    for q in ps: d=np.convolve(d,[1-q,q])
    return d[:kobs+1].sum()
jj=A[A.set.isin(['test3','tess3'])&(A.route=='joint')]; print('\n45 judged:', len(jj), 'said two', jj.p_two.sum(), 'found', int(jj.two.sum()), 'P<=', pb_tail(jj.p_two,int(jj.two.sum())), '| said right', jj.p_right.sum(), 'found', int(jj.right.sum()), 'P<=', pb_tail(jj.p_right,int(jj.right.sum())))
for s in ('test3','tess3','agree3','css3','bulge3'):
    x=A[(A.set==s)&(A.route=='joint')&((s!='css3')|(A.g_mag<16))].copy()
    if len(x)>=3:
        x['third']=pd.qcut(x.p_two.rank(method='first'),3,labels=False)
        print(s,len(x),x.groupby('third').agg(n=('two','size'),said=('p_two','mean'),two=('two','mean'),saidr=('p_right','mean'),right=('right','mean')).round(2).to_dict('list'))
    else: print(s,len(x),x[['p_two','two','right']].to_dict('list'))
# under 200 visits joint (3a answers) in dev and tests
D=pd.concat([pd.read_parquet(S+'scored-dev_disk-dev_tess-dev_bulge-dev_bright.parquet')],ignore_index=True)
for nm,X in (('dev',D),('tests incl bulge',A),('tests outside bulge',out)):
    x=X[(X.route=='joint')&(X.nz<200)]; print(nm,'joint under 200:',len(x),'two',int(x.two.sum()), x.groupby('set').size().to_dict())
# lowest third of tess3
x=A[(A.set=='tess3')&(A.route=='joint')].sort_values('p_two'); print(x[['g_mag','nz','p_two','two','right']].head(7).to_string())
# test stars in the table: same answers as scored?
T=pd.read_parquet(S+'public.parquet'); m=Z[Z.set.isin(['tess3','agree3','css3'])].merge(T[['source_id','answer','period','p_two','test_set']],on='source_id',suffixes=('','_t'))
print('\ntest stars also in table:', len(m), m.source_id.nunique(), '| period same to 1e-3 rel:', (np.abs(m.period_t/m.period-1)<1e-3).sum(), 'nan in table', m.period_t.isna().sum(), '| route same', (m.route==m.answer).sum())
print('stars in 2 test sets:', Z[Z.set!='bulge3'].source_id.duplicated().sum(), Z[Z.source_id.duplicated(keep=False)&(Z.set!='bulge3')][['source_id','set','route','two']].sort_values('source_id').to_string())
c=pd.read_parquet(S+'css3.parquet'); print('css3 drawn', len(c), 'under 16', (c.g_mag<16).sum(), 'in table', c.source_id.isin(T.source_id).sum())
