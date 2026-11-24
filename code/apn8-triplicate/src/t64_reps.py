# One space per distinct classify8 invariant: reads classify8's out file (src = <basis file>:<line>) and writes the
# same-numbered lines of the S file and of the basis file (t64_solve writes basis line k from S line k), each prefixed
# by nothing (S lines stay readable by t64_solve stab; basis lines by classify8).
# Usage: python apn10/t64_reps.py runs/t64/n4-cls.txt runs/t64/n4-S.txt runs/t64/n4-basis.txt runs/t64/n4-reps
#   -> runs/t64/n4-reps.txt (S lines), runs/t64/n4-reps-basis.txt, in line order of the S file
import sys

cls_path, s_path, b_path, out = sys.argv[1:5]
want = {}
for line in open(cls_path):
    f = line.split()
    src = f[f.index("src") + 1]
    want[int(src.rsplit(":", 1)[1])] = f[0]


def pick(path):
    got = {}
    with open(path) as fh:
        for k, line in enumerate(fh, 1):
            if k in want:
                got[k] = line
    return got


s, b = pick(s_path), pick(b_path)
with open(out + ".txt", "w") as o, open(out + "-basis.txt", "w") as ob:
    for k in sorted(want):
        o.write(s[k])
        ob.write(b[k])
print(f"{len(want)} invariants; {len(s)} S lines, {len(b)} basis lines written to {out}.txt, {out}-basis.txt")
