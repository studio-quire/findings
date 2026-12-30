"""Reads inject_path.csv / inject_thin.csv.   Claude Opus 5.6."""
import sys, pandas as pd, numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); T=['1/1','1/2','2/1']
for f in sys.argv[1:]:
    D=pd.read_csv(f'{H}/{f}'); print('==',f,len(D))
    def line(X,t):
        o=[f'{t:22s}{len(X):4d}']
        for n in ('conv','flux','r3a','gaia'):
            w=X[X[n+'_route']=='witness']; j=X[X[n+'_route']=='joint']; ok=lambda Z:int(Z[n+'_rel'].isin(T).sum())
            o.append(f"{n}: alone {int(X[n+'_rel1'].isin(T).sum())}, wit {ok(w)}/{len(w)} (exact {int((w[n+'_rel']=='1/1').sum())}), joint {ok(j)}/{len(j)} (exact {int((j[n+'_rel']=='1/1').sum())})")
        print(' | '.join(o))
    line(D,'all'); D['sno']=D.sn*D.own
    for a,b in ((0,3.5),(3.5,5),(5,7),(7,20)): line(D[(D.sno>=a)&(D.sno<b)],f'own s/n {a}-{b}')
    for a,b in ((0,.25),(.25,.5),(.5,9)): line(D[(D.d1>=a)&(D.d1<b)],f'depth {a}-{b}')
    for a,b in ((0,.5),(.5,1.01)): line(D[(D.own>=a)&(D.own<b)],f'own share {a}-{b}')
    J=D[D.conv_route=='joint']; ag=np.array([any(abs(a/b/m-1)<2e-3 for m in(1,.5,2)) for a,b in zip(J.conv_period,J.conv_p1)],bool); r=J.conv_rel.isin(T); g=J.gaia_rel.isin(T)
    print('joint, agrees with ASAS-SN alone:',int(r[ag].sum()),'of',int(ag.sum()),'; differs:',int(r[~ag].sum()),'of',int((~ag).sum()),'; Gaia alone on the same:',int(g[ag].sum()),int(g[~ag].sum()))
    print('words where joint:',J.conv_word.value_counts().to_dict(),'; ASAS-SN alone right but no yes:',int(J.conv_rel1.isin(T).sum()),', then joint right on',int((J.conv_rel1.isin(T)&r).sum()))
    d=D[D.conv_rel1!=D.flux_rel1]; print('conversion changed the ASAS-SN answer on',len(d),d[['conv_rel1','flux_rel1','conv_route','flux_route']].values.tolist())
A=pd.concat([pd.read_csv(f'{H}/{f}').assign(f=f) for f in sys.argv[1:]],ignore_index=True); W=A[~A.conv_rel1.isin(T)]; print('ASAS-SN alone wrong, full and thin:'); print(pd.crosstab(W.conv_rel1,W.conv_word)); print('witness answers, flux and 3a:',pd.crosstab(A.conv_route,A.r3a_route).to_dict()); x=A[A.conv_route=='witness']; print('exact',int((x.conv_rel=='1/1').sum()),'of',len(x))
S=A[(A.conv_route=='witness')]; print('Gaia alone right up to two on the witness stars',int(S.gaia_rel.isin(T).sum()),'of',len(S))
