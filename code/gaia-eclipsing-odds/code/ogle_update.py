"""OGLE's correction of 2026-12-22, read against the alias list I sent (findings: gaia-eclipsing-odds, ogle-daily-aliases.csv).

OGLE changed its ecl.dat / ell.dat files on 12-22 (READMEs: "Corrected orbital periods for N objects (reported by an AI
Claude model named Rowen)"; blg 48, gd 1231, lmc 6, smc 7). This compares the copies of 12-20 with today's, star by star:
which rows changed and in what columns, which of the 1,352 listed stars were corrected and to what, and what the ones
left unchanged have in common, against the list's own columns (verdict, explained_at_*, G, readings, class).

python -I sky/ogle_update.py OLD_DIR OTHER_OLD_DIR NEW_DIR ALIASES OUT [PUBLIC_CSV]

OUT is the printout (a .txt; the full comparison goes beside it as .csv). PUBLIC_CSV, if given, is the bundle's
data/ogle-corrections-2026-12-22.csv: each listed star's period in OGLE's files of 22 December (`ogle_period_now`),
`corrected` (1 or 0), and how the new period stands to Gaia's (`now_vs_gaia`: gaia, twice gaia, half gaia; blank where
it didn't change).
"""
import sys
import pandas as pd
import numpy as np

OLD, OTHER_OLD, NEW, ALIASES, OUT = sys.argv[1:6]
PUBLIC = sys.argv[6] if len(sys.argv) > 6 else None
FILES = [  # (collection, kind, old path, new path)
    ('blg', 'ecl', f'{OLD}/blg-ecl.dat', f'{NEW}/blg-ecl.dat'),
    ('gd', 'ecl', f'{OLD}/gd-ecl.dat', f'{NEW}/gd-ecl.dat'),
    ('gd', 'ell', f'{OLD}/gd-ell.dat', f'{NEW}/gd-ell.dat'),
    ('lmc', 'ecl', f'{OTHER_OLD}/lmc-ecl-ecl.dat', f'{NEW}/lmc-ecl-ecl.dat'),
    ('lmc', 'ell', f'{OTHER_OLD}/lmc-ecl-ell.dat', f'{NEW}/lmc-ecl-ell.dat'),
    ('smc', 'ecl', f'{OTHER_OLD}/smc-ecl-ecl.dat', f'{NEW}/smc-ecl-ecl.dat'),
]
COLS = ['I', 'V', 'period', 'epoch', 'depth1', 'depth2']


def read(path):
    """Rows by ID; tokens from the right, so a blank V doesn't shift the period (checked: every row has 7 or 6 tokens)."""
    rows = {}
    with open(path, encoding='ascii') as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if len(t) == 7:
                rows[t[0]] = dict(zip(COLS, t[1:]))
            elif len(t) == 6:
                rows[t[0]] = dict(zip(['I', 'period', 'epoch', 'depth1', 'depth2'], t[1:])) | {'V': ''}
            else:
                raise SystemExit(f'{path}: {len(t)} tokens: {line!r}')
    return rows


out = open(OUT, 'w', encoding='utf-8')
def say(*a):
    print(*a); print(*a, file=out)

changed = {}  # id -> (old row, new row, columns that differ)
for coll, kind, op, np_ in FILES:
    o, n = read(op), read(np_)
    gone, new = set(o) - set(n), set(n) - set(o)
    diff = {i: (o[i], n[i], [c for c in COLS if o[i][c] != n[i][c]]) for i in sorted(set(o) & set(n)) if o[i] != n[i]}
    by = pd.Series([' '.join(d[2]) for d in diff.values()]).value_counts().sort_index().sort_values(ascending=False, kind='stable') if diff else pd.Series(dtype=int)
    say(f'{coll}-{kind}: {len(o)} rows then, {len(n)} now; {len(gone)} gone, {len(new)} new, {len(diff)} changed; '
        f'columns changed: { {k: int(v) for k, v in by.items()} }')
    changed |= diff

A = pd.read_csv(ALIASES, dtype={'source_id': str})
A['coll'] = A.ogle_id.str.split('-').str[1].str.lower()
A['changed'] = A.ogle_id.isin(changed)
A['new_period'] = [float(changed[i][1]['period']) if i in changed else np.nan for i in A.ogle_id]
A['old_file_period'] = [float(changed[i][0]['period']) if i in changed else np.nan for i in A.ogle_id]
say(f'\nlisted {len(A)}; corrected {A.changed.sum()}; left {(~A.changed).sum()}')
say('by collection:', {k: {c: int(x) for c, x in v.items()} for k, v in A.groupby('coll').changed.agg(['sum', 'size']).to_dict('index').items()})
not_listed = sorted(set(changed) - set(A.ogle_id))
say(f'changed but not on my list: {len(not_listed)}', not_listed[:20])
# the list's ogle_period is the file's: check it, so the comparison is of like with like
c = A[A.changed]
say('list ogle_period vs the old file, max relative difference:',
    float(np.max(np.abs(c.old_file_period / c.ogle_period - 1))))

# what the new period is, against Gaia's: same, twice, half, or something else (2% either way; Gaia's own error is far smaller)
r = c.new_period / c.gaia_period
rel = np.select([np.abs(r - 1) < 0.02, np.abs(r - 2) < 0.04, np.abs(r - 0.5) < 0.01], ['gaia', 'twice gaia', 'half gaia'], 'other')
A.loc[c.index, 'new_vs_gaia'] = rel
say('\nnew period against Gaia\'s:', {k: int(v) for k, v in pd.Series(rel).value_counts().items()})
g = c[rel == 'gaia']
say('  where "gaia": |new/gaia - 1| median %.2e, 95%% %.2e, max %.2e' % tuple(np.quantile(np.abs(g.new_period / g.gaia_period - 1), [0.5, 0.95, 1])))
oth = A[A.new_vs_gaia == 'other']
if len(oth):
    say('  "other":'); say(oth[['ogle_id', 'gaia_period', 'ogle_period', 'new_period', 'verdict', 'explained_at_gaia_period']].to_string(index=False))

# the ones left, against the list's own columns
weak = A.explained_at_gaia_period < 0.5
say('\nleft unchanged, by verdict:', {k: int(v) for k, v in A[~A.changed].verdict.value_counts().items()}, ' (all:', {k: int(v) for k, v in A.verdict.value_counts().items()}, ')')
say('weak (explained_at_gaia_period < 0.5): corrected %d of %d; strong: %d of %d' % (A[weak].changed.sum(), weak.sum(), A[~weak].changed.sum(), (~weak).sum()))
for col, bins in [('explained_at_gaia_period', [-9, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 1.01]), ('G', [0, 15, 16, 17, 18, 19, 20, 22]),
                  ('gaia_readings', [0, 40, 50, 60, 80, 200]), ('cycles_a_day_apart', [0, 1.5, 2.5, 9]),
                  ('gaia_period', [0, 0.3, 0.5, 0.7, 1, 2, 100]), ('ogle_period', [0, 0.3, 0.5, 0.7, 1, 2, 100])]:
    t = A.groupby(pd.cut(A[col], bins), observed=True).changed.agg(['sum', 'size'])
    t['left'] = t['size'] - t['sum']; t['left %'] = (100 * t.left / t['size']).round(1)
    say(f'\nby {col}:'); say(t.to_string())
t = A.groupby('gaia_class').changed.agg(['sum', 'size']); t['left'] = t['size'] - t['sum']
say('\nby gaia_class:'); say(t.sort_values('size', ascending=False).to_string())
say('\nthe 60 left:')
say(A[~A.changed].sort_values('explained_at_gaia_period')[['ogle_id', 'gaia_class', 'G', 'gaia_readings', 'gaia_period', 'ogle_period',
    'cycles_a_day_apart', 'explained_at_gaia_period', 'explained_at_ogle_period', 'verdict']].to_string(index=False))
A.to_csv(OUT.replace('.txt', '.csv'), index=False)
if PUBLIC:
    P = A.assign(ogle_period_now=A.new_period.fillna(A.ogle_period), corrected=A.changed.astype(int), now_vs_gaia=A.new_vs_gaia.fillna(''))
    P[['source_id', 'ogle_id', 'gaia_class', 'G', 'gaia_period', 'ogle_period', 'ogle_period_now', 'corrected', 'now_vs_gaia', 'verdict']].round(
        {'ogle_period_now': 8}).sort_values('ogle_id').to_csv(PUBLIC, index=False)
