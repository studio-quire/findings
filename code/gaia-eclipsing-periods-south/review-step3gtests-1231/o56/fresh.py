"""Is there OGLE truth left for a fresh test, just outside the selection? Catalogue columns only. Opus 5.6."""
import pandas as pd
T=pd.read_parquet('runs/sky/table-public.parquet',columns=['source_id','dec','g_mag','p_binary','p_other','sky','ogle_id','ogle_relation'])
T=T[T.ogle_id.notna()]; used=set()
for s in ('disk','clouds','edge'): used|=set(pd.read_parquet(f'runs/sky/step3g/pool_{s}.parquet').source_id)
T=T[~T.source_id.isin(used)]; T['gd']=T.ogle_id.str.contains('-GD-')
S=T[(T.sky=='clouds')|(T.gd&(T.dec<=-28)&(T.g_mag>=17))]
S=S.assign(rightdr4=S.ogle_relation.isin(['1/1','1/2','2/1']),pb=pd.cut(S.p_binary,[0,.5,.7,.8,.9,1]),po=pd.cut(S.p_other,[0,.2,.35,.5,1]))
print(S.groupby(['sky','po','pb'],observed=True).agg(n=('dec','size'),dr4wrong=('rightdr4',lambda x:(~x).sum())).to_string())
