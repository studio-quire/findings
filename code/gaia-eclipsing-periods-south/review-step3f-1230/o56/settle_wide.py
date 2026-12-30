"""Would settle() mend an orbit at a simple ratio of the right one if it also tried 2/3, 3/2, 1/3 and 3 (step 2's tries 1, 1/2, 2)?
Same made-up binaries; ASAS-SN in flux, Gaia in magnitudes. Handed the right orbit, 3/2, 2/3, 3 and 1/3 of its period; an answer counts
as right up to two.   Claude Opus 5.6."""
import sys, time, numpy as np, pandas as pd, path3f as P
from sim import make, R, N
r=np.random.default_rng(51); rows=[]; t0=time.process_time(); k=0; OLD=N.FAMILY.copy(); WIDE=np.array([1,1/2,2,2/3,3/2,1/3,3.])
good=lambda f,o: min(abs(f*o['P']/m-1) for m in (1,.5,2))<2e-3
while time.process_time()-t0<240:
    v,g,o=make(k,r); k+=1; z=P.reader(v,'flux')
    if z is None or len(z)<60: continue
    for kind,m in (('right',1.),('3/2',1.5),('2/3',2/3),('3',3.),('1/3',1/3)):
        if not 1/100<1/(o['P']*m)<6: continue
        q=dict(kind=kind,**o)
        for n,F in (('old',OLD),('wide',WIDE)):
            N.FAMILY=F; s,_=N.settle(dict(freq=1/(o['P']*m)),g,z,R); N.FAMILY=OLD; q[n]=good(s['freq'],o); q[n+'_exact']=abs(s['freq']*o['P']-1)<2e-3
        rows.append(q)
D=pd.DataFrame(rows); D.to_csv(P.OUT+'/settle_wide.csv',index=False); print(k,'signals'); print(D.groupby('kind')[['old','wide','old_exact','wide_exact']].agg('sum').join(D.groupby('kind').size().rename('n')))
