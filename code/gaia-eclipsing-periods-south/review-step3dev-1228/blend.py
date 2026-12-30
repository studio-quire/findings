import pandas as pd, numpy as np, json
pd.set_option('display.width',280); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
A=pd.read_parquet('sky/review-step3dev-1228/all.parquet'); A['g2']=A.gw.isin(['right','half','double']); A['a2']=A.aw.isin(['right','half','double'])
O=json.load(open('runs/sky/step2/odds-test.json')); ex=lambda x:1/(1+np.exp(-x))
G=pd.concat([pd.read_parquet(f'runs/sky/step3/gaia-{s}.parquet') for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']])
G=G[G.route=='joint']; X=np.column_stack([np.ones(len(G)),np.log(np.clip(G.margin,1,2000)),G.period>8,G.chi>3,G.period<.5]).astype(float)
G['g_p_two']=np.minimum(ex(X@np.array(O['joint'])),.97); A=A.merge(G[['source_id','g_p_two']],on='source_id',how='left')
J=A[(A.route=='joint')]
print('joint stars by excess: current answer vs Gaia alone (said = carried odds; g_said = the same function on the Gaia-alone answer)')
print(J.groupby(['set',pd.cut(J.a_excess,[-9,.3,.75,1.0,1.5,2,9])],observed=True).agg(n=('two','size'),said=('p_two','mean'),two=('two','mean'),g_said=('g_p_two','mean'),g_two=('g2','mean'),ans_not_g=('two',lambda s:int((s&~J.loc[s.index,'g2']).sum())),g_not_ans=('two',lambda s:int((~s&J.loc[s.index,'g2']).sum()))).round(3).to_string())
c=['set','source_id','g_mag','a_med_g','a_excess','nz','kind','ztf_period','period','g_period','known','aw','w','gw','p_two','g_p_two','ztf_margin','margin']
print(J[(J.a_excess>1.5)].sort_values(['set','a_excess'])[c].round(3).to_string(index=False))
print('\nGaia alone over all, said (step 2 odds on its own answer) vs found, by set')
print(A[A.g_p_two.notna()].groupby('set').agg(n=('g2','size'),said=('g_p_two','mean'),two=('g2','mean')).round(3).to_string())
B=A[(A.set=='dev_bulge')&(A.route=='joint')]
for nm,v in (('bulge joint, excess<=0.75',B[B.a_excess<=.75]),('bulge joint, excess>0.75',B[B.a_excess>.75])):
    n=len(v); s=v.p_two.mean(); f=v.two.mean(); e=np.sqrt((v.p_two*(1-v.p_two)).sum())/n; print(nm,n,'said',round(s,3),'found',round(f,3),'se',round(e,3))
for st in ['dev_disk','dev_tess']:
  B=A[(A.set==st)&(A.route=='joint')]
  for nm,v in ((st+' joint, excess<=0.75',B[~(B.a_excess>.75)]),(st+' joint, excess>0.75',B[B.a_excess>.75])):
    n=len(v); s=v.p_two.mean(); f=v.two.mean(); e=np.sqrt((v.p_two*(1-v.p_two)).sum())/n; print(nm,n,'said',round(s,3),'found',round(f,3),'se',round(e,3))
# tess doubles: are both dips seen and unequal?
T=A[(A.set=='dev_tess')&(A.route=='witness')].copy(); T['seen']=np.minimum(T.depth1/T.depth1_error,T.depth2/T.depth2_error)>4; T['uneq']=abs(T.depth1-T.depth2)/np.hypot(T.depth1_error,T.depth2_error)
T['gapoff']=abs(T.gap-.5)
print('\ntess witness: by relation to TESS: both dips seen (>4 sigma), depths unequal by >5 sigma, second dip off half-cycle by >0.02')
print(T.groupby('w').agg(n=('seen','size'),seen=('seen','mean'),uneq5=('uneq',lambda u:(u>5).mean()),gapoff=('gapoff',lambda g:(g>.02).mean()),share=('share','median'),p_right=('p_right','mean')).round(3).to_string())
D=A[(A.set=='dev_disk')&(A.route=='witness')].copy(); D['seen']=np.minimum(D.depth1/D.depth1_error,D.depth2/D.depth2_error)>4; D['uneq']=abs(D.depth1-D.depth2)/np.hypot(D.depth1_error,D.depth2_error); D['gapoff']=abs(D.gap-.5)
print(D.groupby('w').agg(n=('seen','size'),seen=('seen','mean'),uneq5=('uneq',lambda u:(u>5).mean()),gapoff=('gapoff',lambda g:(g>.02).mean()),share=('share','median'),p_right=('p_right','mean')).round(3).to_string())
try:
    S=pd.read_parquet('runs/sky/step2/run-tess.parquet'); K=pd.read_parquet('runs/sky/step3/dev_tess.parquet')[['source_id','tess_period']]
    S=S.merge(K,on='source_id'); S=S[S.period.notna()]; r=S.tess_period/S.period
    S['w2']=np.select([abs(r-1)<.005,abs(r/2-1)<.005,abs(r*2-1)<.005],['right','half','double'],'other')
    M=A[A.set=='dev_tess'][['source_id','w','route']].merge(S[['source_id','w2','route']].rename(columns={'route':'route2'}),on='source_id')
    print('\nthe same tess stars: step 3 (rows) against step 2 with ZTF (columns)'); print(pd.crosstab(M.w,M.w2,margins=True).to_string())
except Exception as e: print(e)
