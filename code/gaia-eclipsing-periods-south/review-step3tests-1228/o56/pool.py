"""joint pooled over sets; P(right); what predicts a wrong joint answer; the mix of 3a's own stars against the tests'."""
import numpy as np, pandas as pd, glob
def pb(p):
    d=np.array([1.])
    for x in p: d=np.convolve(d,[1-x,x])
    return d
low=lambda p,k: pb(p)[:int(k)+1].sum()
A=pd.read_parquet('sky/review-step3tests-1228/o56/all.parquet')
dv=pd.read_parquet('runs/sky/step3/scored-dev_disk-dev_tess-dev_bulge-dev_bright.parquet')
dv=dv[dv.set.isin(['dev_disk','dev_tess'])] if 'set' in dv else dv
J=A[(A.route=='joint')&~A.theirs]; DJ=dv[(dv.route=='joint')&~dv.theirs.astype(bool)]
def rep(l,X):
    print(f"{l}: n {len(X)} two {X.two.sum()} said {X.p_two.sum():.1f} P<= {low(X.p_two,X.two.sum()):.3f}; right {X.right.sum()} said {X.p_right.sum():.1f} P<= {low(X.p_right,X.right.sum()):.4f}")
for l,s in (('test3',['test3']),('tess3',['tess3']),('test3+tess3',['test3','tess3']),('+agree3+css3',['test3','tess3','agree3','css3']),('bulge3',['bulge3'])): rep(l,J[J.set.isin(s)])
o=J[J.set.isin(['test3','agree3'])&(J.kind=='ogle')]; rep('OGLE disk (test3+agree3)',o)
rep('dev disk+tess',DJ); rep('dev disk',DJ[DJ.set=='dev_disk']); X=pd.concat([DJ,J[J.set!='bulge3']]); rep('dev + all four tests',X)
rep('dev_disk+test3+agree3 OGLE',pd.concat([DJ[DJ.set=='dev_disk'],o]))
print('right given two, joint', 'said',(X[X.two].p_right/X[X.two].p_two).mean(),'found',X[X.two].right.mean(),X.two.sum())
print('joint words', X[X.two].word_.value_counts().to_dict() if 'word_' in X else '')
J4=J[J.set!='bulge3']
al=lambda P:(abs(P-2)<.012)|(abs(P-1)<.006)
for l,Y in (('four tests',J4),('dev',DJ),('bulge3',J[J.set=='bulge3'])):
    for n,m in (('ASAS-SN alone at 1 or 2 d',al(Y.ztf_period)),('else',~al(Y.ztf_period))): rep(f'{l} {n}',Y[m])
    ag=[any(abs(a*k/p-1)<.005 for k in (.5,1,2)) for a,p in zip(Y.ztf_period,Y.period)]; ag=np.array(ag,bool)
    rep(f'{l} joint agrees with ASAS alone',Y[ag]); rep(f'{l} joint differs',Y[~ag])
# witness P(right)
W=A[(A.route=='witness')]
for s,X in W.groupby('set'):
    print(s,'witness words',X.w.value_counts().to_dict(),'found right',round(X.right.mean(),3),'said',round(X.p_right.mean(),3))
for s in ('tess3','css3','test3'):
    X=W[(W.set==s)&(W.w=='double')]; q=np.abs(X.depth1-X.depth2)/np.hypot(X.depth1_error,X.depth2_error); print(s,'doubles',len(X),'depths differ >5 sigma',(q>5).sum())
# mix
S=pd.read_parquet('runs/sky/step3/solve3a.parquet'); print(S.sky.value_counts().to_dict() if 'sky' in S else '',S.part.value_counts().to_dict())
T=pd.read_parquet('runs/sky/table-public.parquet'); print([c for c in T.columns][:60])
def lat(ra,dec):
    r,d,a,b=map(np.radians,(ra,dec,192.85948,27.12825)); return np.degrees(np.arcsin(np.sin(d)*np.sin(b)+np.cos(d)*np.cos(b)*np.cos(r-a)))
S=S.merge(T[['source_id','ra']+[c for c in ('period','period_gaia','gaia_period','frequency') if c in T]],on='source_id'); S['b']=lat(S.ra,S.dec)
per=[c for c in S if 'period' in c or c=='frequency'][0]; print('per col',per); S['P']=1/S[per] if per=='frequency' else S[per]
def mix(l,X,P): print(f"{l}: n {len(X)} |b|<10 {np.mean(abs(X.b)<10):.2f} <5 {np.mean(abs(X.b)<5):.2f} G<9 {np.mean(X.g_mag<9):.3f} G<12.5 {np.mean(X.g_mag<12.5):.2f} G15+ {np.mean(X.g_mag>=15):.2f} period q10/50/90 {np.nanpercentile(P,[10,50,90]).round(2)} >20d {np.mean(P>20):.3f} <1d {np.mean(P<1):.3f}")
mix('solve3a (Gaia period)',S,S.P)
for s,X in A.groupby('set'):
    mix(s+' (known period)',X,X.known); m=X[['source_id']].merge(T[['source_id',per]],on='source_id'); gp=1/m[per] if per=='frequency' else m[per]; print('     Gaia period q',np.nanpercentile(gp,[10,50,90]).round(2),'>20',round((gp>20).mean(),3))
print('\n--- joint: agrees with ASAS-SN alone (up to two, 0.5%) or not, by stated odds')
Z=pd.concat([J.assign(src='tests'),DJ.assign(src='dev')]); Z['ag']=[any(abs(a*k/p-1)<.005 for k in (.5,1,2)) for a,p in zip(Z.ztf_period,Z.period)]
Z['bul']=Z.set=='bulge3'
print(Z.groupby(['src','bul','ag',pd.cut(Z.p_two,[0,.6,.9,.9699,1])],observed=True).agg(n=('two','size'),said=('p_two','mean'),two=('two','mean'),right=('right','mean'),said_r=('p_right','mean')).round(3).to_string())
for (b,a),X in Z.groupby(['bul','ag']): print('bulge' if b else 'off',a,len(X),X.two.sum(),X.p_two.mean().round(3),'right',X.right.sum(),X.p_right.mean().round(3))
Q=J[J.aw.isin(['right','half','double'])&~J.two]; print('ASAS-SN alone right, joint wrong:',Q.groupby('set').size().to_dict()); print(Q[['source_id','set','known','ztf_period','ztf_margin','ztf_chi','period','margin','chi','word','ratio','p_two']].round(3).to_string())
print('joint right, ASAS alone wrong:',J[~J.aw.isin(['right','half','double'])&J.two].groupby('set').size().to_dict())
print('all 3a answers, off bulge tests: up to two',{s:(int(X.two.sum()),len(X)) for s,X in A.groupby('set')})
# bias: tess3 off plane only
U=A[(A.set.isin(['tess3','agree3','css3']))&(abs(A.b)>=10)]; print('|b|>=10 judged:',U.groupby(['set','route']).two.agg(['sum','size']).to_string()); print('tess3 |b|<10',A[(A.set=='tess3')&(abs(A.b)<10)].groupby('route').two.agg(['sum','size']))
W=A[A.route=='witness']; g=pd.cut(W.known,[0,1,20,1e4]); print(W.groupby(['set',g],observed=True).two.agg(['sum','size']).to_string())
