"""Opus 5.6: are the 25 kept peaks really ties? 14 of Rowen's 40 breadth stars (first 7 moved, first 7 kept in a seeded order): scan only, clean and noisy (seed 1)."""
import os,sys,re,time
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,"..","..","..")); sys.path.insert(0,os.path.join(ROOT,"sky"))
txt=open(os.path.join(ROOT,"sky/logs3g/probe-plateau-breadth.txt")).read()
L=[(int(a),b=="True") for a,b in re.findall(r"'source_id': (\d+), 'stable': (True|False)",txt)]
r=np.random.default_rng(56); mv=[a for a,b in L if not b]; kp=[a for a,b in L if b]
pick=[(i,"moved") for i in r.choice(mv,7,replace=False)]+[(i,"kept") for i in r.choice(kp,7,replace=False)]
import step3_run as R3, step2_run as S2
N=S2.N; G,_=R3.gaia_for([int(i) for i,_ in pick]); t0=time.time()
for i,nm in pick:
    g0=G[int(i)]; out=[]
    for k in(0,1):
        g=g0.copy()
        if k: g[:,1]+=np.random.default_rng(1).normal(0,1e-7,len(g))
        a=N.pack(N.join(g,None)); w=a["w"]; f=N.grid(max(a["span"],3000.)); v=N.scan(a["t"],w*a["yc"],w,f,N.QS,N.NB,3*np.median(w)); p=N.peaks(f,v,a["span"],25); out.append((f,v,p,a["span"]))
    f,v,p,sp=out[0]; q=out[1][2]; lv=v[p[-1]]; rel=3e-6*lv
    share=sum(np.min(np.abs(f[j]-f[q]))<1/sp for j in p)
    tied=int((np.abs(v[p]-lv)<=max(rel,.002)).sum())
    print(f"{i} {nm}: top {v.max():.3f}, 25th kept {lv:.3f}; freqs above the 25th's level {int((v>lv+max(rel,.002)).sum())}, at it {int((np.abs(v-lv)<=max(rel,.002)).sum())}; of the 25, {tied} tied at that level; 25 in common clean/noisy {share}",flush=True)
print("s",round(time.time()-t0))
