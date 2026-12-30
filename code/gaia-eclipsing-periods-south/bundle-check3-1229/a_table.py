"""Bundle check, part 1: the table's numbers from the published Parquet (own code). Claude Opus 5.6"""
import numpy as np, pandas as pd, hashlib, gzip, io, sys
D='runs/sky/deposit3/gaia-dr4-eclipsing-periods-south'
t=pd.read_parquet(D+'.parquet'); print(t.dtypes.to_string()); print(t.head(3).T.to_string())
for e in ('.parquet','.csv.gz'): print(e, hashlib.sha256(open(D+e,'rb').read()).hexdigest())
c=pd.read_csv(D+'.csv.gz',float_precision='round_trip',dtype={'source_id':'int64'})
print('cols same',list(c.columns)==list(t.columns),'rows',len(c),len(t),'ids',(c.source_id.values==t.source_id.values).all())
for k in t.columns[1:]:
    a,b=t[k],c[k]; na=(a.isna()|(a.astype(str)=='')).values; nb=b.isna().values
    if (na!=nb).any(): print('  EMPTY DIFF',k,na.sum(),nb.sum())
    m=~na&~nb
    if a.dtype.kind in 'fiu' : d=np.abs(a[m].astype(float).values-b[m].astype(float).values); rel=d/np.maximum(np.abs(a[m].astype(float).values),1e-300); print(f'  {k:22s} max abs {d.max():.2e} max rel {rel.max():.2e}')
    else:
        av=a[m].map(lambda x:str(int(x)) if isinstance(x,(bool,np.bool_)) else str(x)); bv=b[m].map(lambda x:str(int(x)) if isinstance(x,(float,int,np.floating,np.integer,bool)) else str(x)); print(f'  {k:22s} unequal {(av.values!=bv.values).sum()}')
raw=list(io.TextIOWrapper(gzip.open(D+'.csv.gz'),encoding='utf8',newline='')); print(raw[0].strip()); print(raw[1].strip()); print('CR' if '\r' in raw[1] else 'LF')
A=t[t.answer!='set apart'].copy(); S=A[A.p_two>.9]; W=A[A.answer=='witness']; J=A[A.answer=='joint']; X=t[t.answer=='set apart']
print('\n#table', t.answer.value_counts().to_dict(), X.apart.value_counts().to_dict(), 'sorted unique',t.source_id.is_monotonic_increasing and t.source_id.is_unique)
so=t.dec<-28; print('south',so.sum(),(so&(t.answer!='set apart')).sum(),'north',(~so).sum(),(~so&(t.answer!='set apart')).sum(),'south G max',t.g_mag[so].max(),'north G max',t.g_mag[~so].max(), 'dec nearest', t.dec[so].max(), t.dec[~so].min())
print('p_binary min',t.p_binary.min(),'p_other min',t.p_other.min())
n=X[X.apart=='no ASAS-SN answer']; print('no answer visits max',n.n_asassn.max(),'G<9',(n.g_mag<9).sum(),'all apart G<9',(X.g_mag<9).sum(),'period given among apart',X.period.notna().sum())
h=X[X.apart.str.startswith('heavy')]; print('blend_excess in heavy min',h.blend_excess.min(),'said',h.gaia_says.value_counts().to_dict(),'; joint<200 max',X[X.apart.str.startswith('joint')].n_asassn.max(),'joint kept min',J.n_asassn.min(),'witness kept min visits',W.n_asassn.min(),'witness blends',(W.blend_excess>1.5).sum(),'joint blends',(J.blend_excess>1.5).sum())
print('G<12.5 answers',(A.g_mag<12.5).sum(),'sure',len(S),len(S)/len(A),S.answer.value_counts().to_dict(),'cap',(J.p_two>=.97-1e-9).sum(),'under',(J.p_two<.97-1e-9).sum(),'under not agree',((J.p_two<.97-1e-9)&(J.asassn_agrees==False)).sum(),'agree',(J.asassn_agrees==True).sum())
print('expected',(A.p_binary*A.p_two).sum(),(A.p_binary*A.p_right).sum(),'not bin',(1-A.p_binary).sum(),(1-A.p_binary).mean())
print('p_two witness',W.p_two.unique()[:5]); jb=J[J.p_two<.97-1e-9]; print('8/17:',np.abs(jb.p_right/jb.p_two-8/17).max(),'cap p_right',J[J.p_two>=.97-1e-9].p_right.describe()[['min','mean','max']].to_dict(),'below max',jb.p_right.max())
od=A[A.one_dip_a_cycle==True]; w1=od[od.answer=='witness']; print('one dip',len(od),len(w1),np.abs(w1.p_right-w1.p_two/2).max(), od.g_mag.describe()[['min','max']].to_dict())
from numpy import radians as R
b=np.degrees(np.arcsin(np.sin(R(A.dec))*np.sin(R(27.12825))+np.cos(R(A.dec))*np.cos(R(27.12825))*np.cos(R(A.ra-192.85948)))); A['b']=b
A['GB']=pd.cut(A.g_mag,[0,12.5,14,15,16.01],right=False); A['LB']=pd.cut(b.abs(),[0,10,30,91],right=False); print(A.groupby(['GB','LB'],observed=True).p_two.agg(['size','mean']))
r=A.period/A.gaia_period; e=lambda v:(r/v-1).abs()<.002
own,tw,ha,tt,th=e(1),e(2),e(.5),e(2/3),e(1.5); oth=np.zeros(len(A),bool)
for p in range(1,7):
    for q in range(1,7): oth|=e(p/q)
oth&=~(own|tw|ha|tt|th); da=(1/A.period-1/A.gaia_period).abs(); day=np.zeros(len(A),bool)
for k in (1,2,3,4): day|=((da-k*1.0027379).abs()<.1/365.25)|((2*da-k*1.0027379).abs()<.1/365.25)
oneday={}
for k in(1,2,3,4):
  for u in (1.0,1.0027379): oneday[k,u]=((da-k*u).abs()<1/4500).sum()
sv=(A.p_two>.9)
for nme,m in dict(own=own,twice=tw,half=ha,twothirds=tt,threehalves=th,other=oth,day_any=day,day_only=day&~(own|tw|ha|tt|th|oth),none=~(own|tw|ha|tt|th|oth|day)).items(): print(' rel',nme,m.sum(),(m&sv).sum())
print('  day k,unit',oneday)
A['rel2']=own|tw|ha; print('right up to two after all',A.rel2.mean(),'1-p_other',(1-A.p_other).mean(),'sum',A.rel2.sum())
P=A.period; print('period quantiles',P.quantile([.1,.5,.9]).tolist(),'>20',(P>20).sum(),'<1',(P<1).sum(),'>40',(P>40).sum(),'>60',(P>60).sum(),'max/min',P.max(),P.min(),'W>20',(W.period>20).sum(),'W>40',(W.period>40).sum(),'J>40',(J.period>40).sum(),'W>60',(W.period>60).sum(),'>40 sure',(S.period>40).sum(),'gaia<1: all',(t.gaia_period<1).mean(),'answered',(A.gaia_period<1).mean())
print('ephem',A.ephemeris.value_counts(dropna=False).to_dict(),'period_error',A.period_error.notna().sum(),'epoch',A.epoch_bjd_tdb.notna().sum(), A[~A.ephemeris.isin(['ok','one dip unseen'])][['source_id','answer','p_two','ephemeris','period','epoch_error']].to_string())
E=A[A.epoch_bjd_tdb.notna()]; ec=E[E.other_phase.notna()]
print('second',len(ec),'ecc',((ec.other_phase-.5).abs()>.02).sum(),'other err empty',(E.epoch_other_bjd_tdb.notna()&E.epoch_other_error.isna()).sum(),'corr',E.epoch_period_corr.abs().median(),E.epoch_period_corr.abs().max(),'rel err',(E.period_error/E.period).median(),'min',(E.epoch_error*1440).quantile([.25,.5,.75]).tolist())
print('other = deeper + phase*P max diff min',((ec.epoch_other_bjd_tdb-ec.epoch_bjd_tdb-ec.other_phase*ec.period)*1440).abs().max(),'phase range',ec.other_phase.min(),ec.other_phase.max(),'depth>=other',(ec.depth>=ec.depth_other).mean(),'depth<=0',(E.depth<=0).sum(),(E.depth_other<=0).sum(),'depth na',E.depth.isna().sum(),E.depth_other.isna().sum())
for rt in('witness','joint'):
  for nm2,df in(('all',E),('sure+ok',E[(E.p_two>.9)&(E.ephemeris=='ok')])):
    v=df[df.answer==rt]; k=((2461771.5-v.epoch_bjd_tdb)/v.period).round(); s=np.hypot(v.epoch_error,k*v.period_error)*1440; print('  2027',rt,nm2,len(v),s.median(),s.quantile(.9))
print('crowding',A.crowding.median(),(A.crowding>50).sum(),'na',A.crowding.isna().sum(),'visits median >=60',t.n_asassn[t.n_asassn>=60].median(),'n>=60',(t.n_asassn>=60).sum(),'near_day',(A.near_day==True).sum(), 'check near_day',sum((A.period/k-1).abs().lt(.003).sum() for k in (1,2,3)))
N=A[A.test_set.isna()|(A.test_set=='')]; nw=N[N.answer=='witness']; print('nontest',len(N),'yes',(N.gaia_says=='yes').mean(),'ratio<1.3 nontest wit',(nw.gaia_ratio<1.3).mean(),'all wit',(W.gaia_ratio<1.3).mean(),'test wit',(W[W.test_set.fillna('')!=''].gaia_ratio<1.3).mean(),'sure nontest',((N.p_two>.9)).sum(),'witness says',W.gaia_says.value_counts().to_dict(),J.gaia_says.value_counts().to_dict(),'min ratio W',W.gaia_ratio.min())
print('test_set',t.test_set.value_counts().to_dict(),'gaps',(A.gap_asassn>.05).sum())
ag=((J.period/J.asassn_period-1).abs()<.005)|((J.period/J.asassn_period-2).abs()<.01)|((J.period/J.asassn_period-.5).abs()<.0025); print('asassn_agrees recomputed differs',(ag!=(J.asassn_agrees==True)).sum(),'witness: period/asassn 1,.5,2',((W.period/W.asassn_period-1).abs()<.005).sum(),((W.period/W.asassn_period-2).abs()<.01).sum(),((W.period/W.asassn_period-.5).abs()<.003).sum())
print('asassn_agrees in witness',W.asassn_agrees.value_counts(dropna=False).to_dict()); print('apart columns filled',[k for k in X if (X[k].notna()&(X[k].astype(str)!='')).any()])
L=pd.read_csv('findings/code/gaia-eclipsing-periods-south/data/lists.csv',dtype={'source_id':'int64'}); print('\n#lists',len(L),L.source.value_counts().to_dict(),'ids not in table',(~L.source_id.isin(t.source_id)).sum(),'sep max',L.sep.max(),'dup',L.duplicated().sum())
u2=lambda a,b:((a/b-1).abs()<.002)|((2*a/b-1).abs()<.002)|((a/b/2-1).abs()<.002)
Q=N[N.p_two>.9]; M=L.merge(Q[['source_id','period','gaia_period','dec','answer','g_mag']],on='source_id',suffixes=('','_f')); M['hit']=u2(M.period,M.period_f); M['dr4']=u2(M.period,M.gaia_period)
for s,g in M.groupby('source'): h=g.groupby('source_id').hit.any(); print('  ',s,len(h),h.sum(),h.mean())
h=M.groupby('source_id').hit.any(); print('any',len(h),'hit',h.sum(),'none hit',len(Q)-h.sum(),(len(Q)-h.sum())/len(Q),'no list',len(Q)-len(h)); nob=Q[~Q.source_id.isin(h[h].index)]; own4=u2(nob.period,nob.gaia_period); new=nob[~own4]; print('DR4s own',own4.sum(),'new',len(new),len(new)/len(Q),(new.p_binary*new.p_two).sum(),(new.p_binary*new.p_right).sum())
g=M[M.source=='vsx: another survey'].groupby('source_id').agg(hit=('hit','any'),dr4=('dr4','any'),dec=('dec','first')); print('vsx other',len(g),g.hit.mean(),'Gaia wrong',(~g.dr4).sum(),g.hit[~g.dr4].mean(),'south',(g.dec<-28).sum(),g.hit[g.dec<-28].mean(),'north',(g.dec>=-28).sum(),g.hit[g.dec>=-28].mean())
g=M[M.source.isin(['asassn','vsx: ASAS-SN'])].groupby('source_id').hit.any(); print('asassn both',len(g),g.mean()); g=M[M.source=='atlas: a class'].groupby('source_id').agg(hit=('hit','any'),dec=('dec','first')); print('atlas south',(g.dec<-28).sum(),'north',(g.dec>=-28).sum())
T=pd.read_csv('findings/code/gaia-eclipsing-periods-south/data/tests.csv',dtype={'source_id':'int64'},low_memory=False); cs=T[(T.set=='css3')&(T.g_mag<16)]; m=L[L.source.str.startswith('vsx')].merge(cs[['source_id','their_period']],on='source_id'); m['same']=(m.period/m.their_period-1).abs()<.002; m['two']=u2(m.period,m.their_period); print('css3 in table',cs.source_id.isin(t.source_id).sum(),'of',len(cs),'VSX same period',m[m.same].source_id.nunique(),'up to two',m[m.two].source_id.nunique())
