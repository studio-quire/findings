"""Own recomputation from run-*.parquet and the sets; scored-*.parquet used only for the excuse flags and to compare."""
import json, numpy as np, pandas as pd, os
os.chdir('runs/sky')
def rel(P, K, kind):
    f, f0 = 1/P, 1/K
    for w, k in (('right',1),('half',2),('double',.5)):
        if kind=='tess':
            if abs(f/(f0*k)-1) < .005: return w
        else:
            st = 1e-7 if kind=='ogle' else 1e-6
            if abs(f-f0*k) < .25/1900 + f0**2*st/2*k: return w
    return 'other'
def pb(p):
    d=np.array([1.])
    for x in p: d=np.convolve(d,[1-x,x])
    return d
def lowp(p,k): return pb(p)[:int(k)+1].sum()
def load(n):
    R=pd.read_parquet(f'step3/run-{n}.parquet'); K=pd.read_parquet(f'step3/{n}.parquet')
    K['kind']=K.truth if n=='agree3' else {'test3':'ogle','bulge3':'ogle','tess3':'tess','css3':'css'}[n]
    K['known']=[getattr(r,{'ogle':'ogle_period','tess':'tess_period','css':'css_period'}[r.kind]) for r in K.itertuples()]
    D=R.merge(K[['source_id','g_mag','known','kind']],on='source_id'); D['set']=n; assert len(D)==len(K)
    heavy=(D.a_excess.astype(float)>1.5)&(D.word!='yes')
    D['a3']=(D.route=='witness')|((D.route=='joint')&D.ztf_period.notna()&~heavy)
    D['w']=[rel(a,b,c) for a,b,c in zip(D.period,D.known,D.kind)]
    D['aw']=[rel(a,b,c) if a==a and a else 'none' for a,b,c in zip(D.ztf_period.astype(float),D.known,D.kind)]
    return D
if __name__=='__main__':
    A=pd.concat([load(n) for n in ('test3','tess3','agree3','css3','bulge3')])
    S=pd.concat([pd.read_parquet('step3/'+f) for f in ('scored-test3-tess3.parquet','scored-agree3.parquet','scored-css3.parquet','scored-bulge3.parquet')])
    m=A[A.a3].merge(S[['source_id','set','p_two','p_right','two','right','theirs','why','crowd','b','a3']],on=['source_id','set'],suffixes=('','_s'),how='outer')
    print('rows',len(m),len(S),'word disagree',((m.w!='other')!=m.two).sum(),((m.w=='right')!=m.right).sum())
    ac=dict(test3=0); 
    for n,D in m.groupby('set',sort=False):
        for lab,X in [(n,D)]+([(n+' G<12.5',D[D.g_mag<12.5])] if n=='tess3' else [])+([(n+' G<16',D[D.g_mag<16])] if n=='css3' else []):
            w=X[X.route=='witness']; j=X[X.route=='joint']
            print(f"\n{lab}: witness raw {w.two.sum()}/{len(w)} kept {w[~w.theirs].two.sum()}/{(~w.theirs).sum()}  right raw {w.right.sum()} said {w.p_right.mean():.3f}; ASAS-SN alone two {(w.aw!='other').sum()}/{len(w)}")
            print(f"   joint two {j.two.sum()}/{len(j)} said {j.p_two.mean():.3f} exact P(<=) {lowp(j.p_two,j.two.sum()):.3f}; right {j.right.sum()} said {j.p_right.mean():.3f} P(<=) {lowp(j.p_right,j.right.sum()):.3f}; at cap {(j.p_two>.9699).sum()} right {j[j.p_two>.9699].two.sum()}; ASAS alone two {(~j.aw.isin(['other','none'])).sum()}")
            for a,b in ((0,.6),(.6,.9),(.9,.9699),(.9699,1)):
                q=j[(j.p_two>a)&(j.p_two<=b)]
                if len(q): print(f"      odds {a}-{b}: {q.two.sum()}/{len(q)} said {q.p_two.mean():.3f} P(<=) {lowp(q.p_two,q.two.sum()):.3f}")
    T=m[m.set.isin(['test3','tess3'])]; print('pooled wit', T[T.route=='witness'].two.agg(['sum','size']).tolist())
    # tie-breaking: thirds
    rng=np.random.default_rng(1)
    for n in ('test3','tess3'):
        C=m[(m.set==n)&(m.route=='joint')&~m.theirs]; s=S[(S.set==n)&(S.route=='joint')&~S.theirs]
        print(n,'joint thirds: ties at cap',(s.p_two>.9699).sum(),'of',len(s))
        cnt={}
        for q,y in (('p_two','two'),('p_right','right')):
            F=np.zeros(3);N=20000
            for _ in range(N):
                x=s.sample(frac=1,random_state=rng); t=pd.qcut(x.p_two.rank(method='first'),3,labels=False).to_numpy()
                for k in range(3):
                    v=x[t==k]; sd=np.sqrt((v[q]*(1-v[q])).sum())/len(v); d=v[y].mean()-v[q].mean(); 
                    if n=='tess3': d=min(d,0)
                    F[k]+=abs(d)>.05 and abs(d)>2*sd
                if _==2999: N=3000;break
            print('  ',q,'share of tie orders in which each third fails',F/N)
        t=pd.qcut(s.p_two.rank(method='first'),3,labels=False)
        for k in range(3):
            v=s[t==k]; print('   third',k+1,'two',v.two.sum(),len(v),'exact',round(lowp(v.p_two,v.two.sum()),4),'right',v.right.sum(),'exact',round(lowp(v.p_right,v.right.sum()),4))
    print(m[(m.route=='joint')&m.set.isin(['test3','tess3'])].sort_values(['set','p_two'])[['source_id','set','g_mag','b','crowd','a_excess','word','period','known','ztf_period','w','aw','p_two','p_right']].round(4).to_string())
    m.to_parquet('../../sky/review-step3tests-1228/o56/all.parquet')
