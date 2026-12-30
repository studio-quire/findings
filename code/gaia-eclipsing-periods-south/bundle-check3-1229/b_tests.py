"""Bundle check, part 2: the tests' numbers from data/tests.csv and data/errors-test.csv. Claude Opus 5.6"""
import numpy as np, pandas as pd
from scipy.stats import beta
B='findings/code/gaia-eclipsing-periods-south/data/'
T=pd.read_csv(B+'tests.csv',dtype={'source_id':'int64'},low_memory=False); print(T.dtypes.to_string())
print(T.groupby(['test','set']).size()); print('css3 G<16',((T.set=='css3')&(T.g_mag<16)).sum()); print(T.groupby(['set','excused']).size().unstack())
print('answer cols',T.answer_3a_frozen.value_counts().to_dict(),T.answer_3a.value_counts().to_dict(), pd.crosstab(T.apart_frozen.fillna('-'),T.apart_now.fillna('-')).to_string())
ag=T[T.set=='agree3']; print('agree3 with ogle_id',ag.ogle_id.notna().sum(),'without',ag.ogle_id.isna().sum())
print('test3 dec max',T[T.set=='test3'].dec.max(),'G max',T[T.set=='test3'].g_mag.max()); te=T[T.set=='tess3']; print('tess3 bright',(te.g_mag<12.5).sum(),'south',(te.dec<-28).sum())
T=T[(T.set!='css3')|(T.g_mag<16)]
fz=T[T.answer_3a_frozen==True]; R='right_up_to_two'
def cp(k,n): return beta.ppf(.025,k,n-k+1),beta.ppf(.975,k+1,n-k)
W=T[T.route=='witness']; print('witness not frozen answers',(W.answer_3a_frozen!=True).sum(), 'not now',(W.answer_3a!=True).sum())
for s,g in fz.groupby('set'):
    w=g[g.route=='witness']; j=g[(g.route=='joint')]; k=w[w.excused==0]; print(s,'answers',len(g),'wit raw',w[R].sum(),len(w),'kept',k[R].sum(),len(k),'joint',len(j),'excused joint',(j.excused==1).sum())
    if len(j)>=6 and not s.startswith('dev'):
        q=pd.qcut(j.p_two_frozen.rank(method='first'),3,labels=False); print(j.assign(q=q).groupby('q').agg(n=(R,'size'),said2=('p_two_frozen','mean'),two=(R,'mean'),k2=(R,'sum'),saidr=('p_right_frozen','mean'),r=('right','mean'),kr=('right','sum')).round(4).to_string())
w=W[W.set.isin(['test3','tess3'])]; print('pooled',w[R].sum(),len(w),w[R].mean(),cp(w[R].sum(),len(w)),'excused',(w.excused==1).sum())
O=['test3','tess3','agree3','css3']; wo=W[W.set.isin(O)]; print('outside bulge',wo[R].sum(),len(wo),'stars',wo.source_id.nunique()); d=wo[wo.source_id.duplicated(keep=False)].sort_values('source_id'); print(d[['set','source_id','period','their_period',R,'right','excused']].to_string())
print('raw misses incl bulge',(W[W.test!='development'][R]==0).sum(),W[(W.test!='development')&(W[R]==0)][['set','source_id','g_mag','period','their_period','excused','why']].to_string())
lat=lambda x:np.degrees(np.arcsin(np.sin(np.radians(x.dec))*np.sin(np.radians(27.12825))+np.cos(np.radians(x.dec))*np.cos(np.radians(27.12825))*np.cos(np.radians(x.ra-192.85948))))
for n,m in {'crowd>50':wo.crowding>50,'|b|>10':lat(wo).abs()>=10,'>20':wo.period>20,'>40':wo.period>40,'<1':wo.period<1}.items(): print('  ',n,m.sum(),wo[m][R].sum())
print('  witness G range',wo.g_mag.min(),wo.g_mag.max(),'below 9',(wo.g_mag<9).sum())
allo=fz[fz.set.isin(O)]; print('Gaia yes share outside bulge',(allo.route=='witness').mean(),len(allo),'now',(T[T.set.isin(O)&(T.answer_3a==True)].route=='witness').mean())
br=te[te.g_mag<12.5]; f=br[br.answer_3a_frozen==True]; print('bright',len(br),'answered',len(f),'now',(br.answer_3a==True).sum(),'wit',f[f.route=='witness'][R].sum(),(f.route=='witness').sum())
j=fz[fz.set.isin(['tess3'])&(fz.route=='joint')].copy(); print(j.sort_values('p_two_frozen')[['source_id','g_mag','n_asassn','p_two_frozen',R,'right','excused']].to_string())
j=fz[fz.set.isin(['test3','tess3'])&(fz.route=='joint')]; 
def low(p,k):
    x=np.array([1.]); 
    for q in p: x=np.convolve(x,[1-q,q])
    return x[:k+1].sum()
print('45:',len(j),j.p_two_frozen.sum(),j[R].sum(),low(j.p_two_frozen,j[R].sum()),j.p_right_frozen.sum(),j.right.sum(),low(j.p_right_frozen,j.right.sum()))
jn=T[T.set.isin(O)&(T.route=='joint')&(T.answer_3a==True)]; cap=jn.p_two_table>=.97-1e-9
print('56:',len(jn),'cap',cap.sum(),jn[cap][R].sum(),jn[cap].right.sum(),jn[cap].p_right_table.mean(),jn[cap].p_right_frozen.mean(),'below',(~cap).sum(),jn[~cap][R].sum(),jn[~cap].p_two_table.mean(),jn[~cap].right.sum(),'sum said',jn.p_two_table.sum(),jn[R].sum(),'8/17 CI',cp(8,17)); print(jn.groupby('asassn_agrees')[R].agg(['size','sum'])); print(jn[~cap].groupby('asassn_agrees')[R].agg(['size','sum']))
few=fz[(fz.route=='joint')&(fz.n_asassn<200)]; print('under 200:',few.groupby('set')[R].agg(['size','sum']).to_string(),len(few),few[R].sum())
fz3=T[(T.route=='joint')&(T.answer_3a_frozen==True)&(T.answer_3a!=True)]; print('dropped',fz3.apart_now.value_counts().to_dict())
o=W[W.one_dip_a_cycle==1]; print('one dip:',o.groupby('set').right.agg(['size','sum']).to_string(),'all',len(o),o.right.sum(),'said frozen',o.p_right_frozen.mean(),'by scope tests outside',o[o.set.isin(O)].right.agg(['size','sum']).tolist(),'said',o[o.set.isin(O)].p_right_frozen.mean())
t3=W[W.set=='test3']; k=t3[t3.excused==0]; print('test3 exactly: said',t3.p_right_frozen.mean(),'table',t3.p_right_table.mean(),'found',t3.right.mean(),t3.right.sum(),'kept said',k.p_right_frozen.mean(),'found',k.right.mean())
tw=W[W.set=='tess3']; r=tw.period/tw.their_period; print('tess3 twice',((r/2-1).abs()<.005).sum(),'half',((r*2-1).abs()<.005).sum(),tw.relation.value_counts().to_dict())
dv=T[T.test=='development']; print(dv.groupby('set').agg(n=('source_id','size'),gmin=('g_mag','min'),gmax=('g_mag','max'),decmin=('dec','min'))); print(dv[dv.route=='witness'].groupby('set')[R].agg(['size','sum'])); print('dev total',len(dv),dv.source_id.nunique())
lg=dv[(dv.route=='witness')&(dv.asassn_period>=20)]; print('dev wit asassn_period>=20',len(lg),lg[R].sum(),lg.groupby('set')[R].agg(['size','sum']).to_string())
hb=dv[(dv.apart_frozen.fillna('').str.startswith('heavy'))]; print('dev heavy',len(hb),hb[R].sum()); 
na=dv[(dv.apart_frozen.fillna('').str.startswith('no'))]; print('dev no answer',len(na),'said',na.p_two_frozen.mean(),'found',na[R].mean(),na.groupby('set').agg(n=(R,'size'),s=('p_two_frozen','mean'),f=(R,'mean')).to_string())
u=((T.period/T.their_period-1).abs()<.002)|((T.period/T.their_period-2).abs()<.004)|((T.period/T.their_period-.5).abs()<.001); print('right_up_to_two vs simple 0.2% test differs',(u!=(T[R]==1)).sum()); print(T[u!=(T[R]==1)][['set','route','period','their_period',R]].head(12).to_string())
dd=((T.period-T.their_period).abs()*1900/T.their_period**2); x=(dd<.25); print('own rule 1/4 cycle in 1900 d (no print rounding): right differs',(x!=(T.right==1)).sum())
X=pd.read_csv(B+'errors-test.csv',dtype={'source_id':'int64'}); print('\n#errors',len(X),X.status.value_counts().to_dict(),X.route.value_counts().to_dict())
z=lambda v:(v.notna().sum(),v.abs().median(),(v.dropna().abs()>2).mean(),(v.dropna().abs()>3).mean())
print('P',z(X.z_P),'T',z(X.z_T)); [print(q,z(g.z_P),z(g.z_T)) for q,g in X.groupby('route')]
print('n_ogle',X.n_ogle.median(),'span',X.span_ogle.median(),'dt',X.dt_min.median()); b=X[X.z_T.abs()>3]; oc=X.one_dip_a_cycle==1; ec=~oc&((X.other_phase-.5).abs()>.02); T2=X.z_T.notna()
print('tail',len(b),'one-dip',(b.one_dip_a_cycle==1).sum(),(oc&T2).sum(),'ecc',(ec&(X.z_T.abs()>3)).sum(),(ec&T2).sum(),'rest',((~oc&~ec)&(X.z_T.abs()>3)).sum(),((~oc&~ec)&T2).sum())
e=X[ec&(X.z_T.abs()>3)]; print(e[['ogle_id','P','dt_min','dt_err_min','z_T','cycles','other_phase']].to_string()); print('all 27 |dt|',b.dt_min.abs().min(),b.dt_min.abs().max())
c=(X.cycles*X.P).abs()/365.25; print('carry',c.median(),c.quantile(.9),'ecc misses carry',(e.cycles*e.P).abs().div(365.25).median())
zP=(X.P_ogle_data-X.P)/np.hypot(X.P_err,X.P_ogle_data_err); print('z_P recomputed, max diff',np.nanmax((zP.abs()-X.z_P.abs()).abs())); zT=X.dt_min/X.dt_err_min; print('z_T recomputed',np.nanmax((zT.abs()-X.z_T.abs()).abs()))
s3=T[(T.set=='test3')&(T.answer_3a==True)&(T[R]==1)]; f3=T[(T.set=='test3')&(T.answer_3a_frozen==True)&(T[R]==1)]; print('test3 answers right up to two: table',len(s3),'frozen',len(f3),'errors-test ids same',set(X.source_id)==set(s3.source_id),set(X.source_id)==set(f3.source_id))
