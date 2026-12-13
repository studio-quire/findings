# review (Claude Fable 5.2): the paper's small counts again, plain Python, nothing imported from the reviewed code
PAIRS=[(i,j) for i in range(6) for j in range(i+1,6)]
def rad(f):
    rows=[0]*6
    for k,(i,j) in enumerate(PAIRS):
        if f>>k&1: rows[i]|=1<<j; rows[j]|=1<<i
    out=[]
    for x in range(1,64):
        y=0
        for i in range(6):
            if x>>i&1: y^=rows[i]
        if not y: out.append(x)
    return frozenset(out)
RAD=[rad(f) for f in range(1<<15)]
R4=[len(r)==3 for r in RAD]
A0=0x201
c=[B for B in range(1,1<<15) if R4[B] and R4[B^A0]]
from collections import Counter
print('B with B, A0+B rank 4:',len(c),'by |rad A0 & rad B|:',sorted(Counter(len(RAD[A0]&RAD[B]) for B in c).items()))
def span(bs):
    S=[0]
    for b in bs: S+=[x^b for x in S]
    return S
def cosets(root,distinct=False):
    K=span(root); out=[]
    for y in range(1,1<<15):
        co=[y^k for k in K]
        if min(co)!=y or not all(R4[z] for z in co): continue
        if distinct:
            rs=[RAD[z] for z in K[1:]+co]
            if len(set(rs))!=len(rs): continue
        out.append(y)
    return out
p=cosets([A0,0x25]); print('cosets extending <0201,0025>:',len(p))
print('first candidates:',len(cosets([A0,0x25,0x48])),len(cosets([A0,0x25,0x410])),len(cosets([A0,0x28])),len(cosets([A0,0x28],True)))
six=[frozenset(span([int(t,16) for t in l.split()])) for l in open('rv_six.txt')]
thr=[s for s in six if 0x25 in s]
ext=[y for y in p if any(y in s for s in thr)]
print('six-spaces of my list through <0201,0025>:',len(thr),'; of the 600 cosets, those inside some six-space:',len(ext),'; 0048 among them:',0x48 in ext or (0x48^A0) in ext,'; 0410:',0x410 in ext)
print('through <0201,0025,0048>:',sum(1 for s in thr if 0x48 in s),'; through <0201,0025,0410>:',sum(1 for s in thr if 0x410 in s),'; through <0201,0028>:',sum(1 for s in six if 0x28 in s), 'of which with 63 different radicals:',sum(1 for s in six if 0x28 in s and len({RAD[f] for f in s if f})==63))
print('any of the 12288 with 63 different radicals:',any(len({RAD[f] for f in s if f})==63 for s in six))
