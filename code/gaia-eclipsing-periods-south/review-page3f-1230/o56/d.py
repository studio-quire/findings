import pandas as pd, numpy as np
t=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',dtype={'source_id':str,'ogle_id':str}); print(t.groupby(['test','set']).size())
for k in ('right_up_to_two','right','excused'): t[k]=pd.to_numeric(t[k].replace({True:1,False:0,'True':1,'False':0}),errors='coerce').fillna(0)
t['ans']=t.answer_frozen.astype(str)=='True'
w=t[t.ans&(t.kind=='witness')]; j=t[t.ans&(t.kind!='witness')]
print(w.groupby('set').agg(n=('right_up_to_two','size'),two=('right_up_to_two','sum'),ex=('right','sum'),said=('p_right_frozen','mean'))); print(j.groupby(['set','kind']).agg(n=('right_up_to_two','size'),two=('right_up_to_two','sum'),ex=('right','sum'),said=('p_right_frozen','mean')))
x=w[(w.right_up_to_two==0)|(w.excused==1)]; print(x[['set','source_id','period','their_period','relation','excused','why','own_lead','asassn_lead','crowding','blend_excess','gaia_corr']].to_string())
T=w[w['set']=='test3f']; top=T.p_right_frozen>.9; print('top',top.sum(),T[top].right.sum(),T[top].p_right_frozen.mean(),'low',(~top).sum(),T[~top].right.sum(),T[~top].p_right_frozen.mean()); print('low values',T[~top].p_right_frozen.describe().to_dict())
print('excused in top',(T[top].excused==1).sum())
a=t[t['set']=='test3f']; print('test3f',len(a),'ans',a.ans.sum(),'curve',(a.n_asassn>0).sum(),'crowd>80',(a.crowding>80).sum(),a[a.crowding>80].ans.sum()); d=t[t['set']=='dev_disk_f']; print('devdisk',len(d),d.ans.sum(),(d.n_asassn>0).sum(),d.ans.sum()/(d.n_asassn>0).sum())
b=a.b.abs(); print('b med',b.median())
O=t[t.ans&t['set'].isin(['dev_disk_f','north3f_dev','dev_css_f','dev_out_f'])]; print('dev outside bulge',len(O),O.right_up_to_two.sum())
al=pd.concat([w,j]); print('weakest',w.gaia_corr.nsmallest(3).tolist(),len(w))
c=w[(w.period>20)]; print('>20 d witness',c.groupby('set').right_up_to_two.agg(['size','sum'])); c=w[w.one_dip.astype(str)=='True']; print('one dip',c.groupby('set').agg(n=('right','size'),ex=('right','sum'),said=('p_right_frozen','mean')))
print('gaia_ratio<1.3',w[w.gaia_ratio<1.3].groupby('set').right_up_to_two.agg(['size','sum']))
v=pd.read_parquet('runs/sky/step3/public-v2.parquet'); v=v[(v.part=='3a-flux')&(v.answer=='witness')]; print('table witness ratio<1.3',(v.gaia_ratio<1.3).mean(),'tests',(w[w['set'].isin(['test3f','north3f'])].gaia_ratio<1.3).mean(),'one dip',v.one_dip_a_cycle.sum(),'yes share',756/846,'test3f',147/149)
print('crowding quantiles table',v.crowding.quantile([.5,.9]).tolist(),'test3f',T.crowding.quantile([.5,.9]).tolist(),'north',w[w['set']=='north3f'].crowding.quantile([.5,.9]).tolist())
from scipy.stats import beta
print('CI 232/234',beta.ppf(.025,232,3),beta.ppf(.975,233,2),'raw',beta.ppf(.025,232,8),beta.ppf(.975,233,7))
P=w[w['set'].isin(['test3f','north3f'])]; print('pooled raw',P.right_up_to_two.sum(),len(P))
