"""Compare the S8s found by two searches as sets of spans (r4k3 against fivecheck, apn/r4-classify.md).

Usage: python apn/r4k3_compare.py A.txt B.txt [more B files...]
Each S8 line ends in 8 hex forms; a span's canonical form is its reduced row echelon basis, sorted.
"""
import sys


def spans(paths):
    out = set()
    for p in paths:
        for line in open(p):
            if not line.startswith("S8 "):
                continue
            tok = line.split()
            if tok[1] != "APN":
                raise SystemExit(f"{p}: a non-APN S8 line")
            out.add(canon([int(t, 16) for t in tok[-8:]]))
    return out


def canon(vecs):
    rows = []
    for v in vecs:
        for r in rows:
            if v ^ r < v:  # r's leading bit is set in v
                v ^= r
        if v:
            rows = [r ^ v if r ^ v < r else r for r in rows]
            rows.append(v)
            rows.sort(reverse=True)
    if len(rows) != 8:
        raise SystemExit("an S8 line that doesn't span 8 dimensions")
    return tuple(sorted(rows))


if __name__ == "__main__":
    a, b = spans([sys.argv[1]]), spans(sys.argv[2:])
    print(f"{len(a)} spans in {sys.argv[1]}, {len(b)} in the others; common {len(a & b)}, only first {len(a - b)}, only others {len(b - a)}")
    sys.exit(0 if a == b else 1)
