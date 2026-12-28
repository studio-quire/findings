# day-pileup of found periods; neighbours sharing a period; the relative look re-done and its selection
import pandas as pd, numpy as np, glob, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
sys.path.insert(0,'../../sky')
T=pd.read_parquet('step2/table.parquet');A=T[T.answer.isin(['witness','joint'])].copy()
# excess of f or 2f near n cycles/sidereal-solar day: f2=2/P; distance to nearest integer c/d and to nearest sidereal
def near(P,k=1,tol=.004):   # |k f - n| small, n>=1
    f=k/P; n=np.round(f); return (n>=1)&(np.abs(f-n)<tol)
def frac(P,q,tol):  # P near q days (or q sidereal)
    return np.abs(P/q-1)<tol
A['z']=A.n_ztf>=60
for nm,g in (('witness',A[A.answer=='witness']),('joint ztf cap',A[(A.answer=='joint')&A.z&(A.p_two>.9699)]),('joint ztf <cap',A[(A.answer=='joint')&A.z&(A.p_two<.9699)]),('joint gaia only',A[(A.answer=='joint')&~A.z])):
    r=[]
    for q in (.5,2/3,1,4/3,1.5,2,2.5,3,4,5,6,7,8,9,10):
        for tol in (.005,):
            c=frac(g.period,q,tol).sum(); bg=(frac(g.period,q*1.02,tol).sum()+frac(g.period,q*.98,tol).sum()+frac(g.period,q*1.03,tol).sum()+frac(g.period,q*.97,tol).sum())/4
            r.append(f'{q:.2f}:{c}/{bg:.1f}')
    print(nm,len(g),' '.join(r))
# neighbours
def pairs(R,rad):
    from scipy.spatial import cKDTree
    ra,de=np.radians(R.ra),np.radians(R.dec); X=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]; p=cKDTree(X).query_pairs(np.radians(rad/3600)); p=np.array(sorted(p)); d=np.degrees(np.linalg.norm(X[p[:,0]]-X[p[:,1]],axis=1))*3600; return p,d
R=A.reset_index(drop=True); p,d=pairs(R,60)
P=R.period.to_numpy(); r=P[p[:,0]]/P[p[:,1]]; same=np.zeros(len(r),bool)
for v in(1,2,.5): same|=np.abs(r/v-1)<1e-3
print('pairs in table within 60":',len(p),'same period up to two:',same.sum())
for lo,hi in((0,2),(2,3),(3,5),(5,10),(10,30),(30,60)): k=(d>=lo)&(d<hi); print(lo,hi,k.sum(),(k&same).sum())
Q=[]
for i,j,x in zip(p[same][:,0],p[same][:,1],d[same]): Q.append(dict(sep=x,a=R.source_id[i],b=R.source_id[j],Ga=R.g_mag[i],Gb=R.g_mag[j],Pa=P[i],Pb=P[j],ga=R.gaia_period[i],gb=R.gaia_period[j],ra=R.answer[i],rb=R.answer[j],pa=R.p_two[i],pb=R.p_two[j],da=R.depth[i],db=R.depth[j]))
if Q: print(pd.DataFrame(Q).sort_values('sep').round(4).to_string())
