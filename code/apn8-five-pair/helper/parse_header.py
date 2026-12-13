# Reads the released case_b_830.h as data and writes plain numbers; checks A1_ROWS against the formula for V_B.
import re, sys
src, out = sys.argv[1], sys.argv[2]
txt = open(src, encoding="utf-8").read()
a1 = re.search(r"A1_ROWS\[32\]\[5\]\s*=\s*\{(.*?)\};", txt, re.S).group(1)
rows = [[int(t) for t in re.findall(r"\d+", line)] for line in re.findall(r"\{([^{}]*)\}", a1)]
assert len(rows) == 32 and all(len(r) == 5 for r in rows)
cm = re.search(r"C_MATS\[830\]\[3\]\s*=\s*\{(.*?)\};", txt, re.S).group(1)
cols = [[int(t) for t in re.findall(r"(\d+)u", line)] for line in re.findall(r"\{([^{}]*)\}", cm)]
assert len(cols) == 830 and all(len(c) == 3 for c in cols)

def vb(b):
    # A_1(b) = sum_{i<4} b_i eps0^eps_{i+1} + b_4 (eps1^eps4 + eps2^eps3), rows as 5-bit masks
    m = [0] * 5
    def add(i, j):
        m[i] ^= 1 << j; m[j] ^= 1 << i
    for i in range(4):
        if (b >> i) & 1: add(0, i + 1)
    if (b >> 4) & 1:
        add(1, 4); add(2, 3)
    return m
ok = all(vb(b) == rows[b] for b in range(32))
print("A1_ROWS equals the star-space formula for all 32 b:", ok)
with open(out, "w") as f:
    for c in cols:
        f.write(f"{c[0]} {c[1]} {c[2]}\n")
print("wrote", len(cols), "column triples; reps:", {s: cols[s] for s in (0, 2, 18, 19, 122, 140)})
