# The exact necessary condition from Lemma 3.2 (not additivity): a subspace U of dimension d with
# pi(U \ 0) u {0} a d-dimensional subspace, pi the ortho-derivative.  d = 4, 5, 6 are what the five profiles need.
# Brute force over all subspaces of F_2^8 of each dimension, in reduced echelon form.
import sys, re, itertools, time
sys.path.insert(0, ".")
from nc_subspace import ortho, is_quadratic, gf_pow

def subspaces(n, d):
    """yield bases (lists of ints) of all d-dimensional subspaces of F_2^n, each once (echelon form)."""
    for piv in itertools.combinations(range(n), d):
        pivset = set(piv)
        free = [[c for c in range(p + 1, n) if c not in pivset] for p in piv]
        ranges = [range(1 << len(fr)) for fr in free]
        for choice in itertools.product(*ranges):
            basis = []
            for p, fr, ch in zip(piv, free, choice):
                v = 1 << p
                for k, c in enumerate(fr):
                    if (ch >> k) & 1: v |= 1 << c
                basis.append(v)
            yield basis

def has_image_subspace(pi, d, limit_report=3):
    hits = []
    count = 0
    for basis in subspaces(8, d):
        count += 1
        # walk the span, keeping an echelon basis of the images; stop once the image rank exceeds d
        piv = {}
        ok = True
        span = [0]
        for b in basis:
            span += [s ^ b for s in span]
        seen = set()
        for x in span[1:]:
            v = pi[x]
            if v in seen: ok = False; break
            seen.add(v)
            while v:
                h = v.bit_length() - 1
                if h in piv: v ^= piv[h]
                else:
                    piv[h] = v
                    break
            if len(piv) > d: ok = False; break
        if ok and len(piv) == d:
            hits.append(basis)
    return count, hits

def load(path, lines):
    out = []
    want = set(lines)
    with open(path) as f:
        for n, line in enumerate(f, 1):
            if n in want:
                nums = [int(t) for t in re.findall(r"\d+", line)]
                if len(nums) == 256: out.append((f"{path.replace(chr(92), '/').split('/')[-1]}#{n}", nums))
            if n > max(want): break
    return out

if __name__ == "__main__":
    dims = [int(t) for t in sys.argv[1].split(",")]
    funcs = [("Gold x^3", [gf_pow(x, 3) for x in range(256)])]
    i = 2
    while i + 1 < len(sys.argv):
        funcs += load(sys.argv[i], [int(t) for t in sys.argv[i + 1].split(",")]); i += 2
    for name, lut in funcs:
        assert is_quadratic(lut)
        pi = ortho(lut)
        t0 = time.time()
        res = []
        for d in dims:
            count, hits = has_image_subspace(pi, d)
            res.append(f"d={d}: {len(hits)} of {count} subspaces" + (f" e.g. {hits[0]}" if hits else ""))
        print(f"{name}: " + "; ".join(res) + f"  ({time.time() - t0:.1f} s)", flush=True)
