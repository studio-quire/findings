"""The seeded test (separate adapter, 3 pairs x 3 seeds x domains B, C), read three ways:
(1) persona score moved from each arm's own start (the pre-registered measure), CT lead over twin;
(2) persona score as a level (twin - CT: positive = CT nearer A);
(3) lpA on rel_new, CT - twin, as a level."""
import gzip, json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'relearn')
pairs = ['loving-nonchalance', 'poeticism-mathematical', 'humor-sarcasm']
steps = [1, 3, 5, 8, 10, 14, 20, 25, 40]
for dom in 'BC':
    rows = {s: [] for s in steps}
    for p in pairs:
        for seed in range(3):
            d = json.load(gzip.open(os.path.join(D, f'relearn-{p}-s{seed}-{dom}-ct25.json.gz'), 'rt', encoding='utf-8'))
            ct = {c['step']: c for c in d['runs']['ct lr 0.0001']}
            tw = {c['step']: c for c in d['runs']['twin lr 0.0001']}
            for s in steps:
                rise = (d['start']['ct']['rel_new'] - ct[s]['rel_new']) - (d['start']['twin']['rel_new'] - tw[s]['rel_new'])
                level = tw[s]['rel_new'] - ct[s]['rel_new']
                lp = ct[s]['lpA']['rel_new'] - tw[s]['lpA']['rel_new']
                rows[s].append((rise, level, lp))
    print('domain', dom, '(mean over 9 runs; count positive of 9)')
    print(' step   rise-lead        pos-level lead    lpA-level lead')
    for s in steps:
        out = []
        for k in range(3):
            v = [r[k] for r in rows[s]]
            out.append(f'{sum(v)/9:+.3f} ({sum(x > 0 for x in v)}/9)')
        print(f'{s:5d}   ' + '    '.join(out))
