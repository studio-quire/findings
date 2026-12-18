"""Independent helpers for nl3.cpp (Fable 5.2, 2026-12-18).

  check.py verify ANF HEX...   each HEX is a 256-bit word e as nl3.exe prints it; reports wt(e) and
                               deg(F+e), F from the ANF. deg <= 3 means c = F+e is a cubic at distance wt(e).
  check.py plant SEED W T      random cubic c + random word e of weight W; runs the decoder at radius T and
                               checks that e is in its list (and, when T < 32-W, that the list is exactly {e}).
  check.py near ANF HEX K SEED print hex of F + e + (K random points of e's support): a word whose coset holds
                               a word of weight wt(e)-K, for running the decoder on.
Point index p has bit i = variable chr(ord('a')+i); hex is the 4 quarters (g,h = 00,10,01,11), 16 digits each,
bit p&63 of quarter p>>6.
"""
import random, subprocess, sys, os
EXE = os.path.join(os.path.dirname(__file__), '..', '..', 'runs', 'bin', 'rl3_nl3.exe')

def tt_from_anf(anf):
    v = 0
    for t in anf.strip('+').split('+'):
        if t in ('', '0'): continue
        mask = 0 if t == '1' else sum(1 << (ord(ch) - 97) for ch in t)
        for p in range(256):
            if p & mask == mask: v ^= 1 << p
    return v

def to_hex(v): return ''.join('%016x' % ((v >> (64 * i)) & (2**64 - 1)) for i in range(4))
def from_hex(s): return sum(int(s[16 * i:16 * i + 16], 16) << (64 * i) for i in range(4))

def degree(v):
    a = [(v >> p) & 1 for p in range(256)]
    for i in range(8):                      # Moebius transform: truth table -> ANF coefficients
        for p in range(256):
            if p >> i & 1: a[p] ^= a[p ^ (1 << i)]
    return max([bin(p).count('1') for p in range(256) if a[p]], default=-1)

def random_cubic(rng):
    a = [0] * 256
    for p in range(256):
        if bin(p).count('1') <= 3: a[p] = rng.getrandbits(1)
    for i in range(8):
        for p in range(256):
            if p >> i & 1: a[p] ^= a[p ^ (1 << i)]
    return sum(b << p for p, b in enumerate(a))

def run(args):
    out = subprocess.run([EXE] + [str(x) for x in args], capture_output=True, text=True).stdout
    assert 'DONE' in out, out
    return out

cmd = sys.argv[1]
if cmd == 'verify':
    F = tt_from_anf(sys.argv[2])
    print('F hex', to_hex(F), 'deg', degree(F))
    for h in sys.argv[3:]:
        e = from_hex(h)
        print(h, 'wt', bin(e).count('1'), 'deg(F+e)', degree(F ^ e))
elif cmd == 'plant':
    rng = random.Random(int(sys.argv[2])); W = int(sys.argv[3]); T = int(sys.argv[4])
    c = random_cubic(rng); assert degree(c) <= 3
    e = sum(1 << p for p in rng.sample(range(256), W))
    out = run(['d8', 'hex:' + to_hex(c ^ e), T, 'show=100000000'] + sys.argv[5:])
    found = [l.split('e=')[1] for l in out.splitlines() if l.startswith('found')]
    ok = to_hex(e) in found
    exact = (len(found) == 1) if T < 32 - W else None
    for h in found: assert degree(from_hex(h) ^ e) <= 3 and bin(from_hex(h)).count('1') <= T
    print('plant seed', sys.argv[2], 'W', W, 'T', T, 'list', len(found), len(set(found)), 'planted found:', ok,
          'unique:', exact, [l for l in out.splitlines() if l.startswith('total')][0])
    sys.exit(0 if ok and exact in (None, True) else 1)
elif cmd == 'near':
    F = tt_from_anf(sys.argv[2]); e = from_hex(sys.argv[3]); K = int(sys.argv[4]); rng = random.Random(int(sys.argv[5]))
    assert degree(F ^ e) <= 3
    pts = rng.sample([p for p in range(256) if e >> p & 1], K)
    target = e
    for p in pts: target ^= 1 << p
    print('input hex:' + to_hex(F ^ e ^ target), ' expect', to_hex(target), 'wt', bin(target).count('1'))
