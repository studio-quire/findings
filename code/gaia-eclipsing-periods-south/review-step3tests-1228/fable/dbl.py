import numpy as np, pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
A=pd.read_parquet('sky/review-step3tests-1228/fable/all.parquet'); a=A[A.answered&A.a3&(A.set!='bulge3')].copy()
a['uneq']=(a.depth1-a.depth2).abs()/np.hypot(a.depth1_error,a.depth2_error); a['seen2']=np.minimum(a.depth1/a.depth1_error,a.depth2/a.depth2_error)
a['offhalf']=(a.gap-.5).abs()
d=a[a.w.isin(['double','half'])]
print(d[['source_id','set','kind','route','g_mag','period','known','w','p_right','depth1','depth2','uneq','seen2','gap']].round(3).sort_values(['set','route','w']).to_string(index=False))
print('\nfound = double of the listed: both dips seen (>4 sigma each) and unequal (>4 sigma) or off phase 0.5 by >0.02: the list halved')
d2=a[a.w=='double']; d2=d2.assign(ours=(d2.seen2>4)&((d2.uneq>4)|(d2.offhalf>.02)))
print(d2.groupby(['set','route']).agg(n=('ours','size'),list_halved=('ours','sum')))
print(a[a.source_id.isin([4733041217025519872,5930141751722734336])][['source_id','set','period','known','depth1','depth2','depth1_error','depth2_error','uneq','gap']].round(4).to_string(index=False))
for s in ('test3','tess3','agree3','css3'):
    v=a[(a.set==s)&(a.route=='witness')&~a.theirs&((s!='css3')|(a.g_mag<16))]; h=d2[(d2.set==s)&(d2.route=='witness')&d2.ours]
    print(s,'witness: right by the list',int(v.right.sum()),'/',len(v),'= %.3f'%v.right.mean(),'; counting the doubles the list halved as right: %.3f'%((v.right.sum()+len(h))/len(v)),' said %.3f'%v.p_right.mean())
