"""Bundle check: the first two parts' main counts on the third version's file, own code. Claude Opus 5.6.
(Their sets and tests files are byte-identical to the published version's, whose numbers two earlier bundle checks recomputed; here the table's.)"""
import numpy as np, pandas as pd
P=print; t=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet'); S=t[t.set_apart_before.notna()]
for p in ('3a','3a-flux'):
    A=t[t.part==p]; X=S[S.set_apart_before.str.startswith(p+':')]; allr=pd.concat([A,X]); s=A[A.p_two>.9]; P('\n',p,len(A),len(X),A.answer.value_counts().to_dict(),X.set_apart_before.value_counts().to_dict())
    so=allr.dec<-28; P('south stars/answered',int(so.sum()),int((A.dec<-28).sum()),'north',int((~so).sum()),int((A.dec>=-28).sum())); P('over .9',len(s),s.answer.value_counts().to_dict(),'exp',(A.p_binary*A.p_two).sum(),(A.p_binary*A.p_right).sum(),'not',(1-A.p_binary).sum())
    P('G<9 set apart',int((X.g_mag<9).sum()),'answers <12.5',int((A.g_mag<12.5).sum()),'crowd med/>50',A.crowding.median(),int((A.crowding>50).sum()),'>20d',int((A.period>20).sum()),'>40',int((A.period>40).sum()),'<1',int((A.period<1).sum()),'>40&>.9',int((s.period>40).sum()),'max',A.period.max())
    e=A[A.other_phase.notna()]; P('2nd eclipse',len(e),'ecc',int(((e.other_phase-.5).abs()>.02).sum()),'one dip',int(A.one_dip_a_cycle.sum()),'witness>20',int(((A.answer=='witness')&(A.period>20)).sum()),'witness>40',int(((A.answer=='witness')&(A.period>40)).sum()))
    P('epoch err med min',(A.epoch_error*1440).median(),'rel P err',(A.period_error/A.period).median(),'n_asassn med >=60',allr.n_asassn[allr.n_asassn>=60].median(),'curves',int((allr.n_asassn>=60).sum()),'zero visits',int((allr.n_asassn.fillna(0)==0).sum()),'mean 1-p_other',(1-A.p_other).mean())
    o=A[(A.ephemeris=='ok')&(A.p_two>.9)]; T=2461771.5; fl=.0011*o.period if p=='3a-flux' else 0
    c=np.round((2461770.5-o.epoch_bjd_tdb)/o.period); er=np.sqrt(o.epoch_error**2+(c*o.period_error)**2+fl**2)*1440; P('end of 2027 error min',er.groupby(o.answer).quantile([.5,.9]).round(1).to_dict(),'all',er.median(),er.quantile(.9))
    r=A.period/A.gaia_period; k=lambda q:np.abs(r/q-1)<2e-3; P('ratios',{n:int(k(q).sum()) for n,q in (('own',1),('2',2),('1/2',.5),('2/3',2/3),('3/2',1.5))})
    j=A[A.answer=='joint']; P('joint cap/under/agree',int((j.p_two>=.9699).sum()),int((j.p_two<.9699).sum()),int(j.asassn_agrees.sum()),'under&not agree',int(((j.p_two<.9699)&(j.asassn_agrees==False)).sum()),'test',A.test_set.notna().sum(), s.test_set.isna().sum())
P('timed brighter?'); P('all rows pbinary min',t.p_binary.min(),'p_other min',t.p_other.min())
