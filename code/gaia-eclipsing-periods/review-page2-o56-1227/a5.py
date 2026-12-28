import pandas as pd, numpy as np, json, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',200)
sys.path.insert(0,'../../sky'); from step2_run import odds
O=json.load(open('step2/odds-test.json'))
T=pd.read_parquet('step2/table.parquet');A=T[T.answer.isin(['witness','joint'])].copy()
t2=lambda a,b:(np.abs(a/b-1)<.002)|(np.abs(2*a/b-1)<.002)|(np.abs(a/b/2-1)<.002)
S={k:pd.read_parquet(f'step2/scored-{k}.parquet') for k in ('test','outside-tess-css','agree')}
for k,D in S.items():
    D['q'],D['qr']=odds(D,O);C=D[~D.theirs]
    print('\n==',k); print('witness word_',C[C.route=='witness'].groupby('set').word_.value_counts().unstack())
    W=D[(D.route=='witness')]; print('rival>1 raw: ',W.groupby(W.liked>1)[['two','right','qr']].agg(['size','mean']).round(3).to_string())
    Wc=W[~W.theirs];print('rival>1 excused:',Wc.groupby(Wc.liked>1).two.agg(['size','sum','mean']).round(3).to_string())
    print('sure raw',D[D.q>.9].two.agg(['size','sum','mean']).tolist(),'joint sure',D[(D.q>.9)&(D.route=='joint')&~D.theirs].two.agg(['size','sum','mean']).tolist())
    b=C[(C.route=='joint')&(C.q<=.9)];print('joint <=.9',len(b),b.q.mean(),b.two.sum(),b.two.mean())
D=S['outside-tess-css'];print('mags',D.groupby('set').g_mag.describe().round(2).to_string());print('G>15 outside',((D.set=='outside')&(D.g_mag>15)).sum(),'G>=16 all',(D.g_mag>=16).sum())
# joint near one day in tests
for k,D in S.items():
    J=D[(D.route=='joint')]; n=J[(np.abs(J.period-1)<.01)|(np.abs(J.period-2)<.01)|(np.abs(J.period-.5)<.005)]; print(k,'joint near .5/1/2 d',len(n),n.two.sum(),n.q.mean())
J=A[A.answer=='joint']; Z=J[J.ztf_period.notna()]
for q in (.5,1,2,3,4): 
  for h in (.003,.01): print(q,h,'joint with ZTF within',(np.abs(Z.period/q-1)<h).sum(),'expected', np.mean([(np.abs(Z.period/(q*x)-1)<h).sum() for x in (.9,.93,.96,1.04,1.07,1.1)]).round(1),'>.9:',((np.abs(Z.period/q-1)<h)&(Z.p_two>.9)).sum(), 'median gap_ztf',Z[np.abs(Z.period/q-1)<h].gap_ztf.median())
# simple ratio chance
r=A.period/A.gaia_period
def cnt(s): 
    m=np.zeros(len(r),bool)
    for a in range(1,7):
        for b in range(1,7): m|=np.abs(r*s/(a/b)-1)<.002
    return m.sum()
print('ratio up to 6 all',cnt(1),'chance (shifted 1-2%)',[cnt(s) for s in(.985,.988,1.012,1.015)], 'own chance',[(np.abs(r*s-1)<.002).sum() for s in (.985,1.015)])
print('found=DR4 up to two',t2(A.period,A.gaia_period).sum(),'sure',t2(A.period,A.gaia_period)[A.p_two>.9].sum(), 'exact', (np.abs(r-1)<.002).sum())
u=t2(A.period,A.gaia_period); print('not Gaia up to two: n',(~u).sum(),'sure',((~u)&(A.p_two>.9)).sum())
# expected right if below-cap joint is half: 
j=(A.answer=='joint')&(A.p_two<.9699); print('sum pbin*ptwo',(A.p_binary*A.p_two).sum(),'with below-cap x .54',(A.p_binary*A.p_two*np.where(j,.538,1)).sum(), 'with <=.9 joint x(10/54/.41)',(A.p_binary*A.p_two*np.where((A.answer=='joint')&(A.p_two<=.9),.45,1)).sum())
# epoch inside the readings
f=pd.read_parquet('step2/ephem-solve.parquet'); print(f.columns.tolist())
pk=A[(A.p_two>.9)&(A.n_gaia>0)&A.epoch_bjd_tdb.notna()].sample(8,random_state=2251).sort_values('period');print(pk[['source_id','dec','g_mag','gaia_period','period','p_two','answer','n_ztf','depth','depth_other']].to_string())
# other eclipse close to the deeper
x=np.minimum(A.other_phase,1-A.other_phase); c=A[x<.05]; print('close',len(c),'ok flag',(c.ephemeris=='ok').sum(),'p',c.period.describe().round(2).to_dict(),'depth_other/err? alike',c.depths_alike.mean(),'missing depth_other',c.depth_other.isna().mean(), 'err missing',c.epoch_other_error.isna().mean())
ok=c[(c.ephemeris=='ok')&(c.answer=='witness')]; print(ok.sample(8,random_state=1)[['source_id','period','gaia_period','other_phase','other_phase_error','depth','depth_other','g_mag','n_ztf']].to_string())
o=A[(A.ephemeris=='ok')&A.epoch_other_error.isna()];print('ok but other err missing: depth_other',o.depth_other.describe().round(3).to_dict(),o.answer.value_counts().to_dict())
# DR4 pairs against whole catalogue
P=pd.read_parquet('table-public.parquet');print(P.columns.tolist(),len(P))
