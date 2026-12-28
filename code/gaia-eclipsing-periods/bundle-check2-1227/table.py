"""Bundle check, part 2: the page's numbers from the Parquet and lists.csv, my own code. Claude Opus 5.6, 2026-12-27. Run from the repo root."""
import datetime, itertools
import numpy as np, pandas as pd
D='runs/sky/deposit2/gaia-dr4-eclipsing-periods.parquet'; B='findings/code/gaia-eclipsing-periods/data/'
T=pd.read_parquet(D); A=T[T.answer!="can't say"].copy(); S=A[A.p_two>.9]
p=lambda *a: print(*a)
near=lambda x,y,t=.002: np.abs(x/y-1)<t
def two(x,y): return near(x,y)|near(x,y/2)|near(x,2*y)
p('rows',len(T),T.answer.value_counts().to_dict(),'over .9',len(S),len(S)/len(A),S.answer.value_counts().to_dict(),'all witness over .9',(A[A.answer=='witness'].p_two>.9).all())
p('no answer\n',T[T.answer=="can't say"][['source_id','n_ztf','n_gaia']])
p('selection: G',T.g_mag.min(),T.g_mag.max(),'dec',T.dec.min(),'p_binary',T.p_binary.min(),'p_other',T.p_other.min())
p('Gaia readings pct 5,10,50,90,95',np.percentile(T.n_gaia,[5,10,50,90,95]),'share 40-150',T.n_gaia.between(40,150).mean(),'ZTF pct',np.nanpercentile(T.n_ztf,[5,10,50,90,95]))
jo=A[A.answer=='joint']; p('joint n_ztf<60',(jo.n_ztf<60).sum(),(jo.n_ztf<60).sum()/len(A),'ztf_period empty',A.ztf_period.isna().sum(),'rest',(A.ztf_period.isna()&(A.n_ztf>=60)).sum(),'gaia_says empty same',(A.gaia_says.isna()|(A.gaia_says=='')).eq(A.ztf_period.isna()).all())
p('gaia_says by route',pd.crosstab(A.gaia_says.fillna(''),A.answer).to_dict(),'| yes but joint: ztf_period min',jo[jo.gaia_says=='yes'].ztf_period.min(),'| witness ztf_period max',A[A.answer=='witness'].ztf_period.max())
t2=two(A.period,A.gaia_period); p('differs by more than two',(~t2).sum(),'Gaia up to two',t2.sum(),t2.mean(),'over .9',two(S.period,S.gaia_period).mean(),'1-p_other',(1-A.p_other).mean(),(1-S.p_other).mean())
pb=A.p_binary*A.p_two; p('expected',pb.sum(),'with low joint at 10/54/.41',pb.sum()-(1-10/54/.40987)*pb[(A.answer=='joint')&(A.p_two<=.9)].sum())
# galactic latitude from the rotation matrix (ICRS -> galactic), last row
r,d=np.radians(A.ra),np.radians(A.dec); A['b']=np.degrees(np.arcsin(-0.8676661490*np.cos(d)*np.cos(r)-0.1980763734*np.cos(d)*np.sin(r)+0.4559837762*np.sin(d))); S=A[A.p_two>.9]
A['gb']=pd.cut(A.g_mag,[0,16,17.5,18.5,19.5001],right=False); A['bb']=pd.cut(A.b.abs(),[0,10,30,91],right=False); S=A[A.p_two>.9]
p(A.pivot_table(index='gb',columns='bb',values='p_two',observed=True).round(3)); p('faint',(A.g_mag>=16).mean(),'faint and off',((A.g_mag>=16)&(A.b.abs()>=10)).mean())
# relations
q=A.period/A.gaia_period; rel=pd.Series('none',A.index); df=(1/A.period-1/A.gaia_period).abs(); sid=1.0027379; win=.1/365.25
def day(off): 
    m=np.zeros(len(A),bool)
    for k in range(0,5):
        x=(k+off)*sid
        if x>0 and k+off<=4.8: m|=((df-x).abs()<win).values|((2*df-x).abs()<win).values
    return m
ratios=sorted({a/b for a in range(1,7) for b in range(1,7)}); named={'same':1,'twice':2,'half':.5,'two thirds':2/3,'three halves':1.5}
rel[day(0)]='day'
for x in ratios: rel[near(q,x)]='other ratio'
for n,x in named.items(): rel[near(q,x)]=n
p(pd.crosstab(rel,A.p_two>.9,margins=True)); un=rel.isin(['none','day'])
p('day chance, simple ratios out',{o:int((day(o)&un).sum()) for o in (.1,.2,.25,.3,.4,.5,.6,.7,.75,.8,.9)})
oth=[x for x in ratios if x not in named.values()]; p('ratio windows moved',{s:int(np.any([near(q,x*(1+s)) for x in oth],axis=0).sum()) for s in (-.01,-.006,.006,.01)})
# ephemerides
p('flags',A.ephemeris.value_counts().to_dict(),'errors',A.period_error.notna().sum(),'solve with ephemeris',((A.found_in=='solve')&A.period_error.notna()).sum()); c=A.epoch_period_corr.abs(); p('corr median',c.median(),'>.1',(c>.1).sum(),'max',c.max())
G=A[A.ephemeris.isin(['ok','one dip unseen'])]
jd=lambda y,m,d: (datetime.date(y,m,d)-datetime.date(2000,1,1)).days+2451544.5
p('JD of 2028-01-01',jd(2028,1,1),'of 2030-01-01',jd(2030,1,1))
for name,j in (('2027-12-31',jd(2027,12,31)),('2028-01-01',jd(2028,1,1)),('check.py 2462502.5',2462502.5)):
    e=np.hypot(G.epoch_error,np.round((j-G.epoch_bjd_tdb)/G.period)*G.period_error)*1440
    p('  carried to',name,{k:(round(float(v.median()),1),round(float(v.quantile(.9)),1),len(v)) for k,v in e.groupby(G.answer)},'| over .9 only',{k:(round(float(v.median()),1),round(float(v.quantile(.9)),1)) for k,v in e[G.p_two>.9].groupby(G.answer)})
p('epoch years',np.percentile((G.epoch_bjd_tdb-2451544.5)/365.25+2000,[5,50,95]))
p('period range',A.period.min(),A.period.max(),'witness over 20 d',((A.answer=='witness')&(A.period>20)).sum())
one=A[A.one_dip_a_cycle==True]; p('one dip',len(one),(one.p_two>.9).sum(),'other columns empty',one[['epoch_other_bjd_tdb','epoch_other_error','other_phase','other_phase_error','depth_other','depths_alike']].isna().all().all(),'flags',one.ephemeris.value_counts().to_dict())
nd=np.any([near(A.period,k,.003) for k in (1,2,3)],axis=0); p('near_day',nd.sum(),((A.near_day==True)==nd).all(),A[nd].answer.value_counts().to_dict())
jz=A[(A.answer=='joint')&A.ztf_period.notna()]; w=A[A.answer=='witness']
for n,v in (('joint+ztf',jz),('witness',w)): p(' pile',n,[(int(near(v.period,k,.003).sum()),round(sum(int(near(v.period,k*(1+s*.006*m),.003).sum()) for s in(-1,1) for m in(1,2,3))/6,1)) for k in(1,2,3)])
p('joint <=.9',(jo.p_two<=.9).sum(),'joint<.5d',(jo.period<.5).sum(),'n_ztf>=60 share',(T.n_ztf>=60).mean(),(A.n_ztf>=60).mean())
g=A.gap_ztf>.1; well=A.n_ztf>=60; p('gaps',g.sum(),(g&~well).sum(),A[g&~well].answer.value_counts().to_dict(),'well',well.sum(),(g&well).sum(),(g&well&(A.answer=='witness')).sum(),'not filled',(g&well&(A.gap_both>=.1)).sum(),'gap_ztf==1 where n_ztf 0',(A[A.n_ztf==0].gap_ztf==1).all())
p('not binaries',(1-T.p_binary).sum(),(1-T.p_binary).mean())
o=G[(G.one_dip_a_cycle!=True)]; dt=(o.epoch_other_bjd_tdb-o.epoch_bjd_tdb)/o.period; p('other eclipse: after by phase, max mismatch',(dt-o.other_phase).abs().max(),'phase range',o.other_phase.min(),o.other_phase.max(),'| deeper really deeper',(o.depth>=o.depth_other).mean(),'| other_error empty',o.epoch_other_error.isna().sum(),'depth<=0',(A.depth<=0).sum(),(A.depth_other<=0).sum())
p('unseen: depth_other empty',A[A.ephemeris=='one dip unseen'].depth_other.isna().mean(),'n',(A.ephemeris=='one dip unseen').sum())
al=A.depths_alike.astype(object); p('depths_alike values',al.value_counts(dropna=False).to_dict())
p('observer snippet rows',(S.ephemeris.isin(['ok','one dip unseen'])).sum())
# lists
L=pd.read_csv(B+'lists.csv',dtype={'name':str}).merge(A[['source_id','period','gaia_period','p_two','p_right','p_binary','found_in','answer','g_mag','b']].rename(columns={'period':'P'}),on='source_id',how='inner'); p('lists rows',len(L),'columns',list(L.columns)[:7],L.source.value_counts().to_dict())
L['m']=two(L.period,L.P); L['m4']=two(L.period,L.gaia_period); L['same4']=near(L.period,L.gaia_period)
F=S[S.found_in=='solve']; X=L[(L.p_two>.9)&(L.found_in=='solve')]; X2=L[(L.p_two>.9)&(L.found_in!='solve')]; p('solve over .9',len(F),'test 2',len(S)-len(F),'any list',X.source_id.nunique(),'two',X[X.m].source_id.nunique())
p(X.groupby(['source','source_id']).m.any().groupby('source').agg(['size','sum','mean']).round(3))
d3=X[X.source.isin(['gaiadr3'])].groupby('source_id')[['same4','m4','m']].any(); p('DR3 against DR4',d3.mean().round(4).to_dict()); d3=X[X.source.isin(['gaiadr3','vsx: Gaia DR3'])].groupby('source_id')[['same4','m4','m']].any(); p('  with VSX DR3',len(d3),d3.mean().round(4).to_dict())
N=F[~F.source_id.isin(X[X.m].source_id)]; own=two(N.period,N.gaia_period); W=N[~own]; p('nobody',len(N),len(N)/len(F),'no list',(~F.source_id.isin(X.source_id)).sum(),'DR4s own',own.sum(),'new',len(W),len(W)/len(F),'expected',(W.p_binary*W.p_two).sum(),(W.p_binary*W.p_right).sum())
J=['asassn','ztf','vsx: another survey']
def look(x,j): return x[x.source.isin(j)].groupby('source_id').agg(m=('m','any'),m4=('m4','any'),G=('g_mag','first'),b=('b','first'),a=('answer','first'))
def sh(v): return len(v),round(100*v.m.mean(),1)
q=look(X,J); p('look faint',sh(q[q.G>=16]),'off',sh(q[(q.G>=16)&(q.b.abs()>=10)]),'bright',sh(q[q.G<16]),q.groupby('a').m.agg(['size','sum','mean']).to_dict()); f_,b_=q[q.G>=16].m,q[q.G<16].m; p('  2 s.e. of the difference',2*np.sqrt(f_.var()/len(f_)+b_.var()/len(b_)))
i=X[(X.source=='asassn')|((X.source=='vsx: another survey')&~X.name.fillna('').str.startswith('ZTF'))]; q3=look(i,J); p('not on ZTF: faint',sh(q3[q3.G>=16]),'bright',sh(q3[q3.G<16]))
p('like for like',sh(q[~q.m4]),'test 2',sh(look(X2,J)),'test2 where not DR4',sh((lambda z:z[~z.m4])(look(X2,J))),'atlas',sh(look(X,['atlas: a class'])),sh(look(X2,['atlas: a class'])))
