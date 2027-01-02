"""Which G<17 stars to solve have readings in V3's copy; provenance of the rerun's folders. Claude Opus 5.6."""
import pandas as pd, glob
t=pd.read_parquet('runs/sky/step3g/table.parquet',columns=['source_id','g_mag','run','ng']); b=set(t.source_id[t.g_mag<17]); r=pd.read_parquet('runs/sky/step3/gaia-rerun.parquet').set_index('source_id'); old=pd.read_parquet('runs/sky/step3g/table-0101-before-rerun.parquet').set_index('source_id')
H={}
for d in ('v3','rest','tess','ogle','v3-esa','v3-check','step3g'):
    s=set()
    for f in glob.glob(f'runs/sky/lc/{d}/part-*.csv'):
        try: s|=set(pd.read_csv(f,usecols=['source_id']).source_id)
        except Exception as e: pass
    H[d]=s&b; print(d,len(glob.glob(f'runs/sky/lc/{d}/*')),'holds of the 731:',len(H[d]))
st={i for i in b if old.ng[i]==0}; v=H['v3']; print('in v3, not stale',len(v-st),'in v3 stale',len(v&st),'v3 and tess/ogle',len(v&(H['tess']|H['ogle'])))
mv={i for i in b-st if abs(old.period[i]/r.period[i]-1)>1e-3}; print('moved',len(mv),'of them in v3',len(mv&v),'in rest',len(mv&H['rest']),'in tess/ogle',len(mv&(H['tess']|H['ogle'])))
o={i for i in b-st if old.answer[i] and old.p_two[i]>=.9}; print('offered before',len(o),'of them in v3',len(o&v))
