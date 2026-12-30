"""Fable's own recomputation of step 3a's tests from run-SET.parquet and SET.parquet. From the repo root.
Excuses (`theirs`) are taken from the scorer's parquet (recomputing them means its fits); everything else is mine."""
import json, sys
import numpy as np, pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
S='runs/sky/step3/'
def word(period, known, step):
    f, f0 = 1/period, 1/known
    ok = lambda k: abs(f - f0*k) < .25/1900 + f0**2*step/2*k
    return 'right' if ok(1) else 'half' if ok(2) else 'double' if ok(.5) else 'other'
def rel(found, known, tol=.005):
    r = known/found
    return 'right' if abs(r-1)<tol else 'half' if abs(r/2-1)<tol else 'double' if abs(r*2-1)<tol else 'other'
def lat(ra, dec):
    r,d,a,b=(np.radians(np.asarray(x,float)) for x in (ra,dec,192.85948,27.12825))
    return np.degrees(np.arcsin(np.sin(d)*np.sin(b)+np.cos(d)*np.cos(b)*np.cos(r-a)))
ex=lambda x: 1/(1+np.exp(-np.clip(x,-30,30)))
def lg(p): p=np.clip(p,1e-6,1-1e-6); return np.log(p/(1-p))
O=json.load(open('runs/sky/step2/odds-test.json')); O3=json.load(open(S+'odds.json'))
T=pd.read_parquet('runs/sky/table-public.parquet',columns=['source_id','ra','dec'])
def load(s):
    K=pd.read_parquet(S+s+'.parquet'); D=pd.read_parquet(S+'run-'+s+'.parquet')
    if s=='agree3': K['kind']=K.truth; K['known']=np.where(K.truth=='ogle',K.ogle_period,K.tess_period)
    else:
        k={'test3':'ogle','bulge3':'ogle','tess3':'tess','css3':'css'}[s]; K['kind']=k; K['known']=K[k+'_period']
    assert K.source_id.is_unique and D.source_id.is_unique and set(K.source_id)==set(D.source_id), s
    K=K[['source_id','g_mag','known','kind']].merge(T,on='source_id',how='left')
    D=D.merge(K,on='source_id'); D['b']=lat(D.ra,D.dec); D['set']=s
    D['answered']=D.route.isin(['witness','joint'])
    w=D.route=='witness'; j=D.route=='joint'
    heavy=(D.a_excess>1.5)&(D.word!='yes')
    D['a3']=w|(j&D.ztf_period.notna()&~heavy)
    D['apart']=np.where(D.a3|~D.answered,'',np.where(D.ztf_period.isna(),'no ASAS-SN answer','heavy blend'))
    m=np.log(np.clip(D.margin.astype(float),1,2000))
    X=np.column_stack([np.ones(len(D)),m,D.period>8,D.chi>3,D.period<.5]).astype(float)
    cap=np.where(np.abs(D.b)<O3['plane_deg'],O3['disk']['cap'],O3['tess']['cap']); sh=np.where(np.abs(D.b)<O3['plane_deg'],O3['disk']['shift'],O3['tess']['shift'])
    D['p_two']=np.where(w,O3['witness'],np.where(j,np.minimum(ex(X@np.array(O['joint'])+sh),cap),np.nan))
    seen=np.minimum(D.depth1/D.depth1_error,D.depth2/D.depth2_error).to_numpy(float)>4
    X1=np.column_stack([np.ones(len(D)),lg(np.clip(D.share.to_numpy(float),.3,.999)),j.to_numpy(),seen]).astype(float)
    D['p_right']=D.p_two*np.minimum(ex(X1@np.array(O['share'])),.96)
    f=lambda p,k,kd: 'none' if not np.isfinite(p) else rel(p,k) if kd=='tess' else word(p,k,1e-7 if kd=='ogle' else 1e-6)
    D['w']=[f(p,k,kd) for p,k,kd in zip(D.period,D.known,D.kind)]
    D['aw']=[f(p,k,kd) for p,k,kd in zip(D.ztf_period,D.known,D.kind)]
    D['two']=D.w.isin(['right','half','double']); D['right']=D.w=='right'
    return D
def line(v,q,y,both):
    n=len(v)
    if not n: return 'n 0',False
    s,f=v[q].mean(),v[y].mean(); e=np.sqrt((v[q]*(1-v[q])).sum())/n; d=f-s if both else min(f-s,0)
    bad=abs(d)>.05 and abs(d)>2*e
    return f'n {n:4d} said {s:.3f} found {f:.3f} ({int(v[y].sum())}/{n}) se {e:.3f} z {((f-s)/e if e else 0):+.2f}',bad
def crit2(C,both,exact,title):
    print('\n crit 2',title); j=C[C.route=='joint']; b=pd.Series('witness',C.index)
    if len(j)>=3: b[j.index]='joint third '+(pd.qcut(j.p_two.rank(method='first'),3,labels=False)+1).astype(str)
    else: b[j.index]='joint'
    worst=False
    for q,y in (('p_two','two'),('p_right','right')):
        for k,v in [('all',C),('joint all (not a line)',j)]+list(C.groupby(b)):
            t,bad=line(v,q,y,both); judged=(q=='p_two' or exact) and not k.startswith('joint all'); worst|=bad and judged
            print(f'   {q:8s} {k:22s} {t}',('FAILS' if judged else 'low/off, not judged') if bad else '')
    print('   ->','FAILS' if worst else 'HOLDS')
def crit1(C,D,title):
    w=C[C.route=='witness']; r=D[D.route=='witness']
    print(f'\n crit 1 {title}: kept {int(w.two.sum())}/{len(w)} = {w.two.mean():.4f}; raw {int(r.two.sum())}/{len(r)} = {r.two.mean():.4f}')
if __name__=='__main__':
    A={s:load(s) for s in ['test3','tess3','agree3','css3','bulge3']}
    sc={'test3':'test3-tess3','tess3':'test3-tess3','agree3':'agree3','css3':'css3','bulge3':'bulge3'}
    for s,D in A.items():
        Z=pd.concat([pd.read_parquet(S+f'scored-{sc[s]}.parquet'),pd.read_parquet(S+f'scored-{sc[s]}-apart.parquet')]); Z=Z[Z.set==s]
        M=D.merge(Z[['source_id','a3','p_two','p_right','word_','theirs','why','crowd','own','ztf','said']],on='source_id',how='left',suffixes=('','_s'))
        a=M[M.answered]
        print(f'\n##### {s}: {len(D)} stars, routes {D.route.value_counts().to_dict()}; scorer rows {len(Z)}')
        print('  differences from the scorer: a3',int((a.a3!=a.a3_s.astype(bool)).sum()),' word',int((a.w!=a.word_).sum()),
              ' p_two',float(np.abs(a.p_two-a.p_two_s).max()),' p_right',float(np.abs(a.p_right-a.p_right_s).max()))
        M['theirs']=M.theirs.fillna(False).astype(bool); A[s]=M
        print('  apart:',M[M.answered&~M.a3].groupby('apart').agg(n=('two','size'),two=('two','sum'),right=('right','sum'),said=('p_two','mean')).round(3).to_dict('index'))
        print('  |b|<10:',int((np.abs(M.b)<10).sum()),'of',len(M),' min margin to 10:',float(np.abs(np.abs(M.b)-10).min()))
    P=pd.concat([A['test3'],A['tess3']],ignore_index=True); D=P[P.a3]; C=D[~D.theirs]
    print('\n======== THE TEST')
    crit1(C,D,'pooled'); crit1(C[C.set=='test3'],D[D.set=='test3'],'test3'); crit1(C[C.set=='tess3'],D[D.set=='tess3'],'tess3')
    crit2(C[C.set=='test3'],True,True,'test3 (both ways, P(right) judged)')
    crit2(C[C.set=='tess3'],False,False,'tess3 (shortfall only)')
    crit2(C,False,False,'pooled, for a view (not a verdict)')
    B=D[(D.set=='tess3')&(D.g_mag<12.5)]; crit1(B[~B.theirs],B,'bright line'); crit2(B[~B.theirs],False,False,'bright line')
    for s in ('agree3','css3','bulge3'):
        D=A[s][A[s].a3]; 
        if s=='css3': D=D[D.g_mag<16]
        C=D[~D.theirs]; crit1(C,D,s); crit2(C,s=='bulge3',s=='bulge3',s)
        if s=='agree3': crit2(C[C.kind=='ogle'],False,True,'agree3 ogle')
    pd.concat(A.values()).to_parquet('sky/review-step3tests-1228/fable/all.parquet',index=False)
