"""Bundle check, 3a-flux: numbers from the table (Parquet), CSV v Parquet, first version v second. Claude Opus 5.6. Run from the repo root."""
import pandas as pd, numpy as np, hashlib, io, gzip
D='runs/sky/deposit3/gaia-dr4-eclipsing-periods-south'; B='findings/code/gaia-eclipsing-periods-south/'
t=pd.read_parquet(D+'.parquet'); c=pd.read_csv(D+'.csv.gz')
print('rows',len(t),'cols',len(t.columns),'sorted',t.source_id.is_monotonic_increasing,'unique',t.source_id.is_unique, 'same cols',list(t.columns)==list(c.columns))
fp={l.split()[1].strip('*'):l.split()[0] for l in open(B+'table.sha256')}
for e in ('.parquet','.csv.gz'): print(e, hashlib.sha256(open(D+e,'rb').read()).hexdigest()==fp[(D+e).split('/')[-1]])
for k in t.columns:
    a,b=t[k],c[k]; na,nb=a.isna().to_numpy(),b.isna().to_numpy()
    if (na!=nb).any(): print('BLANKS differ',k,(na!=nb).sum())
    m=~(na|nb)
    if a.dtype==object or str(a.dtype) in('str','string'): 
        if (a[m].astype(str).to_numpy()!=b[m].astype(str).to_numpy()).any(): print('DIFF',k)
    else:
        x=a[m].astype(float).to_numpy(); y=b[m].astype(float).to_numpy(); d=np.abs(x-y)
        print(f'  {k}: max abs {d.max():.2g} max rel {np.max(d/np.maximum(np.abs(x),1e-300)):.2g}')
ans=t.answer.isin(['witness','joint']); F=t[t.part=='3a-flux']; A=F[ans]; T=t[t.part=='3a']; TA=T[ans]
p=print
p('3a',len(T),TA.shape[0],T.answer.value_counts().to_dict(),'flux',len(F),len(A),F.answer.value_counts().to_dict(),F.apart.value_counts().to_dict())
p('all answers',ans.sum()); p('G',F.g_mag.min(),F.g_mag.max(),'dec max',F.dec.max(),'<16.5',(F.g_mag<16.5).sum(),(F.g_mag>=16.5).sum())
p('odds sums',(A.p_binary*A.p_two).sum(),(A.p_binary*A.p_right).sum(),'not binary',(1-A.p_binary).sum(),'pbin>.9,poth>.5',(F.p_binary>.9).all(),(F.p_other>.5).all())
n=F.n_asassn.fillna(0); p('no readings',(n==0).sum(),'1-59',((n>0)&(n<60)).sum(),'>=60',(n>=60).sum(),'median visits',n[n>=60].median(),'under 1000',((n>=60)&(n<1000)).sum())
p('no answer n_gaia',F[F.apart=='no answer'].n_gaia.unique(),'n_asassn',F[F.apart=='no answer'].n_asassn.unique(),'answers min visits',A.n_asassn.min(), 'nan n_asassn',F.n_asassn.isna().sum())
C=F[n>=60]; ca=C.answer!='set apart'; p('crowd null with curve',C.crowding.isna().sum())
for lo,hi in((-1,20),(20,50),(50,80),(80,101)):
    for nm,m in (('(]',(C.crowding>lo)&(C.crowding<=hi)),('[)',(C.crowding>=lo)&(C.crowding<hi))): p('  yield',nm,lo,hi,m.sum(),(m&ca).sum(),round((m&ca).sum()/m.sum(),3))
r=np.radians; # galactic latitude
b=np.degrees(np.arcsin(np.sin(r(F.dec))*np.sin(r(27.12825))+np.cos(r(F.dec))*np.cos(r(27.12825))*np.cos(r(F.ra-192.85948))))
fa=F.answer!='set apart'; p('b<5',(abs(b)<5).sum(),((abs(b)<5)&fa).sum(),'beyond',(abs(b)>=5).sum(),((abs(b)>=5)&fa).sum())
w=A[A.answer=='witness']; j=A[A.answer=='joint']
p('witness >20',(w.period>20).sum(),'>40 answers',(A.period>40).sum(),'witness>40',(w.period>40).sum(),'max',A.period.max(),'<1',(A.period<1).sum())
nt=A[A.test_set.isna()]; p('witness share',len(w)/len(A),'ratio<1.3',(w.gaia_ratio<1.3).mean(),'blend>1.5 witness',(w.blend_excess>1.5).sum(),w[w.blend_excess>1.5].gaia_corr.min())
p('3a rule touch',((TA.answer=='witness')&(TA.blend_excess>1.5)&(TA.gaia_corr<.5)).sum(),'3a gaia_corr null in witness',TA[TA.answer=='witness'].gaia_corr.isna().sum(),'3a w corr<.5',(TA[TA.answer=='witness'].gaia_corr<.5).sum(),'flux',((w.blend_excess>1.5)&(w.gaia_corr<.5)).sum())
p('joint agrees',j.asassn_agrees.all(),j.p_two.unique(),w.p_two.unique(),'joint blend>1.5',(j.blend_excess>1.5).sum())
p('gaia_inside<=1',(A.gaia_inside<=1).sum(),(TA.gaia_inside<=1).sum(),'crowd>50',(A.crowding>50).sum(),(A.crowding<=50).sum(),(A.crowding>80).sum(),'med',A.crowding.median(),'3a',TA.crowding.median(),(TA.crowding>50).sum())
p('rel perr',(A.period_error/A.period).median(),'epoch min',(A.epoch_error*1440).quantile([.25,.5,.75]).tolist())
fl=np.hypot(A.epoch_error,.0011*A.period)*1440; p('epoch_error with floor median',fl.median(),'floor',(.0011*A.period*1440).median())
p('period med',A.period.median(),'>=8',(A.period>=8).sum(),'>=20',(A.period>=20).sum())
for nm,Q in (('flux',A),('3a w',TA[TA.answer=='witness']),('3a j',TA[TA.answer=='joint'])):
    q=Q[(Q.ephemeris=='ok')&(Q.p_two>.9)]; k=np.round((2461771.5-q.epoch_bjd_tdb)/q.period); s=np.hypot(q.epoch_error,k*q.period_error)*1440; f=np.sqrt(s**2+(.0011*q.period*1440)**2)
    p('2027',nm,len(q),s.median(),s.quantile(.9),'with floor',f.median(),f.quantile(.9),'period share of var',((k*q.period_error*1440)**2/f**2).median())
for nm,Q in(('flux',A),('3a',TA),('whole',t[ans])):
    s=Q.epoch_other_bjd_tdb.notna(); p(nm,'ephem',Q.ephemeris.value_counts().to_dict(),'one dip',(Q.one_dip_a_cycle==True).sum(),'second',s.sum(),'ecc',(s&((Q.other_phase-.5).abs()>.02)).sum(),'other no err',(s&Q.epoch_other_error.isna()).sum(),'near_day',(Q.near_day==True).sum(),'corr',Q.epoch_period_corr.abs().median(),Q.epoch_period_corr.abs().max())
od=A[A.one_dip_a_cycle==True]; p('one dip p_right<=half',(od.p_right<=od.p_two/2+1e-9).all(),'dips empty',od.epoch_other_bjd_tdb.isna().all())
ta=t[ans]; p('n perioderr',ta.period_error.notna().sum())
def rel(f,g):
    x=f/g
    return ((abs(x-1)<.002)|(abs(x/2-1)<.002)|(abs(x*2-1)<.002))
p('test_set',t.groupby('part').test_set.value_counts().to_dict())
# who had them
def who(Q,fn,r10=None,atl=True):
    L=pd.read_csv(B+'data/'+fn); L=L[L.period>0]
    if r10: 
        E=pd.read_csv(B+'data/'+r10); E=E[E.period>0].assign(source='r10'); L=pd.concat([L,E])
    M=L.merge(Q[['source_id','period','gaia_period']].rename(columns={'period':'P'}),on='source_id'); M['ok']=rel(M.period,M.P)
    g=M.groupby('source').agg(st=('source_id','nunique')); g['ok']=M[M.ok].groupby('source').source_id.nunique(); 
    had=set(M.source_id); two=set(M[M.ok].source_id); q=Q.assign(o=rel(Q.period,Q.gaia_period)); q=q[~q.source_id.isin(two)]
    new=q[~q.o]; 
    only=[i for i,x in M.groupby('source_id').source.agg(set).items() if x<= {'gaiadr3','vsx: Gaia DR3'}]
    return g.fillna(0).astype(int).to_dict('index'),dict(any=len(had),two=len(two),nobody=len(q),nolist=len(Q)-len(had),dr4own=int(q.o.sum()),new=len(new),share=len(new)/len(Q),exp2=(new.p_binary*new.p_two).sum(),expx=(new.p_binary*new.p_right).sum(),onlyDR3=len(only))
p('answers not test',len(nt)); p(who(nt,'lists3f.csv')); p('r10',who(nt,'lists3f.csv','lists3f-r10.csv')[1])
L=pd.read_csv(B+'data/lists3f.csv'); L=L[L.source_id.isin(F.source_id)]; p('all1444 stars',L.groupby('list').source_id.nunique().to_dict(),L.groupby('source').source_id.nunique().to_dict(),'dups',L.duplicated().sum())
n3=TA[TA.test_set.isna()&(TA.p_two>.9)]; p('3a',len(n3),who(n3,'lists.csv'))
# first part key numbers on part 3a
p('3a >0.9',(TA.p_two>.9).sum(),TA[TA.p_two>.9].answer.value_counts().to_dict(),'G<12.5',(TA.g_mag<12.5).sum(),'cap',((TA.answer=='joint')&(TA.p_two>=.97-1e-9)).sum(), 'whole>0.9',(t.p_two>.9).sum())
p('3a sums',(TA.p_binary*TA.p_two).sum(),(TA.p_binary*TA.p_right).sum(),(1-TA.p_binary).sum(),'south',(T.dec<-28).sum(),((T.dec<-28)&(T.answer!='set apart')).sum())
p('3a per',TA.period.quantile([.1,.5,.9]).tolist(),(TA.period>20).sum(),(TA.period>40).sum(),(TA.period<1).sum(),(TA.period>60).sum(),TA.period.max(),'P>20 w',((TA.period>20)&(TA.answer=='witness')).sum())
p('3a eph',(TA.period_error/TA.period).median(),(TA.epoch_error*1440).quantile([.25,.5,.75]).tolist(),'visits',T.n_asassn[T.n_asassn>=60].median())
x=TA.period/TA.gaia_period; p('3a gaia right up to two',rel(TA.period,TA.gaia_period).mean(),'flux',rel(A.period,A.gaia_period).mean())
