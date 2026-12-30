"""Amounts only, on the pilots' 56 curves: how the visits' scatter compares with their stated errors (bright side only, so eclipses
don't count), and what share of visits, and of statistical weight, the 0.4 cut in flux removes. Claude Opus 5.6."""
import path3f as P, numpy as np, pandas as pd, glob, os, time
t0=time.process_time(); rows=[]
for s in ('pilot','pilot-target'):
    D=pd.read_csv(f'step3f/{s}-summary.csv')
    ids=[int(x) for x in open(f'step3f/{s}.ids')]; G,_=P.S3.gaia_for(ids)
    for r in D.itertuples():
        f=f'asassn/v3/{r.source_id}.csv'
        o=dict(set=s,id=r.source_id,G=r.G,crowd=r.crowd,excess=r.excess,gaia=0 if r.source_id not in G else int((G[r.source_id][:,3]==0).sum()))
        if os.path.exists(f):
            v=P.visits(pd.read_csv(f,comment='#')); W=Wk=n=nk=gl=0; q=[]
            for _,g in v.groupby(['camera','band']):
                m=np.median(g.f); 
                if m<=0 or len(g)<20: gl+=1; continue
                u=(g.f-m)/g.e; up=u[u>0]; q.append((np.median(up)/.6745,np.percentile(up,95)/1.96,len(g))); e=P.K*g.e/m; ok=e<.4
                n+=len(g); nk+=ok.sum(); W+=(1/e**2).sum(); Wk+=(1/e**2)[ok].sum()*(ok.sum()>=20)
            q=np.array(q); o.update(sn=r.sn_g,core=np.average(q[:,0],weights=q[:,2]),tail=np.average(q[:,1],weights=q[:,2]),kept=nk/n,weight_kept=Wk/W,neg=gl)
        rows.append(o)
D=pd.DataFrame(rows); D.to_csv(P.OUT+'/noise.csv',index=False); pd.set_option('display.width',200); print(D.round(2).to_string()); print(D.groupby('set')[['core','tail','kept','weight_kept','gaia']].median()); print('cpu',time.process_time()-t0)
