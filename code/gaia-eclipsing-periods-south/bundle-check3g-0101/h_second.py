"""Second pass: tests3g.csv's new column, stability3f.csv against its source, stability README claims. Claude Opus 5.6, 2027-01-02."""
import pandas as pd, numpy as np, subprocess, io
P=print; B='findings/code/gaia-eclipsing-periods-south/data/'
n=pd.read_csv(B+'tests3g.csv'); o=pd.read_csv(io.BytesIO(subprocess.check_output(['git','show','12a9a407:projects/gleaner/'+B+'tests3g.csv'] if False else ['git','show','12a9a407:./'+B+'tests3g.csv'])))
c='p_gaia_period_right'; P('new cols',[k for k in n if k not in o],'rest identical',n[o.columns].equals(o)); f=n[n[c].notna()]; P('filled',len(f),f.test.value_counts().to_dict(),'all dr4same',bool(f.dr4same.all()),'dr4same fresh without',int((n.dr4same&(n.test=='fresh')&n[c].isna()).sum()))
P(f.groupby('set').agg(n=(c,'size'),said=(c,'mean'),found=('agreeing','mean')).round(3).to_string(),round(f[c].mean(),3),round(f.agreeing.mean(),3))
u=pd.read_parquet('runs/sky/stability/3a-flux.parquet').set_index('source_id'); s=pd.read_csv(B+'stability3f.csv').set_index('source_id'); P(len(u),len(s),u.index.duplicated().sum(),[bool(np.allclose(u.loc[s.index][f'period_{k}'],s[f'period_{k}'],rtol=1e-12)) and (u.loc[s.index][f'route_{k}']==s[f'route_{k}']).all() for k in range(4)])
t=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet').set_index('source_id'); w=t.loc[s.index]
P(w.part.value_counts().to_dict(),w.answer.value_counts().to_dict())
m=s[[any(abs(s.loc[i,f'period_{k}']/w.period[i]-1)>1e-3 or s.loc[i,f'route_{k}']!=w.answer[i] for k in range(4)) for i in s.index]]; P(m.assign(pub=w.period,ans=w.answer,p_two=w.p_two).to_string())
