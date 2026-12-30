import sys; sys.path.insert(0,'sky/review-step3tests-1228/o56')
import numpy as np, pandas as pd
from scipy.stats import beta
from recompute import *
cwd=os.getcwd()
A=pd.read_parquet('../../sky/review-step3tests-1228/o56/all.parquet'); J=A[(A.route=='joint')]
dv=pd.read_parquet('step3/scored-dev_disk-dev_tess-dev_bulge-dev_bright.parquet'); print('dev sets',dv.groupby(['set','route']).size().to_dict())
ag=lambda X: np.array([any(abs(a*k/p-1)<.005 for k in (.5,1,2)) for a,p in zip(X.ztf_period,X.period)],bool)
J=J.assign(ag=ag(J)); dj=dv[(dv.route=='joint')&~dv.theirs.astype(bool)].assign(); dj['ag']=ag(dj)
c=['source_id','set','g_mag','nz','ztf_chi','ag','two','p_two','period','known','word']
print('joint with under 400 visits\n',J[(J.nz<400)][c].round(3).to_string()); print(dj[dj.nz<400][c].round(3).to_string())
print('by agreement, each set'); print(pd.concat([J,dj]).groupby(['ag','set']).agg(n=('two','size'),two=('two','sum'),said=('p_two','sum'),right=('right','sum'),said_r=('p_right','sum')).round(1).to_string())
X=J[J.set.isin(['test3','tess3','agree3','css3'])]
for a in (True,False):
    x=X[X.ag==a]; t=x[x.two]; print('tests',a,'two',x.two.sum(),len(x),round(lowp(x.p_two,x.two.sum()),4),'right given two',t.right.mean().round(3),'said',(t.p_right/t.p_two).mean().round(3))
cp=lambda k,n:(beta.ppf(.025,k,n-k+1) if k else 0, beta.ppf(.975,k+1,n-k) if k<n else 1)
for l,k,n in (('witness raw pooled',491,499),('kept',491,491),('all sets raw',853,864),('test3 raw',376,383),('tess3 raw',115,116),('bright raw',59,60),('agree off bulge',34,34),('agree+dev',91,91),('differ tests',15,27),('differ +dev',26,48),('long',21+0,23)): print(l,k,n,np.round(cp(k,n),3))
# false-failure with the actual rows
rng=np.random.default_rng(5); N=4000
def crit(v,both,exact):
    b=np.array(['w']*len(v),object); j=np.where(v.route=='joint')[0]; q=v.p_two.to_numpy(); r=v.p_right.to_numpy(); o=q[j].argsort(kind='stable'); 
    for t,s in enumerate(np.array_split(o,3)): b[j[s]]=str(t)
    gs=[np.ones(len(v),bool)]+[b==g for g in ('w','0','1','2')]; f=0; fr=0
    for _ in range(N):
        u=rng.random(len(v)); y=u<q; z=u<r; bad=badr=False
        for g in gs:
            for p,h,isr in ((q,y,0),(r,z,1)):
                d=h[g].mean()-p[g].mean(); d=d if both else min(d,0); e=np.sqrt((p[g]*(1-p[g])).sum())/g.sum()
                if abs(d)>.05 and abs(d)>2*e:
                    if isr: badr=True
                    else: bad=True
        f+=bad; fr+=bad or badr
    return f/N,fr/N
K=A[~A.theirs]
print('false failure, actual rows: test3',crit(K[K.set=='test3'],True,True),'tess3',crit(K[K.set=='tess3'],False,False),'bright',crit(K[(K.set=='tess3')&(K.g_mag<12.5)],False,False))
P=pd.concat([load(n) for n in ('test3','tess3','agree3','css3','bulge3')]); P=P[~P.a3]; P['none']=P.ztf_period.isna(); P['two']=P.w!='other'; P['atwo']=~P.aw.isin(['other','none'])
print(P.groupby(['none','set']).agg(n=('two','size'),joint=('two','sum'),asas_alone=('atwo','sum')).to_string()); print(P[~P.none&(P.set!='bulge3')][['source_id','set','ztf_period','period','known','a_excess','word','ratio','see']].round(3).to_string())
W=A[A.route=='witness']; w=W[(W.ztf_period>=20)]; print('long witness',w.groupby('set').two.agg(['sum','size']).to_string(), 'known>=20',W[W.known>=20].two.agg(['sum','size']).tolist())
S=pd.read_parquet('step3/solve3a.parquet'); print('solve3a G<9',(S.g_mag<9).sum(),'<10',(S.g_mag<10).sum(),len(S))
L=pd.concat([W[W.set.isin(['test3','agree3','bulge3'])&(W.kind=='ogle')]]); s=(np.minimum(L.depth1/L.depth1_error,L.depth2/L.depth2_error)>4); print('OGLE witness right by both dips seen',L.groupby(s).agg(n=('right','size'),right=('right','mean'),said=('p_right','mean')).round(3))
