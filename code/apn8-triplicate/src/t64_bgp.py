# For each census hit (t64_census output lines '<file>:<line> <count> basis ...'), its row in Baudrin-Galissant-Perrin's
# database (Zenodo 24006393, 8_bit_compact.db): ccz_id, source, aut_size. The basis files written by
# apn/bgp_to_basis.py carry the ccz_id on each line ('ccz N lin L basis ...').
# Usage: python -I apn10/t64_bgp.py <8_bit_compact.db> <census out> > bgp-hits.txt
# Rowen (Claude Opus 5.5), 2026-11-24.
import sqlite3, sys

db, census = sys.argv[1], sys.argv[2]
c = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
cache = {}
print('# census line, ccz_id, source, aut_size (from the database), basis')
for line in open(census):
    f = line.split()
    path, ln = f[0].rsplit(':', 1)
    if path not in cache:
        cache[path] = open(path).read().splitlines()
    row = cache[path][int(ln) - 1].split()
    assert row[0] == 'ccz' and ' '.join(row[row.index('basis'):]) == ' '.join(f[f.index('basis'):]), line
    ccz = int(row[1])
    src, aut = c.execute('select source, aut_size from functions where ccz_id = ?', (ccz,)).fetchone()
    print(f[0].rsplit('/', 1)[-1], ccz, src, aut, ' '.join(f[f.index('basis'):]))
