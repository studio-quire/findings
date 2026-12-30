import pandas as pd, numpy as np
pd.set_option('display.width',280); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
A=pd.read_parquet('sky/review-step3dev-1228/all.parquet'); A['q0s']=A.a_q0/A.a_rows; A['g2']=A.gw.isin(['right','half','double']); A['a2']=A.aw.isin(['right','half','double'])
c=['source_id','g_mag','a_rows','a_q0','q0s','nz','a_groups','a_med_g','a_excess','ng','kind','word','ztf_period','period','g_period','known','aw','w','gw','p_two','ztf_margin','margin','ztf_chi','chi']
B=A[A.set=='dev_bright']
print('--- bright, q0 share < 0.3 or G<10'); print(B[(B.q0s<.3)|(B.g_mag<10)].sort_values('g_mag')[c].round(3).to_string(index=False))
print('--- bright wrong'); print(B[~B.two][c].round(3).to_string(index=False))
print('\n--- q0 share and nz in the other sets')
for s in ['dev_disk','dev_tess','dev_bulge']:
    D=A[A.set==s]; print(s,'q0s quantiles',D.q0s.quantile([0,.05,.25,.5,.75,1]).round(2).tolist(),'nz',D.nz.quantile([0,.05,.25,.5,.75,1]).tolist(), 'groups',D.a_groups.value_counts().sort_index().to_dict())
    print(D.groupby(pd.cut(D.q0s,[0,.3,.5,.6,.7,1.01])).agg(n=('two','size'),two=('two','mean'),a2=('a2','mean'),wit=('route',lambda r:(r=='witness').mean())).round(3).to_string())
    print(D.groupby(pd.cut(D.nz,[0,60,300,800,1200,2000,1e5])).agg(n=('two','size'),two=('two','mean'),a2=('a2','mean'),wit=('route',lambda r:(r=='witness').mean())).round(3).to_string())
print('\n--- answer vs ASAS-SN alone vs Gaia alone, joint by kind (non-bright)')
for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']:
    D=A[(A.set==s)&(A.route=='joint')]
    print(s); print(D.groupby('kind').agg(n=('two','size'),ans2=('two','mean'),asas2=('a2','mean'),gaia2=('g2','mean'),said=('p_two','mean')).round(3).to_string())
    print('  joint: answer==asas period', int((abs(D.period/D.ztf_period-1)<1e-3).sum()), ' answer==gaia-alone period', int((abs(D.period/D.g_period-1)<1e-3).sum()), 'of', len(D))
    print('  asas two & answer not:', int((D.a2&~D.two).sum()), ' answer two & asas not:', int((~D.a2&D.two).sum()),' gaia two & answer not:', int((D.g2&~D.two).sum()),' answer two & gaia not:', int((~D.g2&D.two).sum()))
print('\n--- excess')
for s in ['dev_disk','dev_tess','dev_bulge']:
    D=A[(A.set==s)&A.route.isin(['witness','joint'])]
    print(s); print(D.groupby([pd.cut(D.a_excess,[-9,-.1,.3,.75,1.5,9]),'route'],observed=True).agg(n=('two','size'),said=('p_two','mean'),two=('two','mean'),asas2=('a2','mean'),gaia2=('g2','mean'),saidr=('p_right','mean'),right=('right','mean')).round(3).to_string())
print('\n--- long: Gaia yes, ASAS period >= 20'); L=A[A.kind=='j:yes but long']; print(L[['set']+c].round(3).to_string(index=False))
print('\n--- truth > 20 d'); L=A[A.known>20]; print(L.groupby(['set','kind']).agg(n=('two','size'),ans2=('two','mean'),asas2=('a2','mean'),said=('p_two','mean')).round(3).to_string())
print('\n--- found period > 20 d (non-bulge)'); L=A[(A.period>20)&(A.set!='dev_bulge')]; print(L[['set']+c].round(3).to_string(index=False))
print('\n--- tess witness doubles by list'); T=A[(A.set=='dev_tess')]; print(pd.crosstab([T.list,T.route],T.w).to_string())
print('\n--- faint: a_med_g'); 
for s in ['dev_disk','dev_tess']:
    D=A[(A.set==s)]; print(s); print(D.groupby([pd.cut(D.a_med_g,[0,15,16,16.5,17,20])],observed=True).agg(n=('two','size'),wit=('route',lambda r:(r=='witness').mean()),said=('p_two','mean'),two=('two','mean'),asas2=('a2','mean'),nz=('nz','median')).round(3).to_string())
