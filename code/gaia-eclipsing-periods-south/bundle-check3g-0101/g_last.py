"""Bundle check: the two stars with 40+ G readings and no period; definition variants of rerun_fits_better; development's make-up. Claude Opus 5.6."""
import numpy as np, pandas as pd, glob
P=print; T=pd.read_parquet('runs/sky/step3g/table.parquet').set_index('source_id'); two=[4062275352592538880,5990086610249662208]
P(T.loc[two].T.to_string()); n=T[T.apart=='no period from the search']; P(n.route.value_counts().to_dict())
for f in glob.glob('runs/sky/lc/rest/part-*.csv'):
    d=pd.read_csv(f); d=d[d.source_id.isin(two)]
    if len(d): P(f,list(d.columns)); P(d.head(3).to_string()); bc=[c for c in d.columns if 'band' in c or 'filter' in c]; P(d.groupby(['source_id']+bc).size() if bc else len(d)); num=[c for c in d.columns if d[c].dtype.kind in 'fb']; P(d.groupby(['source_id']+bc)[num].agg(lambda s:s.notna().sum()).to_string())
B='findings/code/gaia-eclipsing-periods-south/data/'
x=pd.read_csv(B+'tests3g.csv'); F=x[(x.test=='fresh')&x.answer&~x.theirs]; D=F.merge(pd.read_csv(B+'stability3g-fresh.csv'),on='source_id'); up=lambda p,q,t=2e-3:(np.abs(p/q-1)<t)|(np.abs(p/q/2-1)<t)|(np.abs(2*p/q-1)<t)
C=np.stack([np.where(D[f'route_{k}'].eq('joint')&D[f'chi_{k}'].notna(),D[f'chi_{k}'],1e9) for k in range(4)],1); b=C.argmin(1); i=np.arange(len(D)); cb=C[i,b]; pb=np.stack([D[f'period_{k}'] for k in range(4)],1)[i,b]
for nm,dof in (('n-10',10),('n',0)):
    for fl in (0,.01):
        dc=(D.chi_0-cb)*(D.n_0-dof)/cb; f=(b>0)&~up(pb,D.period)&(dc>3)&(D.chi_0-cb>fl); z=D[f&D.p_two.between(.5,.9,inclusive='left')]; P('dof',nm,'floor',fl,'fits better',int(f.sum()),'.5-.9:',int(z.two.sum()),len(z)); 
        if fl==0 and dof==10: q=f&(D.chi_0-cb<=.01); P(D[q].assign(dc=dc[q],dchi=(D.chi_0-cb)[q])[['source_id','p_two','two','n_0','chi_0','dc','dchi']].to_string())
d=pd.read_parquet('runs/sky/step3g/dev-rows.parquet'); P(len(d),[c for c in d.columns][:60])
if 'dec' in d: P('dev dec<-28',int((d.dec<-28).sum()),d[d.dec<-28][[c for c in ('set','g_mag','dec') if c in d]].head().to_string())
for c in ('set','sky','kind','from'):
    if c in d: P(c,d[c].value_counts().to_dict())
