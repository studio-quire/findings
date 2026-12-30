"""Bundle check, 3a-flux: what needs unpublished files, the first version against the second, and the last few counts. Claude Opus 5.6."""
import pandas as pd, numpy as np, hashlib, sys
B='findings/code/gaia-eclipsing-periods-south/data/'; S='runs/sky/step3f/'; p=print
def gb(ra,de):
    r=np.radians; return np.degrees(np.arcsin(np.sin(r(de))*np.sin(r(27.12825))+np.cos(r(de))*np.cos(r(27.12825))*np.cos(r(ra-192.85948))))
t=pd.read_csv(B+'tests3f.csv'); pub=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet')
for n in ('test3f','north3f','bulge3f','agree3f','css3f','dev_disk_f','north3f_dev','dev_bulge_f','dev_css_f','dev_out_f'):
    d=pd.read_parquet(S+n+'.parquet'); k=t[t.set==n]; b=gb(d.ra,d.dec) if 'ra' in d else d.b
    p(n,'drawn',len(d),'in tests3f',len(k),'|b| median all',round(np.median(abs(b)),2),'min',round(abs(b).min(),2),'max',round(abs(b).max(),2),'in file',round(k.b.abs().median(),2) if len(k) else '')
d=pd.read_parquet(S+'test3f.parquet'); R=pd.read_parquet(S+'run-test3f.parquet'); p([c for c in R.columns])
c=t[(t.set=='test3f')&(t.n_asassn>=60)].source_id
f=d[(d.g_mag>=16.75)]; p('test3f G>=16.75',len(f),'curve',f.source_id.isin(c).sum(),'all under',(d.g_mag<16.75).sum(),d[d.g_mag<16.75].source_id.isin(c).sum())
g=pd.concat([pd.read_parquet(S+n+'.parquet') for n in ('test3f','dev_disk_f','agree3f')]); g=g[g.g_mag>=16.75]; c2=t[t.set.isin(['test3f','dev_disk_f','agree3f'])&(t.n_asassn>=60)].source_id; p('all OGLE disk sets G>=16.75',len(g),g.source_id.isin(c2).sum())
Q=pd.read_parquet(S+'run-solve3f.parquet'); 
for col in Q.columns:
    if 'sn' in col.lower(): p('solve3f',col,Q[col].quantile([.05,.1,.25,.5,.75,.9,.95]).round(2).tolist())
p('tests3f own_sn quant',t.own_sn.quantile([.05,.1,.25,.5,.75,.9,.95]).round(2).tolist(),'under 3',(t.own_sn<3).mean())
if 'a_med_g' in Q: p('a_med_g',Q.a_med_g.describe().to_dict())
T=t.set_index('source_id'); wr=t[(t.answer_frozen==True)&(t.right_up_to_two!=1)]; p((wr[['set','source_id','period','asassn_period','their_period']]).to_string())
b=t[(t.set=='test3f')&(t.n_asassn>=60)]; p('test3f crowd >80, >=80',[((m).sum(),(b[m].answer_frozen==True).sum()) for m in (b.crowding>80,b.crowding>=80)])
e=pd.read_csv(B+'errors-test3f.csv'); m=e.merge(t[t.set=='test3f'][['ogle_id','source_id','period','their_period']],on='ogle_id'); p('errors ids ok',len(m),(m.source_id_x==m.source_id_y).all(),'P rel',(m.P/m.period-1).abs().max(),'listed',(m.P_listed/m.their_period-1).abs().max())
o=e[e.status=='ok']; p('period err mine larger',(o.P_err>o.P_ogle_data_err).sum(),'flag',(o.mine_larger.astype(str)=='True').sum(),'time',(o.time_mine_larger.astype(str)=='True').sum())
l=pd.read_csv(B+'times-look3f.csv'); q=l[l.set=='test3f']; p('time mine larger by budget',(np.hypot(q.epoch_error_min,q.carried_min)>q.ogle_min).sum()); y=(l.cycles.abs()*l.P/365.25); p('carry >5 yr',(y>5).sum(),'max',y.max(),'median',y.median(),'<=528')
z=l.z_T.abs()
# first version against second
import os
for v in ('runs/sky/step3/public.parquet',)+tuple(sys.argv[1:]):
    p(v,hashlib.sha256(open(v,'rb').read()).hexdigest()); a=pd.read_parquet(v).sort_values('source_id').reset_index(drop=True); s=pub[pub.part=='3a'].reset_index(drop=True)
    p('  cols only in second',[x for x in s if x not in a],'only first',[x for x in a if x not in s],len(a),len(s)); bad=[]
    for k in a.columns:
        if k in s:
            x,y=a[k],s[k]; same=(x.isna().to_numpy()&y.isna().to_numpy())|(x.astype(object).where(x.notna(),None).to_numpy()==y.astype(object).where(y.notna(),None).to_numpy())
            if not same.all(): bad.append((k,(~same).sum()))
    p('  differing columns',bad)
