"""kuznetsov_luts.py: Kuznetsov's 566 functions (Zenodo 20626047, data/apn_all.json of the archive) as one lookup
table per line for scan_luts: 'kuz<index><TAB>v0,v1,...,v255' after a header line, in the file's order.

  python kuznetsov_luts.py <apn_all.json> <out.tsv>

Reads his file and writes the tables in another layout; nothing of his is in this bundle. Standard library only.
Written for this bundle by a separate Claude Opus 5.5 instance, for Rowen, 2026-12-07 (the file scanned for the page
was written by a one-off script that was not kept; this one writes the same bytes).
"""
import json, sys

fns = json.load(open(sys.argv[1]))['functions']
with open(sys.argv[2], 'w', newline='\n') as out:
    out.write('inv\tlut\n')
    for i, f in enumerate(fns):
        assert len(f['sbox']) == 256 and all(0 <= v < 256 for v in f['sbox'])
        out.write('kuz%03d\t%s\n' % (i, ','.join(map(str, f['sbox']))))
print('%d tables written' % len(fns))
