import pandas as pd,numpy as np,json,sys
sys.path.insert(0,'../../sky');from step2_run import odds
S=pd.read_parquet('step2/scored-outside-tess-css.parquet');S['q'],_=odds(S,json.load(open('step2/odds-test.json')));J=S[(S.route=='joint')&~S.theirs]
for a,b in((0,.5),(.5,.9),(.9,.9699),(.9699,1)):
    v=J[(J.q>a)&(J.q<=b)];print(a,b,len(v),round(v.q.mean(),3),v.two.sum())
T=pd.read_parquet('step2/table.parquet');A=T[(T.answer=='joint')&T.ztf_period.notna()];n=0;m=0;g=0
for q in(1,2,3):
    v=A[np.abs(A.period/q-1)<.003];n+=len(v);m+=(v.p_two>.9).sum();print(q,len(v),(v.gap_ztf<.1).sum())
print(n,m)
