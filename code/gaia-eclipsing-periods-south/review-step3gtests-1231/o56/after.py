"""With the two shape flags (fitted on development only): what is left, threshold sensitivity, and the top group by shape.
Opus 5.6. A diagnosis after the test."""
import sys; sys.path.insert(0,'sky'); sys.path.insert(0,'sky/review-step3gtests-1231/o56')
from look import *
O=load('runs/sky/step3g/odds.json'); y=V.two.to_numpy(float); rng=np.random.default_rng(1); fold=rng.integers(0,10,len(V))
def ll(p,y): p=np.clip(p,1e-4,1-1e-4); return -(y*np.log(p)+(1-y)*np.log(1-p))
def sh(D,g=.02,l=1.05):
    lost=sum(1-10**(-.4*np.clip(D[c].to_numpy(float),0,20)) for c in ('depth1','depth2')); return np.c_[(D.gap-.5).abs()>g,lost>l].astype(float)
def go(t,V=V):
    X=np.c_[X_f(V),t(V)]; h=np.zeros(len(V))
    for k in range(10): h[fold==k]=np.minimum(expit(X[fold==k]@fitted(X[fold!=k],y[fold!=k],HOLD)),CAP_TWO)
    b=fitted(X,y,HOLD); f=np.minimum(expit(np.c_[X_f(J),t(J)]@b),CAP_TWO); return h,b,f,odds(J,O,f)[0]
h0=go(lambda D:np.zeros((len(D),0)))[0]
print('thresholds: gap, lost, dev gain, pools middle fifth said/found')
for g in (.01,.02,.03,.05):
    for l in (1.,1.05,1.15):
        h,b,f,t=go(lambda D:sh(D,g,l)); q=pd.qcut(pd.Series(t).rank(method='first'),5,labels=False).to_numpy()==2
        d=ll(h0,y)-ll(h,y); print(g,l,round(d.mean(),4),round(t[q].mean(),3),round(J.two.to_numpy()[q].mean(),3),'z on the three pools',[round((J.two[m].mean()-t[m].mean())/(np.sqrt((t[m]*(1-t[m])).sum())/m.sum()),1) for m in [(J.set==s).to_numpy() for s in ('pool_disk','pool_clouds','pool_edge')]])
h,b,f,t=go(sh); K=J.assign(new=t); K['pb']=pd.cut(K.period,[0,.5,1,2,4,8,16,1e4]); K['field']=K.set+K.ogle_id.str.extract(r'OGLE-(\w+)-')[0]
K['faint']=K.g_mag>=19.5; K['n6']=K.ng.between(60,100); K[['ecc','imp']]=sh(K).astype(bool)
for c in [['set','pb'],['field'],['faint'],['n6'],['n6','set']]: print(tab(K,c,said='new'))
w=K[~K['at']&(K.p_two>=.9)]; print('frozen top, not at ratio, by shape'); print(tab(w,['ecc','imp'])); print(tab(K[K['at']&(K.p_two>=.9)],['ecc','imp']))
print('edge top misses'); print(K[(K.set=='pool_edge')&(K.p_two>=.9)&~K.two][['ogle_id','g_mag','ng','period','known','dr4','at','agreeing','margin','gap','depth1','depth2','p_two','new','lead','own_n']].round(3).to_string())
t_=K[(K.p_two>=.9)]; print('frozen top',len(t_),'with shape-odds>=.9',(K.new>=.9).sum(),'found',K.two[K.new>=.9].mean().round(3))
print('dev, held-out, off+ogle, new f by sky x ecc',); print(tab(V.assign(hh=h,ecc=sh(V)[:,0],imp=sh(V)[:,1]),['sky','ecc','imp'],said='hh'))
print('dev fifths by sky: frozen held-out, then shape')
for nm,x in (('frozen',h0),('shape',h)):
    Q=V.assign(x=x); Q['q']=Q.groupby('sky').x.transform(lambda s:pd.qcut(s.rank(method='first'),5,labels=False)); print(nm); print(tab(Q,['sky','q'],said='x'))
