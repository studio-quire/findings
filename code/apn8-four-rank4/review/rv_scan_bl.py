# From Beierle-Leander's apn_8bit.txt: the quadratic APN tables with four rank-4 components, as S8 lines
# (8 forms straight from the table), for rv_r4 canon.
import re, sys
def rank8(rows):
    rows = list(rows); r = 0
    for bit in range(8):
        p = next((i for i in range(r, 8) if rows[i] >> bit & 1), None)
        if p is None: continue
        rows[p], rows[r] = rows[r], rows[p]
        for i in range(8):
            if i != r and rows[i] >> bit & 1: rows[i] ^= rows[r]
        r += 1
    return r
out = []; n = 0; quad = 0
for ln in open("runs/known/apn_8bit.txt"):
    F = [int(x) for x in re.findall(r"\d+", ln)]
    if len(F) != 256: continue
    n += 1
    # quadratic: second derivative D_a D_b F constant in x, tested on basis directions and a few x
    B = [[F[(1 << i) ^ (1 << j)] ^ F[1 << i] ^ F[1 << j] ^ F[0] if i != j else 0 for j in range(8)] for i in range(8)]
    ok = True
    for x in (3, 77, 130, 201, 255):
        for i in range(8):
            for j in range(i + 1, 8):
                if F[x ^ (1 << i) ^ (1 << j)] ^ F[x ^ (1 << i)] ^ F[x ^ (1 << j)] ^ F[x] != B[i][j]: ok = False
    if not ok: continue
    quad += 1
    forms = []
    for b in range(8):
        forms.append([sum(((B[i][j] >> b) & 1) << j for j in range(8)) for i in range(8)])
    n4 = 0
    for m in range(1, 256):
        rows = [0] * 8
        for b in range(8):
            if m >> b & 1: rows = [r ^ s for r, s in zip(rows, forms[b])]
        if rank8(rows) == 4: n4 += 1
    if n4 >= 4:
        out.append("%d %d : " % (n, n4) + " ".join("%016x" % sum(forms[b][i] << (8 * i) for i in range(8)) for b in range(8)))
open("runs/review-r4/bl_n4.txt", "w").write("\n".join(out) + "\n")
print("tables", n, "quadratic (sampled test)", quad, "with >= 4 rank-4 components", len(out), [l.split(" :")[0] for l in out])
