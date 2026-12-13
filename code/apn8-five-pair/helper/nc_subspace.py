# Necessary condition from Shittu's Lemma 3.2, tested on known quadratic APN functions in dimension 8.
# If F is CCZ-equivalent to a permutation there are subspaces U_1, U_2 (dims (6,2),(6,4),(5,5),(5,3) or (4,4))
# on which the ortho-derivative pi (x -> the unique nonzero b with x in rad B_b) maps U_i\0 bijectively onto
# W_i\0 for a subspace W_i.  Equivalently pi is additive on U_i: pi(x)+pi(y) = pi(x+y) for all x != y in U_i\0.
# So a first test: does pi have an "additive" subspace of dimension >= 4 at all?
# Reads look-up tables "{v0, v1, ..., v255}" one per line.  Prints, per file, the histogram of the largest
# additive subspace dimension and the number of additive 2-dimensional subspaces.
import sys, re, collections

def ortho(lut):
    """pi[a] for a != 0: the nonzero b with b.(F(x+a)+F(x)+F(a)+F(0)) = 0 for all x; None if F is not APN-shaped."""
    pi = [0] * 256
    f0 = lut[0]
    for a in range(1, 256):
        # image of x -> F(x+a)+F(x)+F(a)+F(0) is a hyperplane for quadratic APN; find its annihilator
        basis = []
        piv = {}
        for x in range(256):
            v = lut[x ^ a] ^ lut[x] ^ lut[a] ^ f0
            while v:
                h = v.bit_length() - 1
                if h in piv: v ^= piv[h]
                else:
                    piv[h] = v; break
        if len(piv) != 7:
            return None
        cands = [b for b in range(1, 256) if all(bin(b & p).count("1") % 2 == 0 for p in piv.values())]
        if len(cands) != 1:
            return None
        pi[a] = cands[0]
    return pi

def is_quadratic(lut):
    f0 = lut[0]
    # second derivative constant in x: check B(x,y) bilinear on a basis-generated sample
    for a in (1, 2, 4, 8, 16, 32, 64, 128):
        for b in (1, 2, 4, 8, 16, 32, 64, 128):
            c = lut[a ^ b] ^ lut[a] ^ lut[b] ^ f0
            for x in (3, 5, 90, 165, 255, 77):
                if lut[x ^ a ^ b] ^ lut[x ^ a] ^ lut[x ^ b] ^ lut[x] != c:
                    return False
    return True

def analyse(pi):
    add = [[False] * 256 for _ in range(256)]
    lines = 0
    for x in range(1, 256):
        px = pi[x]; row = add[x]
        for y in range(1, 256):
            if x != y and (px ^ pi[y]) == pi[x ^ y]:
                row[y] = True
    lines = sum(1 for x in range(1, 256) for y in range(x + 1, 256) if add[x][y] and (x ^ y) > y)
    # grow additive subspaces: a subspace is additive iff all pairs of distinct nonzero elements are
    best = 1
    level = set()
    for x in range(1, 256):
        for y in range(x + 1, 256):
            if add[x][y]:
                level.add(frozenset((x, y, x ^ y)))
    counts = {2: len(level)}
    d = 2
    while level:
        best = d
        nxt = set()
        for S in level:
            Sl = list(S)
            for z in range(1, 256):
                if z in S: continue
                if all(add[z][s] for s in Sl):
                    T = set(S); T.add(z)
                    ok = True
                    for s in Sl:
                        T.add(s ^ z)
                    Tl = list(T)
                    for i in range(len(Tl)):
                        ri = add[Tl[i]]
                        for j in range(i + 1, len(Tl)):
                            if not ri[Tl[j]]:
                                ok = False; break
                        if not ok: break
                    if ok:
                        nxt.add(frozenset(T))
        d += 1
        if nxt: counts[d] = len(nxt)
        level = nxt
    return best, counts

def gf_mul(a, b, poly=0x11d):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 0x100: a ^= poly
        b >>= 1
    return r
def gf_pow(a, e):
    r = 1
    while e:
        if e & 1: r = gf_mul(r, a)
        a = gf_mul(a, a); e >>= 1
    return r

def run(name, luts):
    hist = collections.Counter(); linehist = collections.Counter(); bad = 0; shown = 0
    for idx, lut in luts:
        if not is_quadratic(lut): bad += 1; continue
        pi = ortho(lut)
        if pi is None: bad += 1; continue
        best, counts = analyse(pi)
        hist[best] += 1; linehist[counts.get(2, 0)] += 1
        if best >= 3 and shown < 12:
            shown += 1
            print(f"  {name} #{idx}: largest additive subspace dim {best}, counts by dim {counts}")
    print(f"{name}: functions {sum(hist.values())} (skipped {bad}); largest additive subspace dim -> count: {dict(sorted(hist.items()))}")
    ls = sorted(linehist.items())
    print(f"   additive 2-dim subspaces per function: min {ls[0][0]}, max {ls[-1][0]}")

if __name__ == "__main__":
    gold = [("x^3", [gf_pow(x, 3) for x in range(256)]), ("x^9", [gf_pow(x, 9) for x in range(256)])]
    for nm, lut in gold:
        run("Gold " + nm, [(0, lut)])
    for path, first, count in [(sys.argv[i], int(sys.argv[i + 1]), int(sys.argv[i + 2])) for i in range(1, len(sys.argv) - 2, 3)]:
        luts = []
        with open(path) as f:
            for n, line in enumerate(f):
                if n < first: continue
                if n >= first + count: break
                nums = [int(t) for t in re.findall(r"\d+", line)]
                if len(nums) == 256: luts.append((n + 1, nums))
        run(path.replace("\\", "/").split("/")[-1], luts)
