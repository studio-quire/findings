import re,sys,collections
orbs=["0_0_0","0_0_1","0_0_6","0_1_2","0_1_6","0_1_12","0_6_9"]
dre=re.compile(r"^done (\d+) w (\d+) lo (\d+) hi (\d+) c1 (\d+) t2 (\d+) T4 (\d+) found (\d+) ([\d.]+) s\n$")
for o in orbs:
    tasks={}
    hdr=None
    for l in open(f"runs/r3/a/tasks_{o}.txt"):
        if l[0]=='#': hdr=l.strip()[:90]; continue
        k,w,lo,hi=map(int,l.split()); assert k not in tasks; tasks[k]=(w,lo,hi)
    done={}; s8=0; nota=0; other=[]; pend=0; foundsum=0; dup=0; mism=0; c1zero=0; bads8=0
    raw=open(f"runs/r3/a/out_{o}.txt",'rb').read().decode('ascii')
    raw=raw.replace(chr(13)+chr(10),chr(10)); assert chr(13) not in raw; lines=raw.split(chr(10)); assert lines[-1]==''
    for l in lines[:-1]:
        l+='\n'
        m=dre.match(l)
        if m:
            k=int(m.group(1)); v=tuple(int(m.group(i)) for i in (2,3,4))
            if k in done: dup+=1
            if k not in tasks or tasks[k]!=v: mism+=1
            if pend!=int(m.group(8)): mism+=1000
            pend=0
            done[k]=v; foundsum+=int(m.group(8))
            if int(m.group(5))==0: c1zero+=1
        elif l.startswith("S8 "):
            s8+=1; pend+=1
            if not l.startswith("S8 APN"): nota+=1
            t=l.split()
            if len(t)!=21 or any(len(x)!=16 for x in t[-8:]): bads8+=1
        else: other.append(l.strip()[:100])
    miss=set(tasks)-set(done)
    print(o,hdr); print("  tasks",len(tasks),"done",len(done),"missing",len(miss),"extra",len(set(done)-set(tasks)),"dup",dup,"mismatch",mism,"S8",s8,"notAPN",nota,"badS8",bads8,"foundsum",foundsum,"c1zero",c1zero)
    for x in other: print("   |",x)
