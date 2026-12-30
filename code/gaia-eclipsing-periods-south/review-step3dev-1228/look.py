import pandas as pd, numpy as np, json
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
for s in ['dev_disk','dev_tess','dev_bulge','dev_bright']:
    K=pd.read_parquet(f'runs/sky/step3/{s}.parquet'); D=pd.read_parquet(f'runs/sky/step3/run-{s}.parquet'); G=pd.read_parquet(f'runs/sky/step3/gaia-{s}.parquet')
    print(s,len(K),len(D),len(G)); print(list(K.columns)); print(list(D.columns)); print(D.route.value_counts().to_dict(), G.route.value_counts().to_dict())
    print(K.head(2).to_string())
print(json.load(open('runs/sky/step2/odds-test.json')))
