"""Step 3a, spent runs: which ratio to the known period the wrong answers have, and what Gaia said of them. Claude Opus 5.6."""
import sys; 0
import path3f as P, pandas as pd
from step2_known import rel
for s in ('test3','dev_disk','bulge3','dev_bulge'):
    D=pd.read_parquet(f'step3/run-{s}.parquet'); K=pd.read_parquet(f'step3/{s}.parquet').set_index('source_id').ogle_period
    D['r']=[rel(1/p,k) if p==p else 'none' for p,k in zip(D.period,K.reindex(D.source_id))]; D['ra']=[rel(1/p,k) if p==p else 'none' for p,k in zip(D.ztf_period,K.reindex(D.source_id))]
    print(s,'witness',D[D.route=='witness'].r.value_counts().to_dict(),'| ASAS-SN alone',D.ra.value_counts().to_dict())
    X=D[~D.ra.isin(['1/1','1/2','2/1','none'])]; print('   ASAS-SN alone wrong, Gaia yes:',pd.crosstab(X.ra,X.word).to_dict())
