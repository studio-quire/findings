"""How often Gaia says yes to a wrong orbit: the witness stage alone, on made-up binaries' Gaia readings. The orbit handed over has the
star's own depths and width but (a) a period with nothing to do with it (log-uniform 0.3 to 30 d, any phase), or (b) 3/2, 2/3, 3 or 1/3 of
the right one with its deep dip on the true one's; (c) the right orbit.   Claude Opus 5.6."""
import sys, time, numpy as np, pandas as pd, path3f as P
from sim import make, R, N
r=np.random.default_rng(41); rows=[]; k=0; t0=time.process_time()
while time.process_time()-t0<150:
    v,g,o=make(k,r); k+=1; start=float(g[:,0].min())
    m=N.mags if hasattr(N,'mags') else None
    a=N.join(g,None); 
    if len(a)<25: continue
    # the true orbit's epoch from Gaia's own readings: the fit at the true frequency
    p=N.pack(a); c,q,z,e=N.refine(p,1/o['P'],False)
    base=dict(start=p['start'],d1=o['d1'],d2=o['d2'],w1=0.,w2=0.,s1=o['s'],s2=o['s'])
    for kind,mult in (('right',1),('random',None),('random',None),('random',None),('3/2',1.5),('2/3',2/3),('3',3.),('1/3',1/3)):
        if mult is None: Pd=10**r.uniform(-.5,1.5); ph=r.random(); s=min(.0303*Pd**(-2/3),.1)
        else: Pd=o['P']*mult; ph=(q[1]/q[0])/Pd%1; s=o['s']/mult if kind!='right' else o['s']
        w=N.witness(dict(base,freq=1/Pd,c1=ph,c2=(ph+.5)%1,s1=s,s2=s),g); rows.append(dict(id=o['id'],P=o['P'],d1=o['d1'],gin=o['gin'],kind=kind,word=w['word'],ratio=w['ratio']))
D=pd.DataFrame(rows); D.to_csv(P.OUT+'/witness_false.csv',index=False); print(k,'signals'); print(D.groupby('kind').word.value_counts().unstack(fill_value=0)); print('right orbit, yes by G readings in eclipse'); X=D[D.kind=='right']; print(X.groupby(pd.cut(X.gin,[-1,0,2,5,10,99])).word.value_counts().unstack(fill_value=0))
