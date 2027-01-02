import pandas as pd, numpy as np, os
os.chdir('runs/sky')
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
def same(a,b,tol=1e-3): return (np.abs(a/b-1)<tol)
def two(a,b,tol=5e-3):
    r=a/b; return (np.abs(r-1)<tol)|(np.abs(r-2)<tol)|(np.abs(r-.5)<tol)
T=pd.read_parquet('step3g/table.parquet').set_index('source_id')
ans=T.answer.fillna(False).astype(bool)
print('== table sets: run 0 against the table, and the reruns')
for name in ['bright','faint','stale']:
    S=pd.read_parquet(f'step3g/stability-{name}.parquet').set_index('source_id')
    S=S.join(T[['period','p_two','g_mag','route','margin']].rename(columns={'period':'tp','route':'troute','margin':'tmargin'}))
    a=S[ans.loc[S.index].values].copy()
    a['r0']=same(a.period_0,a.tp)
    a['ns']=sum(same(a[f'period_{k}'],a.tp).astype(int) for k in (1,2,3))
    a['nt']=sum(two(a[f'period_{k}'],a.tp).astype(int) for k in (1,2,3))
    print(name, len(S), 'answers', len(a), 'run0==table', int(a.r0.sum()), '; all three', int((a.ns==3).sum()), round((a.ns==3).mean(),3), 'none', int((a.ns==0).sum()), 'up to two all', int((a.nt==3).sum()))
    hi=a[a.p_two>.9]; print('   offered', len(hi), 'ns', hi.ns.value_counts().sort_index().to_dict(), 'nt', hi.nt.value_counts().sort_index().to_dict())
    for lo,hi_ in [(0,.05),(.05,.15),(.15,.3),(.3,.5),(.5,.7),(.7,.9),(.9,1.01)]:
        u=a[(a.p_two>=lo)&(a.p_two<hi_)]
        if len(u): print(f'   said {lo}-{hi_}: {len(u)} all three {(u.ns==3).mean():.3f} none {(u.ns==0).mean():.3f}')
print('== fresh')
F=pd.read_parquet('step3g/stability-fresh.parquet').set_index('source_id'); C=pd.read_parquet('step3g/scored-fresh.parquet').set_index('source_id')
print('scored', len(C), C.word_.value_counts().to_dict() if 'word_' in C else '')
C=C.join(F[[f'period_{k}' for k in range(4)]+[f'route_{k}' for k in range(4)]])
print('columns two/right/theirs', C.two.value_counts(dropna=False).to_dict(), C.theirs.value_counts(dropna=False).to_dict())
C=C[~C.theirs.fillna(False).astype(bool)] if C.theirs.dtype==bool else C
print('after excusing', len(C))
C['ns']=sum(same(C[f'period_{k}'],C.period).astype(int) for k in (1,2,3)); C['nt']=sum(two(C[f'period_{k}'],C.period).astype(int) for k in (1,2,3))
print('run0==scored', int(same(C.period_0,C.period).sum()))
C['grp']=np.where(C.ns==3,'3',np.where(C.ns==0,'0','1-2'))
C['band']=pd.cut(C.p_two,[0,.05,.15,.3,.5,.7,.9,1.01],right=False)
t=C.groupby(['band','grp'],observed=True).agg(n=('two','size'),found=('two','mean'),said=('p_two','mean'),right=('right','mean')).round(3); print(t.unstack())
print(C.groupby('band',observed=True).agg(n=('two','size'),found=('two','mean'),said=('p_two','mean')).round(3))
m=(C.p_two>=.15)&(C.p_two<.5)
for gname,u in [('kept',C[m&(C.ns==3)]),('moved',C[m&(C.ns<3)])]: print(gname, len(u), round(u.two.mean(),3), round(u.p_two.mean(),3))
h=C[C.p_two>=.9]
print('hi', len(h), 'two', int(h.two.sum()), '; ns3', int((h.ns==3).sum()), int(h[h.ns==3].two.sum()), 'exact', round(h[h.ns==3].right.mean(),3), round(h[h.ns==3].p_right.mean(),3), '; ns0', int((h.ns==0).sum()), int(h[h.ns==0].two.sum()), round(h[h.ns==0].p_two.mean(),3), '; nt3', int((h.nt==3).sum()))
print(h.groupby(['set','grp']).agg(n=('two','size'),ok=('two','sum')))
# logit fit
from scipy.optimize import minimize
lg=lambda p: np.log(p/(1-p)); p=C.p_two.clip(1e-4,1-1e-4); y=C.two.astype(float).values
def fit(X):
    nll=lambda b: np.sum(np.logaddexp(0,X@b)-y*(X@b)); r=minimize(nll,np.zeros(X.shape[1]),method='BFGS'); pr=1/(1+np.exp(-X@r.x)); H=(X*(pr*(1-pr))[:,None]).T@X; return r.x.round(3), np.sqrt(np.diag(np.linalg.inv(H))).round(3)
X=np.c_[np.ones(len(C)),lg(p),(C.ns==3).astype(float)]; print('logit: const, logit said, stable', *fit(X))
print(' with log margin too', *fit(np.c_[X,np.log(C.margin.clip(.1))]))
print(' ns==0 mark instead', *fit(np.c_[np.ones(len(C)),lg(p),(C.ns==0).astype(float)]))
# what reruns would be right: truth = known
for k in (1,2,3):
    hk=two(h[f'period_{k}'],h.known); print('run',k,'of the 552 offered stars, rerun period right up to two of OGLE:', int(hk.sum()))
# hi ns0 binomial
from scipy.stats import binom
print('P(<=11 of 14 | 0.949)=', binom.cdf(11,14,.949), ' P(<=80 of 84|.947)', binom.cdf(80,84,.947), 'P(<=69+11 ...)')
print('hi by ns', h.groupby('ns').agg(n=('two','size'),ok=('two','sum'),said=('p_two','mean'),margin=('margin','median')).round(3))
print('margin median by ns all', C.groupby('ns').margin.median().round(2).to_dict())
