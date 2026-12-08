import re,collections
BA={0:'0_0_0',1:'0_0_6',2:'0_0_1',3:'0_6_9',4:'0_1_2',5:'0_1_6',6:'0_1_12'}
for c in range(7):
    n=None; R={}; sol=collections.Counter(); bad=0; dupdiff=0; done=0; hdr=[]; other=0; cov=collections.Counter(); osz=collections.Counter(); tot=0; solsum=0; cnt_sol_lines=0
    for l in open(f"runs/r3b/run-{c}.txt"):
        if l[0]=='#':
            hdr.append(l.strip()[:120]); m=re.search(r'(\d+) nodes',l)
            if m and 'first level' in l: n=int(m.group(1))
        elif l.startswith('R '):
            f=l.split(); kv=dict(zip(f[3::2],f[4::2])); j=int(f[1])
            body=' '.join(f[1:-4])
            if not l.endswith('\n') or 'ms' not in kv: bad+=1000
            if j in R and R[j][0]!=body: dupdiff+=1
            R[j]=(body,int(kv['cover']),int(kv['sols']),int(kv['osize']),f[2])
            if int(kv['bad']): bad+=1
        elif l.startswith('SOL '):
            f=l.split(); sol[(int(f[1]),' '.join(f[4:9]))]+=1; cnt_sol_lines+=1
        elif l.startswith('DONE'): done+=1
        else: other+=1
    miss=[j for j in range(n) if j not in R]
    # sols per node from distinct SOL lines vs R's sols
    pn=collections.Counter()
    for (j,T) in sol: pn[j]+=1
    mism=sum(1 for j in R if R[j][2]!=pn.get(j,0))
    ossum=sum(v[3] for v in R.values())
    print(c,hdr[:2]); print("  n",n,"R",len(R),"missing",len(miss),"bad",bad,"dupdiff",dupdiff,"DONE",done,"other",other,"SOL lines",cnt_sol_lines,"distinct (node,T)",len(sol),"R.sols!=SOLs at",mism,"nodes; osize sum",ossum)
    if c in (5,6):
        b=collections.Counter((v[1],v[2]) for v in R.values())
        a=collections.Counter()
        for l in open(f"runs/r3/a/out_{BA[c]}.txt"):
            if l.startswith('done '):
                f=l.split(); a[(int(f[3]),int(f[15]))]+=1
        print("  A (w,found) multiset == B (cover,sols) multiset:",a==b, sorted((k,v) for k,v in a.items() if k[1]) , sorted((k,v) for k,v in b.items() if k[1]))
