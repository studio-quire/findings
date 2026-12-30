"""The development sets under two changes, in sample: (b) a `joint` star with excess over 1.5 takes Gaia alone's answer and
its odds; (c) Gaia's yes makes `witness` whatever the period (long.parquet). Development rows only."""
import pandas as pd, numpy as np, json
A=pd.read_parquet('sky/review-step3dev-1228/all.parquet'); O=json.load(open('runs/sky/step2/odds-test.json')); ex=lambda x:1/(1+np.exp(-x))
G=pd.concat([pd.read_parquet(f'runs/sky/step3/gaia-{s}.parquet') for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']]); G=G[G.route=='joint']
X=np.column_stack([np.ones(len(G)),np.log(np.clip(G.margin,1,2000)),G.period>8,G.chi>3,G.period<.5]).astype(float); G['g_p']=np.minimum(ex(X@np.array(O['joint'])),.97)
A=A.merge(G[['source_id','g_p']],on='source_id',how='left'); A['g2']=A.gw.isin(['right','half','double'])
L=pd.read_parquet('sky/review-step3dev-1228/long.parquet').merge(A[['source_id','known','set']],on=['source_id','set'],suffixes=('','_'))
def word(p,k,ogle):
    if ogle:
        f,f0=1/p,1/k; ok=lambda m: abs(f-f0*m)<.25/1900+f0**2*1e-7/2*m; return ok(1) or ok(2) or ok(.5)
    r=k/p; return abs(r-1)<.005 or abs(r/2-1)<.005 or abs(r*2-1)<.005
L['wit2']=[word(p,k,s in('dev_disk','dev_bulge')) for p,k,s in zip(L.wit,L.known,L.set)]
def show(D,label):
    D=D[D.route.isin(['witness','joint'])]; out=[]
    def ln(v,nm):
        n=len(v); s,f=v.p.mean(),v.y.mean(); e=np.sqrt((v.p*(1-v.p)).sum())/n; bad=abs(f-s)>.05 and abs(f-s)>2*e
        out.append(f'{nm} n {n:3d} said {s:.3f} found {f:.3f} ({int(v.y.sum())}){" REJECTS" if bad else ""}')
    ln(D,'all'); ln(D[D.route=='witness'],'witness'); j=D[D.route=='joint'].copy(); ln(j,'joint'); j['t']=pd.qcut(j.p.rank(method='first'),3,labels=False)
    for t,v in j.groupby('t'): ln(v,f'third {t+1}')
    print(label+': '+'; '.join(out))
for s in ['dev_disk','dev_tess','dev_bulge']:
    D=A[A.set==s].copy(); D['p']=D.p_two; D['y']=D.two.astype(float); show(D,f'{s} as run     ')
    B=D.copy(); m=(B.route=='joint')&(B.a_excess>1.5)&B.ztf_period.notna()&B.g_p.notna(); B.loc[m,'p']=B.loc[m,'g_p']; B.loc[m,'y']=B.loc[m,'g2'].astype(float); show(B,f'{s} blend rule ({int(m.sum())})')
    C=D.copy(); l=L[L.set==s].set_index('source_id'); k=C.source_id.isin(l.index); C.loc[k,'route']='witness'; C.loc[k,'p']=.98; C.loc[k,'y']=l.wit2.reindex(C.loc[k,'source_id']).to_numpy().astype(float); show(C,f'{s} no 20-d limit ({int(k.sum())})')
    E=B.copy(); E.loc[k,'route']='witness'; E.loc[k,'p']=.98; E.loc[k,'y']=C.loc[k,'y']; show(E,f'{s} both          ')
