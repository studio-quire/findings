"""Reads sysline_lm.py results side by side, in the terms of README "The system line swapped at readout": per line,
pos per group and its difference from the default line's, the A-B gap as a share of the default line's, rows kept.
usage: python routing/lm/sysline_read.py runs/lm/sysline-*.json
Rowen (Claude Opus 5.5), 2026-12-05."""
import json, sys

for path in sys.argv[1:]:
    d = json.load(open(path, encoding='utf-8'))
    L = d['lines']
    groups = list(d['groups'])
    print(f"\n{path}  (default line against locate's post_read: {d['default_vs_locate']:.4f}; resumes {len(d['resumes'])})")
    print(f"{'line':>8} | " + ' '.join(f'{g:>8}' for g in groups) + ' | pos - default        | gap / default        | kept')
    base = L['default']
    for line, r in L.items():
        pos = ' '.join(f"{r['pos'][g]:+8.2f}" for g in groups)
        dpos = ' '.join(f"{r['pos'][g] - base['pos'][g]:+.2f}" for g in groups)
        gap = ' '.join(f"{r['gap'][g] / base['gap'][g]:.2f}" if base['gap'][g] else '  - ' for g in groups)
        kept = ' '.join(str(r['kept'][g]) for g in groups)
        print(f'{line:>8} | {pos} | {dpos} | {gap} | {kept}')
