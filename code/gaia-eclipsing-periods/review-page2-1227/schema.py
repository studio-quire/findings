import pandas as pd, glob, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
for f in ['table','scored-test','scored-outside-tess-css','scored-agree','run-solve','ephem-solve','gaps','ogle-check-test','solve','settle','witness','gaps-test','scored-known']:
    t=pd.read_parquet(f'step2/{f}.parquet')
    print(f, t.shape); print(list(t.columns)); print(t.head(2).T.to_string()[:3000]); print()
