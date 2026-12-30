"""What the depth conversion does to candidates whose fitted linear depth is near or past the whole light (1.0857): lnprior of the
same orbit before and after, second dip absent.   Claude Opus 5.6."""
import path3f as P, numpy as np
from path3f import N
R=P.prior(); print('columns: linear d1, its error, d2 -> converted d1, error; lnprior unconverted, converted; difference in chi2 units (2 x)')
for per in (.7,3.):
  for d1,e1,d2,e2,gap in [(.26,.03,.15,.03,.5),(.54,.05,.2,.05,.5),(.54,.05,.2,.05,.3),(.65,.05,.6,.05,.5),(.9,.15,.1,.05,.5),(1.05,.2,.1,.05,.3),(1.3,.25,.1,.05,.3),(1.3,.25,1.2,.25,.3),(1.3,.25,1.2,.25,.5),(2.,.4,.2,.1,.3)]:
    s=.0303*per**(-2/3); C=np.array([[1000,1/per,.1,s,(.1+gap)%1,s,d1,d2,0,0,0,e1,e2]],float); A=N.lnprior(C,R)[0]; D=P.convert(dict(cand=C.copy()))['cand']; B=N.lnprior(D,R)[0]
    print(per,gap,(d1,e1,d2),'->',D[0,6].round(2),D[0,11].round(2),D[0,7].round(2),'|',A.round(2),B.round(2),'|',round(2*(B-A),1))
