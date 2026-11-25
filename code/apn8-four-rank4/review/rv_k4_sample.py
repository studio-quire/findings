# Writes rv_k4.cmd: a sample of representatives through search A's engine (r4k3_v1.exe), point-first, no symmetry.
import random
random.seed(20261124)
BS = chr(92)
lines = ["@echo off", "set OMP_NUM_THREADS=8"]
pick = {}
for c in range(3):
    mine = [l.split() for l in open(f"runs/review-r4/orbits_c0{c}.txt")]
    adm = [int(m[0]) for m in mine if m[6] == "1" and m[8] == "4"]
    info = {}
    for i in adm:
        L = open(f"runs/check5/c4c0{c}/l_r4_c0{c}_{i:06d}.txt").read().split("\n")
        kv = L[1].split()
        info[i] = int(kv[kv.index("nodes") + 3])
    n = {0: 24, 1: 12, 2: 5}[c]
    s = set(random.sample(adm, n))
    s |= set(sorted(adm, key=lambda i: -info[i])[:2])
    if c == 1: s.add(5203)
    if c == 2: s |= {2, 4, 176, 208}
    pick[c] = sorted(s)
    for i in pick[c]:
        d = mine[i][1:5]
        out = BS.join(["runs", "review-r4", "k4", f"c{c}_{i:06d}"])
        exe = BS.join(["runs", "bin", "r4k3_v1.exe"])
        lines.append(f"if not exist {out}.ok ({exe} search tuple {c} {' '.join(d)} {out}.txt first=point > {out}.log && echo ok > {out}.ok)")
lines.append("echo RVK4DONE")
open("runs/review-r4/rv_k4.cmd", "w", newline="").write("\r\n".join(lines) + "\r\n")
print(pick, sum(len(v) for v in pick.values()))
