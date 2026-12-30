import numpy as np, pandas as pd
from scipy.stats import fisher_exact
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
S='runs/sky/step3/'
G=pd.read_parquet('sky/review-page3-1229/gap.parquet'); O=pd.read_parquet(S+'ogle-check-test3.parquet'); R=pd.read_parquet(S+'run-test3.parquet')[['source_id','sigma1','sigma2']]
D=O.merge(G,on='source_id').merge(R,on='source_id'); D=D[D.z_T.notna()].copy()
sep=np.minimum(D.my_gap,1-D.my_gap); D['one']=(sep<.05)|(sep<2*(D.sigma1+D.sigma2)); D['cls']=np.where(D.one,'one dip',np.where((D.my_gap-.5).abs()>.02,'eccentric','rest')); D['out']=D.z_T.abs()>3
print('check same fit: T diff from dt', np.nanmedian(np.abs((D.T_ogle-(D.my_epoch+D.cycles*D.P))*1440-D.dt_min)))
print('Fisher eccentric vs rest:', fisher_exact([[13,134],[9,220]]))
k=2.105
dg=((D.ogle_gap-D.my_gap+.5)%1-.5); D['dgap']=dg; D['zgap']=dg/(k*np.hypot(D.ogle_gap_err,D.my_gap_err)); D['dgap_min']=dg*D.P*1440
print('years between mean epochs: |.| median', ((D.t_ogle_mean-D.my_epoch).abs()/365.25).median(), 'q', ((D.t_ogle_mean-D.my_epoch)/365.25).quantile([.05,.25,.5,.75,.95]).round(2).tolist())
print('OGLE readings first, last (yr): medians', 2000+(D.t_ogle_first.median()-2451545)/365.25, 2000+(D.t_ogle_last.median()-2451545)/365.25, ' my epoch median', 2000+(D.my_epoch.median()-2451545)/365.25)
q=lambda z:(len(z), round(np.nanmedian(np.abs(z)),2), round(np.nanmean(np.abs(z)>3)*100,1))
for c,x in D.groupby('cls'):
    print(c,'gap z (with k on both): n, median|z|, %>3:', q(x.zgap.dropna()), '| among time-outliers:', q(x[x.out].zgap.dropna()), '| among others', q(x[~x.out].zgap.dropna()))
x=D[D.out].sort_values('cls')
print(x[['source_id','cls','P','my_gap','dt_min','z_T','dgap_min','zgap','n_dip1','n_dip2','n_ogle','depth1_ogle','depth2_ogle','red']].round(3).to_string())
# OGLE points in the timed dip: outlier rate
D['nd']=pd.cut(D.n_dip1,[-1,3,6,10,20,1000])
print(D.groupby('nd').out.agg(['sum','size','mean']).round(3))
print(pd.crosstab(D.cls,D.nd)); print(D.groupby(['cls','nd']).out.mean().unstack().round(2))
print('apsidal sign test: for eccentric time-outliers with a gap measured, does dgap have sign opposite dt and size ~2x?'); e=x[(x.cls=='eccentric')&x.zgap.notna()]; print((np.sign(e.dgap_min)==-np.sign(e.dt_min)).sum(), 'of', len(e), '| ratio dgap/dt', (e.dgap_min/e.dt_min).round(2).tolist())
print('\n--- more')
print('gap z>3: eccentric vs rest Fisher', fisher_exact([[12,132],[3,226]]))
D['dy']=((D.T_ogle-D.my_epoch)/365.25); D['ady']=D.dy.abs()
for c in ('eccentric','rest'):
    x=D[D.cls==c]; print(c,'by |years carried| (to OGLE own uncorrelated cycle):'); print(x.groupby(pd.cut(x.ady,[0,1,2,3,12])).agg(n=('out','size'),out=('out','sum'),rate=('out','mean'),med_abs_dt=('dt_min',lambda v: v.abs().median()),med_err=('dt_err_min','median')).round(2))
print('years carried |.| q', D.ady.quantile([.1,.5,.9]).round(2).tolist())
e=D[(D.cls=='eccentric')]; big=e[e.zgap.abs()>3]; print('eccentric with gap changed >3 (k on both):', len(big), 'of them time-outliers', big.out.sum(), '| periods', big.P.round(1).tolist())
print(big[['source_id','P','my_gap','dt_min','z_T','dgap_min','zgap','n_dip1','n_dip2','red','dy']].round(2).to_string())
