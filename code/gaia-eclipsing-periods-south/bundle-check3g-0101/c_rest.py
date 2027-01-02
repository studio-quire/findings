"""Bundle check: lists, the rerun, stability tables, the edge pool, p_gaia. Claude Opus 5.6, 2027-01-02."""
import numpy as np, pandas as pd
P=print; B='findings/code/gaia-eclipsing-periods-south/'; R='runs/sky/step3g/'
t=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet'); g=t[t.part=='gaia alone'].copy(); a=g[g.answer=='gaia alone']; o=a[a.p_two>.9]
x=pd.read_csv(B+'data/tests3g.csv')
up=lambda p,q,t=2e-3:(np.abs(p/q-1)<t)|(np.abs(p/q/2-1)<t)|(np.abs(2*p/q-1)<t)
P('== lists'); L=pd.read_csv(B+'data/lists3g.csv'); P(len(L),L.source_id.nunique(),'not in target',(~L.source_id.isin(g.source_id)).sum(),L.groupby(['list','source']).size().to_dict())
n=o[o.test_set.isna()]; M=L.merge(n[['source_id','period','gaia_period','p_binary','p_two','p_right','dec','g_mag']],on='source_id',suffixes=('_l','')); M=M[M.period_l>0]
M['same']=np.abs(M.period_l/M.period-1)<2e-3; M['up']=up(M.period_l,M.period); P('offered non-test',len(n))
P(M.groupby('source').agg(stars=('source_id','nunique')).assign(same=M[M.same].groupby('source').source_id.nunique(),up=M[M.up].groupby('source').source_id.nunique()).to_string())
had=set(M[M.up].source_id); new=n[~n.source_id.isin(had)]; P('any',M.source_id.nunique(),'up',len(had),'new',len(new),len(new)/len(n),'DR4 own',int(up(new.period,new.gaia_period).sum()),'exp',(new.p_binary*new.p_two).sum(),(new.p_binary*new.p_right).sum()); 
P('new by place',pd.Series(np.select([new.dec.isna(),new.dec<-28,new.g_mag>=19.5],['nopos','south','faintN'],'brightN')).value_counts().to_dict()); P('GDR3 EB rows equal VSX DR3 copies?')
P('\n== G 19.50 northerners'); q=g[(g.dec>=-28)&(g.g_mag>=19.495)&(g.g_mag<19.505)]; P(len(q),q.g_mag.value_counts().to_dict()); tb=pd.read_parquet(R+'table.parquet'); P(list(tb.columns)); tt=tb.set_index('source_id').loc[g[(g.dec>=-28)&(g.g_mag==19.5)].source_id]; P(tt[[c for c in tt.columns if c in('g_mag','ng','p_two')]].to_string()[:1500])
P('north dec exactly -28?',int((g.dec==-28).sum()))
P('\n== rerun'); rr=pd.read_parquet('runs/sky/step3/gaia-rerun.parquet'); old=pd.read_parquet(R+'table-0101-before-rerun.parquet').set_index('source_id'); nw=tb.set_index('source_id'); P(len(rr),rr.source_id.duplicated().sum(),rr.readings.value_counts().to_dict())
both=old.index; P('same stars',set(old.index)==set(nw.index)); ob,nb=old,nw.loc[old.index]; per=lambda d:d.period
ch=~((ob.period==nb.period)|(ob.period.isna()&nb.period.isna())); rel=np.abs(ob.period/nb.period-1)
P('G<17 stars',int((nb.g_mag<17).sum()),'rows changed anywhere outside rerun',int((ch&~ch.index.isin(rr.source_id)).sum()))
mv=ch&~(rel<1e-3); P('moved period >0.1%',int(mv.sum())); st=ob.ng==0; P('stale ng0',int(st.sum()), 'stale all G<17',bool((nb.g_mag[st]<17).all()),'ng now',nb.ng[st].min(),nb.ng[st].max(), 'answers',int(nb.answer[st].sum()),'offered',int((nb.p_two[st&nb.answer]>.9).sum()),'own',int(nb.dr4same[st].sum()))
mm=mv&~st; P('moved among non-stale',int(mm.sum()),'up to two',int(up(ob.period[mm],nb.period[mm]).sum())); P('answer status changed non-stale',pd.crosstab(ob.answer[~st],nb.answer[~st]).to_dict('index'))
for c in ob.columns:
    if 'read' in c or 'from' in c or 'copy' in c or c=='run': P(c,ob[c].value_counts().to_dict(),nb[c].value_counts().to_dict())
O=ob.answer&(ob.p_two>=.9); N=nb.answer&(nb.p_two>=.9); rs=pd.Series(both.isin(rr.source_id),both)
P('offered within G<17 nonstale before/after',int((O&rs&~st).sum()),int((N&rs&~st).sum()),'left',int((O&~N).sum()),'came in nonstale',int((N&~O&~st).sum()),'kept same period',int((O&N&rs&~mv).sum()),'kept moved',int((O&N&rs&mv).sum()), 'stale in',int((N&st).sum()),'all before/after',int(O.sum()),int(N.sum()),int(ob.answer.sum()),int(nb.answer.sum()))
import glob
P('\n== edge pool, table against the test'); e=x[x.set=='pool_edge'].merge(nb.reset_index()[['source_id','period','answer','dr4same','p_two','g_mag']],on='source_id',suffixes=('','_t')); P('edge stars in target',len(e)); d=(np.abs(e.period/e.period_t-1)<1e-4)|(e.period.isna()&e.period_t.isna()); P('same period',int(d.sum()),'answer same',int((e.answer==e.answer_t).sum()),'p_two same',int((np.abs(e.p_two-e.p_two_t)<1e-4).sum())); P(e[~d][['period','period_t','answer','answer_t']].to_string())
e2=x[x.set=='pool_edge'].merge(ob.reset_index()[['source_id','period','ng']],on='source_id',suffixes=('','_o')); d=(np.abs(e2.period/e2.period_o-1)<1e-3)|(e2.period.isna()&e2.period_o.isna()); P('before: differed',int((~d).sum()),'of them stale',int((e2.ng_o[~d]==0).sum()))
P('\n== edge pool in the plane'); h=x[(x.set=='pool_edge')&x.answer&~x.theirs].merge(g[['source_id','ra','dec']],on='source_id',how='left'); P('answers',len(h),'in target',h.ra.notna().sum())
r_,d_=np.radians(h.ra),np.radians(h.dec); h['b']=np.degrees(np.arcsin(np.sin(d_)*np.sin(np.radians(27.12825))+np.cos(d_)*np.cos(np.radians(27.12825))*np.cos(r_-np.radians(192.85948))))
from scipy.optimize import brentq
for nm,z in (('|b|<10',h[h.b.abs()<10]),('|b|<10.5..15',h[h.b.abs()<15]),('b any target',h[h.b.notna()])):
    m=z[(z.p_two>=.15)&(z.p_two<.9)]; l=np.log(m.p_two/(1-m.p_two)); f=lambda c:(1/(1+np.exp(-l-c))).sum()-m.two.sum(); c=brentq(f,-5,5); p=1/(1+np.exp(-l-c)); k=z[(z.p_two>=.15)&(z.p_two<.5)]; P(nm,len(z),'middle',len(m),round(c,2),round((p*(1-p)).sum()**-.5,2),'| .15-.5',int(k.two.sum()),len(k),round(k.p_two.mean(),3))
P('\n== edge misses, OGLE readings'); m=x[(x.test=='the test')&x.answer&~x.two&~x.theirs]; 
for s,z in m.groupby('set'): P(s,len(z),'own_n quantiles',z.own_n.quantile([0,.05,.1]).tolist(),{k:int(((z.lead.abs()<k)|z.lead.isna()|(z.own_n<40)).sum()) for k in (5,10,20,25,30,50)})
P('\n== p gaia right'); ap=pd.read_parquet(R+'scored-fresh-apart.parquet'); P(list(ap.columns)); 
s=ap[ap.dr4same] if 'dr4same' in ap else ap
pc=[c for c in s.columns if 'dr4_right' in c]; P(len(s),pc); tx=x.set_index('source_id'); s=s.assign(ag=s.source_id.map(tx.agreeing),st=s.source_id.map(tx.set)); P(s.groupby('st')[pc+['ag']].mean().round(3).to_string(), s[pc+['ag']].mean().round(3).to_dict())
P('\n== stability files'); S={k:pd.read_parquet(R+f'stability-{k}.parquet') for k in ('bright','stale','faint','table','fresh')}
for k,z in S.items(): P(k,len(z),'dup in file',int(z.source_id.duplicated().sum()))
al=pd.concat([S[k].assign(s=k) for k in ('bright','stale','faint','table')]); vc=al.source_id.value_counts(); dd=al[al.source_id.isin(vc[vc>1].index)]; P('across sets repeated',int((vc>1).sum()),dd.groupby('source_id').s.apply(lambda v:'+'.join(v)).value_counts().to_dict())
cs=[c for c in S['bright'].columns if c.startswith('period')]; z=S['stale'].merge(S['bright'],on='source_id',suffixes=('','_b')); P('stale vs bright runs equal',[int(((z[c]==z[c+'_b'])|(z[c].isna()&z[c+'_b'].isna())).sum()) for c in cs],len(z))
A=al.drop_duplicates('source_id').set_index('source_id'); P('answers covered',int(a.source_id.isin(A.index).sum()),len(a),'stability extra (not answers)',int((~A.index.isin(a.source_id)).sum()))
P(S['table'][~S['table'].source_id.isin(a.source_id)].shape)
def cols(A,per,floor):
    J=[A[f'route_{k}'].eq('joint') for k in range(4)]; rs=sum((J[k]&(np.abs(A[f'period_{k}']/per-1)<1e-3)).astype(int) for k in (1,2,3)); rt=sum((J[k]&up(A[f'period_{k}'],per)).astype(int) for k in (1,2,3))
    C=np.stack([np.where(J[k]&A[f'chi_{k}'].notna(),A[f'chi_{k}'],1e9) for k in range(4)],1); b=C.argmin(1); i=np.arange(len(A)); pb=np.stack([A[f'period_{k}'] for k in range(4)],1)[i,b]; cb=C[i,b]; dc=(A.chi_0-cb)*(A.n_0-10)/cb
    return rs,rt,(b>0)&~up(pb,per)&(dc>3)&((A.chi_0-cb)>floor),dc,A.chi_0-cb
w=a.set_index('source_id'); A=A.loc[w.index]; P('run0 = table',int((np.abs(A.period_0/w.period-1)<1e-4).sum()),int((A.period_0==w.period).sum()))
for fl in (0,.01):
    rs,rt,fb,dc,dd=cols(A,w.period,fl); P('floor',fl,'runs_same differ',int((rs!=w.runs_same).sum()),'runs_two differ',int((rt!=w.runs_two).sum()),'fits differ',int((fb!=w.rerun_fits_better).sum()),'mine',int(fb.sum()),'offered',int(fb[w.p_two>.9].sum()))
    if fl==0: z=fb&~w.rerun_fits_better.astype(bool); P(pd.DataFrame(dict(dc=dc[z],diff=dd[z],chi=A.chi_0[z],n=A.n_0[z],p_two=w.p_two[z])).to_string())
P('ng>=40 rule: none stars ng',g[g.answer=='set apart'][g.apart=='no period from the search'].n_gaia.describe().to_dict())
P('offered answers moved?'); 
