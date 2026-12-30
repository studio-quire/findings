import numpy as np, pandas as pd, json
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
S='runs/sky/step3/'
O=pd.read_parquet(S+'ogle-check-test3.parquet'); E=pd.read_parquet(S+'ephem-test3.parquet'); R=pd.read_parquet(S+'run-test3.parquet')[['source_id','sigma1','sigma2','period']]
q=lambda z:(len(z), round(np.median(np.abs(z)),2), round(np.mean(np.abs(z)>2)*100,1), round(np.mean(np.abs(z)>3)*100,1))
print('periods',q(O.z_P.dropna()),'times',q(O.z_T.dropna()))
for r in ('witness','joint'): x=O[O.route==r]; print(r,len(x),q(x.z_P.dropna()),q(x.z_T.dropna()))
print('dt median', O.dt_min.median(), 'abs', O.dt_min.abs().median(), '| n_ogle med', O.n_ogle.median(), 'span', O.span_ogle.median())
D=O.merge(E,on='source_id').merge(R,on='source_id')
sep=np.minimum(D.e_gap,1-D.e_gap); D['one']=(sep<.05)|(sep<2*(D.sigma1+D.sigma2)); D['ecc']=~D.one&((D.e_gap-.5).abs()>.02)
D=D[D.z_T.notna()].copy(); D['cls']=np.where(D.one,'one dip',np.where(D.ecc,'eccentric','rest')); D['out']=D.z_T.abs()>3
print(D.groupby('cls').out.agg(['sum','size','mean']))
# is OGLE's side half the variance?
Pm=D.P_err; Po=D.P_ogle_data_err; print('period: share of variance mine, median', np.median(Pm**2/(Pm**2+Po**2)), '| my error larger', (Pm>Po).mean())
# time: dt_err total; my part = hypot(time err, n*Perr)
k=2.105; mine=np.hypot(np.hypot(k*D.e_epoch_error,20/86400), D.cycles*D.P_err)*1440; print('time: share of variance mine, median', np.median(mine**2/D.dt_err_min**2), ' median total err min', D.dt_err_min.median(), 'median mine', mine.median())
# sizes of misses
for c,x in D.groupby('cls'): print(c,'|dt| median min all', round(x.dt_min.abs().median(),1), '| outliers: |dt| median', round(x[x.out].dt_min.abs().median(),1), 'range', x[x.out].dt_min.abs().round(0).min(), x[x.out].dt_min.abs().round(0).max(), '| as phase median', round((x[x.out].dt_min.abs()/1440/x[x.out].P).median(),4))
# does the ecc tail show in periods too? and with eccentricity size / period
print('period z beyond 3 by class'); print(D.groupby('cls').apply(lambda x: pd.Series(dict(n=len(x),P3=(x.z_P.abs()>3).sum(),T3=x.out.sum(),both=((x.z_P.abs()>3)&x.out).sum()))))
D['off']=(D.e_gap-.5).abs()
print('eccentric: outlier rate by offset from half'); print(D[D.cls=='eccentric'].groupby(pd.cut(D.off,[.02,.05,.1,.2,.5])).out.agg(['sum','size','mean']))
print('eccentric: outlier rate by period'); print(D[D.cls=='eccentric'].groupby(pd.cut(D.P,[0,3,6,12,100])).out.agg(['sum','size','mean']))
print('rest: by period'); print(D[D.cls=='rest'].groupby(pd.cut(D.P,[0,3,6,12,100])).out.agg(['sum','size','mean']))
print('significance of offset: e_gap_error median for ecc', D[D.cls=='eccentric'].e_gap_error.median(), 'offset/err <3:', ((D.off/D.e_gap_error)[D.cls=='eccentric']<3).sum())
print('alike depths among ecc outliers', D[(D.cls=='eccentric')&D.out].e_alike.sum(), 'among ecc', D[D.cls=='eccentric'].e_alike.mean(), '| best from listed among outliers', (D[D.out].best=='listed').mean(), 'overall', (D.best=='listed').mean())
# |z| distribution ecc vs rest core
for c,x in D.groupby('cls'): print(c, q(x.z_T), 'periods', q(x.z_P))
# sign of dt in ecc outliers; time separation: OGLE epoch relative to mine in years
print('cycles*P years median', (D.cycles*D.P/365.25).median(), ' for outliers', (D[D.out].cycles*D[D.out].P/365.25).median())
print(D[D.out][['source_id','route','cls','P','e_gap','dt_min','dt_err_min','z_T','z_P','e_alike','best','cycles']].round(3).sort_values('cls').to_string())

# ---- the same split in ASAS-SN's own halves (6 years apart), on the stars to solve: no truth needed
T=pd.read_parquet(S+'public.parquet'); Es=pd.read_parquet(S+'ephem-solve3a.parquet'); M=json.load(open(S+'ephem-errors.json')); kk,a=M['k'],M['a']
X=T[T.answer.isin(['witness','joint'])&T.ephemeris.isin(['ok','one dip unseen'])].merge(Es,on='source_id')
def scaled(P,eP,span): return np.hypot(kk*eP, a*P**2/span)   # my reading of the floor: a cycles over the span
def carried(X,A,B):
    X=X.dropna(subset=[f'{A}_F',f'{B}_F']); PA=1/X[f'{A}_F']; n=np.round((X[f'{B}_T']-X[f'{A}_T'])/PA); pred=X[f'{A}_T']+n*PA
    sP=scaled(PA,X[f'{A}_sF']*PA**2,X[f'{A}_span']); te=lambda s: np.hypot(kk*s,20/86400)
    s=np.sqrt(te(X[f'{A}_sT'])**2+(n*sP)**2+te(X[f'{B}_sT'])**2); return X.assign(z=(X[f'{B}_T']-pred)/s, miss=(X[f'{B}_T']-pred).abs()*1440)
X['cls']=np.where(X.one_dip_a_cycle.fillna(False),'one dip',np.where((X.other_phase-.5).abs()>.02,'eccentric','rest'))
print('\ntable answers by class', X.cls.value_counts().to_dict())
for A_,B_ in (('h1','h2'),('t1','t3')):
    Y=carried(X,A_,B_); print(A_,B_,'all',q(Y.z),'median miss',round(Y.miss.median(),1))
    for c,y in Y.groupby('cls'): print('   ',c,q(y.z),'median miss',round(y.miss.median(),1))
