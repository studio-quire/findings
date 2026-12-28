"""Bundle check, part 1: fingerprints, CSV against Parquet, check.py under two Pythons. Claude Opus 5.6, 2026-12-27. Run from the repo root."""
import gzip, hashlib, io, subprocess, os
import numpy as np, pandas as pd
D='runs/sky/deposit2/gaia-dr4-eclipsing-periods'; B='findings/code/gaia-eclipsing-periods'
for x in ('.parquet','.csv.gz'): print(x, hashlib.sha256(open(D+x,'rb').read()).hexdigest() in open(B+'/table.sha256').read())
P=pd.read_parquet(D+'.parquet'); C=pd.read_csv(D+'.csv.gz',dtype=str,keep_default_na=False)
print('shape',P.shape,C.shape,'same columns',list(P.columns)==list(C.columns)); print(P.dtypes.to_string())
step=dict(ra=5e-7,dec=5e-7,g_mag=5e-4,p_binary=5e-5,p_other=5e-5,p_two=5e-5,p_right=5e-5,epoch_bjd_tdb=5e-7,epoch_other_bjd_tdb=5e-7,epoch_period_corr=5e-4,other_phase=5e-6,depth=5e-5,depth_other=5e-5,gap_ztf=5e-5,gap_both=5e-5)
sig=dict(gaia_period=8,period=10,ztf_period=10,gaia_ratio=4,gaia_rival=4,period_error=3,epoch_error=3,epoch_other_error=3,other_phase_error=3)
for c in P:
    p=P[c]; s=C[c]; e=s==''; nul=p.isna()
    miss=(e!=nul).sum()
    if c in step or c in sig or c in('n_ztf','n_gaia'):
        a=pd.to_numeric(s).values.astype(float); v=p.values.astype(float); ok=~np.isnan(v)
        d=np.abs(a-v)[ok]; lim=step.get(c,0)*(1+1e-6)+3e-10 if c in step else (0 if c not in sig else np.abs(v[ok])*.5*10.**(1-sig[c])*1.0001)
        print(f'{c:22s} blanks differ {miss}  beyond rounding {(d>lim).sum()}  max diff {d.max():.3g}')
    else:
        u=p.map(lambda x:'' if x is None or x!=x else str(x)); print(f'{c:22s} blanks differ {miss}  text differs {(u!=s).sum()}', sorted(set(s))[:6] if s.nunique()<12 else '')
f=lambda t:C[t].astype(float)
print('p_two >0.9 csv/parquet',(pd.to_numeric(C.p_two)>.9).sum(),(P.p_two>.9).sum(),'| at .97',(P.p_two>=.97-1e-9).sum())
exp=open(B+'/expected-output.txt','rb').read()
for py in ('3.8.20','3.12.15'):
    r=subprocess.run([os.path.expandvars(r'%APPDATA%\uv\python\cpython-'+py+r'-windows-x86_64-none\python.exe'),B+'/check.py',D+'.csv.gz'],capture_output=True)
    print(py,'exit',r.returncode,'identical bytes',r.stdout==exp,'identical but for line endings',r.stdout.replace(b'\r\n',b'\n')==exp.replace(b'\r\n',b'\n'),r.stderr[-200:])
print('expected has CRLF', b'\r\n' in exp)
