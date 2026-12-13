# Five component forms of a function given as a look-up table, as 64-bit hex (bit 8*i+j = entry (i,j)),
# the input format of runs/consult/fable1/core.exe.  usage: lut_forms.py <file> <line> <b1,b2,b3,b4,b5>
import sys, re
path, line, bs = sys.argv[1], int(sys.argv[2]), [int(t) for t in sys.argv[3].split(",")]
with open(path) as f:
    for n, l in enumerate(f, 1):
        if n == line:
            lut = [int(t) for t in re.findall(r"[0-9]+", l)]
            break
def par(x): return bin(x).count("1") & 1
out = []
for b in bs:
    v = 0
    for i in range(8):
        for j in range(8):
            if i != j and par(b & (lut[(1 << i) ^ (1 << j)] ^ lut[1 << i] ^ lut[1 << j] ^ lut[0])):
                v |= 1 << (8 * i + j)
    out.append("%016x" % v)
print(" ".join(out))
