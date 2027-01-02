"""Which star property carries the off-disk shortfall? Opus 5.6."""
import sys; sys.path.insert(0,'sky'); sys.path.insert(0,'sky/review-step3gtests-1231/o56')
from look import *
W=J[~J.agreeing].copy(); W['field']=W.set+'-'+W.ogle_id.str.extract(r'OGLE-(\w+)-')[0]
e=np.radians(23.43929); r,d=np.radians(W.ra),np.radians(W.dec)
W['ebeta']=np.degrees(np.arcsin(np.sin(d)*np.cos(e)-np.cos(d)*np.sin(e)*np.sin(r)))
print(tab(W,['field'],said='f'))
W['tb']=pd.cut(W.known,[0,1,2,4,8,16,1e4]); print(tab(W[~W['at']],['tb','set'],said='f'))
W['ob']=W.ogle_relation; print(tab(W,['ob','set'],said='f'))
X=W[~W['at']&W.f.between(.3,.85)].copy()
X['dmax']=X[['depth1','depth2']].max(axis=1); X['dmin']=X[['depth1','depth2']].min(axis=1)
X['ecc']=((X.gap-.5).abs()>.02); X['dr']=pd.cut(X.dmin/X.dmax,[-9,.3,.6,.8,1]); X['dm']=pd.cut(X.dmax,[0,.3,.5,.8,9]); X['sb']=pd.cut(X.share,[0,.5,.8,.95,1.01]); X['bb']=pd.cut(X.ebeta.abs(),[0,10,30,50,70,90])
for c in ['ecc','dr','dm','sb','bb']: print(tab(X,['set',c],said='f'))
print(tab(X,['set','ecc','dm'],said='f'))
