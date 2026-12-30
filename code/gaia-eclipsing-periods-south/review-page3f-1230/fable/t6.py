import pandas as pd, numpy as np
from scipy.optimize import minimize
D=pd.read_csv('sky/review-page3f-1230/fable/pooled-times.csv')
T=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',dtype={'source_id':str})
D=D.merge(T[['ogle_id','set','crowding','blend_excess']],on=['ogle_id','set'],how='left')
def q(z): z=np.abs(np.asarray(z,float)); return f'n {len(z)} med {np.median(z):.2f} >2 {np.mean(z>2)*100:.1f}% >3 {np.mean(z>3)*100:.1f}% q90 {np.quantile(z,.9):.2f}'
for cl,cm in [('crowd<=50',D.crowding<=50),('crowd>50',D.crowding>50)]:
    for lab,m in [('epoch share>.5',D.fe>.5),('carry share>.5',D.fc>.5),('ogle share>.5',D.fo>.5)]: print(cl,lab,q(D[cm&m].z_T))
    g=D[cm]
    def nll(x,nu=3):
        v=(np.exp(x[0])*g.dt_err_min.values)**2+np.exp(x[1])**2; return np.sum(.5*np.log(v)+(nu+1)/2*np.log1p(g.dt_min.values**2/v/nu))
    r=minimize(nll,[0.,0.],method='Nelder-Mead'); r1=minimize(lambda x:nll([x[0],-20]),[0.],method='Nelder-Mead')
    print('  factor+floor',np.round(np.exp(r.x),2),'nll',round(r.fun,2),'| factor only',np.round(np.exp(r1.x),2),round(r1.fun,2))
    print('  median stated combined err (min)',round(g.dt_err_min.median(),1),'median |dt|',round(g.dt_min.abs().median(),1),'median Te',round(g.Te.median(),2))
# what the solve stars' stated epoch errors are by crowding
t=pd.read_parquet('runs/sky/step3/public-v2.parquet'); f=t[(t.part=='3a-flux')&(t.answer!='set apart')]
print(f.groupby(pd.cut(f.crowding,[-1,20,50,80,101]),observed=True).epoch_error.median()*1440)
# logistic-ish: |z|>3 vs crowding within sets excluding bulge
g=D[~D.set.str.contains('bulge')]; print('disk sets only:'); 
for d,h in g.groupby(pd.cut(g.crowding,[-1,20,50,80,101]),observed=True): print('  ',d,q(h.z_T))
