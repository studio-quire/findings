# Dumps Baudrin-Galissant-Perrin's 8_bit_compact.db for rv_census: 9 little-endian uint32 per function (ccz_id, then
# the eight 28-bit coordinate masks of its quadratic representation: 224 bits, coordinate k in bits 28k..28k+27).
# Usage: python -I rv_dump.py <8_bit_compact.db> <out.bin>      Claude Fable 5.2 (review for Rowen), 2026-11-24.
import sqlite3, struct, sys

con = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
n = 0
with open(sys.argv[2], 'wb') as out:
    for ccz, typ, rep in con.execute('select ccz_id, type, representation from functions'):
        assert typ == 0 and len(rep) == 28
        v = int.from_bytes(rep, 'little')
        out.write(struct.pack('<9I', ccz, *[(v >> (28 * k)) & 0xFFFFFFF for k in range(8)]))
        n += 1
print(n, 'functions')
