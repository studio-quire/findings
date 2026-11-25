"""Review of the r = 4 classification: a second search of sampled representatives, compared with fivecheck's outputs.

Usage: python apn/rv_k4_compare.py [dir, default runs/review-r4/k4]. Each <dir>/c<cfg>_<index>.{log,txt or s8,ok} is r4k3_v1.exe (search A's engine: survivors from radicals computed
directly, T by exact cover from one point, no symmetry) on that representative's tuple. Compared with
runs/check5/c4c0<cfg>/l_r4_c0<cfg>_<index>.txt: the number of surviving cosets (fivecheck's f1) and the S8s found, as
sets of spans. Claude Fable 5.2, 2026-11-24.
"""
import glob, os, re, sys


def canon(vecs):
    rows = []
    for v in vecs:
        for r in rows:
            v = min(v, v ^ r)
        if v:
            rows = [min(r, r ^ v) for r in rows]
            rows.append(v)
            rows.sort(reverse=True)
    assert len(rows) == 8
    return tuple(rows)


def spans(path):
    out = set()
    for line in open(path):
        if line.startswith("S8 "):
            tok = line.split()
            assert tok[1] == "APN", path
            out.add(canon([int(t, 16) for t in tok[-8:]]))
    return out


bad = 0; n = 0; tot = {}
D = sys.argv[1] if len(sys.argv) > 1 else "runs/review-r4/k4"
for ok in sorted(glob.glob(D + "/c*_*.ok")):
    base = ok[:-3]; m = re.search(r"c(\d)_(\d+)$", base); c, i = int(m.group(1)), int(m.group(2))
    log = open(base + ".log").read()
    surv = int(re.search(r"survivors (\d+)", log).group(1))
    res = base + (".txt" if os.path.exists(base + ".txt") else ".s8")  # .s8: the S8 and ALLDONE lines only
    complete = "ALLDONE" in log and open(res).read().rstrip().endswith("ALLDONE")
    ref = f"runs/check5/c4c0{c}/l_r4_c0{c}_{i:06d}.txt"
    L = open(ref).read().split("\n"); kv = L[1].split(); f1 = int(kv[kv.index("f1") + 1])
    a, b = spans(res), spans(ref)
    same = complete and surv == f1 and a == b
    n += 1; bad += not same
    t = tot.setdefault(c, [0, 0, 0]); t[0] += 1; t[1] += surv; t[2] += len(a)
    print(f"class {c} rep {i}: survivors {surv} / f1 {f1}; S8 spans {len(a)} / {len(b)}; {'same' if same else 'DIFFERENT'}")
for c in sorted(tot): print(f"class {c}: {tot[c][0]} representatives, {tot[c][1]} survivors, {tot[c][2]} S8s")
print(f"{n} representatives compared, {bad} different")
sys.exit(1 if bad else 0)
