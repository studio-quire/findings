"""Bundle check, part 3: the three tests and the errors' test from data/, my own code. Claude Opus 5.6, 2026-12-27. Run from the repo root."""
import numpy as np, pandas as pd
B='findings/code/gaia-eclipsing-periods/data/'; S=pd.read_csv(B+'tests.csv',dtype={'test':str}); p=print
S=S.rename(columns={'right_up_to_two':'t','right':'r','p_two_frozen':'f','p_right_frozen':'fr','p_two_table':'q','p_right_table':'qr'})
p(S.groupby(['test','set']).agg(n=('t','size'),gmin=('g_mag','min'),gmax=('g_mag','max'),exc=('excused','sum')))
P=lambda v:[round(100*float(x),1) for x in v]
def th(x,k):
    x=x.sort_values(k,kind='stable'); n=len(x); r=np.arange(1,n+1); c=np.where(r<=1+(n-1)/3,0,np.where(r<=1+2*(n-1)/3,1,2)); return [x[c==i] for i in range(3)]
for t in '123':
    D=S[S.test==t]; C=D[D.excused==0]; w=C[C.route=='witness']; wr=D[D.route=='witness']; j=C[C.route=='joint']
    p(f'\nTEST {t} scored',len(D),'excused',D.excused.sum(),D[D.excused==1].route.value_counts().to_dict()); p(' witness',P([w.t.mean()]),len(w),'raw',P([wr.t.mean()]),len(wr),'wrong kept',(w.t==0).sum())
    for k,kr in (('f','fr'),('q','qr')):
        h=th(j,k); p(' ',k,'joint',len(j),'said',P(x[k].mean() for x in h),'found',P(x.t.mean() for x in h),'2se pts',P(2*np.sqrt((x[k]*(1-x[k])).sum())/len(x) for x in h),'| all said, found',P([C[k].mean(),C.t.mean()]))
        p('   p_right: witness said, found',P([w[kr].mean(),w.r.mean()]),'joint said',P(x[kr].mean() for x in h),'found',P(x.r.mean() for x in h),'2se',P(2*np.sqrt((x[kr]*(1-x[kr])).sum())/len(x) for x in h))
    lo,hi=j[j.q<=.9],j[j.q>.9]; cap=j[j.q>=.97-1e-9]; be=j[j.q<.97-1e-9]; p('  table odds: <=.9',len(lo),P([lo.q.mean(),lo.t.mean()]),lo.t.sum(),'| >.9',len(hi),hi.t.sum(),'| cap',len(cap),cap.t.sum(),'below',len(be),P([be.q.mean(),be.t.mean()]),be.t.sum(),'<30%',(be.q<.3).sum(),be[be.q<.3].t.sum(),'>70%',(be.q>.7).sum(),be[be.q>.7].t.sum())
    p('  over .9: excused out',P([C[C.q>.9].t.mean(),C[C.q>.9].q.mean()]),(C.q>.9).sum(),C[C.q>.9].t.sum(),'raw',P([D[D.q>.9].t.mean()]),(D.q>.9).sum())
    jr=D[D.route=='joint']
    for n,m in (('filled',(jr.gap_ztf>.1)&(jr.gap_both<.1)),('not',(jr.gap_ztf>.1)&(jr.gap_both>=.1))): x=jr[m]; p('  gap',n,len(x),x.t.sum(),P([x.t.mean(),x.q.mean()]),'n_ztf>=60:',(x.n_ztf>=60).sum())
    gw=D[(D.route=='witness')&(D.gap_ztf>.1)]; p('  witness with gap',len(gw),gw[['source_id','period','their_period','t','gap_ztf','gap_both']].values.tolist()[:2])
C1=S[(S.test=='1')&(S.excused==0)]; j=C1[C1.route=='joint']
for n,x in (('<60',j[j.n_ztf<60]),('>=60',j[j.n_ztf>=60])): h=th(x,'f'); p(n,len(x),'said',P(y.f.mean() for y in h),'found',P(y.t.mean() for y in h),'2se',P(2*np.sqrt((y.f*(1-y.f)).sum())/len(y) for y in h))
C2=S[(S.test=='2')&(S.excused==0)]; j2=C2[C2.route=='joint']; z=j2[j2.n_ztf>=60]; d=z.q.mean()-z.t.mean(); p('test 2 joint with ZTF',len(z),P([z.q.mean(),z.t.mean(),d]),'se',d/(np.sqrt((z.q*(1-z.q)).sum())/len(z)),'plain',d/np.sqrt(z.t.mean()*(1-z.t.mean())/len(z)))
for s in ('tess','outside'): x=j2[j2.set==s]; p(' ',s,len(x),P([x.q.mean(),x.t.mean()]))
be=j2[j2.q<.97-1e-9]; g=np.random.default_rng(56); i=g.integers(0,len(be),(20000,len(be))); r=be.t.values[i].mean(1)/be.q.values[i].mean(1); p('ratio',be.t.mean()/be.q.mean(),np.percentile(r,[2.5,97.5]))
# the capped tie, best and worst order, frozen odds
def worst(j,k,best):
    x=j.assign(o=j.t if not best else -j.t).sort_values([k,'o']); n=len(x); r=np.arange(1,n+1); c=np.where(r<=1+(n-1)/3,0,np.where(r<=1+2*(n-1)/3,1,2)); return P(x[c==1][v].mean() for v in (k,'t'))
p('middle third said, found, with ties misses first / hits first, frozen',worst(j2,'f',False),worst(j2,'f',True))
w2=C2[C2.route=='witness']; p('w2 p_right table',P([w2.qr.mean(),w2.r.mean()]))
for s in ('tess','outside','css'): x=w2[w2.set==s]; m=x[(x.t==1)&(x.r==0)]; p(' ',s,len(x),P([x.qr.mean(),x.r.mean()]),len(m),m.relation.value_counts().to_dict(),'found/their median for double',(m[m.relation=='double'].period/m[m.relation=='double'].their_period).median())
for t in '13': w=S[(S.test==t)&(S.excused==0)&(S.route=='witness')]; p('witness table p_right',t,P([w.qr.mean(),w.r.mean()]))
for t in ('1','2'): x=S[(S.test==t)&(S.excused==0)&(S.one_dip_a_cycle==1)&(S.q>.9)]; p('one dip',t,len(x),x.t.sum(),x.r.sum(),P([x.qr.mean()]))
for t in ('1','development'): x=S[(S.test==t)&(S.excused==0)&(S.route=='witness')&S.share.between(.8,.999)]; p('share .8-.999',t,len(x),P([x.qr.mean(),x.r.mean()]))
x=j[j.period<.5]; a,b=x[x.n_ztf<60],x[x.n_ztf>=60]; p('<.5 d',len(x),len(a),a.t.sum(),len(b),b.t.sum(),P([b.q.mean()])); x=j2[j2.period<.5]; p(' test 2',len(x),P([x.f.mean(),x.q.mean()]),x.t.sum(),x.r.sum())
D2=S[S.test=='2']; x=D2[D2.g_mag>=16]; p('test 2 faint',len(x),x.set.value_counts().to_dict(),x.t.sum(),'excused',x.excused.sum()); o=D2[D2.set=='outside']; p('ASAS-SN brighter than 15',(o.g_mag<15).mean(),'G',o.g_mag.min(),o.g_mag.max())
T=pd.read_parquet('runs/sky/deposit2/gaia-dr4-eclipsing-periods.parquet').set_index('source_id'); y=D2.join(T[['p_two','p_right','period','answer','gap_ztf','one_dip_a_cycle']].add_prefix('T_'),on='source_id'); p('test 2 in the table: missing',y.T_p_two.isna().sum(),'odds differ',(abs(y.T_p_two-y.q)>1e-6).sum(),(abs(y.T_p_right-y.qr)>1e-6).sum(),'period rel diff max',(y.T_period/y.period-1).abs().max(),'route',(y.T_answer!=y.route).sum(),'gap diff max',(y.T_gap_ztf-y.gap_ztf).abs().max()); p(' over .9 by table periods: 627?',(y.T_p_two>.9).sum())
p('other tests in the table',S[S.test.isin(['1','3','development'])].source_id.isin(T.index).sum(),'dup ids',S.source_id.duplicated().sum())
p('3.989 star\n',S[S.source_id==4301121301256137344].T.to_string())
E=pd.read_csv(B+'errors-test.csv'); z=lambda v:(len(v),round(v.abs().median(),3),*P([(v.abs()>2).mean(),(v.abs()>3).mean()]))
p('errors test',E.status.value_counts().to_dict(),'P',z(E.z_P),'T',z(E.z_T),{k:z(v) for k,v in E.groupby('route').z_P},'n_ogle, span',E.n_ogle.median(),E.span_ogle.median())
zp=(E.P-E.P_ogle_data)/np.hypot(E.P_err,E.P_ogle_data_err); p(' z_P rebuilt from the columns, max diff',(zp.abs()-E.z_P.abs()).abs().max(), 'by m',E.m.value_counts().to_dict()); zt=E.dt_min/E.dt_err_min; p(' z_T rebuilt max diff',(zt-E.z_T).abs().max())
P0=E.P_listed; m=E.m; lz=(P0-E.P_ogle_data)/E.P_ogle_data_err; p(' listed against own fit, as is',z(lz),'rel',(P0/E.P_ogle_data-1).abs().median(),' mine/listed',z(E.z_listed),'rounding',(5e-8/P0).median()); p(E[['m','P','P_ogle_data','P_listed']].groupby('m').head(2))
print(np.corrcoef(E.z_P,E.z_T)[0,1])
