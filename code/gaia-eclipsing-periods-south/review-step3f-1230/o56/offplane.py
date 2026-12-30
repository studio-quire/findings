"""Catalogue columns only: Catalina's southern eclipsing stars (Drake et al. 2017) among the table's at G 16-17, by whether Gaia's period
agrees; and how often 3a's `joint` answers agree with ASAS-SN's own period.   Claude Opus 5.6."""
import path3f as P, numpy as np, pandas as pd
from step2_draw2 import catalina, unit, arcsec
from scipy.spatial import cKDTree
from step3_test import latitude
from path3f import rel
T=pd.read_parquet('table-public.parquet'); T=T[(T.g_mag>=16)&(T.g_mag<17)&(T.p_binary>.9)&(T.dec<=-28)].reset_index(drop=True); A=catalina(); A=A[A.css_dec<-20].reset_index(drop=True)
d,i=cKDTree(unit(A.css_ra,A.css_dec)).query(unit(T.ra,T.dec)); T['sep']=arcsec(d); C=pd.concat([T,A.iloc[i].reset_index(drop=True)],axis=1); C=C[C.sep<2]; C['rel']=[rel(1/a,b) for a,b in zip(C.period,C.css_period)]; b=np.abs(latitude(C.ra,C.dec))
print(len(C),'Catalina matches, south, G 16-17; |b|>10:',int((b>10).sum()),C.rel.value_counts().to_dict(),C.css_list.value_counts().to_dict(),C.css_class.value_counts().to_dict(),'in solve3f',int(C.source_id.isin([int(x) for x in open('step3f/solve3f.ids')]).sum()))
D=pd.read_parquet('step3/run-solve3a.parquet').merge(pd.read_parquet('step3/solve3a.parquet')[['source_id','g_mag']],on='source_id'); J=D[(D.route=='joint')&D.ztf_period.notna()]; ag=pd.Series([rel(1/a,b) in('1/1','1/2','2/1') for a,b in zip(J.period,J.ztf_period)],index=J.index); print('3a joint agreeing with ASAS-SN:',ag.groupby(pd.cut(J.g_mag,[0,14,15,15.5,16.01])).agg(['size','sum']).to_string())
