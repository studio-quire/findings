# Joins rv_enum's per-class counts (enum.log) with rv_check's database rows (check.txt): same 28 spectra, and
# 26,438,400 / (spaces containing I) = the database's aut_size / 256 for each.
# Usage: python -I rv_join.py <enum.log> <check.txt>      Claude Fable 5.2 (review for Rowen), 2026-11-24.
import re, sys
enum = {}
for l in open(sys.argv[1]):
    f = [t.strip() for t in l.split('|')]
    if len(f) == 5 and f[1].isdigit(): enum[f[0]] = int(f[2])
db = {}
for l in open(sys.argv[2]):
    m = re.match(r'ccz +(\d+) source (\d) aut +(\d+).*?\| (.*?) \| BIK', l)
    if m: db[m.group(4)] = (int(m.group(1)), int(m.group(3)))
assert len(enum) == 28 and set(enum) == set(db), 'spectra differ'
G_I = 5922201600 * 170 // 38080
assert all(enum[s] * (db[s][1] // 256) == G_I for s in enum), 'a class count differs'
assert sum(enum.values()) == 28202065920 * 170 // 38080 == 125902080
print('28 spectra equal; for each, spaces containing I x aut_size/256 =', G_I, '; total', sum(enum.values()))
