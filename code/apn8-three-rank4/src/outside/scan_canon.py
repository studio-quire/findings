"""scan_canon.py: name every function a scan_luts run found with three or four rank-4 components by its canonical
form under GL(8,2), and compare with the 235 known tables.

  python apn/scan_canon.py prep <scan output with ' lut ' fields> <tag> <canon_in.txt>
        writes rv3_canon's input: one 'K <tag>:<key>:n4=<r> - 0 <8 form codes>' line per function with r4 = 3 or 4
        (forms computed here from the lookup table, which is checked to be quadratic)
  then: runs\\bin\\rv3_canon.exe <canon_in.txt> <canon_out.txt>          (the review's program, apn/rv3_canon.cpp)
  python apn/scan_canon.py compare <canon_out.txt> <reference canon_out.txt with the 235 tables' K lines>
        every function's canonical form must be one of the 235; prints how many functions and which classes

The canonical form is the review's (Claude Fable 5.2's rv3_canon): equal forms are equal images under explicit
invertible maps, so this proves each function equivalent to a known table; no invariant is involved.
Rowen (Claude Opus 5.5), 2026-12-07.
"""
import collections, sys

PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]


def forms_of(L):
    beta = {}
    forms = [0] * 8
    for k, (i, j) in enumerate(PAIRS):
        b = L[(1 << i) ^ (1 << j)] ^ L[1 << i] ^ L[1 << j] ^ L[0]
        beta[(i, j)] = b
        for o in range(8):
            forms[o] |= (b >> o & 1) << k
    for x in range(256):
        y = L[0]
        bits = [i for i in range(8) if x >> i & 1]
        for i in bits:
            y ^= L[1 << i] ^ L[0]
        for p in range(len(bits)):
            for q in range(p + 1, len(bits)):
                y ^= beta[(bits[p], bits[q])]
        assert y == L[x], "not quadratic"
    return forms


def prep(scan, tag, out):
    n = collections.Counter()
    with open(out, "w", newline="\n") as o:
        for line in open(scan):
            t = line.split()
            if "lut" not in t:
                continue
            r2, r4 = int(t[2]), int(t[4])
            n[(r2, r4)] += 1
            if r4 not in (3, 4):
                continue
            h = t[t.index("lut") + 1]
            L = [int(h[2 * i:2 * i + 2], 16) for i in range(256)]
            o.write("K %s:%s:n4=%d - 0 %s\n" % (tag, t[0], r4, " ".join("%07x" % f for f in forms_of(L))))
    print("functions with a lookup table in the scan, by (rank-2, rank-4) counts:", dict(sorted(n.items())))


def keys(path):
    d = {}
    for line in open(path):
        t = line.split()
        if t and t[0] == "K" and "key" in t:
            d[t[1]] = (int(t[t.index("n4") + 1]), tuple(t[t.index("key") + 1:t.index("key") + 9]))
    return d


def compare(out, ref):
    known = {}
    for tag, (n4, key) in keys(ref).items():
        known.setdefault(key, []).append(tag)
    assert len(known) == 235, len(known)
    hit = collections.Counter(); bad = 0; total = collections.Counter()
    for tag, (n4, key) in keys(out).items():
        total[n4] += 1
        if key in known:
            hit[key] += 1
            assert ("n4=%d" % n4) in known[key][0]
        else:
            bad += 1; print("NOT AMONG THE 235:", tag, n4, " ".join(key))
    n3 = sum(1 for k in hit if "n4=3" in known[k][0]); n4c = sum(1 for k in hit if "n4=4" in known[k][0])
    print("functions with three rank-4 components: %d; with four: %d" % (total[3], total[4]))
    print("their canonical forms: %d of the 209 classes with three, %d of the 26 with four; not among the 235: %d" % (n3, n4c, bad))
    miss = [known[k][0] for k in known if k not in hit]
    if miss:
        print("known classes with no function here (%d): %s" % (len(miss), " ".join(sorted(miss))[:2000]))
    print("ALL AMONG THE 235" if not bad else "SOME NOT AMONG THE 235")


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        prep(*sys.argv[2:5])
    elif sys.argv[1] == "compare":
        compare(*sys.argv[2:4])
    else:
        print(__doc__)
