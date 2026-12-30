"""The wider settle on real, spent stars: 3a's `witness` answers on dev_disk (OGLE's northern disk, G < 16) settled again from ASAS-SN's own
period with step 2's family and with 2/3, 3/2, 1/3, 3 added; 3a's reader; judged by OGLE. Then p_right of the pilot's nine real
`witness` answers.   Claude Opus 5.6."""
import path3f as P, numpy as np, pandas as pd, time
from path3f import N, rel
import step2_run as S2, json
R=P.prior(); D=pd.read_parquet('step3/run-dev_disk.parquet'); D=D[D.route=='witness']; K=pd.read_parquet('step3/dev_disk.parquet').set_index('source_id').ogle_period; G,_=P.S3.gaia_for(list(D.source_id)); rows=[]; OLD=N.FAMILY.copy(); t0=time.process_time()
for i,p1,p in zip(D.source_id,D.ztf_period,D.period):
    if time.process_time()-t0>400: print('stopped'); break
    z=P.reader(P.visits(pd.read_csv(f'asassn/v3/{i}.csv',comment='#')),'3a'); o=dict(id=i,known=K[i],published=rel(1/p,K[i]),alone=rel(1/p1,K[i]))
    for n,F in (('old',OLD),('wide',np.array([1,1/2,2,2/3,3/2,1/3,3.]))): N.FAMILY=F; s,_=N.settle(dict(freq=1/p1),G[i],z,R); N.FAMILY=OLD; o[n]=rel(s['freq'],K[i])
    rows.append(o)
W=pd.DataFrame(rows); W.to_csv(P.OUT+'/wide_real.csv',index=False); print(len(W),'old',W.old.value_counts().to_dict(),'wide',W.wide.value_counts().to_dict()); print(W[W.old!=W.wide].to_string()); print('cpu',time.process_time()-t0)
X=pd.read_csv(P.OUT+'/real_dev.csv'); X=X[X.conv_route=='witness']; O=json.load(open('step2/odds-test.json')); Y=pd.DataFrame(dict(share=X.conv_share,route=X.conv_route,depth1=X.conv_depth1,depth2=X.conv_depth2,rel=X.conv_rel)); Y['depth1_error']=Y['depth2_error']=.001
print('upper bound on p_right (both dips taken as seen):'); print(Y.assign(p=.98*np.minimum(S2.expit(S2.features1(Y)@np.array(O['share'])),S2.CAP1)).round(3).to_string())
