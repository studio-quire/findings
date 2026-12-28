import pandas as pd, numpy as np, sys
sys.path.insert(0,'../../sky')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import newp as N; from load import load
T=pd.read_parquet('step2/table.parquet').set_index('source_id'); OUT='../../sky/review-page2-o56-1227/'
G=load('lc/step2-solve')
def draw(jobs,fn,cols=6):
    rows=int(np.ceil(len(jobs)/cols));f,ax=plt.subplots(rows*2,cols,figsize=(3.1*cols,4.2*rows),squeeze=False)
    for k,(i,P1,P2,lab) in enumerate(jobs):
        r=T.loc[i];a=N.join(G.get(i),np.load(f'ztf/{i}.npz')['a']);t=a[:,0]+2455197.5-r.epoch_bjd_tdb;z=a[:,3]>=10;g=a[:,3]==0
        for j,P in enumerate((P1,P2)):
            b=ax[k//cols*2+j,k%cols];ph=(t/P+.25)%1;b.plot(ph[z],a[z,1],'.',ms=1.5,c='.6');b.plot(ph[g],a[g,1],'.',ms=5,c='C1');lo,hi=np.percentile(a[:,1],[1,99.8]);h=hi-lo;b.set_ylim(hi+.1*h,lo-.1*h);b.set_title(f'{("found","other")[j]} {P:.4f} '+(lab if j else str(i)),fontsize=7)
    f.tight_layout();f.savefig(OUT+fn,dpi=75);plt.close(f)
c=T[(np.minimum(T.other_phase,1-T.other_phase)<.05)&(T.found_in=='solve')&(T.answer=='witness')].sample(12,random_state=3)
draw([(i,r.period,2*r.period,f'(2x) phase {r.other_phase:.3f} G{r.g_mag:.1f}') for i,r in c.iterrows()],'close.png')
import io,contextlib,runpy
buf=io.StringIO()
bad=pd.read_csv(OUT+'bad.csv')
draw([(int(r.source_id),r.period,r.P,f'{r.src} x{r.r:.2f}') for r in bad.itertuples()],'disagree.png',7)
from step2_test import lead,flattened
rows=[]
yes=lambda q,g:N.witness(q,g)
for r in bad.itertuples():
    i=int(r.source_id);z=np.load(f'ztf/{i}.npz')['a'];l,fit=lead(flattened(z,r.period),r.period,r.P,.003)
    rows.append((i,r.src,r.P,r.period,r.r,round(l,1)))
print(pd.DataFrame(rows,columns='id src survey found ratio ztf_lead'.split()).round(4).to_string())
