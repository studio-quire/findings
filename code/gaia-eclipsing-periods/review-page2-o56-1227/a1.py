import pandas as pd, numpy as np, json
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
T=pd.read_parquet('step2/table.parquet'); print(T.dtypes.to_string()); print(T.describe().T.to_string())
A=T[T.answer.isin(['witness','joint'])]
print(len(T),T.answer.value_counts().to_dict(), T.source_id.duplicated().sum())
print('gaps',(A.gap_ztf>.1).sum(),((A.gap_ztf>.1)&(A.n_ztf<60)).sum(),((A.gap_ztf>.1)&(A.n_ztf>=60)).sum(),((A.gap_ztf>.1)&(A.n_ztf>=60)&(A.gap_both>.1)).sum(),(A.n_ztf>=60).sum(), A[A.gap_ztf>.1].answer.value_counts().to_dict())
print('ztf_period empty',A.ztf_period.isna().sum(),(A.n_ztf<60).sum(), pd.crosstab(A.gaia_says.fillna('-'),A.answer))
print('faint',(A.g_mag>=16).mean(),((A.g_mag>=16)&(T.loc[A.index].answer!='x')).sum())
print('G period under .5',(T.gaia_period<.5).mean(), 'not binary',(1-T.p_binary).sum(), T.p_binary.min(), T.p_other.min())
print('eph',A.ephemeris.value_counts().to_dict(), T.ephemeris.isna().sum(), 'gaia_rival>1', A.groupby('answer').gaia_rival.apply(lambda s:(s>1).mean()).to_dict())
print('joint period <.5',((A.answer=='joint')&(A.period<.5)).sum(), 'joint below cap',((A.answer=='joint')&(A.p_two<.9699)).sum(),'joint >.9 below cap',((A.answer=='joint')&(A.p_two<.9699)&(A.p_two>.9)).sum())
print('joint p_two dist',np.histogram(A[A.answer=='joint'].p_two,[0,.2,.4,.6,.8,.9,.9699,1]))
print('found period hist'); print(A.groupby([pd.cut(A.period,[0,.5,1,2,5,10,20,60,121]),'answer']).size().unstack())
print('period_error rel med', (A.period_error/A.period).median(), 'epoch err min med', A.epoch_error.median()*1440, 'epoch range',A.epoch_bjd_tdb.min(),A.epoch_bjd_tdb.max(), 'corr max',A.epoch_period_corr.abs().max(),(A.epoch_period_corr.abs()>.1).sum())
# carry to 2027
c=(2461771.5-A.epoch_bjd_tdb)/A.period; e=np.hypot(A.epoch_error,c*A.period_error)*1440
print('err of eclipse 2027-06 min quant',e.quantile([.1,.5,.9,.99]).round(1).to_dict(), 'as phase >.1:',(e/1440/A.period>.1).sum())
