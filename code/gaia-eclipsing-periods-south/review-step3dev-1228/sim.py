"""How often the scorer's lines fail when the stated odds are exactly true, at the tests' sizes. Stars resampled from the
development rows (route and carried p_two, p_right); outcomes drawn from the stated odds. Development rows only."""
import pandas as pd, numpy as np
A=pd.read_parquet('sky/review-step3dev-1228/all.parquet'); A=A[A.route.isin(['witness','joint'])]
rng=np.random.default_rng(5)
def c2(route,p,y,both):
    def bad(m):
        n=m.sum()
        if n==0: return False
        s,f=p[m].mean(),y[m].mean(); e=np.sqrt((p[m]*(1-p[m])).sum())/n; d=f-s if both else min(f-s,0); return abs(d)>.05 and abs(d)>2*e
    j=np.where(route=='joint')[0]; out=[bad(np.ones(len(p),bool)), bad(route=='witness')]
    if len(j)>=3:
        r=np.argsort(np.argsort(p[j],kind='stable'),kind='stable'); t=(r*3//len(j))
        for k in range(3):
            m=np.zeros(len(p),bool); m[j[t==k]]=True; out.append(bad(m))
    else:
        m=np.zeros(len(p),bool); m[j]=True; out.append(bad(m))
    return out
def run(src,n,both,exact,label,N=4000):
    D=A[A.set==src]; f2=f1=fr=0; nj=[]; nw=[]
    for _ in range(N):
        S=D.sample(n,replace=True,random_state=int(rng.integers(1<<31))); route=S.route.to_numpy(); p=S.p_two.to_numpy(); pr=S.p_right.to_numpy()
        y=(rng.random(n)<p).astype(float); yr=y*(rng.random(n)<pr/p)
        b=any(c2(route,p,y,both)); br=any(c2(route,pr,yr,both)) if exact else False
        f2+=b; fr+=(b or br); w=route=='witness'; nw.append(w.sum()); nj.append(n-w.sum()); f1+=(y[w].mean()<.97) if w.any() else 0
    print(f'{label:46s} n {n:3d} (witness ~{np.mean(nw):.0f}, joint ~{np.mean(nj):.0f}): criterion 2 fails {f2/N:.1%} on P(two)'+(f', {fr/N:.1%} with P(right) judged too' if exact else '')+f'; witness under 0.97 when it is truly 0.98: {f1/N:.1%}')
run('dev_disk',433,True,True,'test3 (rows like dev_disk)')
run('dev_tess',142,False,False,'tess3 (rows like dev_tess)')
run('dev_tess',80,False,False,'tess3 bright line (rows like dev_tess)')
run('dev_bright',80,False,False,'tess3 bright line (rows like dev_bright)')
run('dev_tess',26,False,False,'css3 under G 16 (rows like dev_tess)')
run('dev_disk',116,False,True,"agree3's OGLE stars (rows like dev_disk)")
run('dev_tess',146,False,False,'agree3 (rows like dev_tess)')
# criterion 1 pooled
for n,l in ((470,'test3+tess3 pooled witness ~470'),(64,'bright line witness ~64')):
    from math import comb
    for p in (.98,.99,.96):
        k=int(np.floor(.03*n)); print(l,'true',p,'P(rate<0.97)=',round(1-sum(comb(n,i)*(1-p)**i*p**(n-i) for i in range(k+1)),3))
