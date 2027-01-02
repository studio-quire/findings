"""Second pass: item 9's count of readings, for the 34 stars with no period and 300 answers with the fewest G readings. Claude Opus 5.6."""
import os,sys; sys.dont_write_bytecode=True
H=os.path.abspath('sky'); sys.path.insert(0,H)
import numpy as np, pandas as pd
import step3_run as R3, step2_run as S2
N=S2.N; T=pd.read_parquet('step3g/table.parquet'); n=T[T.route=='none'].source_id.tolist(); a=T[T.answer].nsmallest(300,'ng').source_id.tolist()
G,_=R3.gaia_for(n+a)
def c(i):
    g=G[i]; b=[g[g[:,3]==k] for k in (0,1,2)]; raw=[len(x) for x in b]; j=N.join(g,None); aft=[int((j[:,3]==k).sum()) for k in (0,1,2)] if len(j) else [0]*3
    err=sum(int((x[:,2]>=.4).sum()) for x in b if len(x)>=15); tot=sum(r for r in raw if r>=15); return raw,aft,tot-err-len(j),err,len(j)
r={i:c(i) for i in n+a}; print('the 34: after the cuts, max',max(r[i][4] for i in n),'of 34 under 40:',sum(r[i][4]<40 for i in n)); print('300 answers with fewest: min after the cuts',min(r[i][4] for i in a))
for i in (4062275352592538880,5990086610249662208): print(i,'raw G,BP,RP',r[i][0],'after',r[i][1],'spikes cut',r[i][2],'errors cut',r[i][3])
print('a band under 15 after the cut but used:',sum(any(0<x<15 for x in r[i][1]) for i in r),'of',len(r))
