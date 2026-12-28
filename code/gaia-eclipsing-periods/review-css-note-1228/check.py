# Claude Opus 5.6, independent recount for the Catalina note. Run from runs/sky.
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
def sexa(x):
    p=[float(v) for v in x.strip().lstrip('+-').split()]; v=p[0]+p[1]/60+p[2]/3600
    return -v if x.strip()[0]=='-' else v
def unit(ra,de):
    ra,de=np.radians(ra),np.radians(de); return np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]
SPAN=1900.
def read(p):
    A=pd.read_csv(p,sep='\t',comment='#',dtype=str); A=A[A.CRTS.str.match(r'^J\d',na=False)].copy()
    c=unit(15*A.RAJ2000.map(sexa).values,A.DEJ2000.map(sexa).values); A['P']=pd.to_numeric(A.Per,errors='coerce'); return A.reset_index(drop=True),c
E=pd.read_parquet('step2/solve.parquet'); print('solve',len(E)); E=E[E.g_mag>=12.5].reset_index(drop=True); ce=unit(E.ra.values,E.dec.values)
T=pd.read_parquet('deposit2/gaia-dr4-eclipsing-periods.parquet').set_index('source_id'); print(T.columns.tolist(), T.found_in.value_counts().to_dict())
S=pd.read_parquet('step2/css.parquet'); print(S.css_list.value_counts().to_dict(),S.css_class.value_counts().to_dict(),'G',S.g_mag.min(),S.g_mag.max())
taken=set(pd.concat([pd.read_parquet(f'step2/{t}.parquet').source_id for t in('outside','tess')]))
near=lambda a,b,k:abs(1/a-k/b)<.25/SPAN
for f in('css2014','sss2017','sss2017-ecl'):
    A,c=read(f'css/{f}.tsv')
    L=cKDTree(c).query_ball_point(ce,3.5/206265)   # every pair, not only the nearest
    i=np.array([a for a,l in enumerate(L) for _ in l],int); j=np.array([b for l in L for b in l],int); sep=2*np.arcsin(np.linalg.norm(ce[i]-c[j],axis=1)/2)*206265
    D=pd.DataFrame(dict(sid=E.source_id.values[i],g=E.g_mag.values[i],pg=E.period.values[i],pc=A.P.values[j],Cl=A.Cl.str.strip().values[j],id=A.CRTS.values[j],V=A['<Vmag>'].values[j],sep=sep))
    D['other']=~(near(D.pg,D.pc,1)|near(D.pg,D.pc,2)|near(D.pg,D.pc,.5)); D['taken']=D.sid.isin(taken); D['incss']=D.sid.isin(set(S.source_id))
    for r in(2,3): d=D[D.sep<r]; print(f,'classes',A.Cl.str.strip().value_counts().to_dict(),'<',r,'"',len(d),d.sid.nunique(),'draw',(d.other&~d.taken).sum(),'in css',(d.other&~d.taken&d.incss).sum())
    if f!='css2014':
        D=D.join(T[['period','p_two','p_right','found_in','gaia_says']],on='sid'); D['cyc']=abs(1/D.period-1/D.pc)*SPAN
        pd.set_option('display.width',300,'display.max_columns',30,'display.precision',7); print(D.to_string())
# the other binary-like classes of the 2014 list (14 ELL, 16 PCEB, 17 EAUP), if fetched
import os
if os.path.exists('../../sky/review-css-note-1228/css2014-other.tsv'):
    A,c=read('../../sky/review-css-note-1228/css2014-other.tsv'); d,j=cKDTree(c).query(ce); m=d<2/206265
    print('2014 other classes',A.Cl.str.strip().value_counts().to_dict()); print(pd.DataFrame(dict(sid=E.source_id[m],pg=E.period[m],pc=A.P.values[j[m]],Cl=A.Cl.values[j[m]],taken=E.source_id[m].isin(taken))).to_string())
