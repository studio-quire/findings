"""Could the fresh test tell the shape refit from the odds it replaces? Log-loss, shape against frozen and the recipe's refit,
each pool left out of both fits, and the size of the same comparison on the fresh skies. Seen rows only. Opus 5.6."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np, pandas as pd
import step3g_shape as S, step3g_odds as Q, step3g_refit as RF, step3g_test as T
fz=Q.load('step3g/odds.json'); dev=S.development(); Pall,Pa=S.pools(); P=Pall[~Pall.theirs].reset_index(drop=True)
def ll(h,y): h=np.clip(h,1e-4,1-1e-4); return -(y*np.log(h)+(1-y)*np.log(1-h))
for s,frac in (('pool_disk',1369/1646),('pool_clouds',732/1387),('pool_edge',0)):
    m=P.set==s; rows=S.all_rows(dev,P[~m],Pa[Pa.set!=s]); O=S.refit(*rows,fz); R=RF.refit(*rows,fz); D=P[m]; y=D.two.to_numpy(float)
    sh=S.odds(D,O)[0]; fr=D.p_two.to_numpy(float); rc=Q.odds(D,R,f=RF.f_r(D,R))[0]
    for nm,o in (('frozen',fr),('recipe',rc)):
        d=ll(o,y)-ll(sh,y); z=d.mean()/(d.std()/len(d)**.5)
        print(f'{s}: {nm} log-loss less shape {d.mean():+.4f} +- {d.std()/len(d)**.5:.4f} (z {z:.1f}; on the fresh sky about {z*frac**.5:.1f})',end=' | ')
        t=o>=.9; print(f'{nm} top {t.sum()} found {y[t].mean():.3f} (1) fails {T.short(o[t],y[t],int(y[t].sum()),t.sum())}')
    t=sh>=.9; print(f'   shape top {t.sum()} found {y[t].mean():.3f}; new to the top {(t&(fr<.9)).sum()} found {y[t&(fr<.9)].mean():.3f}; dropped {((fr>=.9)&~t).sum()} found {y[(fr>=.9)&~t].mean():.3f}')
