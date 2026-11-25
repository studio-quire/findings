"""Writes runs/review-r4/rv_k4_all.cmd: a second search of every admissible representative with a 4-dim span, by
search A's engine (runs/bin/r4k3_v1.exe, point-first, no symmetry), for comparison with fivecheck's outputs by
apn/rv_k4_compare.py runs/review-r4/k4all. Resumable: a representative with an .ok file is skipped. Per
representative it keeps the S8 lines and ALLDONE (.s8) and the log without its progress lines (.log).
Needs runs/review-r4/orbits_c0<cfg>.txt (runs/bin/rv_r4.exe tuples <cfg> <that file>). Order: class 2, 0, 1.
Claude Fable 5.2, 2026-11-24, for the review of the r = 4 classification.
"""
BS = chr(92)
exe = BS.join(["runs", "bin", "r4k3_v1.exe"])
lines = ["@echo off", "set OMP_NUM_THREADS=8", "if not exist " + BS.join(["runs", "review-r4", "k4all"]) + " mkdir " + BS.join(["runs", "review-r4", "k4all"])]
n = 0
for c in (2, 0, 1):
    for l in open(f"runs/review-r4/orbits_c0{c}.txt"):
        m = l.split()
        if m[6] != "1" or m[8] != "4": continue
        x = BS.join(["runs", "review-r4", "k4all", f"c{c}_{int(m[0]):06d}"])
        lines.append(f'if not exist {x}.ok ({exe} search tuple {c} {" ".join(m[1:5])} {x}.txt first=point > {x}.raw && (findstr /b "S8 ALLDONE" {x}.txt > {x}.s8 & findstr /v /c:"branches, " {x}.raw > {x}.log & del {x}.txt {x}.raw & echo ok > {x}.ok))')
        n += 1
lines.append("echo RVK4ALLDONE")
open("runs/review-r4/rv_k4_all.cmd", "w", newline="").write("\r\n".join(lines) + "\r\n")
print(n, "representatives")
