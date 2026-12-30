"""Own look at the eclipse times' tail: does the second eclipse's distance from the first differ between OGLE-IV (2010-20) and my table (2014-26)?
Apsidal motion moves the two eclipses opposite ways; a wrong period or clock moves both alike. Own fit: Gaussian dips at fixed period, own widths."""
import os,sys,numpy as np,pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0,'sky'); 
R='runs/sky/step3/'
o=pd.read_parquet(R+'ogle-check-test3.parquet'); e=pd.read_parquet(R+'ephem-test3.parquet'); r=pd.read_parquet(R+'run-test3.parquet')[['source_id','sigma1','sigma2']]
s=pd.read_parquet(R+'test3.parquet'); D=o.merge(e,on='source_id').merge(r,on='source_id')
sep=np.minimum(D.e_gap,1-D.e_gap); D['one']=(sep<.05)|(sep<2*(D.sigma1+D.sigma2)); D['ecc']=((D.e_gap-.5).abs()>.02)&~D.one
D['tl']=D.z_T.abs()>3; ok=D.z_T.notna()
D['cls']=np.where(D.one,'one',np.where(D.ecc,'ecc','rest')); print(D[ok].groupby('cls').tl.agg(['size','sum','mean']))
print('nan z_T',(~ok).sum(),'median |dt|',D.dt_min.median())
os.chdir('runs/sky'); import step2_ephem as E, newp as N
from asassn_read import read
pos=pd.read_parquet('table-public.parquet',columns=['source_id','ra','dec']); D=D.merge(pos,on='source_id')
def ph(t,y,w,g,T0,P,gap,s1,s2):
  """offsets of both dips (cycles) from T0 and T0+gap*P; amplitudes/levels free by linear solve"""
  x=(t-T0)/P; ng=g.max()+1
  def mod(q):
    u=(x-q[0]+.5)%1-.5; v=(x-gap-q[1]+.5)%1-.5
    A=np.c_[np.exp(-.5*(u/(s1*1))**2),np.exp(-.5*(v/(s2*1))**2),np.eye(ng)[g]]; sw=np.sqrt(w); c=np.linalg.lstsq(A*sw[:,None],y*sw,rcond=None)[0]; return (y-A@c)*sw
  f=least_squares(mod,[0,0],bounds=([-.03,-.03],[.03,.03]),x_scale=[s1,s2],loss='linear')
  chi=max((mod(f.x)**2).mean(),1); C=np.linalg.pinv(f.jac.T@f.jac)*chi; return f.x[0],f.x[1],np.sqrt(C[0,0]),np.sqrt(C[1,1])
out=[]
for d in D[(~D.one)&ok].itertuples():
  if not(d.cls=='ecc' or d.tl): continue
  P,T0=d.P,d.e_epoch; prim=d.e_primary; s1,s2=(d.sigma1,d.sigma2) if prim==1 else (d.sigma2,d.sigma1)
  f=[x for x in os.listdir('ogle_phot') if x.startswith(d.ogle_id)]
  a=np.loadtxt('ogle_phot/'+f[0]); t=E.bjd(a[:,0],d.ra,d.dec); y=a[:,1]-np.median(a[:,1])
  try:
    O=ph(t,y,1/np.maximum(a[:,2],.003)**2,np.zeros(len(t),int),T0,P,d.e_gap,s1,s2)
    z,_=read(f'asassn/v3/{d.source_id}.csv'); z=z[z[:,2]<.4]; g=np.unique(z[:,3],return_inverse=True)[1]
    late=z[:,0]>np.median(z[:,0]); 
    S=ph(z[:,0],z[:,1],1/z[:,2]**2,g,T0,P,d.e_gap,s1,s2)
  except Exception as x: print(d.ogle_id,repr(x)); continue
  dsep=(O[1]-O[0])-(S[1]-S[0]); es=np.sqrt(O[2]**2+O[3]**2+S[2]**2+S[3]**2)
  out.append(dict(ogle=d.ogle_id,cls=d.cls,tl=d.tl,P=P,gap=d.e_gap,zT=d.z_T,dt=d.dt_min,O1=O[0]*P*1440,O2=O[1]*P*1440,S1=S[0]*P*1440,S2=S[1]*P*1440,dsep=dsep*P*1440,esep=es*P*1440,want=-2*d.dt_min,zsep=dsep/es,G=d.g_mag))
X=pd.DataFrame(out); X.to_csv('../../sky/review-page3-o56-1229/e_tail2.csv',index=False); print(X[X.tl].round(2).to_string())
print(X.assign(big=X.zsep.abs()>3,vbig=X.zsep.abs()>5).groupby(['cls','tl'])[['big','vbig']].agg(['sum','size']))
X['z_apsidal']=(X.dsep-X.want)/X.esep
Y=X[X.tl]; print(Y[['ogle','cls','P','gap','zT','dt','dsep','want','esep','zsep','z_apsidal']].round(2).to_string())
s=np.sign(X.dsep)==np.sign(X.want); print('sign as apsidal motion:',s.groupby([X.cls,X.tl]).agg(['sum','size']))
print('able to tell (esep<|dt|):',(Y.esep<Y.dt.abs()).sum(),'of',len(Y)); k=Y[Y.esep<Y.dt.abs()]; print(k.assign(big=(k.zsep.abs()>3)&(np.sign(k.dsep)==np.sign(k.want))).groupby('cls').big.agg(['sum','size']))
