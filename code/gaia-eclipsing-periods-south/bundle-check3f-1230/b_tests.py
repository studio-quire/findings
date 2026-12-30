"""Bundle check, 3a-flux: tests3f.csv, errors-test3f.csv, times-look3f.csv. Claude Opus 5.6. Run from the repo root."""
import pandas as pd, numpy as np
B='findings/code/gaia-eclipsing-periods-south/data/'; p=print
t=pd.read_csv(B+'tests3f.csv'); p(t.groupby(['test','set','truth']).agg(n=('set','size'),kinds=('kind',lambda s:s.value_counts(dropna=False).to_dict()),route=('route',lambda s:s.value_counts(dropna=False).to_dict()),curve=('n_asassn',lambda s:(s>=60).sum()),ans=('answer_frozen','sum'),anst=('answer_table','sum')).to_string())
p('G',t.g_mag.min(),t.g_mag.max()); p('apart',t.apart_now.value_counts(dropna=False).to_dict())
# my own scoring of right up to two: a quarter cycle over 1900 days plus rounding of printed period
def dec(s): s=str(s); return len(s.split('.')[1]) if '.' in s else 0
raw=pd.read_csv(B+'tests3f.csv',dtype=str).their_period
hu=np.array([0.5*10.0**-dec(x) for x in raw])
def match(P,T,h): return abs(1/P-1/T)*1900<=.25+1900*h/T**2
P,T=t.period.to_numpy(),t.their_period.to_numpy(); mine=match(P,T,hu)|match(P,2*T,2*hu)|match(P,T/2,hu/2)
d=(mine!=(t.right_up_to_two==1))&t.period.notna(); p('my up-to-two v column, differing:',d.sum()); p(t[d][['set','source_id','kind','period','their_period','detail','right_up_to_two','answer_frozen']].to_string())
a=t[t.answer_frozen==True]; w=a[a.kind=='witness']; j=a[a.kind!='witness']
for s,g in w.groupby('set'):
    k=g[~((g.excused==1)&(g.why=='own readings'))]; b=g[g.excused!=1]
    p('witness',s,g.right_up_to_two.sum(),len(g),'C',k.right_up_to_two.sum(),len(k),'both',b.right_up_to_two.sum(),len(b),'exact',g.right.sum(),g.right.mean(),'said',g.p_right_frozen.mean())
    for nm,m in(('low',g.p_right_frozen<.919),('top',g.p_right_frozen>=.919)): p('    ',nm,m.sum(),g[m].p_right_frozen.mean(),g[m].right.sum(),g[m].right.mean())
p(j.groupby('set').agg(n=('set','size'),two=('right_up_to_two','sum'),ex=('right','sum'),said=('p_right_frozen','mean')))
J=w[w.set.isin(['test3f','north3f'])]
for lo,hi in((-1,20),(20,50),(50,80),(80,101)): 
    m=(J.crowding>lo)&(J.crowding<=hi); m2=(J.crowding>=lo)&(J.crowding<hi); p('crowd',lo,hi,J[m].right_up_to_two.sum(),m.sum(),'[)',J[m2].right_up_to_two.sum(),m2.sum())
p('judged >20',(J.period>20).sum(),J[J.period>20].right_up_to_two.sum(),'>40',(J.period>40).sum(),'<1',(J.period<1).sum(),'ratio<1.3',(J.gaia_ratio<1.3).sum(),len(J),J[J.gaia_ratio<1.3].right_up_to_two.sum())
p('all witness',len(w),w.sort_values('gaia_corr')[['set','source_id','period','gaia_corr','gaia_ratio','blend_excess','crowding']].head(3).to_string(),'\nratio sorted',w.sort_values('gaia_ratio').gaia_ratio.head(4).tolist())
p('rule touches',((w.blend_excess>1.5)&(w.gaia_corr<.5)).sum(),(t.answer_frozen!=t.answer_table).sum())
wr=a[a.right_up_to_two!=1]; p(wr[['set','source_id','kind','period','their_period','own_lead','asassn_lead','excused','why','crowding','blend_excess','said']].to_string())
sd=1/0.99726957
for _,r in wr.iterrows(): p('  ',r.source_id,round(r.period/r.their_period,4),'2/P+2/T',(2/r.period+2/r.their_period)/sd-1,'4/P+2/T',(4/r.period+2/r.their_period)/sd-1, '|2/P-2/T|',abs(2/r.period-2/r.their_period)/sd)
p('1.995 v 2 sid days',1.9950/(2/sd))
tt=w[w.set=='test3f']; ex=tt[(tt.excused==1)]; top=tt[tt.p_right_frozen>.9]; p('top',top.right.sum(),len(top),'no own',top[top.why!='own readings'].right.agg(['sum','size']).tolist(),'no exc',top[top.excused!=1].right.agg(['sum','size']).tolist(),'excused in top',(top.excused==1).sum())
dk=w[w.set=='dev_disk_f']; b=pd.concat([dk,tt]); b=b[(b.p_right_frozen>.9)&(b.excused!=1)]; p('dev+test >.9 no exc',b.right.sum(),len(b),b.right.mean(),b.p_right_frozen.mean()); p('dev disk top',dk[dk.p_right_frozen>.9].right.agg(['sum','size']).tolist(),dk[dk.p_right_frozen<=.9].right.agg(['sum','size']).tolist(),dk[dk.p_right_frozen<=.9].p_right_frozen.mean())
s=t[t.set=='test3f']; p('test3f |b| median',s.b.abs().median(),'yield 80+',(s.n_asassn>=60).sum(),s.answer_frozen.sum(),[( ((s.crowding>80)&(s.n_asassn>=60)).sum(), (s[(s.crowding>80)&(s.n_asassn>=60)].answer_frozen==True).sum())],'G>16.75',((s.g_mag>16.75)).sum(),((s.g_mag>16.75)&(s.n_asassn>=60)).sum())
n=t[t.set=='north3f']; p('north |b| min',n.b.abs().min(),'own_lead',n.own_lead.describe().to_dict())
p('own_sn answers in all',t.own_sn.quantile([0,.05,.1,.5,.9,.95,1]).tolist())
dv=t[(t.test=='development')]; p('dev disk/north witness 3 wrong',dk[dk.right_up_to_two!=1].excused.tolist()); 
from scipy.stats import binom
p('fail 3a',[(k,binom.cdf(k,14,.97)*1) for k in (13,12,11,10)])
# errors test
e=pd.read_csv(B+'errors-test3f.csv'); p(len(e),e.status.value_counts().to_dict()); e=e[e.status=='ok']
for k in('z_P','z_T'): z=e[k].abs(); p(k,len(z),z.median(),(z>2).mean(),(z>3).mean())
p('recomputed z_T',np.nanmax(abs(abs(e.dt_min)/e.dt_err_min-abs(e.z_T))),'z_P',np.nanmax(abs(abs(e.P-e.P_ogle_data)/np.hypot(e.P_err,e.P_ogle_data_err)-abs(e.z_P))))
p('n ogle',e.n_ogle.median(),e.span_ogle.median(),'dt med',e.dt_min.median(),e.best.value_counts().to_dict(),'carry yr',(e.cycles.abs()*e.P/365.25).quantile([.5,.9]).tolist()); p(e.groupby('tail').z_T.agg([('n','size'),('b3',lambda z:(z.abs()>3).mean()),('m',lambda z:z.abs().median())]))
z=e.z_T.abs().to_numpy(); r=np.random.default_rng(1); m=np.median(r.choice(z,(20000,len(z))),axis=1); p('resampled >.85',(m>.85).mean())
# times look
l=pd.read_csv(B+'times-look3f.csv'); p(len(l),l.set.value_counts().to_dict()); y=l.dt_min.abs()
p('floor col',abs(l.floor_min-.0011*l.P*1440).max(),'carried col',abs(l.carried_min-abs(l.cycles*l.P_err)*1440).max(),'budget',abs(np.sqrt(l.epoch_error_min**2+l.carried_min**2+l.ogle_min**2)/l.dt_err_min-1).max())
m=l.merge(t[t.set.isin(l.set.unique())][['set','source_id','crowding','b','answer_frozen','period']],on=['set','source_id'],how='left',suffixes=('','_t')); p('crowd agrees',(m.crowding==m.crowding_t).sum(),'max|b|',m.b.abs().max(),'median|b|',m.b.abs().median(),'>5',(m.b.abs()>5).sum(),'>10',(m.b.abs()>10).sum(),'frozen ans',m.answer_frozen.sum(), 'period rel',(abs(m.P/m.period-1)).max())
q=l[l.set=='test3f'].merge(e[['source_id','z_T']],on='source_id'); p('test rows equal errors file',len(q),abs(q.z_T_x-q.z_T_y).max())
p('as tested',l.z_T.abs().median(),(l.z_T.abs()>3).mean(),l.groupby('set').z_T.agg(lambda z:z.abs().median()).to_dict())
f=np.sqrt(l.dt_err_min**2+l.floor_min**2); zf=y/f; p('floor',zf.median(),(zf>3).mean(),zf.groupby(l.set).median().to_dict())
rc=y/np.sqrt(l.epoch_error_min**2+l.floor_min**2+l.carried_min**2); g=rc<3
def cov(nm,m): p('  recipe',nm,m.sum(),g[m].sum(),round(g[m].mean(),4))
cov('all',l.P>0); cov('<=50',l.crowding<=50); cov('>50',l.crowding>50); cov('>80',l.crowding>80); cov('>=80',l.crowding>=80)
for lo,hi in((0,1),(1,3),(3,8),(8,20),(20,100)): cov(f'P {lo}-{hi}',(l.P>=lo)&(l.P<hi))
p('P med',l.P.median(),(l.P>=8).sum(),(l.P>=20).sum(),(l.P<1).sum(),'crowd med',l.crowding.median(),'<=23',(l.crowding<=23).sum())
zp=l.z_P.abs(); p('z_P',zp.median(),(zp>3).sum(),(zp>3).mean(),'crowded among',((zp>3)&(l.crowding>50)).sum()); p('clock',l.groupby('set').dt_min.median().to_dict())
# maximum likelihood-ish floor: the value making median |z| .6745, and a robust fit
for fl in(.0005,.0008,.0009,.001,.0011,.0012,.0013,.0015): 
    s=np.sqrt(l.dt_err_min**2+(fl*l.P*1440)**2); p('   floor',fl,'median|z|',round((y/s).median(),3),'gauss loglike',round((-np.log(s)-(y/s)**2/2).sum(),1),'t3',round((-np.log(s)-2*np.log1p((y/s)**2/3)).sum(),1))
