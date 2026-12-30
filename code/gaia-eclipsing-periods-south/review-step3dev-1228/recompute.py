"""Fable's own recomputation of step 3a's development run from the parquets. Run from the repo root."""
import sys, os, json
import pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
S='runs/sky/step3/'
def word(period, known, step=1e-7):
    f, f0 = 1/period, 1/known
    ok = lambda k: abs(f - f0*k) < .25/1900 + f0**2*step/2*k
    return 'right' if ok(1) else 'half' if ok(2) else 'double' if ok(.5) else 'other'
def rel(found, known, tol=.005):
    r = known/found
    return 'right' if abs(r-1)<tol else 'half' if abs(r/2-1)<tol else 'double' if abs(r*2-1)<tol else 'other'
def lat(ra, dec):
    r,d,a,b=(np.radians(np.asarray(x,float)) for x in (ra,dec,192.85948,27.12825))
    return np.degrees(np.arcsin(np.sin(d)*np.sin(b)+np.cos(d)*np.cos(b)*np.cos(r-a)))
def load(s):
    K=pd.read_parquet(S+s+'.parquet'); D=pd.read_parquet(S+'run-'+s+'.parquet'); G=pd.read_parquet(S+'gaia-'+s+'.parquet')
    ogle = s in ('dev_disk','dev_bulge')
    K=K.rename(columns={'period':'gaia_period','p_right':'t_right'})
    K['known']=K.ogle_period if ogle else K.tess_period
    cols=['source_id','g_mag','gaia_period','known','ra','dec','p_other']+(['ogle_id'] if ogle else ['list','tess_rel'])
    D=D.merge(K[cols],on='source_id')
    f=(lambda p,k: word(p,k)) if ogle else rel
    D['w']=[f(p,k) if np.isfinite(p) else 'none' for p,k in zip(D.period,D.known)]
    D['aw']=[f(p,k) if np.isfinite(p) else 'none' for p,k in zip(D.ztf_period,D.known)]
    G=G.merge(K[['source_id','known']],on='source_id'); G['gw']=[f(p,k) if np.isfinite(p) else 'none' for p,k in zip(G.period,G.known)]
    D=D.merge(G[['source_id','gw','period','margin']].rename(columns={'period':'g_period','margin':'g_margin'}),on='source_id')
    D['two']=D.w.isin(['right','half','double']); D['right']=D.w=='right'; D['b']=lat(D.ra,D.dec); D['set']=s
    D['kind']=np.where(D.route!='joint',D.route,np.where(D.ztf_period.isna(),'j:no asas answer',np.where(D.word.isna(),'j:gaia none',np.where((D.word=='yes'),'j:yes but long','j:gaia '+D.word.astype(str)))))
    return D
def line(v,q='p_two',y='two'):
    n=len(v)
    if not n: return ''
    s,f=v[q].mean(),v[y].mean(); e=np.sqrt((v[q]*(1-v[q])).sum())/n
    bad=abs(f-s)>.05 and abs(f-s)>2*e
    return f'n {n:4d} said {s:.3f} found {f:.3f} ({int(v[y].sum())}/{n}) se {e:.3f} diff {f-s:+.3f}{"  <-- REJECTS" if bad else ""}'
if __name__=='__main__':
    A={s:load(s) for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']}
    pd.concat(A.values()).to_parquet('sky/review-step3dev-1228/all.parquet',index=False)
    for s,D in A.items():
        print('\n=====',s,len(D),'G',D.g_mag.quantile([0,.5,1]).round(2).tolist())
        print(pd.crosstab(D.kind,D.w,margins=True).to_string())
        a=D[D.route.isin(['witness','joint'])]
        print('answered',len(a),'up to two',a.two.mean().round(4),'exact',a.right.mean().round(4))
        print('ASAS-SN alone (ztf_period) vs truth:',D.aw.value_counts().to_dict())
        print('Gaia alone vs truth:',D.gw.value_counts().to_dict(),' up to two',D.gw.isin(['right','half','double']).mean().round(3))
        print('witness:',line(a[a.route=='witness']),'| p_right',line(a[a.route=='witness'],'p_right','right'))
        j=a[a.route=='joint'].copy()
        print('joint  :',line(j),'| p_right',line(j,'p_right','right'))
        if len(j)>=3:
            j['third']=pd.qcut(j.p_two.rank(method='first'),3,labels=False)+1
            for t,v in j.groupby('third'): print(f'  third {t} p_two {v.p_two.min():.3f}-{v.p_two.max():.3f}:',line(v),'| p_right',line(v,'p_right','right'))
        print('  at cap (p_two>=.97):',line(j[j.p_two>=.97-1e-9])); print('  below cap        :',line(j[j.p_two<.97-1e-9]))
        for lo,hi in ((0,.5),(.5,.8),(.8,.97-1e-9),(.97-1e-9,1)): print(f'  p_two {lo:.2f}-{hi:.2f}:',line(j[(j.p_two>=lo)&(j.p_two<hi)]))
        print('  joint margin clip>=2000:',int((j.margin>=2000).sum()),'of',len(j))
        print('  all answered:',line(a),'| p_right',line(a,'p_right','right'))
