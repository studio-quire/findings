import sys
sys.argv=[sys.argv[0],sys.argv[1]]
import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.join(sys.argv[1],'runs/sky/review-ogle-1222/recount.py')).read())
c['d7']=(c.now-c.gaia_period).abs(); e=c[eq]
print('now within 0.6e-7 d of gaia (i.e. Gaia rounded to 7 decimals):',(e.d7<0.6e-7).sum(),'of',len(e)); print('within 1e-6 d',(e.d7<1e-6).sum(), '; not rounded gaia by coll',e[e.d7>=.6e-7].groupby('coll').size().to_dict(),e.groupby('coll').size().to_dict())
def f(x): return float(x) if x!='-' else np.nan
R=[]
for k in al.ogle_id[al.ch]:
    o,w=old[k],now[k]; R.append([k,f(o[1]),f(w[1]),f(o[2]),f(w[2]),f(o[4]),f(w[4]),f(o[5]),f(w[5]),f(o[6]),f(w[6])])
R=pd.DataFrame(R,columns='id I0 I1 V0 V1 T0 T1 a0 a1 b0 b1'.split())
R['dI']=R.I1-R.I0; print('V changed',(R.V0.fillna(0)!=R.V1.fillna(0)).sum()); print(R.dI.describe())
print(R.reindex(R.dI.abs().sort_values(ascending=False).index)[:8].to_string()); print('new depth>2:',R[(R.a1>2)|(R.b1>2)].to_string()); print('sec>prim',(R.b1>R.a1).sum(),'zero/neg',((R.a1<=0)|(R.b1<=0)).sum())
from math import comb
def fish(a,n1,b,n2):
    N=n1+n2;K=a+b; return sum(comb(n1,i)*comb(n2,K-i) for i in range(a,min(n1,K)+1))/comb(N,K)
print('fisher faint',fish(55,1062,3,285),'short',fish(55,1018,3,329))
