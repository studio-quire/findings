"""The pilot's spent development stars (step3f/pilot.ids: OGLE's northern disk, Gaia's period wrong) that have both an ASAS-SN curve
and Gaia's readings on disk, through the whole path: the design's reader with and without the conversion, 3a's reader, Gaia alone.
Full search. OGLE's period is the judge. One process.   Claude Opus 5.6, 2026-12-30."""
import path3f as P, pandas as pd, os, time, copy, sys
from path3f import N, rel
src, out = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('step3f/pilot.ids', 'real_dev.csv')
ids=[int(x) for x in open(src)]; ids=[i for i in ids if os.path.exists(f'asassn/v3/{i}.csv')]; G,_=P.S3.gaia_for(ids); ids=[i for i in ids if i in G]
T=pd.read_parquet('table-public.parquet').set_index('source_id'); R=P.prior(); rows=[]; T0=time.process_time(); real=N.solve; memo={}
def solve(a,*x):
    k=(len(a),float(a[:,1].sum()))
    if k not in memo: memo[k]=real(a.copy(),*x)
    return copy.deepcopy(memo[k])
N.solve=solve; print(len(ids),flush=True)
for i in ids:
    if time.process_time()-T0>560: print('stopped at the limit'); break
    memo.clear(); v=P.visits(pd.read_csv(f'asassn/v3/{i}.csv',comment='#')); zf,z3=P.reader(v,'flux'),P.reader(v,'3a'); p=T.ogle_period[i]; o=dict(id=i,G=T.g_mag[i],known=p)
    for n,q in (('conv',P.star(zf,G[i],R,True)),('flux',P.star(zf,G[i],R)),('r3a',P.star(z3,G[i],R)),('gaia',P.star(None,G[i],R))):
        o.update({n+'_'+a:b for a,b in q.items()}); o[n+'_rel']=rel(1/q['period'],p) if 'period' in q else 'none'; o[n+'_rel1']=rel(1/q['p1'],p) if 'p1' in q else 'none'
    rows.append(o); pd.DataFrame(rows).to_csv(P.OUT+'/'+out,index=False)
D=pd.DataFrame(rows).merge(pd.read_csv(P.OUT+'/noise.csv')[['id','sn','crowd','excess']].drop_duplicates('id'),on='id',how='left'); pd.set_option('display.width',250)
print(D[['G','sn','crowd','excess','known']+[n+s for n in ('conv','flux','r3a','gaia') for s in ('_rel1','_route','_rel') if n+s in D]].round(2).to_string()); print('cpu',time.process_time()-T0)
