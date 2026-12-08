"""bellini_key.py: the class key of Bellini's database of quadratic APN functions on F_2^8
(github.com/peacker/quadratic-apn-classes-n8-n10; ePrint 2026/3106), recomputed from its definition, and M.

key = first 16 hex digits of sha1(repr((differential spectrum, extended Walsh spectrum) of the ortho-derivative)).
Written from the database README's definition and the shape of its `ortho_invariant`'s return value; none of the
database's code is imported or run. `selftest` recomputes keys of the database's own lookup tables.
M = largest dimension of a subspace of non-bent components together with 0 (brute force here).
Rowen (Claude Opus 5.5), 2026-12-07.

  python bellini_key.py selftest <luts.tsv> [count]       keys of the first <count> tables against the file's own
  python bellini_key.py known <scan-known.txt> <classes dir> <out.tsv>
        key, M (mine) of every HIT table of runs/r3b/scan-known.txt from apn_8bit.txt or new_apns.txt, looked up in
        the database's classes/part_X.tsv (its M, status, sources)
"""
import hashlib, os, sys
import numpy as np

N = 256
X = np.arange(N)
PAR = np.array([bin(x).count("1") & 1 for x in range(N)], dtype=np.int64)


def bilinear(F):
    d = np.zeros((8, 8), dtype=np.int64)
    for i in range(8):
        for j in range(8):
            if i != j:
                d[i, j] = F[(1 << i) | (1 << j)] ^ F[1 << i] ^ F[1 << j] ^ F[0]
    return d


def ortho(F):
    """pi(a) = the nonzero c with c . B(a, x) = 0 for all x; None if some a has not exactly one."""
    d = bilinear(F)
    pi = np.zeros(N, dtype=np.int64)
    for a in range(1, N):
        row = np.zeros(8, dtype=np.int64)          # row[j] = B(a, e_j)
        for i in range(8):
            if a >> i & 1:
                row ^= d[i]
        ok = [c for c in range(1, N) if not any(PAR[c & int(v)] for v in row)]
        if len(ok) != 1:
            return None
        pi[a] = ok[0]
    return pi


def invariant(F):
    pi = ortho(F)
    if pi is None:
        return None
    ddt = {}
    for a in range(1, N):
        row = np.bincount(pi[X ^ a] ^ pi, minlength=N)       # row[b] = #{x : pi(x + a) + pi(x) = b}
        vals, cnts = np.unique(row, return_counts=True)
        for v, c in zip(vals, cnts):
            ddt[int(v)] = ddt.get(int(v), 0) + int(c)
    # Walsh transform W(u, v) = sum_x (-1)^(u.x + v.pi(x)), v != 0, all u; histogram of |W|
    T = 1 - 2 * PAR[pi[:, None] & X[None, :]]                # T[x, v]
    h = 1
    while h < N:                                             # Hadamard transform along x
        T = T.reshape(N // (2 * h), 2, h, N)
        T = np.concatenate([T[:, 0] + T[:, 1], T[:, 0] - T[:, 1]], axis=1).reshape(N, N)
        h *= 2
    vals, cnts = np.unique(np.abs(T[:, 1:]), return_counts=True)
    return (tuple(sorted(ddt.items())), tuple((int(a), int(b)) for a, b in zip(vals, cnts)))


def key(F):
    inv = invariant(F)
    return None if inv is None else hashlib.sha1(repr(inv).encode()).hexdigest()[:16]


def rank8(rows):
    rows = list(rows); rk = 0
    for col in range(8):
        p = next((i for i in range(rk, 8) if rows[i] >> col & 1), None)
        if p is None:
            continue
        rows[rk], rows[p] = rows[p], rows[rk]
        for i in range(8):
            if i != rk and rows[i] >> col & 1:
                rows[i] ^= rows[rk]
        rk += 1
    return rk


def ranks(F):
    """rank of the form of each component b = 1..255"""
    d = bilinear(F)
    out = {}
    for b in range(1, N):
        rows = [sum(int(PAR[b & int(d[i, j])]) << j for j in range(8)) for i in range(8)]
        out[b] = rank8(rows)
    return out


def big_m(F):
    """largest dimension of a subspace inside {non-bent components} + 0"""
    rk = ranks(F)
    nb = set(b for b in rk if rk[b] < 8)
    best = 0
    spaces = {frozenset([0])}
    while spaces:
        best_next = set()
        for U in spaces:
            for b in nb:
                if b in U:
                    continue
                if all((u ^ b) in nb for u in U):
                    best_next.add(frozenset(U | set(u ^ b for u in U)))
        if not best_next:
            break
        best += 1
        spaces = best_next
    return best, len(nb)


def read_hits(path):
    for line in open(path):
        t = line.split()
        if not t or t[0] != "HIT":
            continue
        src = t[1].replace("\\", "/").split("/")[-1]
        row = int(t[2]); n4 = int(t[t.index("n4") + 1])
        lut = t[t.index("lut") + 1]
        assert len(lut) == 512
        F = np.array([int(lut[2 * i:2 * i + 2], 16) for i in range(N)], dtype=np.int64)
        yield src, row, n4, F


def main():
    if sys.argv[1] == "selftest":
        count = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        good = bad = 0
        for i, line in enumerate(open(sys.argv[2])):
            if i == 0 and line.startswith("inv\t"):
                continue
            k, lut = line.rstrip("\n").split("\t")
            F = np.array(list(map(int, lut.split(","))), dtype=np.int64)
            mine = key(F)
            if mine == k:
                good += 1
            else:
                bad += 1; print("MISMATCH", k, mine)
            if good + bad >= count:
                break
        print("selftest %s: %d keys recomputed, %d equal, %d different" % (os.path.basename(sys.argv[2]), good + bad, good, bad))
        return
    if sys.argv[1] == "known":
        hits = [h for h in read_hits(sys.argv[2]) if h[0] in ("apn_8bit.txt", "new_apns.txt")]
        rows = []
        for src, row, n4, F in hits:
            m, nnb = big_m(F)
            rows.append([src, row, n4, key(F), m, nnb])
        want = {r[3] for r in rows}
        found = {}
        for x in "0123456789abcdef":
            if not any(k.startswith(x) for k in want):
                continue
            for line in open(os.path.join(sys.argv[3], "part_%s.tsv" % x)):
                t = line.rstrip("\n").split("\t")
                if t[0] in want:
                    found[t[0]] = t[1:]
        with open(sys.argv[4], "w", newline="\n") as out:
            out.write("list\trow\tn4\tkey\tM_mine\tnonbent\tM_db\tstatus_db\tsources_db\n")
            for r in rows:
                f = found.get(r[3], ["absent", "absent", "absent"])
                out.write("\t".join(map(str, r + f)) + "\n")
        print("%d tables, %d distinct keys, %d of them in the database" % (len(rows), len(want), len(found)))
        return
    print(__doc__)


if __name__ == "__main__":
    main()
