"""Exact largest target-star span per representative: roots in the 25-layer, every nonzero point (no size filter).
Also the largest over roots outside the 25-layer. Fable 5.2, 2026-12-17."""
import sys, os, runpy
sys.argv = [sys.argv[0]]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rb_sec5.py')).read().split("srcs = {")[0]
exec(src)
for i in (7, 9, 10, 11, 12):
    D = profile(parse_x(H[i])); inH = 0; outH = 0; arg = None
    for a in range(1 << 15):
        for p in range(1, 64):
            st = [r for r in R[p] if D[r ^ a] == 25]
            if not st: continue
            d = dim(st)
            if D[a] == 25:
                if d > inH: inH, arg = d, (a, p)
            else: outH = max(outH, d)
    print(f'h{i}: largest 25-layer star span, roots in the 25-layer {inH} (e.g. root, point {arg}); other roots {outH}'); sys.stdout.flush()
