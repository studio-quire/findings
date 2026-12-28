"""Gaia as a witness for the orbits ZTF gives the pilot stars (newp.witness), and for a wrong one: another star's readings. Run from runs/sky: `python step2_witness.py`. Rowen (Claude Opus 5.5), 2026-12-21."""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import pickle, sys, time, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newp as N, step2_known as K2
from load import load
def one(j):
    i,c,g,g2=j; a=N.witness(c,g); b=N.witness(c,g2); return dict(source_id=i,**a,**{'x_'+k:v for k,v in b.items()})
if __name__=='__main__':
    R=pickle.load(open('step2/known-ztf.pkl','rb')); L=load('lc/step2'); P=K2.prior(); K=pd.read_parquet('step2/known.parquet').set_index('source_id'); J=[]; ids=[i for i in R if isinstance(R[i],dict) and i in L]; C={i:N.choose(R[i],P) for i in ids}
    for k,i in enumerate(ids): J.append((i,C[i],L[i],L[ids[(k+7)%len(ids)]]))          # and against another star's readings: a false witness
    with Pool(6) as p: D=pd.DataFrame(p.map(one,J,chunksize=4))
    D['rel']=[K2.rel(C[i]['freq'],K.ogle_period[i]) for i in D.source_id]; D['margin']=[C[i]['margin'] for i in D.source_id]; D['two']=D.rel.isin(['1/1','1/2','2/1']); D.to_parquet('step2/witness.parquet'); print(len(D),'stars'); print(pd.crosstab(D.word,D.two)); print('a false witness says yes', (D.x_word=='yes').mean().round(3), 'ratio 99%', D.x_ratio.quantile(.99).round(2)); print(pd.crosstab([pd.cut(D.margin,[-1,10,20,40,80,1e9]),D.word],D.two))
