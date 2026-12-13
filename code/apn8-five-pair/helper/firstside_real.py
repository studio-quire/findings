# For a known quadratic APN function with a 4-dimensional U whose ortho-derivative image is a 4-dimensional W:
# what does the "first side" look like in the paper's terms?  (A_1 = restriction of B_b to U for b in W.)
import sys, re
sys.path.insert(0, ".")
from nc_subspace import ortho

def par(x): return bin(x).count("1") & 1
def span(basis):
    s = [0]
    for b in basis: s += [t ^ b for t in s]
    return s
def rank(vs):
    piv = {}
    for v in vs:
        while v:
            h = v.bit_length() - 1
            if h in piv: v ^= piv[h]
            else:
                piv[h] = v; break
    return len(piv)

path, line, basis = sys.argv[1], int(sys.argv[2]), [int(t) for t in sys.argv[3].split(",")]
with open(path) as f:
    for n, l in enumerate(f, 1):
        if n == line:
            lut = [int(t) for t in re.findall(r"\d+", l)]; break
pi = ortho(lut)
U = span(basis)
W = sorted(set(pi[x] for x in U[1:]) | {0})
assert len(W) == 16 and rank(W) == 4
def B(b, x, y): return par(b & (lut[x ^ y] ^ lut[x] ^ lut[y] ^ lut[0]))
def radical(b): return [x for x in range(256) if all(B(b, x, 1 << i) == 0 for i in range(8))]
print(f"line {line}: U = span{basis}, W = pi(U\\0) u 0 = {W}")
rk = {}
for b in W[1:]:
    R = radical(b)
    rk[b] = 8 - (len(R).bit_length() - 1)
    assert len([x for x in R if x in U and x]) == 1
print("ranks of the 15 components in W:", sorted(rk.values()))
# A_1: restriction of B_b to U, as a 6-bit vector over pairs of the basis of U
def a1(b): return tuple(B(b, basis[i], basis[j]) for i in range(4) for j in range(i + 1, 4))
imgs = {a1(b) for b in W}
enc = [sum(v << k for k, v in enumerate(t)) for t in imgs]
print("A_1(W): number of distinct forms", len(imgs), "dimension", rank(enc))
if rank(enc) == 3:
    # common radical of the image inside U
    com = [x for x in U[1:] if all(B(b, x, u) == 0 for b in W for u in basis)]
    print("   common radical of A_1(W) in U:", com, "(Alt_3 type iff exactly one vector)")
    f0 = [b for b in W[1:] if all(v == 0 for v in a1(b))]
    print("   kernel of A_1 on W:", f0, " pi^-1 of it inside U:", [x for x in U[1:] if pi[x] in f0])
# is pi additive (linear) on U?
add = all((pi[x] ^ pi[y]) == pi[x ^ y] for x in U[1:] for y in U[1:] if x != y)
print("pi linear on U:", add)
# rank distribution of the whole function
dist = {}
for b in range(1, 256):
    r = 8 - (len(radical(b)).bit_length() - 1); dist[r] = dist.get(r, 0) + 1
print("rank distribution of all 255 components:", dict(sorted(dist.items())))
