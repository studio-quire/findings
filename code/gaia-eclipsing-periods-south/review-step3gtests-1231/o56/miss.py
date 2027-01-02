"""What the wrong mid-odds answers are: ratio to the truth, and aliases. Opus 5.6."""
import sys; sys.path.insert(0,'sky'); sys.path.insert(0,'sky/review-step3gtests-1231/o56')
from look import *
W=J[~J.agreeing].copy(); M=W[W.f.between(.3,.9)]
V=V.assign(known=V.truth); V['at']=V.at_ratio; VO=V[(V.sky=='ogle')&V.f_held.between(.3,.9)]
def rel(d):
    r=(1/d.period)/(1/d.known)   # answer freq over truth freq
    best=[];
    for x,p in zip(r,d.known):
        nm='none'
        for a,b in [(1,1),(2,1),(1,2),(3,1),(1,3),(3,2),(2,3),(4,1),(1,4),(4,3),(3,4),(5,1),(5,2),(2,5),(5,3),(3,5),(5,4),(4,5),(6,1),(1,5),(1,6)]:
            if abs(x-a/b)/p*1900<.5: nm=f'{a}/{b}';break
        best.append(nm)
    return pd.Series(best,d.index)
M=M.assign(rel=rel(M)); VO=VO.assign(rel=rel(VO)); VO['set']='dev'
A=pd.concat([M,VO],ignore_index=True); print(pd.crosstab(A.rel,A['set'],normalize='columns').round(3)); print(A['set'].value_counts())
N=A[A.rel=='none']
# alias: |k1 f_found - k2 f_true| for harmonics
for s,g in N.groupby('set'):
    df=(1/g.period-1/g.known).abs(); print(s,len(g),'P/Pt',(g.period/g.known).quantile([.1,.25,.5,.75,.9]).round(2).tolist(),'margin med',round(g.margin.median(),1))
print(M[(M.set=='pool_clouds')&~M.two][['g_mag','ng','period','known','dr4','rel','margin','chi','share','depth1','depth2','gap','f','lead','own_n']].head(40).round(3).to_string())
