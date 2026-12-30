import numpy as np, pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
A=pd.read_parquet('sky/review-step3tests-1228/fable/all.parquet')
A['atwo']=A.aw.isin(['right','half','double']); A['aright']=A.aw=='right'
a=A[A.answered&A.a3]; nb=a[a.set!='bulge3']
# css3 judged under G 16 only; one star (5058158181065105024) is in both tess3 and css3
print('stars in more than one set:',A[A.source_id.duplicated(keep=False)][['source_id','set','g_mag','route','w','known','period']].to_string(index=False))
def pb(p,k):
    """P(successes <= k) for independent trials with probabilities p (Poisson binomial)."""
    d=np.array([1.]);
    for q in p: d=np.convolve(d,[1-q,q])
    return d[:k+1].sum()
print('\n== exact tails: P(found this few or fewer | stated odds true)')
for name,v in [('test3 joint',nb[(nb.set=='test3')&(nb.route=='joint')]),('tess3 joint',nb[(nb.set=='tess3')&(nb.route=='joint')]),('agree3 joint',nb[(nb.set=='agree3')&(nb.route=='joint')]),
               ('test3+tess3 joint',nb[nb.set.isin(['test3','tess3'])&(nb.route=='joint')]),('all four sets joint (css3 G<16)',nb[(nb.route=='joint')&(nb.g_mag<16)]),
               ('bulge3 joint',a[(a.set=='bulge3')&(a.route=='joint')]),
               ('tess3 witness raw',nb[(nb.set=='tess3')&(nb.route=='witness')]),('test3 witness raw',nb[(nb.set=='test3')&(nb.route=='witness')])]:
    print(f'  {name:34s} n {len(v):3d}  two: said {v.p_two.mean():.3f} found {int(v.two.sum())}/{len(v)} tail {pb(v.p_two,int(v.two.sum())):.4f}   right: said {v.p_right.mean():.3f} found {int(v.right.sum())}/{len(v)} tail {pb(v.p_right,int(v.right.sum())):.4f}')
print('\n== joint 3a answers: by what ASAS-SN alone had (aw) against what joint gave (w)')
j=nb[nb.route=='joint']; print(pd.crosstab([j.set,j.aw],j.w,margins=True))
print('joint: two',int(j.two.sum()),'/',len(j),'; ASAS-SN alone on the same stars: two',int(j.atwo.sum()),'right',int(j.aright.sum()),'; joint right',int(j.right.sum()))
print(' ASAS alone two & joint not:',int((j.atwo&~j.two).sum()),' joint two & ASAS alone not:',int((j.two&~j.atwo).sum()))
print(' ASAS-SN alone period within 0.3% of 1, 2, 1/2 day or 1/3:',int(((np.abs(j.ztf_period/np.round(j.ztf_period)-1)<.004)|(np.abs(j.ztf_period*2-1)<.01)).sum()))
print('\n== joint 3a answers by visits and G (test3,tess3,agree3,css3)')
j=j.assign(few=np.where(j.nz<200,'nz<200',np.where(j.nz<1000,'200-1000','1000+')),alias=(np.abs(j.ztf_period-np.round(j.ztf_period))<.008)|(np.abs(j.ztf_period-.5)<.004))
f=dict(n=('two','size'),said=('p_two','mean'),two=('two','mean'),said_right=('p_right','mean'),right=('right','mean'),g=('g_mag','median'))
print(j.groupby('few').agg(**f).round(3)); print(j.groupby('word').agg(**f).round(3)); print(j.groupby('alias').agg(**f).round(3))
print(j.groupby(pd.cut(j.p_two,[0,.5,.8,.9,.9699,1])).agg(**f).round(3))
print(j.groupby(pd.cut(j.margin,[0,20,50,100,300,1e9])).agg(**f).round(3))
print(j.groupby(pd.cut(j.a_excess,[-9,.3,.75,1.5])).agg(**f).round(3))
print('at the cap:',j[j.p_two>=.9699].groupby('set').agg(**f).round(3))
print('\n== witness: by G, crowding, excess, period; raw (before excuses), sets test3,tess3,agree3,css3(<16)')
w=nb[(nb.route=='witness')&~((nb.set=='css3')&(nb.g_mag>=16))]
print('raw',int(w.two.sum()),'/',len(w),'= %.4f'%w.two.mean(),' kept',int(w[~w.theirs].two.sum()),'/',int((~w.theirs).sum()),' exact right',int(w.right.sum()))
for k in (pd.cut(w.g_mag,[0,9,10,11,12.5,14,15,16]),pd.cut(w.crowd,[-1,20,50,80,101]),pd.cut(w.a_excess,[-9,-.1,.3,.75,1.5,9]),pd.cut(w.ztf_period,[0,1,2,5,10,20,40,1e4]),pd.cut(np.abs(w.b),[0,10,20,90]),pd.cut(w.nz,[0,200,500,1000,1e5])):
    print(w.groupby(k,observed=True).agg(n=('two','size'),raw_two=('two','sum'),excused=('theirs','sum'),right=('right','mean'),said_right=('p_right','mean')).round(3))
print('\n== witness doubles and halves by set (found/listed)'); print(pd.crosstab(w.set,w.w,normalize='index').round(3))
print('\n== what the verdicts would have been with the withdrawn answers in')
for s in ('test3','tess3','agree3','bulge3'):
    v=A[A.answered&(A.set==s)&~A.theirs]; jj=v[v.route=='joint'].copy(); jj['third']=pd.qcut(jj.p_two.rank(method='first'),3,labels=False)+1
    for t,x in jj.groupby('third'):
        n=len(x); sd,fd=x.p_two.mean(),x.two.mean(); e=np.sqrt((x.p_two*(1-x.p_two)).sum())/n
        print(f'  {s} joint third {t}: n {n} said {sd:.3f} found {fd:.3f} z {(fd-sd)/e:+.2f}',' FAILS' if (sd-fd>.05 and sd-fd>2*e) else '')
print('\n== apart stars: ASAS-SN alone'); ap=A[A.answered&~A.a3]
print(ap.groupby(['set','apart']).agg(n=('two','size'),joint_two=('two','sum'),joint_right=('right','sum'),asas_two=('atwo','sum'),said=('p_two','mean'),p9=('p_two',lambda x:(x>=.9).sum())).round(3))
print('  at p_two>=0.9:',ap[ap.p_two>=.9].groupby(['set','apart']).two.agg(['size','sum']).to_dict('index'))
print('\n== heavy blends with Gaia yes (kept as witness), a_excess>1.5'); h=a[(a.a_excess>1.5)]; print(h.groupby(['set','route']).agg(n=('two','size'),two=('two','sum'),right=('right','sum')))
print('\n== a_excess 0.75-1.5 joint, crowd'); print(nb[(nb.route=='joint')&(nb.a_excess>.75)][['source_id','set','a_excess','crowd','word','ztf_period','period','known','w','p_two']].round(3).to_string(index=False))
# false-failure rates with these very stars: draw outcomes at the stated odds
rng=np.random.default_rng(5)
def c2(v,two,right,both,exact):
    jx=np.where(v.route.to_numpy()=='joint')[0]; r=pd.Series(v.p_two.to_numpy()[jx]).rank(method='first'); th=pd.qcut(r,3,labels=False).to_numpy()
    groups=[np.arange(len(v)),np.where(v.route.to_numpy()=='witness')[0]]+[jx[th==k] for k in range(3)]
    bad2=bad1=False
    for q,y,which in ((v.p_two.to_numpy(),two,2),(v.p_right.to_numpy(),right,1)):
        for g in groups:
            s,fd=q[g].mean(),y[g].mean(); e=np.sqrt((q[g]*(1-q[g])).sum())/len(g); d=fd-s if both else min(fd-s,0)
            if abs(d)>.05 and abs(d)>2*e:
                if which==2: bad2=True
                else: bad1=True
    return bad2, bad2 or (exact and bad1)
print('\n== how often criterion 2 fails on these very stars if the stated odds are exactly true (20,000 draws)')
for s,both,exact in (('test3',True,True),('tess3',False,False)):
    v=nb[(nb.set==s)&~nb.theirs].reset_index(drop=True); n2=n1=0; N=20000
    p2=v.p_two.to_numpy(); pr=v.p_right.to_numpy()/p2
    for _ in range(N):
        two=rng.random(len(v))<p2; right=two&(rng.random(len(v))<pr); b2,b=c2(v,two,right,both,exact); n2+=b2; n1+=b
    print(f'  {s}: n joint {(v.route=="joint").sum()}: fails on P(up to two) {n2/N:.3f}; with P(right) judged {n1/N:.3f}')
