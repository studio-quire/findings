import pandas as pd, numpy as np, json, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',100)
sys.path.insert(0,'../../sky'); from step2_run import odds
from scipy.spatial import cKDTree
O=json.load(open('step2/odds-test.json'))
T=pd.read_parquet('step2/table.parquet');A=T[T.answer.isin(['witness','joint'])].reset_index(drop=True)
P=pd.read_parquet('table-public.parquet',columns=['source_id','ra','dec','g_mag','period','p_binary','p_other'])
P=P[P.ra.notna()&P.dec.notna()].reset_index(drop=True)
X=lambda R:np.c_[np.cos(np.radians(R.dec))*np.cos(np.radians(R.ra)),np.cos(np.radians(R.dec))*np.sin(np.radians(R.ra)),np.sin(np.radians(R.dec))]
tr=cKDTree(X(P)); L=tr.query_ball_point(X(A),np.radians(20/3600)); rows=[]
for i,l in enumerate(L):
    for j in l:
        if P.source_id[j]!=A.source_id[i]:
            d=np.degrees(np.linalg.norm(X(P.iloc[[j]])-X(A.iloc[[i]])))*3600; rows.append((d,i,j))
D=pd.DataFrame(rows,columns=['sep','i','j']);D['f']=A.period.to_numpy()[D.i];D['np']=P.period.to_numpy()[D.j];D['gp']=A.gaia_period.to_numpy()[D.i];D['G']=A.g_mag.to_numpy()[D.i];D['nG']=P.g_mag.to_numpy()[D.j];D['po']=P.p_other.to_numpy()[D.j];D['ans']=A.answer.to_numpy()[D.i];D['two']=A.p_two.to_numpy()[D.i];D['id']=A.source_id.to_numpy()[D.i]
r=D.f/D.np;D['same']=(np.abs(r-1)<.001)|(np.abs(2*r-1)<.001)|(np.abs(r/2-1)<.001)
print('neighbour EBs in DR4 within 20":',len(D));print(D.groupby(pd.cut(D.sep,[0,1,2,3,5,10,20])).same.agg(['size','sum']));print(D[D.same].sort_values('sep').round(4).to_string())
# close pairs of eclipses: histogram of other_phase and test accuracy
x=np.minimum(A.other_phase,1-A.other_phase);print('hist other_phase folded',np.histogram(x.dropna(),[0,.01,.02,.03,.04,.05,.06,.08,.1,.15,.2,.3,.4,.45,.5]))
for sets,n in ((['test'],'test'),(['outside','tess','css'],'outside-tess-css')):
    E=pd.concat([pd.read_parquet(f'step2/ephem-{s}.parquet') for s in sets]);S=pd.read_parquet(f'step2/scored-{n}.parquet').merge(E[['source_id','e_gap','e_alike']],on='source_id',how='left');S['q'],S['qr']=odds(S,O);y=np.minimum(S.e_gap,1-S.e_gap)
    c=S[(y<.05)&(S.q>.9)];print(n,'close & p_two>.9:',len(c),'two',c.two.mean(),'right',c.right.mean(),'said right',c.qr.mean(),c.word_.value_counts().to_dict())
    c=S[(y<.05)];print('   all close',len(c),c.word_.value_counts().to_dict(),'said',c.qr.mean())
R=pd.read_parquet('step2/run-solve.parquet');m=A.merge(R[['source_id','sigma1','sigma2','share','half','double']],on='source_id');x=np.minimum(m.other_phase,1-m.other_phase);c=m[x<.05];sep=np.minimum(c.other_phase,1-c.other_phase);print('sep in units of summed sigma (phase)',(sep/(c.sigma1+c.sigma2)).describe().round(2).to_dict(), 'p_right',c.p_right.mean(),'share',c.share.describe().round(3).to_dict())
