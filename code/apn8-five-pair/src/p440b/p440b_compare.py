"""p440b_compare.py: the fast search (p440b_search) against the slow one from the definitions (p440b_ref), and
against itself on another point of the same orbit.  Claude Fable 5.2, 2026-12-11.

    python apn/p440b_compare.py N SEED [KMIN] [classes...]      (from the gleaner root)

For each class, N random valid P with a branch (with at least KMIN forms of rank 4 in W_1), moved to the least point
of their orbit:
  ref   every branch's eight numbers from p440b_ref equal the fast program's (as text);
  orbit the fast program on the P the sample started from gives the same multiset of branch lines (the branches r
        are relabelled by the symmetry, the numbers are not), with the lines found the plain way (all pairs)
        instead of through the kernel points.
"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import os
BIN = os.path.abspath('runs/shittu/p440b/bin') + os.sep
SIDES = 'runs/shittu/p440sat/sides_m4.txt'
N, SEED = int(sys.argv[1]), sys.argv[2]
KMIN = sys.argv[3] if len(sys.argv) > 3 else '0'
CLASSES = [int(x) for x in sys.argv[4:]] or [0, 1, 2, 3, 4, 5, 6, 7, 8, 16, 18, 21, 25, 26, 27, 28, 32, 34]

def run(*a, timeout=None):
    try:
        return subprocess.run([BIN + a[0] + '.exe'] + [str(x) for x in a[1:]], capture_output=True, text=True, timeout=timeout).stdout
    except subprocess.TimeoutExpired:      # the sampler looks for a P with KMIN forms of rank 4 until it has N
        return 'NONE'

def blocks(text):
    out, cur = [], None
    for l in text.splitlines():
        m = re.match(r'class (\d+) P (\d+) k (\d+) branches (\w+)(?: from (\d+))?', l)
        if m: cur = dict(P=int(m.group(2)), k=int(m.group(3)), br=m.group(4), P0=m.group(5), lines=[]); out.append(cur)
        elif l.startswith('  branch'): cur['lines'].append(l.strip())
        elif 'ANOMAL' in l or 'anomalies' in l and not l.rstrip().endswith('anomalies 0'): raise SystemExit('anomalies: ' + l)
    return out

def one(cls):
    res = []
    text = run('p440b_search', 'sample', SIDES, cls, N, SEED, 'kernel', KMIN, timeout=float(os.environ.get('P440B_TIMEOUT', '1e9')))
    if text == 'NONE': return [(cls, 'no', N, 'such P found in the time allowed', True, True, 0)][:0] + [('note', cls, 'no %d such P found in the time allowed' % N)]
    for b in blocks(text):
        ref = blocks(run('p440b_ref', SIDES, cls, b['P']))
        ok_ref = len(ref) == 1 and ref[0]['br'] == b['br'] and ref[0]['k'] == b['k'] and ref[0]['lines'] == b['lines']
        other = blocks(run('p440b_search', 'one', SIDES, cls, b['P0'], 'generic'))
        strip = lambda ls: sorted(l.split(':', 1)[1] for l in ls)
        ok_orb = len(other) == 1 and strip(other[0]['lines']) == strip(b['lines'])
        res.append((cls, b['P'], b['k'], len(b['lines']), ok_ref, ok_orb, b['P0']))
        if not ok_ref: res.append(('REF DIFFERS', b['lines'], ref))
        if not ok_orb: res.append(('ORBIT DIFFERS', b['lines'], other))
    return res

bad = 0; nb = 0; nP = 0
with ThreadPoolExecutor(int(os.environ.get("P440B_THREADS", "6"))) as ex:
    for res in ex.map(one, CLASSES):
        for r in res:
            print(*r, flush=True)
            if r[0] == 'note': continue
            if isinstance(r[0], str): bad += 1
            else: nb += r[3]; nP += 1
print(f'{nP} P, {nb} branches; differences: {bad}')
