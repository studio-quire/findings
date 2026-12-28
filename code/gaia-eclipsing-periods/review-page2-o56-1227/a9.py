import pandas as pd, numpy as np
C=pd.read_parquet('step2/ogle-check-test.parquet');d=(C.P_listed-C.P_ogle_data);z=d/C.P_ogle_data_err
print('listed vs OGLE own fit: med|z|',z.abs().median(),(z.abs()>3).mean(),'rel',(d/C.P_ogle_data).abs().median()); 
for c in('z_P','z_T','z_listed'): print(c,C[c].abs().median(),(C[c].abs()>2).mean(),(C[c].abs()>3).mean(),C.groupby('route')[c].apply(lambda s:(s.abs()>3).mean()).to_dict())
b=C.best=='listed';print('by best start: listed',(z[b].abs().median(),(z[b].abs()>3).mean(),b.sum()),'mine',(z[~b].abs().median(),(z[~b].abs()>3).mean()))
T=pd.read_parquet('step2/table.parquet');a=T[T.answer.isin(['witness','joint'])]
S=a[a.p_two>.9];x=np.minimum(a.other_phase,1-a.other_phase)
import glob
t0=2455197.5; print('ZTF first/last, few stars',[(np.load(f'ztf/{i}.npz')['a'][[0,-1],0]).tolist() for i in a[a.n_ztf>500].source_id[:3]])
print('other_phase<.05 of ok',((x<.05)&(a.ephemeris=='ok')).sum(),'p_right mean of those with p_two>.9',a[(x<.05)&(a.p_two>.9)].p_right.mean())
m=x<.05
print('p_right>.9 and one eclipse',((m)&(a.p_right>.9)).sum(),'one dip unseen p_right',a[a.ephemeris=='one dip unseen'].p_right.describe().round(3).to_dict())
g=(a.gap_ztf>.1);print('gap in sure',(g&(a.p_two>.9)).sum())
