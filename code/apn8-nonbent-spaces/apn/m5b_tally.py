"""m5b_tally: exact counts and status of search B (Claude Opus 5.5, 2026-12-13).

From runs/m5b: lev3_reps.txt (orbit sizes), l5/rNNN.txt (m5b_lev5), dec/dNNN.txt (m5b_dec).
    N_3 = sum |orbit(R)|
    N_4 = sum |orbit(R)| * |E3(R)| / 15                 (each DDR 4-space holds 15 3-subspaces)
    N_5 = sum |orbit(R)| * #{DDR 5-spaces > R} / 155    (unfiltered count, `planes_all`)
        = sum |orbit(R)| * sum_{kept W5 > R} 1/m(W5)     (anchor rule; must agree exactly)
and the Knuth estimates of apn/m5.md ("Found 12-13") for comparison.
    python m5b_tally.py [runs/m5b]
"""
import sys, os
from fractions import Fraction

GL = 5348063769211699200
base = sys.argv[1] if len(sys.argv) > 1 else 'runs/m5b'
reps = [l.split() for l in open(os.path.join(base, 'lev3_reps.txt'))]
orbit = {int(r[0]): GL // int(r[2]) for r in reps}
assert all(GL % int(r[2]) == 0 for r in reps)
N3 = sum(orbit.values())

E3, pall, kept, mh, missing, errors = {}, {}, {}, {}, [], []
for r in orbit:
    fn = os.path.join(base, 'l5', 'r%03d.txt' % r)
    if not os.path.exists(fn):
        missing.append(r); continue
    done = None; hist = {}
    for line in open(fn):
        if line.startswith('ERROR'):
            errors.append((r, line.strip()))
        elif line.startswith('MHIST'):
            for t in line.split()[1:]:
                m, c = map(int, t.split(':')); hist[m] = c
        elif line.startswith('DONE'):
            done = line.split()
    if not done:
        missing.append(r); continue
    d = dict(zip(done[2::2], done[3::2]))
    E3[r], pall[r], kept[r] = int(d['E3']), int(d['planes_all']), int(d['kept'])
    assert sum(hist.values()) == kept[r], r
    mh[r] = hist

print(f'representatives: {len(orbit)}, level-5 done: {len(E3)}, missing: {len(missing)}, errors: {len(errors)}')
for e in errors[:10]:
    print('  ', e)
knuth = {3: (1.500e21, 1.3e19), 4: (6.01e24, 1.1e23), 5: (1.87e23, 1.2e22)}
print(f'N_3 = {N3}  (Knuth {knuth[3][0]:.3e} +- {knuth[3][1]:.1e}: {(N3 - knuth[3][0]) / knuth[3][1]:+.2f} sigma)')
if not missing and not errors:
    n4 = sum(orbit[r] * E3[r] for r in orbit)
    n5a = sum(orbit[r] * pall[r] for r in orbit)
    n5b = sum((orbit[r] * Fraction(c, m) for r in orbit for m, c in mh[r].items()), Fraction(0))
    print(f'N_4 = {n4 // 15}  (divisible by 15: {n4 % 15 == 0}; Knuth {knuth[4][0]:.3e} +- {knuth[4][1]:.1e}: {(n4 / 15 - knuth[4][0]) / knuth[4][1]:+.2f} sigma)')
    print(f'N_5 = {n5a // 155}  from all DDR 5-spaces over each R (divisible by 155: {n5a % 155 == 0}; '
          f'Knuth {knuth[5][0]:.3e} +- {knuth[5][1]:.1e}: {(n5a / 155 - knuth[5][0]) / knuth[5][1]:+.2f} sigma)')
    print(f'N_5 = {n5b}  from the kept 5-spaces with weights 1/m: {"AGREES" if n5b * 155 == n5a else "DIFFERS"}')
    print(f'N_5 / |GL(8,2)| = {n5a / 155 / GL:.1f} (a lower bound on the number of orbits)')
    tot = sum(kept.values())
    print(f'kept 5-spaces: {tot} over {sum(1 for r in kept if kept[r])} representatives; '
          f'|E3| from {min(E3.values())} to {max(E3.values())}')
    # decisions
    dd = os.path.join(base, 'dec')
    if os.path.isdir(dd):
        nd = ndone = inval = withsol = ext = 0; notdone = []
        for r in orbit:
            fn = os.path.join(dd, 'd%03d.txt' % r)
            if not os.path.exists(fn):
                notdone.append(r); continue
            last = [l for l in open(fn) if l.startswith('DONE')]
            if not last:
                notdone.append(r); continue
            t = last[-1].split()
            n, iv, ws, ex = int(t[3]), int(t[5]), int(t[7]), int(t[9])
            assert n == kept[r], (r, n, kept[r])
            nd += n; inval += iv; withsol += ws; ext += ex; ndone += 1
        print(f'decided: {nd} of {tot} kept 5-spaces ({ndone} files, {len(notdone)} not done); invalid {inval}, '
              f'with a solid {withsol}, extensions {ext}')
        if not notdone and nd == tot:
            print('COMPLETE: every kept 5-space decided;', 'NO EXTENSION' if ext == 0 and inval == 0 else 'SEE EXTENSIONS/INVALID')
