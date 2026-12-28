"""Which of a period, its half and its double, from both telescopes (newp.settle), for the pilot stars Gaia bears out. After step2_witness.py; from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import pickle, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newp as N, step2_known as K2
from load import load
def one(j):
    i,c,g,z,P,o=j; s,S=N.settle(c,g,z,P); C=S['cand']; near=lambda F: C[np.abs(C[:,1]-F)<1./S['span']*1.5]; dof=max(S['n']-10,10); sc=max(C[0,0]/dof,1.); at=near(1/o); return dict(source_id=i,P=1/s['freq'],share=s['share'],half=s['half'],double=s['double'],d1=s['d1'],d2=s['d2'],e1=s['e1'],e2=s['e2'],rel=K2.rel(s['freq'],o),first=K2.rel(c['freq'],o),dchi=((at[0,0]-near(s['freq'])[0,0])/sc if len(at) else np.nan),n=S['n'])
if __name__=='__main__':
    R=pickle.load(open('step2/known-ztf.pkl','rb')); L=load('lc/step2'); P=K2.prior(); K=pd.read_parquet('step2/known.parquet').set_index('source_id'); W=pd.read_parquet('step2/witness.parquet'); J=[(i,N.choose(R[i],P),L[i],np.load(f'ztf/{i}.npz')['a'],P,K.ogle_period[i]) for i in W.source_id[W.ratio>1.1]]
    with Pool(6) as p: D=pd.DataFrame(p.map(one,J,chunksize=4))
    D=D.join(K[['ogle_id','gaia_class','g_mag','ogle_period']],on='source_id'); L2=pd.read_parquet('labels.parquet',columns=['source_id','d1','d2','epochs']).rename(columns=dict(d1='O1',d2='O2')); D=D.merge(L2,on='source_id'); D.to_parquet('step2/settle.parquet'); print(len(D)); print('ZTF alone', D['first'].value_counts().to_dict()); print('both', D.rel.value_counts().to_dict()); x=D[~D.rel.isin(['1/1'])].sort_values('dchi',ascending=False); print(x[['ogle_id','gaia_class','ogle_period','P','rel','dchi','share','d1','e1','d2','e2','O1','O2','epochs','n']].round(3).to_string(index=False)); print('sure (share>.95):', len(D[D.share>.95]), 'right by OGLE', (D.rel[D.share>.95]=='1/1').mean().round(3))
