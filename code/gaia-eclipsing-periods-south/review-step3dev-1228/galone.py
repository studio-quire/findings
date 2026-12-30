"""Gaia alone on the development stars: step 2's carried `joint` odds applied to its answers (what a star with no ASAS-SN
answer gets in 3a) against what was found. Development rows and catalogue columns only."""
import pandas as pd, numpy as np, json
pd.set_option('display.width',250)
A=pd.read_parquet('sky/review-step3dev-1228/all.parquet'); O=json.load(open('runs/sky/step2/odds-test.json')); ex=lambda x:1/(1+np.exp(-x))
G=pd.concat([pd.read_parquet(f'runs/sky/step3/gaia-{s}.parquet') for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']]); G=G[G.route=='joint']
X=np.column_stack([np.ones(len(G)),np.log(np.clip(G.margin,1,2000)),G.period>8,G.chi>3,G.period<.5]).astype(float); G['g_p']=np.minimum(ex(X@np.array(O['joint'])),.97)
A=A.merge(G[['source_id','g_p']],on='source_id'); A['g2']=A.gw.isin(['right','half','double']).astype(float)
def ln(v):
    n=len(v); s,f=v.g_p.mean(),v.g2.mean(); e=np.sqrt((v.g_p*(1-v.g_p)).sum())/n; return f'n {n:3d} said {s:.3f} found {f:.3f} ({(f-s)/e:+.1f} se)'
for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']:
    D=A[A.set==s].copy(); print(s,'all:',ln(D)); D['t']=pd.qcut(D.g_p.rank(method='first'),3,labels=False)
    for t,v in D.groupby('t'): print('   third',t+1,f'{v.g_p.min():.2f}-{v.g_p.max():.2f}',ln(v))
    print('   at the cap:',ln(D[D.g_p>=.97-1e-9]),'| ng median',D.ng.median())
    for k,v in D.groupby(pd.cut(D.g_mag,[0,9,10,12.5,14,15,16.1]),observed=True): print('   G',k,ln(v))
B=A[A.set=='dev_bright']; print('bright by DR4 against TESS:'); 
for k,v in B.groupby('tess_rel'): print('  ',k,ln(v))
for n in ['tess3','solve3a','agree3','css3']:
    K=pd.read_parquet(f'runs/sky/step3/{n}.parquet'); print(n,'G<8',int((K.g_mag<8).sum()),'8-9',int(((K.g_mag>=8)&(K.g_mag<9)).sum()),'9-10',int(((K.g_mag>=9)&(K.g_mag<10)).sum()),'of',len(K))
print('\nlevel refitted for Gaia alone (intercept shift by likelihood; cap 0.97 kept, and cap at the found rate):')
x=np.log(A.g_p/(1-A.g_p))  # capped stars: recompute raw
Gx=dict(zip(G.source_id,X@np.array(O['joint']))); A['x']=A.source_id.map(Gx)
def fit(x,y,cap):
    grid=np.arange(-4,2,.01); ll=[np.sum(y*np.log(np.clip(np.minimum(ex(x+s),cap),1e-6,1-1e-6))+(1-y)*np.log(np.clip(1-np.minimum(ex(x+s),cap),1e-6,1))) for s in grid]; return grid[int(np.argmax(ll))]
for s in ['dev_disk','dev_tess']:
    D=A[A.set==s].copy()
    for cap in (.97,.85):
        sh=fit(D.x.to_numpy(),D.g2.to_numpy(),cap); D['g_p']=np.minimum(ex(D.x+sh),cap); D['t']=pd.qcut(D.g_p.rank(method='first'),3,labels=False)
        print(s,'cap',cap,'shift',round(sh,2),'all',ln(D),'|',' | '.join(ln(v) for _,v in D.groupby('t')))
