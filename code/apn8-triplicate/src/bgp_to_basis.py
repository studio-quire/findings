# Baudrin-Galissant-Perrin's 8_bit_compact.db (Zenodo 24006393) -> classify8 'basis' lines, one file per source.
# Their TYPE_QUADRATIC representation (sboxU v2.1, cpp_quadratic_compact_representation): a bit stream, for each
# output coordinate k = 0..7 and each pair i < j in lexicographic order, bit k*28 + p = [x_i x_j in coordinate k],
# packed low bit first. classify8's basis[s] is the same 28-bit pair mask per coordinate, same pair order.
# Usage: python -I apn/bgp_to_basis.py <8_bit_compact.db> <outdir>     Rowen (Claude Opus 5.5), 2026-11-24.
import sqlite3, sys, os, collections

db, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
outs, counts, lin = {}, collections.Counter(), collections.Counter()
seen = set(); dup = 0
M28 = (1 << 28) - 1
for ccz, typ, src, li, rep in con.execute(
        'select ccz_id, type, source, linearity, representation from functions order by ccz_id'):
    assert typ == 0 and len(rep) == 28, (ccz, typ, len(rep))
    v = int.from_bytes(rep, 'little')
    basis = [(v >> (28 * k)) & M28 for k in range(8)]
    key = tuple(basis)
    if key in seen: dup += 1
    seen.add(key)
    if src not in outs: outs[src] = open(os.path.join(outdir, f'src{src}.txt'), 'w')
    outs[src].write(f'ccz {ccz} lin {li} basis ' + ' '.join(f'{b:07x}' for b in basis) + '\n')
    counts[src] += 1; lin[src, li] += 1
for f in outs.values(): f.close()
print('rows by source:', dict(sorted(counts.items())), 'total', sum(counts.values()))
print('by source and linearity:', dict(sorted(lin.items())))
print('identical representations:', dup)
