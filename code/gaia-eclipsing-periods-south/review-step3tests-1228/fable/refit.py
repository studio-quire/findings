import numpy as np, pandas as pd
from scipy.optimize import brentq
A=pd.read_parquet('sky/review-step3tests-1228/fable/all.parquet'); a=A[A.answered&A.a3&(A.set!='bulge3')&~((A.set=='css3')&(A.g_mag>=16))]
j=a[a.route=='joint']; lg=lambda p: np.log(p/(1-p)); ex=lambda x: 1/(1+np.exp(-x))
def pb(p,k):
    d=np.array([1.])
    for q in p: d=np.convolve(d,[1-q,q])
    return d[:k+1].sum()
def rep(name,v):
    if not len(v): return
    cap=v.p_two>=.9699; s=v[~cap]
    d=brentq(lambda x: ex(lg(s.p_two)+x).sum()-s.two.sum(),-8,8) if 0<s.two.sum()<len(s) else np.nan
    print(f'{name:44s} n {len(v):2d} | cap {int(v[cap].two.sum())}/{int(cap.sum())} right {int(v[cap].right.sum())} (said {v[cap].p_right.mean():.2f}) | below cap two {int(s.two.sum())}/{len(s)} said {s.p_two.mean():.3f} tail {pb(s.p_two,int(s.two.sum())):.4f} shift {d:+.2f} | right {int(s.right.sum())}/{len(s)} said {s.p_right.mean():.3f} tail {pb(s.p_right,int(s.right.sum())):.4f}')
rep('test3',j[j.set=='test3']); rep('tess3',j[j.set=='tess3']); rep('test3+tess3',j[j.set.isin(['test3','tess3'])]); rep('four sets',j)
k=j[j.nz>=200]; rep('test3+tess3, 200 visits or more',k[k.set.isin(['test3','tess3'])]); rep('four sets, 200 visits or more',k)
rep('four sets, |b|<10',j[np.abs(j.b)<10]); rep('four sets, |b|>=10',j[np.abs(j.b)>=10]); rep('four sets, |b|>=10, 200+ visits',k[np.abs(k.b)>=10])
rep('bulge3',A[A.answered&A.a3&(A.set=='bulge3')&(A.route=='joint')])
# bright line false failure with its own stars
rng=np.random.default_rng(7); v=a[(a.set=='tess3')&(a.g_mag<12.5)&~a.theirs].reset_index(drop=True); p=v.p_two.to_numpy(); jx=np.where(v.route=='joint')[0]
th=pd.qcut(pd.Series(p[jx]).rank(method='first'),3,labels=False).to_numpy(); G=[np.arange(len(v)),np.where(v.route=='witness')[0]]+[jx[th==i] for i in range(3)]; n=0; N=20000
for _ in range(N):
    y=rng.random(len(v))<p
    n+=any((p[g].mean()-y[g].mean()>.05) and (p[g].mean()-y[g].mean()>2*np.sqrt((p[g]*(1-p[g])).sum())/len(g)) for g in G)
print('bright line: criterion 2 fails with the stated odds true:',n/N,' (joint',len(jx),')')
w=a[(a.route=='witness')].drop_duplicates('source_id'); print('distinct witness stars, four sets:',len(w))
