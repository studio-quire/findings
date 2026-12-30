import pandas as pd, numpy as np, json
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
M=json.load(open('runs/sky/step3f/ephem-errors.json')); k,a=M['k'],M['a']; CLOCK=20/86400
print('k,a',k,a)
sets=['test3f','dev_disk_f','dev_bulge_f','agree3f','bulge3f']
L=[]
for s in sets:
    o=pd.read_parquet(f'runs/sky/step3f/ogle-check-{s}.parquet'); o=o[o.status=='ok'].copy(); o['set']=s
    e=pd.read_parquet(f'runs/sky/step3f/ephem-{s}.parquet')[['source_id','e_epoch_error','e_period','e_period_error','e_cycles','e_depth','e_depth_error','e_n','e_flag']]
    S=pd.read_parquet(f'runs/sky/step3f/{s}.parquet')[['source_id','ogle_id']]
    o=o.drop(columns='source_id').merge(S,on='ogle_id',how='left').merge(e,on='source_id',how='left'); assert o.e_epoch_error.notna().all(); L.append(o)
D=pd.concat(L,ignore_index=True); print('rows',len(D),'nan zT',D.z_T.isna().sum()); print(D[D.z_T.astype(float).isna()][['set','ogle_id','dt_min','dt_err_min']]); D=D[D.z_T.astype(float).notna()].reset_index(drop=True)
for c in ['z_T','z_P','dt_min','dt_err_min','cycles','P_err','P']: D[c]=D[c].astype(float)
D['Te']=np.hypot(k*D.e_epoch_error,CLOCK)*1440          # my stated epoch error, min
D['Tc']=np.abs(D.cycles)*D.P_err*1440                    # carried period term
D['Tm']=np.hypot(D.Te,D.Tc); D['To']=np.sqrt(np.maximum(D.dt_err_min**2-D.Tm**2,0))
D['az']=D.z_T.abs()
def q(z): z=np.abs(np.asarray(z,float)); return f'n {len(z)} med {np.median(z):.2f} >2 {np.mean(z>2)*100:.1f}% >3 {np.mean(z>3)*100:.1f}% q90 {np.quantile(z,.9):.2f}'
print('ALL times',q(D.z_T),'| periods',q(D.z_P))
for s in sets: g=D[D.set==s]; print(s,'times',q(g.z_T),'| periods',q(g.z_P),'| dt med',g.dt_min.median().round(2))
print('other four',q(D[D.set!='test3f'].z_T))
for c in [2,3,3.5,4,4.4,4.5,5]: print(c,'caught all',(D.az<c).mean().round(3),'test',(D[D.set=='test3f'].az<c).mean().round(3))
# is test different from the others? Mann-Whitney
from scipy import stats
print('MW test vs others',stats.mannwhitneyu(D[D.set=='test3f'].az,D[D.set!='test3f'].az))
rng=np.random.default_rng(1); bs=[np.median(rng.choice(D.az.values,len(D))) for _ in range(4000)]; print('pooled median boot 95%',np.quantile(bs,[.025,.975]), '-> factor',np.quantile(bs,[.025,.975])/0.6745)
t=D[D.set=='test3f'].az.values; bs=[np.median(rng.choice(t,len(t))) for _ in range(4000)]; print('test median boot 95%',np.quantile(bs,[.025,.975]), 'P(boot median>0.85)',np.mean(np.array(bs)>0.85))
print('Tm>To count by set',D.groupby('set').apply(lambda g:(g.Tm>g.To).sum()).to_dict())
# share of variance
D['fe']=D.Te**2/D.dt_err_min**2; D['fc']=D.Tc**2/D.dt_err_min**2; D['fo']=D.To**2/D.dt_err_min**2
print('median shares of variance: epoch',D.fe.median(),'carry',D.fc.median(),'ogle',D.fo.median())
print('dominant term counts', pd.Series(np.select([ (D.fe>D.fc)&(D.fe>D.fo),(D.fc>D.fo)],['epoch','carry'],'ogle')).value_counts().to_dict())
D['dom']=np.select([ (D.fe>D.fc)&(D.fe>D.fo),(D.fc>D.fo)],['epoch','carry'],'ogle')
for d,g in D.groupby('dom'): print(' dom',d,q(g.z_T))
for lab,m in [('epoch share>.7',D.fe>.7),('carry share>.7',D.fc>.7),('ogle share>.7',D.fo>.7),('ogle share<.1',D.fo<.1)]: print(lab,q(D[m].z_T))
# by size of stated epoch error
D['teq']=pd.qcut(D.Te,4); 
for d,g in D.groupby('teq',observed=True): print(' Te',d,q(g.z_T),'med|dt|',g.dt_min.abs().median().round(1))
D['cq']=pd.qcut(D.cycles.abs()*D.P/365.25,4)
for d,g in D.groupby('cq',observed=True): print(' years carried',d,q(g.z_T))
for d,g in D.groupby('tail'): print(' tail',d,q(g.z_T))
for d,g in D.groupby('m'): print(' m',d,q(g.z_T))
for d,g in D.groupby('best'): print(' best',d,q(g.z_T))
# model fit: var = (f1 Te)^2+(f2 Tc)^2+(f3 To)^2 + s0^2 ; robust: student t nu=3 likelihood
from scipy.optimize import minimize
def nll(x,cols,nu=3):
    v=sum((np.exp(xi)*D[c].values)**2 for xi,c in zip(x,cols))
    if len(x)>len(cols): v=v+np.exp(x[-1])**2
    r2=D.dt_min.values**2/v
    return np.sum(0.5*np.log(v)+(nu+1)/2*np.log1p(r2/nu))
for cols,extra,name in [(['dt_err_min'],0,'one factor'),(['Tm','To'],0,'mine, ogle'),(['Te','Tc','To'],0,'epoch,carry,ogle'),(['dt_err_min'],1,'one factor + floor(min)'),(['Tm','To'],1,'mine,ogle+floor')]:
    best=None
    for st in [0.,.5]:
        r=minimize(nll,[st]*len(cols)+[0.]*extra,args=(cols,),method='Nelder-Mead',options=dict(maxiter=4000,xatol=1e-5,fatol=1e-7))
        if best is None or r.fun<best.fun: best=r
    print(name,'nll',round(best.fun,2),'factors',np.round(np.exp(best.x),3))
# after scaling my epoch error by 1.57 only (as the alternative would): new z
for f in [1.57,2.0]:
    z=D.dt_min/np.sqrt((f*D.Te)**2+D.Tc**2+D.To**2); print('epoch_error x',f,q(z), '| test only',q(z[D.set=='test3f']))
    z=D.dt_min/np.sqrt((f*D.Te)**2+(f*D.Tc)**2+D.To**2); print(' whole my side x',f,q(z))
z=D.dt_min/(1.57*D.dt_err_min); print('all x1.57',q(z))
D.to_csv('sky/review-page3f-1230/fable/pooled-times.csv',index=False)
