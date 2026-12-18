"""l3l_tally.py: checks that an l3l run is whole and reads its verdict, from the job files alone.

  python -I rm38/l3l_tally.py RUNDIR          (files j0.txt .. j{N-1}.txt, or any *.txt for a single job)

Checks: every job file has the header and '# done', one build, one F, one direction, one T, job numbers 0..N-1 of
the same N with nothing missing or doubled; each job's outer count is the number of h < 2^20 with h % N == job; the
pairs total 2^28 (every element of G + RM(2,7) in its pair); for every lighter weight w < T, decided == pairs (every
light q was decided); no ERROR line. Every violation line's cubic is rechecked from scratch (degree <= 3 by the
Moebius transform, wt(F + c) recounted). Verdict: no violation means nl3(F) >= T.
It checks wholeness, not content: it doesn't compare the header's F with the class file's entry, can't tell
whether the exe was built from the committed source (it sees one build stamp), and takes the per-weight lines on
trust. A run in `exact` mode reads as not whole, since its threshold falls and later light q aren't decided.
Rowen (Claude Opus 5.5), 2026-12-18.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3u_verify import truth_table, monomials   # noqa: E402  (the verifier's own parser, not l3l's)


def main():
    d = sys.argv[1]
    files = sorted(glob.glob(os.path.join(d, '*.txt')))
    heads, jobs, bad = set(), {}, []
    pairs, decided, viol = {}, {}, {}
    witnesses = []
    outer_total = 0
    N = None
    for fn in files:
        text = open(fn, encoding='ascii').read().splitlines()
        m = re.match(r'# l3l build (.+?) (run|exact) F (\S+) dir (\d+) T (\d+) job (\d+)/(\d+)$', text[0]) if text else None
        if not m or text[-1] != '# done':
            bad.append(f'{fn}: header or done line missing')
            continue
        build, mode, F, direction, T, job, nj = m.groups()
        heads.add((build, mode, F, direction, T, nj))
        N = int(nj)
        if int(job) in jobs:
            bad.append(f'job {job} twice')
        jobs[int(job)] = fn
        outer = None
        for line in text:
            if line.startswith('ERROR'):
                bad.append(f'{fn}: {line}')
            p = line.split()
            if line.startswith('w ') and len(p) == 8:
                w = int(p[1])
                pairs[w] = pairs.get(w, 0) + int(p[3])
                decided[w] = decided.get(w, 0) + int(p[5])
                viol[w] = viol.get(w, 0) + int(p[7])
            elif line.startswith('total outer'):
                outer = int(p[2])
                pairs_all = int(p[4])
                outer_total += outer
                pairs.setdefault('all', 0)
                pairs['all'] += pairs_all
            elif line.startswith('violation'):
                witnesses.append((F, int(p[6]), line.split(' cubic ', 1)[1]))
        expect = len(range(int(job), 1 << 20, int(nj)))
        if outer != expect:
            bad.append(f'{fn}: outer {outer}, expected {expect}')
    if len(heads) != 1:
        bad.append(f'{len(heads)} distinct headers: {heads}')
    if N is not None and sorted(jobs) != list(range(N)):
        bad.append(f'jobs {sorted(jobs)} of {N}')
    if outer_total != 1 << 20:
        bad.append(f'outer total {outer_total}')
    if pairs.get('all') != 1 << 28:
        bad.append(f'pairs total {pairs.get("all")}')
    T = int(next(iter(heads))[4]) if heads else None
    for w in sorted(k for k in decided):
        if w < T and decided[w] != pairs[w]:
            bad.append(f'w {w}: decided {decided[w]} of {pairs[w]}')
    wit_bad = 0
    for F, dist, cub in witnesses:
        f, c = truth_table(F), truth_table(cub)
        deg = max((bin(m).count('1') for m in monomials(c)), default=-1)
        if deg > 3 or sum(a ^ b for a, b in zip(f, c)) != dist:
            wit_bad += 1
    if wit_bad:
        bad.append(f'{wit_bad} witnesses fail the recheck')
    h = next(iter(heads)) if heads else None
    print(f'{d}: {len(jobs)} jobs; build {h[0] if h else "?"}; F {h[2] if h else "?"}; dir {h[3] if h else "?"}; T {T}')
    for w in sorted(k for k in decided):
        print(f'  w {w}: pairs {pairs[w]}, decided {decided[w]}, violations {viol[w]}')
    nv = sum(viol.values())
    print(f'  outer {outer_total}, pairs {pairs.get("all")}, violations {nv}, witnesses rechecked {len(witnesses) - wit_bad}/{len(witnesses)}')
    for b in bad:
        print('  PROBLEM:', b)
    if bad:
        print('  verdict: none (the run is not whole)')
        return 2
    if nv == 0:
        print(f'  verdict: no cubic within {T - 1}: nl3(F) >= {T}')
    else:
        print(f'  verdict: nl3(F) <= {min(x[1] for x in witnesses)} (a cubic at that distance; violations exist below T)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
