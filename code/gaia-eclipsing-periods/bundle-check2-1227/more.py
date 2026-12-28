"""Bundle check, part 5: what the page's readers could trip on. Claude Opus 5.6, 2026-12-27. Run from the repo root."""
import ast, difflib, glob, json, os
import numpy as np, pandas as pd
B='findings/code/gaia-eclipsing-periods'; A=pd.read_parquet('runs/sky/deposit2/gaia-dr4-eclipsing-periods.parquet'); A=A[A.answer!="can't say"]
g=pd.read_parquet('runs/sky/step2/gaps.parquet'); m=A.merge(g[['source_id','t_first','t_last']],on='source_id'); off=(m.epoch_bjd_tdb<m.t_first)|(m.epoch_bjd_tdb>m.t_last); print('epoch outside the readings',off.sum(),m[off].answer.value_counts().to_dict(),'all poor',(m[off].ephemeris=='poor').all())
sp=(m.t_last-m.t_first)/365.25; mid=(m.epoch_bjd_tdb-2451544.5)/365.25+2000
for y in (2027.0,2027.5,2028.0): print(' spans from the epoch to',y,((y-mid)/sp).median(),'| from the middle',((y-((m.t_first+m.t_last)/2-2451544.5)/365.25-2000)/sp).median())
G=A[A.ephemeris.isin(['ok','one dip unseen'])]; print('end of 2027:'); 
for a,x in G.groupby('answer'): e=np.hypot(x.epoch_error,np.round((2461771.5-x.epoch_bjd_tdb)/x.period)*x.period_error)*1440; print('  ',a,round(e.median(),2),round(e.quantile(.9),2))
S=pd.read_csv(B+'/data/tests.csv',dtype={'test':str}); q=S.period/S.their_period; loose=(abs(q-1)<.002)|(abs(q/2-1)<.002)|(abs(q*2-1)<.002); print('right up to two by 0.2% instead of a quarter cycle: disagree',pd.crosstab(S.test,[S.right_up_to_two,loose]))
df=abs(1/S.period-1/S.their_period); st=np.zeros(len(S),bool); f,f0=1/S.period,1/S.their_period
for k in (1,2,.5): st|=(abs(f-f0*k)<.25/1900+np.where(S.set=='tess',.005*f0*k,0))
print('my own quarter-cycle rule against the column: disagree',(st!=(S.right_up_to_two==1)).sum()); print(S[st!=(S.right_up_to_two==1)][['test','set','period','their_period','right_up_to_two']].head(8))
j=A[(A.answer=='joint')]; z=j[j.ztf_period.notna()]
for d in (1,2,3): print(d,'joint+ZTF by the column rule',(abs(z.period/d-1)<.003).sum(),'by log',(abs(np.log(z.period/d))<np.log(1.003)).sum(),'without ZTF search',(abs(j[j.ztf_period.isna()].period/d-1)<.003).sum())
E=pd.read_csv(B+'/data/errors-test.csv'); dl=(1/E.P_listed-1/E.P_ogle_data).abs(); fe=E.P_ogle_data_err/E.P_ogle_data**2; print('listed offset in frequency, rank corr with fit error, 1/span, period',[round(dl.corr(x,method='spearman'),2) for x in (fe,1/E.span_ogle,E.P)],'fit error against period',round(fe.corr(E.P,method='spearman'),2))
have={os.path.basename(f)[:-3] for f in glob.glob(B+'/code/**/*.py',recursive=True)}; loc={os.path.basename(f)[:-3] for f in glob.glob('sky/*.py')}
for f in glob.glob(B+'/code/**/*.py',recursive=True):
    try: t=ast.parse(open(f,encoding='utf8').read())
    except SyntaxError: continue
    n={a.name.split('.')[0] for x in ast.walk(t) if isinstance(x,ast.Import) for a in x.names}|{x.module.split('.')[0] for x in ast.walk(t) if isinstance(x,ast.ImportFrom) and x.module}
    if (n&loc)-have: print('imports a script not published',f,(n&loc)-have)
print('lines dropped by clean_copy:')
for f in glob.glob(B+'/**/*',recursive=True):
    r=os.path.relpath(f,B).replace('\\','/')
    for s in ('sky/'+r.removeprefix('code/'),'sky/bundle2/'+r,'sky/logs2/'+r.removeprefix('logs/'),'sky/'+r.replace('review-step2b-1221/','review-step2b/')):
        if os.path.isfile(s) and not f.endswith('.png'):
            a,b=open(s,encoding='utf8',errors='replace').read().splitlines(),open(f,encoding='utf8',errors='replace').read().splitlines()
            for l in difflib.unified_diff(a,b,lineterm='',n=0):
                if l[0] in '+-' and l[:3] not in('+++','---'): print('  ',r,l[:230])
            break
for n in ('odds','odds-test','ephem-errors'): print(n,open(f'runs/sky/step2/{n}.json').read().strip())
n=0
for f in glob.glob('runs/sky/checks-1227/snad-*.json'):
    J=json.load(open(f)); it=J.values() if isinstance(J,dict) else J; c=sum(len(v.get('lc',[])) if isinstance(v,dict) else 0 for v in it); n+=c; print(os.path.basename(f),c)
print('SNAD readings',n); print(open('runs/sky/checks-1227/known3.txt').read())
