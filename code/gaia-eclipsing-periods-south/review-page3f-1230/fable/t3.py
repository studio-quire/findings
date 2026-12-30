import pandas as pd, numpy as np
pd.set_option('display.width',250)
D=pd.read_csv('sky/review-page3f-1230/fable/pooled-times.csv')
T=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',dtype={'source_id':str})
print(T.groupby(['test','set']).size())
D=D.merge(T[['ogle_id','set','crowding','blend_excess','own_sn','b','n_asassn','kind','one_dip','gaia_inside']],on=['ogle_id','set'],how='left'); print('unmatched',D.crowding.isna().sum())
def q(z): z=np.abs(np.asarray(z,float)); return f'n {len(z)} med {np.median(z):.2f} >2 {np.mean(z>2)*100:.1f}% >3 {np.mean(z>3)*100:.1f}% q90 {np.quantile(z,.9):.2f}'
for c,bins in [('crowding',[-1,20,50,80,101]),('P',[0,1,3,6,12,200]),('own_sn',[0,2.7,4,5.5,7,100]),('g_mag',[16,16.5,17.01]),('blend_excess',[-5,0,.5,1.5,10]),('Te',[0,1.5,3,6,100])]:
    for d,g in D.groupby(pd.cut(D[c],bins),observed=True): print(c,d,q(g.z_T),'| cover4.5',(g.az<4.5).mean().round(2),'| P',q(g.z_P))
for s,g in D.groupby('set'): print(s,'crowd med',g.crowding.median(),'P med',round(g.P.median(),2),'own_sn',g.own_sn.median(),'Te med',round(g.Te.median(),2),'yrs',round((g.cycles.abs()*g.P).median()/365.25,2),'n_ogle',g.n_ogle.median(), 'm!=1',(g.m!=1).sum(),'onedip',(g['tail']=='one dip a cycle').sum())
# clean subset: m==1, not one-dip, crowding<50
g=D[(D.m==1)&(D['tail']!='one dip a cycle')&(D.crowding<50)]; print('clean, uncrowded',q(g.z_T),'cover4.5',(g.az<4.5).mean().round(3), 'cover3',(g.az<3).mean().round(3))
for s,h in g.groupby('set'): print('  ',s,q(h.z_T))
g=D[(D.m==1)&(D['tail']!='one dip a cycle')]; print('m=1 and two dips',q(g.z_T))
# recipe coverage: stated err*f plus floor
for f,fl in [(1.57,0),(1.4,3.0),(2,0),(1.0,5.0)]:
    z=D.dt_min/np.sqrt(f*f*(D.Tm**2)+f*f*D.To**2+fl**2); print('recipe',f,fl,q(z),' cover2',(abs(z)<2).mean().round(3),'cover3',(abs(z)<3).mean().round(3))
# absolute misses
print('abs dt min quantiles',D.dt_min.abs().quantile([.5,.75,.9,.95]).round(1).to_dict(),'test',D[D.set=='test3f'].dt_min.abs().quantile([.5,.9,1]).round(1).to_dict())
print('dt as cycle fraction max',(D.dt_min.abs()/1440/D.P).quantile([.9,.99,1]).round(4).to_dict())
# what do solve stars look like
t=pd.read_parquet('runs/sky/step3/public-v2.parquet'); f=t[(t.part=='3a-flux')&(t.answer!='set apart')]
print('solve: crowding med',f.crowding.median(),'P med',f.period.median(),'epoch err med min',(f.epoch_error*1440).median())
