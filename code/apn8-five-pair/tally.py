# Rechecks the numbers of the page "No quadratic APN function in dimension 8 gives a permutation - every case of a
# posted proof redone independently, and one gap in it closed" from this folder's files, without rerunning a search.
#   python tally.py [--release PATH]      (Python 3.10 or later, standard library only; a few seconds)
# Prints one line per check: ok or FAIL, or pending (what was still running when the folder was made, until its final
# file is copied in), and info lines for numbers the page does not state; then a summary, and the page's statements
# that no file here can check. Exit code 1 if anything fails. With --release PATH, the extracted v1.2.0 release of [1]
# (Zenodo doi:10.5281/zenodo.24772549), it also checks what needs the release: its files against its SHA256SUMS.txt,
# the changed copies of 05a against its 05a, the column triples, V_B, the histograms and Table B.1 quoted here against
# its header, logs and appendix, and its logs of the profile (4,4,0) template by template.
# Written from the page's wording and the raw files. A separate Claude Opus 5.5 instance, for Rowen, 2026-12-09; the
# profile (4,4,0) added by another, 2026-12-11.
import ast, gzip, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from collections import Counter

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)
fails, pend = [], []


def check(ok, what):
    print(('ok      ' if ok else 'FAIL    ') + what)
    if not ok:
        fails.append(what)
    return ok


def pending(what):
    print('pending ' + what)
    pend.append(what)


def info(what):
    print('info    ' + what)


def raw(*a):
    """a file's bytes; a .gz is read through gzip, and a missing x.txt is looked for as x.txt.gz"""
    p = P(*a)
    if not os.path.exists(p) and os.path.exists(p + '.gz'):
        p += '.gz'
    with (gzip.open if p.endswith('.gz') else open)(p, 'rb') as f:
        return f.read()


def lines(*a):
    """a text file's lines, line ends dropped (LF, CRLF, and the CR CR LF of a console's output written out again)"""
    ls = [l.rstrip('\r') for l in raw(*a).decode('utf-8', 'replace').split('\n')]
    return ls[:-1] if ls[-1] == '' else ls


def whole_lines(*a):
    """as lines(), but a last line without its line end (a file copied while a job appended to it) is left out"""
    return [l.rstrip('\r') for l in raw(*a).decode('utf-8', 'replace').split('\n')[:-1]]


def text(*a):
    return '\n'.join(lines(*a))


def prog(*a):
    """a log's lines as the program printed them: the job runner's own lines aside (the published logs drop them)"""
    return [l for l in lines(*a) if l.strip() and not l.startswith(('[runner', '# command:'))]


def has(ls, pat):
    return any(re.search(pat, l) for l in ls)


def hexsha(data):
    return hashlib.sha256(data).hexdigest()


PAR8 = bytes(bin(x).count('1') & 1 for x in range(256))


def gauss(n, k):
    """the number of k-dimensional subspaces of F_2^n"""
    num = den = 1
    for i in range(k):
        num *= (1 << (n - i)) - 1
        den *= (1 << (i + 1)) - 1
    return num // den


GL5 = 1
for i in range(5):
    GL5 *= (1 << 5) - (1 << i)

# ======================================================================================================================
print('== The gap in the profile (5,3,0): the configurations that pass')


def vb_rows(k):
    """A_1(e_k), the k-th generator of V_B on U_1 = F_2^5 (eq. (4) of [1], as shittu_prop62.py builds it): rows of 5 bits"""
    m = [0] * 5
    if k < 4:
        m[0] |= 1 << (k + 1); m[k + 1] |= 1
    else:
        m[1] |= 1 << 4; m[4] |= 1 << 1; m[2] |= 1 << 3; m[3] |= 1 << 2
    return m


A1 = [[0] * 5 for _ in range(32)]
for b in range(1, 32):
    k = b.bit_length() - 1
    A1[b] = [x ^ y for x, y in zip(A1[b ^ (1 << k)], vb_rows(k))]


def apply_L(L, b):
    """the release's column code at b in W_1 (its apply_L): coordinate i = parity of (five bits of L from 5i) & b"""
    return sum(PAR8[((L >> 5 * i) & 31) & b] << i for i in range(5))


def shear(b, v):
    """A_1(b)(., v): what moving the complement by v adds to a column at b"""
    return sum(PAR8[A1[b][i] & v] << i for i in range(5))


P5 = [(i, j) for i in range(5) for j in range(i + 1, 5)]


def survivor_forms(rec, R=True):
    """the eight basis forms of a record of surv_all.txt (sid, three column codes, the lift (v0, v1, v2), five Q codes,
    three P codes; the helper's conventions, as apn/shittu_check530.py reads them) as rows of 8 bits: e_0..e_4 of
    W_1 (their U_2 x U_2 block zero: the test does not specify it), then e_0..e_2 of W_2 with P, Q and R(w) = the form
    on U_2 with radical <w> (or R = 0)"""
    L, lift, M, Pc = rec[1:4], rec[4:7], rec[7:12], rec[12:15]
    F = []
    for k in range(5):
        b = 1 << k
        rows = list(A1[b]) + [0, 0, 0]
        for j in range(3):
            c = apply_L(L[j], b) ^ shear(b, lift[j])
            for i in range(5):
                if c >> i & 1:
                    rows[i] |= 1 << (5 + j); rows[5 + j] |= 1 << i
        F.append(rows)
    for a in range(3):
        rows = [0] * 8
        for p, (i, j) in enumerate(P5):
            if Pc[a] >> p & 1:
                rows[i] |= 1 << j; rows[j] |= 1 << i
        for i in range(5):
            for y in range(3):
                if M[i] >> (3 * a + y) & 1:
                    rows[i] |= 1 << (5 + y); rows[5 + y] |= 1 << i
        if R:
            y, z = [t for t in range(3) if t != a]
            rows[5 + y] |= 1 << (5 + z); rows[5 + z] |= 1 << (5 + y)
        F.append(rows)
    return F


def components(F):
    C = [[0] * len(F[0])]
    for b in range(1, 1 << len(F)):
        k = b.bit_length() - 1
        C.append([x ^ y for x, y in zip(C[b ^ (1 << k)], F[k])])
    return C


def in_rad(rows, x):
    for r in rows:
        if PAR8[r & x]:
            return False
    return True


def alternating(rows):
    n = len(rows)
    return all(not rows[i] >> i & 1 and all((rows[i] >> j & 1) == (rows[j] >> i & 1) for j in range(n)) for i in range(n))


def survivor_conditions(rec):
    """(alternating, first side, kernel vectors with R an isomorphism, condition (5), kernel vectors with R = 0)"""
    F = survivor_forms(rec)
    C = components(F)
    pts = [[x for x in range(1, 32) if in_rad(C[b], x)] for b in range(1, 32)]
    first = all(len(p) == 1 for p in pts) and len({p[0] for p in pts}) == 31
    kern = all([y for y in range(1, 8) if in_rad(C[w << 5], y << 5)] == [w] for w in range(1, 8))
    five = not any(in_rad(C[b], x) for b in range(32, 256) for x in range(1, 32))
    C0 = components(survivor_forms(rec, R=False))
    kern0 = all([y for y in range(1, 8) if in_rad(C0[w << 5], y << 5)] == [w] for w in range(1, 8))
    return all(alternating(r) for r in F), first, kern, five, kern0


recs = [tuple(int(t) for t in l.split()) for l in lines('helper', 'out', 'surv_all.txt') if l.strip()]
dist = list(dict.fromkeys(recs))
by_sid = Counter(r[0] for r in dist)
lifts = {(r[0],) + r[4:7] for r in dist}
lifts_by_sid = Counter(s for s, *_ in lifts)
check(len(recs) == 37 and len(dist) == 36 and dict(by_sid) == {18: 5, 122: 11, 140: 20} and len(lifts) == 32
      and dict(lifts_by_sid) == {18: 5, 122: 10, 140: 17} and all(any(r[4:7]) for r in dist),
      'helper/out/surv_all.txt: 37 records, 36 distinct configurations (one record twice), over three representatives: '
      'sids 18, 122, 140 with 5, 11 and 20; at 32 distinct lifts (5, 10, 17), none of them lift 0')
reps = {int(l.split()[0]): tuple(int(t) for t in l.split()[1:4]) for l in lines('helper', 'reps.txt') if l.strip()}
check(sorted(reps) == [0, 2, 18, 19, 122, 140] and all(r[1:4] == reps[r[0]] for r in dist),
      'helper/reps.txt: the column codes of the six representatives (sids 0, 2, 18, 19, 122, 140); every configuration '
      'is built on its representative\'s codes')

# the samples
rand, ok200 = {}, True
for sid in (0, 2, 18, 19, 122, 140):
    ls = lines('helper', 'out', f'rand200_{sid}.txt')
    rows = [re.match(r'lift \(\s*(\d+),\s*(\d+),\s*(\d+)\): first side ok (\d) \| nonempty\s+(\d+) \| with P (\d+)', l) for l in ls]
    rows = [tuple(map(int, m.groups())) for m in rows if m]
    rand[sid] = rows
    ok200 &= (len(rows) == 200 and rows[0][:3] == (0, 0, 0) and rows[0][4] == 16384 and rows[0][5] == 0
              and all(r[3] == 1 for r in rows) and has(ls, r'^TOTAL lifts 200, '))
allr = [(sid,) + r[:3] for sid, rows in rand.items() for r in rows]
pos = {(sid,) + r[:3] for sid, rows in rand.items() for r in rows if r[5] > 0}
check(ok200 and len(allr) == 1200 and len(set(allr)) == 1198 and pos == lifts and len(pos) == 32,
      'helper/out/rand200_<sid>.txt: for each of the six representatives lift 0 and 199 random lifts (alternating Q, the '
      'identity bijection): 1,200 lines, 1,198 distinct lifts (two drawn twice); a passing (Q, P) at 32 of them, exactly '
      'the lifts of the 36 configurations. Lift 0 has none for every representative, after 16,384 Q with nonempty lists '
      '(the paper\'s intermediate count)')
r12 = [l for l in lines('helper', 'out', 'rand12_all16sigma.txt') if l.startswith('sid=')]
r12p = [(re.search(r'sid=(\d+) sigma=\(([\d ]+)\)', l).groups(), int(re.search(r'lifts with a surviving \(Q,P\) (\d+)', l).group(1)),
         'TOTAL lifts 12,' in l) for l in r12]
other = [x for x in r12p if x[0][1] != '1 2 3 4 5 6 7']
check(len(r12p) == 96 and len(other) == 90 and all(x[2] for x in r12p) and len({x[0] for x in r12p}) == 96,
      f'helper/out/rand12_all16sigma.txt: 12 lifts for each representative in each of the 16 families (the identity '
      f'bijection and the other fifteen): 96 lines; in the other fifteen, {sum(1 for x in other if x[1])} of the 90 '
      f'(representative, family) pairs met passing configurations ({sum(x[1] for x in other)} lifts), over sids '
      f'{sorted({int(x[0][0]) for x in other if x[1]})}: "the smaller sample met configurations in other families too"')
l0 = [l for l in lines('helper', 'out', 'p530_lift0_all96.txt') if l.startswith('sid=')]
ident = [l for l in l0 if 'sigma = (1,2,3,4,5,6,7)' in l]
check(len(l0) == 96 and all('Q with compatible P 0' in l for l in l0) and len(ident) == 6
      and all('nonempty 16384' in l for l in ident),
      'helper/out/p530_lift0_all96.txt: at lift 0, for the six representatives in all 16 families, no (Q, P) passes '
      '(96 of 96), with 16,384 alternating Q with nonempty lists, the paper\'s count: Proposition 6.4, true of the six '
      'released column triples, reproduced by a separately written program')

# the 36 from the definitions, here
res = [survivor_conditions(r) for r in dist]
at0 = [survivor_conditions(r[:4] + (0, 0, 0) + r[7:])[3] for r in dist]
check(all(all(x[:4]) for x in res) and not any(at0),
      'the 36 configurations checked here from the definitions (A_1 = V_B as eq. (4) of [1] gives it, the columns from the '
      'codes plus the shear A_1(b)(., v_j), P, Q, R(w) with radical <w>): alternating; first side (every b in W_1 \\ 0 has '
      'one radical point in U_1, the 31 distinct); for every w in W_2 \\ 0 the radical meets U_2 in <w>; condition (5) '
      '(no radical point in U_1 for the 224 components outside W_1). The same Q and P at lift 0 fail condition (5), all 36')
info(f'{sum(x[4] for x in res)} of the 36 pass with R = 0 as well (the first review counted 35 of the 37 records by the rank of Q_w)')
src18 = open(P('survivor_sid18.py'), encoding='utf-8').read()
B18 = ast.literal_eval(re.search(r'^B = (\[.*?\])\n\n', src18, re.S | re.M).group(1))
check(B18 == survivor_forms(recs[0]) and recs[0][:7] == (18, 262208, 4215808, 32548768, 15, 28, 31),
      'survivor_sid18.py: its eight matrices are the first record of surv_all.txt (sid 18, lift (15, 28, 31)) as built here')
r = subprocess.run([sys.executable, '-I', P('survivor_sid18.py')], capture_output=True, text=True)
check(r.returncode == 0 and r.stdout.startswith('passes: first-side bijection'),
      'survivor_sid18.py, run here: "' + ' '.join(r.stdout.split()) + '"')
gap = text('logs', 'rerun', 'gap.log')
vs = [l for l in lines('helper', 'out', 'verify_survivor_all37.txt') if '=>' in l]
check(len(vs) == 37 and all('passes every condition imposed' in l for l in vs)
      and '37 records; 37 pass (a) and (b)' in text('review', 'survivor_out.txt')
      and '36 of 36 distinct survivors pass conditions 0-3 (37 records in the file; classes: {18: 5, 122: 11, 140: 20}; 32 distinct (class, lift))' in gap
      and 'control: of 75 single-bit changes to the first survivor\'s Q and P, 0 still pass' in gap,
      'the three checkers by different hands: the helper\'s verify_survivor.py (37 of 37 records), the first review\'s survivor.py '
      '(37 of 37), Rowen\'s shittu_check530.py (36 of 36 distinct; 0 of 75 one-bit changes still pass; logs/rerun/gap.log)')
cp = [l for l in lines('helper', 'out', 'completions_37.txt') if l.startswith('survivor ')]
check(len(cp) == 37 and all('assignments tested 16777216, APN completions 0' in l for l in cp)
      and {tuple(int(t) for t in l.split('= ', 1)[1].split(' ::')[0].split()) for l in cp} == set(recs),
      'helper/out/completions_37.txt: for each of the 37 records all 2^24 = 16,777,216 choices of the eight U_2 x U_2 '
      'blocks, no APN completion')
ss = [re.search(r'mirror blocks (\d+) of which first side radical-disjoint (\d+)', l) for l in lines('review', 'survivor_strong_out.txt')]
ss = [tuple(map(int, m.groups())) for m in ss if m]
check(len(ss) == 37 and all(8 <= a <= 76 and b == 0 for a, b in ss) and min(a for a, _ in ss) == 8 and max(a for a, _ in ss) == 76,
      'review/survivor_strong_out.txt: for each of the 37, the blocks A_2|W_1 that give the second side its mirror '
      'incidence (8 to 76 of 2^15), and none of them gives the 31 first-side forms disjoint radicals')
check('equals the matrices of survivor_sid18.py: True' in gap and 'conditions (first side, kernel vectors with R iso, (5)): (True, True, True)' in gap
      and 'same Q, P at lift 0: (True, True, False)' in gap and 'R isomorphism : completions so far 0' in gap and 'R zero : completions so far 0' in gap
      and 'agree 9184 of 9184' in gap and '# result: its output (not repeated here) and runs/shittu/survivor_sid18.py, line ends aside: the same' in gap,
      'logs/rerun/gap.log: survivor_sid18.py is shittu_check530.py\'s export of the first record; the third review\'s emulate.py '
      'rebuilds the same matrices from 05a\'s own conventions; complete_one.py: no block A_2|W_1, with R as given or 0, '
      'completes this configuration (its control agrees 9,184 of 9,184)')

print('== The release\'s 05a with the lift added')
SUMS_05B = '2de84f0580a395a4c286db097273a57b668a9997692f3f45de81529d041aa758'   # SHA256SUMS.txt of [1]: logs/05b_profile_530_altQ_5reps.log
fx0 = open(P('outputs', 'patched05a', '05a_fixed_lift0_out.txt'), 'rb').read().replace(b'\r\n', b'\n')
check(hexsha(fx0) == SUMS_05B,
      'outputs/patched05a/05a_fixed_lift0_out.txt (the changed 05a at lift 0), line ends aside, has the sha256 that the '
      'release\'s SHA256SUMS.txt gives its log logs/05b_profile_530_altQ_5reps.log (05a\'s log): character for character')
fx = text('outputs', 'patched05a', '05a_fixed_out.txt')
trip = dict(re.findall(r'sid=\s*(\d+) .*WITH TRIPLE = (\d+)', fx))
check(trip == {'0': '0', '2': '0', '18': '1', '19': '0', '122': '0'},
      'outputs/patched05a/05a_fixed_out.txt: at the lift (15, 28, 31), one passing triple for sid 18, none for the other four')
pl = text('logs', 'rerun', 'patched05a.log')
res05 = re.findall(r'^# result: (.*)$', pl, re.M)
check(len(res05) == 17 and not [x for x in res05 if 'DIFFERENT' in x]
      and "05a_lift.c, written again from the release's 05a, and this folder's src/patched05a/05a_lift.c: the same" in res05
      and "its output and the release's logs/05b_profile_530_altQ_5reps.log (05a's log): the same, character for character" in res05
      and sum('record(s) [' in x and 'the first record of this sid' in x for x in res05) == 3,
      'logs/rerun/patched05a.log (from this folder\'s builds and the release): make_lift.py and make_fixed.py write the '
      'two changed copies here again from the release\'s 05a; 05a_fixed at lift 0 prints 05a\'s log; 05a_lift prints his '
      'line at lift 0 for each of the five representatives in his loop; at (15, 28, 31), (27, 2, 9) and (12, 11, 28) its '
      'one passing triple for sids 18, 122 and 140 is the first configuration of that sid in surv_all.txt; the third review\'s '
      'apply_mail_patch.py gives its outputs again')
check(GL5 == 9999360 and GL5 // 868 == 11520 and GL5 % 868 == 0 and 11520 < 1 << 15,
      'the count that shows the gap: |Stab(V_B)| = |GL_5(F_2)| / 868 = 9,999,360 / 868 = 11,520 (868: the orbit of V_B, '
      'below) < 2^15 = 32,768 lifts')

# ======================================================================================================================
print('== The repair: Propositions 6.1 and 6.2 of [1], recomputed')
p61 = prog('logs', '20261208-163511-python-i-apn-shittu-prop61-py.log')
check('109221651 five-spaces of Alt_5(F_2) (76 s)' in p61 and 'constant rank four: 129024; with 31 distinct radical lines: 129024' in p61
      and 'nullity of the column equations over them: {5: 129024}' in p61
      and 'with a rank-two form: 868 pass the covering tests, 868 have distinct representatives' in p61
      and 'the orbit of V_B under congruence: 868 spaces; the same set' in p61 and gauss(10, 5) == 109221651,
      'shittu_prop61.py (the first review\'s rerun, logs/20261208-163511-...): 109,221,651 five-spaces of Alt_5 (= the number '
      'of 5-dimensional subspaces of F_2^10), 129,024 of constant rank four, all with 31 distinct radical lines and column '
      'nullity 5; 868 with a rank-two form and distinct radical points, exactly the orbit of V_B')
rp = text('logs', 'rerun', 'repair.log')
check('dim E = 14, dim E_0 = 5, dim E / E_0 = 9' in rp and '788035 three-spaces of E / E_0, 830 admissible' in rp
      and "the release: 830 triples, 0 with a column outside E, 830 distinct three-spaces of E / E_0; the same set as mine" in rp
      and gauss(9, 3) == 788035,
      'shittu_prop62.py (logs/rerun/repair.log): dim E/E_0 = 9, 788,035 three-spaces (= the number of 3-dimensional '
      'subspaces of F_2^9), 830 admissible, the same set as the release\'s list')

print('== The repair: the list of 140,160')
s5 = []
for l in lines('outputs', 's5_all.txt'):
    t = l.split()
    s5.append((int(t[0]), int(t[1]), tuple(int(x, 16) for x in t[2:7])))
cnt = Counter(s for s, _, _ in s5)
s5c = {int(a): int(b) for a, b in (l.split() for l in lines('outputs', 's5_counts.txt'))}
hist = Counter(s5c.values())
REPS = (0, 2, 18, 19, 122, 140)
check(len(s5) == 140160 and len({(s, c) for s, c, _ in s5}) == 140160 and sorted(s5c) == list(range(830))
      and all(s5c[s] == cnt.get(s, 0) for s in s5c) and sum(s5c.values()) == 140160,
      'outputs/s5_all.txt: 140,160 lines, distinct (space, block code); per space as many as outputs/s5_counts.txt says, '
      'for all 830 spaces')
check(dict(hist) == {672: 20, 256: 120, 192: 360, 160: 120, 64: 120, 0: 90}
      and [s5c[s] for s in REPS] == [672, 256, 160, 64, 192, 0] and sum(s5c[s] for s in REPS) == 1344,
      'the counts per space: 672 x 20, 256 x 120, 192 x 360, 160 x 120, 64 x 120, 0 x 90 (the sizes of the paper\'s six '
      'orbits), one value for each of the six representatives (sids 0, 2, 18, 19, 122, 140: 672, 256, 160, 64, 192, 0; '
      '1,344 in all)')
U1M = sum(31 << 8 * i for i in range(5))
UUM = sum(0xe0 << 8 * i for i in range(5, 8))
MIX = (1 << 64) - 1 - U1M - UUM
VB = [sum(r << 8 * i for i, r in enumerate(vb_rows(k))) for k in range(5)]


def a2block(a):
    """the U_2 x U_2 block of a form from (a01, a02, a12) in bits 0, 1, 2"""
    out = 0
    for bit, (i, j) in enumerate(((5, 6), (5, 7), (6, 7))):
        if a >> bit & 1:
            out |= 1 << (8 * i + j) | 1 << (8 * j + i)
    return out


mixed, struct_ok = {}, True
for s, c, F in s5:
    m = tuple(f & MIX for f in F)
    if mixed.setdefault(s, m) != m:
        struct_ok = False
    for k in range(5):
        if F[k] & U1M != VB[k] or F[k] & UUM != a2block(c >> 3 * k & 7):
            struct_ok = False
check(struct_ok and len(mixed) == 740,
      'every line of s5_all.txt: the U_1 x U_1 blocks of the five forms are the generators of V_B in order, the U_2 x U_2 '
      'block of form k is bits 3k..3k+2 of the code, and the mixed block (the space\'s columns) is the same for every line '
      'of a space (740 spaces with a line)')


def rows64(f):
    return [(f >> 8 * i) & 255 for i in range(8)]


samp_ok = True
for s, c, F in s5[::5000]:
    R = [rows64(f) for f in F]
    if not all(alternating(r) for r in R):
        samp_ok = False
    C = components(R)
    for v in range(1, 256):
        if sum(in_rad(C[b], v) for b in range(1, 32)) > 1:
            samp_ok = False
check(samp_ok, f'a sample of {len(s5[::5000])} lines (every 5,000th) from the definition: alternating forms, and no nonzero vector in '
      'the radicals of two of the 31 forms (the admissibility the list is made of)')
hset = {}
for s in (0, 2, 18, 19, 122):
    hset[s] = {tuple(int(x, 16) for x in l.split()[2:7]) for l in lines('helper', 'out', f's5_{s}.txt') if l.startswith('S5 ')}
mine = {}
for s, c, F in s5:
    if s in hset:
        mine.setdefault(s, set()).add(F)
va = {int(a): int(b) for a, b in (l.split() for l in lines('helper', 'out', 'valid_A2_by_sid_830.txt'))}
fs5 = dict(re.findall(r'sid=(\d+)\nvalid A_2\|W_1: (\d+) of 32768', text('helper', 'out', 'firstside5.txt')))
check(all(hset[s] == mine[s] for s in hset) and [len(hset[s]) for s in hset] == [672, 256, 160, 64, 192] and va == s5c
      and {int(a): int(b) for a, b in fs5.items()} == {s: s5c[s] for s in REPS},
      'the helper\'s lists: its first sides for the representatives (helper/out/s5_<sid>.txt) are the same sets of five '
      'forms as s5_all.txt\'s, and its count over all 830 released spaces (valid_A2_by_sid_830.txt) is s5_counts.txt')
rc = []
for f in ('recount_6.txt', 'recount_280.txt', 'recount_555.txt'):
    rc += re.findall(r'sids (\d+)\.\.(\d+): (\d+) admissible first sides by my count, histogram (\{[^}]*\}); (\d+) column spaces where my set', text('review', f))
rc += re.findall(r'sids (\d+)\.\.(\d+): (\d+) admissible first sides by my count, histogram (\{[^}]*\}); (\d+) column spaces where my set', rp)
cover = sorted((int(a), int(b)) for a, b, *_ in rc)
check(cover == [(0, 5), (6, 279), (280, 554), (555, 829)] and sum(int(x[2]) for x in rc) == 140160
      and all(x[4] == '0' for x in rc)
      and all(int(x[2]) == sum(s5c[s] for s in range(int(x[0]), int(x[1]) + 1)) for x in rc)
      and all(ast.literal_eval(x[3]) == dict(Counter(s5c[s] for s in range(int(x[0]), int(x[1]) + 1))) for x in rc),
      'the first review\'s brute-force recount (review/recount_s5.py, own code from the release\'s codes): spaces 6 to 829 in '
      'review/recount_*.txt, 0 to 5 again for this folder (logs/rerun/repair.log; they were on its terminal): 140,160, '
      'every space\'s set of five forms the same as s5_all.txt\'s')

print('== The repair: the extension question, first solver (core.cpp)')
core = {}
for l in lines('outputs', 'core_all.txt'):
    t = l.split()
    core[(int(t[0]), int(t[1]))] = (t[2], int(t[3]), int(t[4]))
keys = {(s, c) for s, c, _ in s5}
v = Counter(x[0] for x in core.values())
g5 = Counter(x[1] for x in core.values())
nodes = [x[2] for x in core.values()]
check(len(core) == 140160 and set(core) == keys and dict(v) == {'UNSAT': 140160} and dict(g5) == {379: 111360, 395: 28800},
      'outputs/core_all.txt: one line for each of the 140,160, none missing and none extra; every one UNSAT (no '
      'extension); |G5| = 379 for 111,360 and 395 for 28,800')
info(f'core.exe\'s first passes: {sum(nodes):.3e} nodes in all, at most {max(nodes):,} on one first side (its cap: 2e9)')
hc = {}
for l in lines('helper', 'out', 'core_all.txt'):
    m = re.match(r'sid=(\d+) code=(\d+) .* iter 0 subset \d+ -> core \d+ nodes (\d+) core rank', l)
    if m:
        hc[(int(m.group(1)), int(m.group(2)))] = int(m.group(3))
check(len(hc) == 1344 and not has(lines('helper', 'out', 'core_all.txt'), r'SAT|cap') and all(core[k][2] == n for k, n in hc.items()),
      'the helper\'s run of the same binary on the representatives\' 1,344 (helper/out/core_all.txt): all unsatisfiable, '
      'with the same first-pass node counts as core_all.txt line for line')
check('G5 291' in rp and 'SAT! size 291 nodes 1115120264' in rp,
      'control (logs/rerun/repair.log): given the first five coordinate forms of a real APN function (line 7 of '
      'Beierle and Leander\'s apn_8bit.txt [5]), core.exe finds three more: "SAT! size 291 nodes 1115120264"')

print('== The repair: the extension question, second solver (shittu_sat.py)')
sat, sat_lines, partial = {}, 0, False
for l in whole_lines('outputs', 'sat_all.txt'):
    t = l.split()
    if len(t) >= 4:
        sat_lines += 1
        sat[(int(t[0]), int(t[1]))] = (t[2], t[4] if len(t) > 4 else None)
partial = not raw('outputs', 'sat_all.txt').endswith(b'\n')
retry = {}
if os.path.exists(P('outputs', 'sat_retry.txt')) or os.path.exists(P('outputs', 'sat_retry.txt.gz')):
    for l in whole_lines('outputs', 'sat_retry.txt'):
        t = l.split()
        if len(t) >= 3:
            retry[(int(t[0]), int(t[1]))] = t[2]
vs = Counter(x[0] for x in sat.values())
limits = sorted(k for k, x in sat.items() if x[0] == 'LIMIT')
decided = {k: x[0] for k, x in sat.items() if x[0] in ('UNSAT', 'SAT')}
for k in limits:
    if retry.get(k) in ('UNSAT', 'SAT'):
        decided[k] = retry[k]
odd = sorted(set(vs) - {'UNSAT', 'SAT', 'LIMIT'})
check(set(sat) <= keys and sat_lines == len(sat) and not odd,
      f'outputs/sat_all.txt: {sat_lines:,} whole lines, each a different first side of the list' + (' (and a last line cut '
      'short where the copy caught the job writing it, left out)' if partial else '') + f'; verdicts {dict(sorted(vs.items()))}')
agree = sum(decided[k] == core[k][0] for k in decided)
check(agree == len(decided) and 'SAT' not in decided.values(),
      f'every first side the second solver has decided ({len(decided):,}) has the first solver\'s verdict: UNSAT, all of them')
repk = [k for k in keys if k[0] in REPS]
check(all(k in decided for k in repk),
      f'among them all 1,344 over the six representatives ({sum(k in decided for k in repk)} of {len(repk)})')
lim_txt = ', '.join(f'sid {s} code {c} ({retry.get((s, c), "not yet run again")})' for s, c in limits)
if limits:
    info(f'{len(limits)} first sides stopped at the pool\'s 4-hour limit (LIMIT): {lim_txt}; core.exe: '
         + ', '.join(core[k][0] for k in limits) + ('; outputs/sat_retry.txt holds the reruns with more time' if retry else
                                                   '; apn/shittu_sat_retry.py runs them again with more time, into outputs/sat_retry.txt'))
cpu = sorted(float(x[1]) for x in sat.values() if x[1] is not None and x[0] in ('UNSAT', 'SAT'))
if cpu:
    info(f'CPU time on the {len(cpu):,} pool lines with a verdict: {sum(cpu) / 3600:.1f} h, median {cpu[len(cpu) // 2]:.1f} s, '
         f'longest {cpu[-1]:,.0f} s; the sample\'s {sum(1 for x in sat.values() if x[1] is None)} lines record wall time only')
untried = len(keys - set(sat))
stuck = [k for k in limits if k not in decided]
if len(decided) == 140160:
    check(True, 'the second solver\'s pass is COMPLETE: 140,160 of 140,160 decided, every one UNSAT, every one as the first')
elif untried or any(k not in retry for k in stuck):
    pending(f'the second solver\'s pass: {len(decided):,} of 140,160 decided (all UNSAT, all agreeing); {untried:,} not yet tried'
            + (f', {len(stuck)} at the limit and not yet run again' if stuck else '') + ': complete when the job\'s final '
            'sat_all.txt (and sat_retry.txt, from shittu_sat_retry.py) are copied into outputs/')
else:
    info(f'the second solver\'s pass has tried every first side: {len(decided):,} decided, all UNSAT and agreeing; {len(stuck)} '
         'still at the limit after the run with more time (outputs/sat_retry.txt): ' + ', '.join(f'sid {s} code {c}' for s, c in stuck)
         + '. Those are decided by the first solver only')
ctl = re.findall(r'^(\d+) isotropic planes of the first five coordinate forms', rp, re.M)
small = re.findall(r'values given on (\d+) of (\d+) planes: SAT in [\d.]+ s, the eight-space found is APN: True', rp)
check(rp.count('SOLVER CONTROL PASSED') == 5 and ctl == ['315', '291', '291', '307', '291']
      and rp.count('one plane\'s value changed, all others given: UNSAT in 20 of 20') == 10
      and min(int(a) for a, b in small) == 3 and rp.count('  passed') == 5,
      'controls through CryptoMiniSat (logs/rerun/repair.log; on lines 1, 7, 4000, 9000, 12800 of apn_8bit.txt, 291 to '
      '315 isotropic planes): with the true values given on 100% down to 5% of the planes (the command line\'s '
      'control) and on 2% and 1% (logs/rerun/sat_control_small.py), the solver finds an extension, lifted and checked as '
      'APN, every time, from as few as 3 planes; with one plane\'s value changed it says UNSAT, 20 of 20 each time')

# ======================================================================================================================
print('== The census of known functions')
ALL = {}
for name, n, M, p4 in (('bgp', 3812324, {2: 209, 3: 3804307, 4: 7808}, 4), ('bellini', 2004969, {3: 1991421, 4: 13548}, 8),
                       ('langevin', 11888039, {2: 2331, 3: 11871959, 4: 13749}, 2)):
    al = [l for l in lines('outputs', 'census', name + '.log') if l.startswith('ALL:')][0]
    m = re.match(r'ALL: functions (\d+) bad (\d+) not-quadratic (\d+) not-APN (\d+) \| M:((?: \d+: \d+)+) \| with a subspace W of dim 5: (\d+), dim 6: (\d+) '
                 r'\| with a pair of dim 4: (\d+) \((\d+) pairs\), dim 5: (\d+), dim 6: (\d+) \| with two complementary: (\d+)', al)
    g = m.groups()
    hm = {int(a): int(b) for a, b in re.findall(r'(\d+): (\d+)', g[4])}
    outl = lines('outputs', 'census', name + '.txt')
    fields = [l.split() for l in outl]
    ALL[name] = (int(g[0]), hm)
    check(int(g[0]) == n and g[1:4] == ('0', '0', '0') and hm == M and g[5:7] == ('0', '0') and int(g[7]) == int(g[8]) == p4
          and g[9:] == ('0', '0', '0') and len(outl) == M[4] and all(f[1:3] == ['M', '4'] for f in fields)
          and all(f[f.index('W5') + 1] == '0' and f[f.index('W6') + 1] == '0' and f[f.index('P5') + 1] == '0' and f[f.index('P6') + 1] == '0'
                  and f[f.index('comp') + 1] == '0' and f[f.index('P4') + 1] in '01' for f in fields)
          and sum(f[f.index('P4') + 1] == '1' for f in fields) == p4 and len({f[0] for f in fields}) == len(fields),
          f'outputs/census/{name}.log and {name}.txt: {n:,} functions, none bad, not quadratic or not APN; M '
          + ', '.join(f'{a}: {b:,}' for a, b in sorted(hm.items())) + f'; no subspace of non-bent components of dimension 5 or 6 '
          f'(so no pair of dimension 5 or 6); {p4} with a 4-dimensional pair, one each; none with two complementary; the '
          f'{M[4]:,} lines of the output are the functions with M = 4')
check(sum(v[0] for v in ALL.values()) == 17705332, 'the census in all: 3,812,324 + 2,004,969 + 11,888,039 = 17,705,332 functions')
bl = {l.split()[0]: l for l in lines('outputs', 'census', 'bl21.txt')}
bgp4 = {l.split()[0]: l.split()[-1] for l in lines('outputs', 'census', 'bgp.txt') if ' P4 1 ' in l}
check(sorted(k for k in bl if ' P4 1 ' in bl[k]) == ['apn_8bit.txt:7', 'apn_8bit.txt:9']
      and bl['apn_8bit.txt:7'].split()[-1] == bl['apn_8bit.txt:9'].split()[-1] == bgp4['bgp_quad.bin:13607/13607'] == bgp4['bgp_quad.bin:13609/13609'],
      'outputs/census/bl21.txt (Beierle and Leander\'s apn_8bit.txt [5]): lines 7 and 9 have a 4-dimensional pair, with the U '
      'and W of the database\'s records 13607 and 13609')
cl = text('logs', 'rerun', 'census.log')
check('# result: ROOT\'s runs/shittu/census/ and this folder\'s outputs/census/: the same bytes (7 files)' in cl
      and 'CENSUS AGREES WITH THE DATABASE; NO SUBSPACE OF DIMENSION 5 OR 6, NO TWO COMPLEMENTARY PAIRS' in cl
      and re.search(r'keys with M >= 4: census 13548, database 13548, the same keys with the same M', cl) is not None,
      'logs/rerun/census.log: od_census_run.py check against Bellini\'s database: M as his, key by key on his 2,004,969 '
      'tables (13,548 with M = 4, the same keys) and by count on [3]\'s classes')
check('classes 5813648 M {2: 209, 3: 5792104, 4: 21335}' in cl and 'classes with none of the three: 0' in cl
      and 'sources "bellini26" only: 8 of 8' in cl
      and '[3]: records [13607, 13609, 1641118, 3745200], their ccz_id [13607, 13609, 1641118, 3745200]: 4 classes' in cl
      and "Langevin's line 1370682: the U and W of [3]'s record(s) [3745200]; the quadratic part of record(s) [3745200]" in cl
      and "Langevin's line 5045067: the U and W of [3]'s record(s) [1641118]; the quadratic part of record(s) [1641118]" in cl
      and "apn_8bit.txt line 7: the U and W of [3]'s record(s) [13607, 13609]; the quadratic part of record(s) [13607]" in cl
      and "apn_8bit.txt line 9: the U and W of [3]'s record(s) [13607, 13609]; the quadratic part of record(s) [13609]" in cl,
      'the twelve (logs/rerun/census.log, by the database\'s labels and twelve.py): of the 5,813,648 known classes, each '
      'has a function in one of the three inputs (census_cover.py); the four of '
      '[3] are four classes (records 13607, 13609, 1641118, 3745200), two of them Beierle and Leander\'s lines 7 and 9 '
      '(the same quadratic part); Bellini\'s eight are classes only he has; Langevin\'s two are the functions of records '
      '3745200 and 1641118. So 4 + 8 = 12 classes with a 4-dimensional pair, one pair each, none with two')

# ======================================================================================================================
print('== Proposition 5.1 (d_1 = 6), recomputed')
e646, e647, e546 = (prog('outputs', 'dim6', f) for f in ('enum_6_4_6.log', 'enum_6_4_7.log', 'enum_5_4_6.log'))
lev = [int(x) for x in re.findall(r'dimension \d: (\d+) subspaces through A0', '\n'.join(e646))]
n546 = int(re.search(r'dimension 5: (\d+) subspaces through A0', '\n'.join(e546)).group(1))
check(lev == [1, 5086, 1344240, 14232960, 3251712, 12288] and 'two-way counts agree at every level' in e646
      and 'dimension 7: 0 subspaces through A0; extensions summed: 0' in e647 and 'two-way counts agree at every level' in e647
      and n546 * 868 % 31 == 0 and n546 * 868 // 31 == 129024,
      'shittu_dim6_enum.cpp (outputs/dim6/enum_*.log): through A0 = 0201, 1 / 5,086 / 1,344,240 / 14,232,960 / '
      '3,251,712 / 12,288 constant-rank-four subspaces of dimension 1 to 6, the counts from below and from above equal '
      'at every level, none of dimension 7; for n = 5 it gives 4,608 x 868 / 31 = 129,024, Proposition 6.1\'s number')

N6 = 6
PA6 = [(i, j) for i in range(N6) for j in range(i + 1, N6)]
RAD = [0] * (1 << 15)                      # the nonzero radical vectors of each form, as a 64-bit mask
for f in range(1 << 15):
    rows = [0] * N6
    for k, (i, j) in enumerate(PA6):
        if f >> k & 1:
            rows[i] |= 1 << j; rows[j] |= 1 << i
    ax = [0] * 64
    mask = 0
    for x in range(1, 64):
        low = x & -x
        ax[x] = ax[x ^ low] ^ rows[low.bit_length() - 1]
        if not ax[x]:
            mask |= 1 << x
    RAD[f] = mask
RK4 = [bin(m).count('1') == 3 for m in RAD]
A0 = 0x0201


def span6(basis):
    out = [0]
    for b in basis:
        out += [v ^ b for v in out]
    return out


def echelon(vs):
    basis = []
    for v in vs:
        for b in basis:
            if v ^ b < v:
                v ^= b
        if v:
            basis = [b ^ v if b ^ v < b else b for b in basis] + [v]
            basis.sort(reverse=True)
    return tuple(sorted(basis))


spaces = [tuple(int(x, 16) for x in l.split()) for l in lines('outputs', 'dim6', 'spaces_through_A0.txt') if l.strip()]
names, spans, kind, list_ok = [], [], Counter(), True
for bs in spaces:
    S = span6(bs)
    if len(set(S)) != 64 or A0 not in S or not all(RK4[f] for f in S[1:]):
        list_ok = False
    spans.append(frozenset(S))
    names.append(echelon(bs))
    rc_ = Counter(RAD[f] for f in S[1:])
    kind[tuple(sorted(Counter(rc_.values()).items()))] += 1
check(len(spaces) == 12288 and list_ok and len(set(names)) == 12288,
      'outputs/dim6/spaces_through_A0.txt, checked here: 12,288 six-dimensional subspaces of Alt_6(F_2), pairwise '
      'different, each containing A0, all 63 nonzero forms of every one of rank four')
check(dict(kind) == {((3, 21),): 192, ((1, 60), (3, 1)): 12096},
      'their radicals: 192 spaces with 21 radicals each of three forms (the Alt_3(F_4) kind), 12,096 with 60 single ones '
      'and one of three; none with 63 different radicals')
rv = [echelon(tuple(int(x, 16) for x in l.split())) for l in lines('review', 'dim6', 'rv_six.txt') if l.strip()]
check(len(rv) == 12288 and set(rv) == set(names),
      'the second review\'s enumeration of another design (review/dim6/rv_six.txt, rv_enum.cpp): the same 12,288 spaces, '
      'compared here as sets of spans')
kind_of = []
for S in spans:
    rc_ = Counter(RAD[f] for f in S if f)
    kind_of.append('F4' if len(rc_) == 21 else '61')
HIST = {'61': {3: 528, 11: 2160, 15: 2280, 17: 2880, 19: 360, 20: 11520, 23: 5040, 24: 20160, 26: 5760, 27: 450, 28: 2880,
               30: 192, 35: 1440, 39: 30, 63: 1},
        'F4': {3: 11088, 9: 60480, 15: 110880, 21: 60480, 27: 24570, 39: 630, 63: 1}}   # the paper's logs 02 and 03
TOTAL = {'61': 55681, 'F4': 268129}


def parse6(name):
    out = {}
    for l in lines('outputs', 'dim6', name):
        parts = [x.strip() for x in l.split('|')]
        i = int(parts[0].split()[0])
        d = {'basis': tuple(int(x, 16) for x in parts[1].split()), 'verdict': parts[-1]}
        for p in parts[2:-1]:
            tag = p[0] if p[:2] in ('P:', 'M:') else ''
            for kv in (p[2:] if tag else p).split():
                a, b = kv.split('=')
                d[tag + a] = b
        out[i] = d
    return out


aM, aP = parse6('all_M.txt'), parse6('all_P.txt')
for nm, dd in (('M', aM), ('P', aP)):
    check(sorted(dd) == list(range(12288)) and all(echelon(dd[i]['basis']) == names[i] for i in dd)
          and all(d['verdict'] == 'none .' and (d['d'], d['forms'], d['vectors'], d['rank'], d['kernel']) == ('6', '63', '63', '30', '6') for d in dd.values())
          and all(d[nm + 'pairs'] == '0' for d in dd.values()),
          f'outputs/dim6/all_{nm}.txt: search {nm} on every one of the 12,288 spaces (index i the list\'s i-th space), '
          f'63 forms, 63 vectors, a pattern space of dimension 30 and 6 dimensions of shears in each; no first side anywhere')
hp = Counter()
hp_ok = True
for i, d in aP.items():
    h = {int(a): int(b) for a, b in (t.split(':') for t in d['Phist'].split(','))}
    k = kind_of[i]
    hp_ok &= int(d['Psingle']) == TOTAL[k] and h == HIST[k] and d['Pempty'] == '0'
    hp[k] += 1
check(hp_ok and dict(hp) == {'61': 12096, 'F4': 192} and all(sum(HIST[k].values()) == TOTAL[k] for k in HIST),
      'search P\'s single-column census on every space: 55,681 columns injective off their zero set with the whole '
      'histogram of the paper\'s log 02 on the 12,096 of the one kind, 268,129 with the histogram of log 03 on the 192 '
      'Alt_3(F_4) ones; no column with an empty zero set')
mleaf = Counter((kind_of[i], d['Mleaves']) for i, d in aM.items())
check(dict(mleaf) == {('61', '0'): 12096, ('F4', '46083'): 192},
      'search M: no injective u survives on the 12,096; 46,083 survive on each of the 192, and no pair of columns among them')

# the paper's small numbers, recomputed here from the forms
cand = [B for B in range(1, 1 << 15) if RK4[B] and RK4[B ^ A0]]
byk = Counter(bin(RAD[A0] & RAD[B]).count('1') for B in cand)
check(len(cand) == 10172 and dict(byk) == {3: 12, 1: 2160, 0: 8000},
      'recomputed here: 10,172 forms B with B and A0 + B of rank four; 12 with the same radical as A0, 2,160 with a radical '
      'meeting it in a line, 8,000 in none (the paper\'s 12 and 2,160, Appendix A.1)')


def cosets(K):
    """the cosets y + K (y not in K) all of whose forms have rank four, as frozensets"""
    Ks = span6(K)
    seen = set()
    for y in range(1, 1 << 15):
        if all(RK4[y ^ k] for k in Ks):
            seen.add(frozenset(y ^ k for k in Ks))
    return seen - {frozenset(Ks)}


c600 = cosets((0x0201, 0x0025))
in_list = set()
for S in spans:
    if 0x0201 in S and 0x0025 in S:
        Ks = span6((0x0201, 0x0025))
        for y in S:
            if y not in Ks:
                in_list.add(frozenset(y ^ k for k in Ks))
w410 = next(c for c in c600 if 0x0410 in c)
w048 = next(c for c in c600 if 0x0048 in c)
check(len(c600) == 600 and len(in_list) == 240 and in_list <= c600 and w410 in in_list and w048 not in in_list,
      'recomputed here: 600 cosets extend <0201, 0025> to a constant-rank three-space (the paper\'s 600); 240 of them '
      'lie in a six-space of the list and 360 in none, the coset of 0410 among the 240 and that of 0048 among the 360 '
      '(the paper: orbits of 360 and 240)')
first = {}
for name, K in (('0048', (0x0201, 0x0025, 0x0048)), ('0410', (0x0201, 0x0025, 0x0410))):
    first[name] = len(cosets(K))
c28 = cosets((0x0201, 0x0028))
norep = [c for c in c28 if len({RAD[f] for f in span6((0x0201, 0x0028, min(c)))[1:]}) == 7]
check(first == {'0048': 56, '0410': 56} and len(c28) == 800 and len(norep) == 788,
      'recomputed here: the first candidates of the three roots, 56 over <0201, 0025, 0048>, 56 over <0201, 0025, 0410>, '
      'and 800 over <0201, 0028>, 788 of them with seven different radicals (the paper\'s 56, 56 and 788)')
B1 = [(0x0818, 0x1100, 0x2180), (0x0819, 0x1101, 0x21c4), (0x081a, 0x1101, 0x2185), (0x081b, 0x1100, 0x21c1),
      (0x081c, 0x1145, 0x21c1), (0x081d, 0x1144, 0x2185), (0x081e, 0x1144, 0x21c4), (0x081f, 0x1145, 0x2180)]   # Table B.1 of [1]
eight = [echelon((0x0201, 0x0025, 0x0410) + t) for t in B1]
through = lambda gens: [i for i, S in enumerate(spans) if all(g in S for g in gens)]
t410, t048, t25, t28 = (through(g) for g in ((0x0201, 0x0025, 0x0410), (0x0201, 0x0025, 0x0048), (0x0201, 0x0025), (0x0201, 0x0028)))
check(len(set(eight)) == 8 and set(eight) <= set(names) and {names[i] for i in t410} == set(eight) and t048 == []
      and len(t25) == 128 and len(t28) == 32 and 128 * 15 == 240 * 8 and [kind_of[names.index(e)] for e in eight] == ['F4', '61', 'F4', '61', '61', '61', '61', '61'],
      'the paper\'s eight spaces (Table B.1): in the list, and exactly its members through <0201, 0025, 0410>; none '
      'through <0201, 0025, 0048>; 128 through <0201, 0025> (128 x 15 = 240 x 8) and 32 through <0201, 0028>; rows 1 and 3 '
      'of the Alt_3(F_4) kind, the other six of the other')
p8 = [l for l in lines('review', 'dim6', 'paper8_P.txt') if ' P | ' in l]
p8ok = []
for l in p8:
    d = {kv.split('=')[0]: kv.split('=')[1] for kv in l.split('P: ')[1].split(' | ')[0].split()}
    h = {int(a): int(b) for a, b in (t.split(':') for t in d['hist'].split(','))}
    p8ok.append(next((k for k in HIST if int(d['single']) == TOTAL[k] and h == HIST[k]), None))
check(p8ok == ['F4', '61', 'F4', '61', '61', '61', '61', '61'],
      'search P on the eight as the paper prints them (the second review, review/dim6/paper8_P.txt): six times 55,681 with the '
      'histogram of log 02, twice 268,129 with that of log 03, line for line')

# the hyperplane control: every witness from the definition
hy = [l for l in lines('outputs', 'dim6', 'hyper.txt') if l.strip()]
wit_ok, nfirst, nnone = True, 0, 0
for l in hy:
    parts = [x.strip() for x in l.split('|')]
    bs = [int(x, 16) for x in parts[1].split()]
    if 'FIRST SIDE' in l:
        nfirst += 1
        m = re.search(r'FIRST SIDE cols ([0-9a-f]+) ([0-9a-f]+) checked', l)
        c1, c2 = int(m.group(1), 16), int(m.group(2), 16)
        used = set()
        for b in range(1, 1 << len(bs)):
            f = 0
            for k in range(len(bs)):
                if b >> k & 1:
                    f ^= bs[k]
            ks = []
            for x in range(1, 64):
                if RAD[f] >> x & 1:
                    mm = sum(x << 6 * k for k in range(len(bs)) if b >> k & 1)
                    if not bin(mm & c1).count('1') & 1 and not bin(mm & c2).count('1') & 1:
                        ks.append(x)
            if len(ks) != 1 or ks[0] in used:
                wit_ok = False
            used.update(ks)
    elif parts[-1] == 'none .':
        nnone += 1
hyo = [l for l in lines('review', 'dim6', 'hyper_out.txt') if ' E | ' in l]
check(len(hy) == 189 and nfirst == 126 and nnone == 63 and wit_ok and len(hyo) == 126 and all('passes the definition' in l for l in hyo),
      'the control (outputs/dim6/hyper.txt): on the 63 hyperplanes of each of the three orbit representatives, a first '
      'side on all 126 of the two of the one kind, each witness checked here from the definition, and none on the '
      'Alt_3(F_4) one; the second review\'s search finds one on the same 126 (review/dim6/hyper_out.txt)')
s61 = [l for l in prog('logs', 'review', 'sample61_out.txt') if ' E | ' in l]
sF4 = [l for l in prog('logs', 'review', 'sampleF4_out.txt') if ' E | ' in l]
samp = [echelon(tuple(int(x, 16) for x in l.split())) for f in ('sample61.txt', 'sampleF4.txt') for l in lines('review', 'dim6', f) if l.strip()]
check(len(s61) == 70 and len(sF4) == 2 and all(l.endswith('| none') for l in s61 + sF4) and len(samp) == 72 and set(samp) <= set(names)
      and len(set(samp)) == 72,
      'the second review\'s own column search (rv_cols.cpp; logs/review/sample*_out.txt) on 72 spaces of the list, the paper\'s '
      'eight among them: no first side')
myc = prog('logs', '20261208-203404-dim6-mycheck.log')
check("verdicts: {'UNSAT': 23}" in myc and sum('UNSAT' in l for l in myc) == 24,
      'Rowen\'s SAT encoding (shittu_dim6_mycheck.py, logs/20261208-203404-dim6-mycheck.log) on 23 spaces, the three orbit '
      'representatives, the paper\'s eight and twelve at random: UNSAT every time')
sp = prog('logs', 'dim6', 'spaces.log')
pd_ = prog('outputs', 'dim6', 'paperdata.log')
d6 = text('logs', 'rerun', 'dim6.log')
check('ALL CHECKS PASSED' in sp and has(sp, r'ok   two orbits, of sizes 240 and 360')
      and has(sp, r'ok   the G0-orbits of 0025 and 0028 have 12 and 2160 forms')
      and 'the tables are the tables of the eight spaces' in pd_ and d6.count('the tables are the tables of the eight spaces') == 1
      and has(prog('logs', 'dim6', 'reps.log'), r'^reps: no first side over any of them, by both searches')
      and 'controls: ALL PASSED' in text('outputs', 'dim6', 'controls.log'),
      'the recomputation\'s own checks, as logged: the list\'s checks and the orbit computations (12, 2,160, 360 and 240 '
      'single orbits; logs/dim6/spaces.log), the release\'s tables checked from the forms (paperdata.log, again in '
      'logs/rerun/dim6.log), the representatives by both searches (reps.log), the controls (controls.log)')
check('SUMMARY: no first side over any space answered: all 12288, by both searches' in d6,
      'shittu_dim6_run.py summary, run again for this folder (logs/rerun/dim6.log): "no first side over any space '
      'answered: all 12288, by both searches", each histogram the paper\'s; outputs/dim6/summary.log is the summary made '
      'before search P had run on every space ("P answered 2005 of 12288")')

# ======================================================================================================================
print('== The profile (4,4,0): the first sides, twice, and their symmetries')
PA4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
PAR4 = [bin(x).count('1') & 1 for x in range(16)]


def alt4(code):
    """a 6-bit alternating form on F_2^4 (bits over the pairs 01 02 03 12 13 23) as four row masks"""
    r = [0] * 4
    for m, (p, q) in enumerate(PA4):
        if code >> m & 1:
            r[p] |= 1 << q; r[q] |= 1 << p
    return r


def span16(vs):
    """the 16 sums of four masks; index b says which are added"""
    out = [0] * 16
    for b in range(1, 16):
        low = b & -b
        out[b] = out[b ^ low] ^ vs[low.bit_length() - 1]
    return out


def rank_rows(rows):
    rows, r = list(rows), 0
    for bit in range(8):
        piv = next((i for i in range(r, len(rows)) if rows[i] >> bit & 1), None)
        if piv is not None:
            rows[r], rows[piv] = rows[piv], rows[r]
            rows = [x ^ rows[r] if i != r and x >> bit & 1 else x for i, x in enumerate(rows)]
            r += 1
    return r


def span16_rows(rows4):
    out = [[0] * 4 for _ in range(16)]
    for b in range(1, 16):
        low = b & -b
        out[b] = [x ^ y for x, y in zip(out[b ^ low], rows4[low.bit_length() - 1])]
    return out


class Side440:
    """a first side (A_1, C): for each basis vector e_j of W_1 the rows of A_1(e_j) on U_1 and of C(e_j) (bit k of row i
    = the entry (x_i, y_k), y in U_2), all as 4-bit masks; worked out here from the definitions"""

    def __init__(self, A, C):
        Ab, Cb = span16_rows(A), span16_rows(C)
        self.Ax = [span16(Ab[b]) for b in range(16)]       # Ax[b][x] = A_1(b)(x, .), Cx[b][x] = C(b)(x, .)
        self.Cx = [span16(Cb[b]) for b in range(16)]
        ker = [[x for x in range(1, 16) if not self.Ax[b][x] and not self.Cx[b][x]] for b in range(16)]
        self.ok = all(len(ker[b]) == 1 for b in range(1, 16)) and len({ker[b][0] for b in range(1, 16)}) == 15
        self.u = [0] + [k[0] if k else 0 for k in ker[1:]]
        self.uinv = [0] * 16
        for b in range(1, 16):
            self.uinv[self.u[b]] = b
        self.zero = not any(any(r) for r in Ab)
        self.ulin = self.ok and all(self.u[a ^ b] == self.u[a] ^ self.u[b] for a in range(1, 16) for b in range(1, 16) if a != b)
        M = [sum(((self.Cx[1 << j][1 << i] >> y) & 1) << (4 * i + j) for i in range(4) for j in range(4)) for y in range(4)]
        self.spanM = set(span16(M))
        self.dim = len(self.spanM).bit_length() - 1      # 4 exactly when no point of U_2 is in every right kernel
        img = {tuple(Ab[b]) for b in range(16)}
        self.adim = len(img).bit_length() - 1
        rad = [x for x in range(1, 16) if all(not self.Ax[b][x] for b in range(16))]
        self.alt3 = self.adim == 3 and len(rad) == 1 and all(not PAR4[r & rad[0]] for rows in img for r in rows)
        self.axis = (len(rad) == 1 and [b for b in range(1, 16) if not any(Ab[b])] == [self.uinv[rad[0]]])
        rk = [()] + [tuple(y for y in range(1, 16) if not any(PAR4[r & y] for r in Cb[b])) for b in range(1, 16)]
        mult = Counter(rk[1:])
        lin = [0] + [sum(self.u[a] ^ self.u[a ^ b] == self.u[b] for a in range(1, 16) if a != b) // 2 for b in range(1, 16)]
        # what (g, h, k) cannot change at b: the ranks of A_1(b) and C(b), how many b share C(b)'s right kernel, and for
        # how many of the seven pairs b = b' + b'' the points add up
        self.inv = [None] + [(rank_rows(Ab[b]), rank_rows(Cb[b]), mult[rk[b]] if rk[b] else 0, lin[b]) for b in range(1, 16)]
        self.sig = (self.zero, self.ulin, self.dim, tuple(sorted(self.inv[1:])))


def equiv440(s, t, first=True):
    """the (g, k) with A_t(kb)(gx, gx') = A_s(b)(x, x') and the column forms C_t(kb)(gx, .) spanning those of s (then
    an h exists): k is searched over images of a basis of W_1 that keep the invariants, g is forced by g u_s = u_t k"""
    if not (s.ok and t.ok) or s.sig != t.sig:
        return []
    cand = [[c for c in range(1, 16) if t.inv[c] == s.inv[1 << j]] for j in range(4)]
    found, k = [], [0] * 16

    def complete():
        g = [0] * 16
        for i in range(4):
            g[1 << i] = t.u[k[s.uinv[1 << i]]]
        for x in range(3, 16):
            if x & (x - 1):
                g[x] = g[x & -x] ^ g[x & (x - 1)]
        if any(g[s.u[b]] != t.u[k[b]] for b in range(1, 16)):
            return False
        for j in range(4):
            for p, q in PA4:
                if PAR4[t.Ax[k[1 << j]][g[1 << p]] & g[1 << q]] != PAR4[s.Ax[1 << j][1 << p] & 1 << q]:
                    return False
        for y in range(4):
            if sum(((t.Cx[k[1 << j]][g[1 << i]] >> y) & 1) << (4 * i + j) for i in range(4) for j in range(4)) not in s.spanM:
                return False
        found.append((tuple(g), tuple(k)))
        return first

    def rec(j):
        if j == 4:
            return complete()
        top = 1 << j
        for c in cand[j]:
            if all(c ^ k[m] and t.inv[c ^ k[m]] == s.inv[top | m] for m in range(top)):
                for m in range(top):
                    k[top | m] = c ^ k[m]
                if rec(j + 1):
                    return True
        return False

    rec(0)
    return found


def side_rowen(t):
    """a line of outputs/p440/sides.txt: kind id stab ulin A_1(e_1..e_4) C(e_1..e_4) (shittu440_sides.py's format)"""
    return Side440([alt4(int(x)) for x in t[4:8]], [[(int(c) >> 4 * i) & 15 for i in range(4)] for c in t[8:12]])


def side_agent(hexrows):
    """the 16 bytes of the second classification's rows field: byte 4j+k = row k of [A_1(e_j) | C(e_j)], A_1 in bits
    0-3 and C in bits 4-7"""
    by = bytes.fromhex(hexrows)
    return Side440([[by[4 * j + k] & 15 for k in range(4)] for j in range(4)], [[by[4 * j + k] >> 4 for k in range(4)] for j in range(4)])


rs = [l.split() for l in lines('outputs', 'p440', 'sides.txt') if l.strip()]
sides440 = [side_rowen(t) for t in rs]
STAB_Z, STAB_A = [360, 24, 24, 6, 6, 6, 4, 2, 4, 1], [24, 8, 8, 24, 24, 8, 8, 24]
check([t[0] for t in rs] == ['zero'] * 10 + ['alt3'] * 8 and [int(t[2]) for t in rs] == STAB_Z + STAB_A
      and all(s.ok and s.dim == 4 for s in sides440) and all(s.zero for s in sides440[:10])
      and all(not s.zero and s.alt3 and s.axis for s in sides440[10:])
      and [int(t[3]) for t in rs] == [int(s.ulin) for s in sides440] == [1] + [0] * 9 + [1] * 4 + [0] * 4,
      'outputs/p440/sides.txt, Rowen\'s first sides, checked here from the definitions: 18 lines, each a first side (for '
      'every b in W_1 \\ 0 one point of U_1 in the left kernel of [A_1(b) | C(b)], a bijection) with no point of U_2 in '
      'every right kernel; ten with A_1 = 0, stabilisers 360, 24, 24, 6, 6, 6, 4, 2, 4, 1; eight of Alt_3 type (A_1(W_1) '
      'the eight forms with one point r_1 in the radical, A_1 zero at one b only, whose point is r_1), stabilisers 24, '
      '8, 8, 24 with u linear and 24, 8, 8, 24 without; u linear also for the first of the ten, as the file says')
sl = prog('logs', '20261211-015042-p440-sides.log')
zl = [re.search(r'size\s+(\d+) stab (\d+)\s+u linear: (\w+)\s+common right kernel: (\w+)', l) for l in sl if re.search(r'^\[[ \d.]+s\]   size', l)]
al = [re.search(r'alt3 size (\d+) stab (\d+)\s+u linear: (\w+)', l) for l in sl if 'alt3 size' in l]
zl, al = [m.groups() for m in zl if m], [m.groups() for m in al if m]
ord37800 = 1
for i in range(3):
    ord37800 *= ((1 << 4) - (1 << i)) ** 2
ord37800 //= ((1 << 3) - 1) * ((1 << 3) - 2) * ((1 << 3) - 4)
stabJ = 20160 ** 2 // ord37800
check(has(sl, r'zero: 430784 distinct 4-spaces through J') and has(sl, r'zero: 17 classes') and len(zl) == 17
      and sum(int(z[0]) for z in zl) == 430784 and all(int(z[0]) * int(z[1]) == 15 * stabJ for z in zl)
      and [int(z[1]) for z in zl if z[3] == 'False'] == STAB_Z and sum(z[3] == 'True' for z in zl) == 7
      and has(sl, r'alt3: 7168 first sides in all') and len(al) == 8 and sum(int(a[0]) for a in al) == 7168
      and all(int(a[0]) * int(a[1]) == 10752 for a in al) and [int(a[1]) for a in al] == STAB_A
      and has(sl, r"\('standard', 6, 448\): 16") and has(sl, r'wrote sides.txt: 18 first sides') and stabJ == 10752,
      'its run (logs/20261211-015042-p440-sides.log): with A_1 = 0, 430,784 four-spaces through J in 17 classes, 7 with a '
      'common right kernel; each class\'s count times its stabiliser is 15 x 10,752 (10,752 = |GL_4(F_2)|^2 / 37,800, the '
      'stabiliser of J: a mass check that no class lost or gained spaces), the ten others the file\'s; of Alt_3 type, 16 of '
      'the 1,920 matchings have 448 spaces each, 7,168 in 8 classes, each count times its stabiliser 10,752')

ag = {}
for l in lines('outputs', 'p440sat', 'sides_m4.txt'):
    m = re.match(r'side (\d+) aut (\d+) nmin \d+ kh \d+ rows ([0-9a-f]{32})$', l)
    if m:
        ag[int(m.group(1))] = (int(m.group(2)), side_agent(m.group(3)))
hd = text('outputs', 'p440sat', 'sides_m4.txt')
z_ag = [c for c in ag if ag[c][1].zero]
need = sorted(c for c in ag if ag[c][1].dim == 4)
check(sorted(ag) == list(range(35)) and all(s.ok for _, s in ag.values()) and len(z_ag) == 17
      and sum(ag[c][1].dim < 4 for c in z_ag) == 7 and all(s.alt3 for _, s in ag.values() if not s.zero)
      and sum(s.dim < 4 for _, s in ag.values() if not s.zero) == 10 and len(need) == 18
      and sorted(ag[c][0] for c in z_ag if ag[c][1].dim < 4) == sorted(int(z[1]) for z in zl if z[3] == 'True')
      and 'classes 35, first-side subspaces 1395233280' in hd and len(re.findall(r'^level \d: .*: agree$', hd, re.M)) == 4
      and 'pairwise inequivalent' in text('outputs', 'p440sat', 'sides_check_m4.txt'),
      'outputs/p440sat/sides_m4.txt, the second classification (orderly generation, another normal form), checked here: '
      '35 classes, each a first side; 17 with A_1 = 0, 7 of them with a common right kernel (with the same stabilisers as '
      'Rowen\'s seven), 18 of Alt_3 type, 10 of them with one; so 18 that matter; its mass checks agree at all four levels, '
      'and its own test finds the 35 pairwise inequivalent (sides_check_m4.txt)')
cmap, cm_ok = {}, True
for i, s in enumerate(sides440):
    hits = [c for c in need if equiv440(s, ag[c][1])]
    cm_ok &= len(hits) == 1 and ag[hits[0]][0] == int(rs[i][2])
    cmap[i] = hits[0] if hits else None
src_runs = open(P('src', 'p440', 'shittu440_cmp_runs.py'), encoding='utf-8').read()
CLS = ast.literal_eval(re.search(r'^CLS = (\{.*?\})', src_runs, re.S | re.M).group(1))
MAPv = ast.literal_eval(re.search(r'^MAP = (\{.*?\})', open(P('src', 'p440b', 'p440b_versus.py'), encoding='utf-8').read(), re.S | re.M).group(1))
check(cm_ok and sorted(cmap.values()) == need and cmap == CLS == MAPv,
      'the two classifications against each other, by an equivalence test written here (k over GL(W_1), g forced by '
      'the points, the column forms up to GL(U_2)): each of Rowen\'s 18 first sides is equivalent to exactly one of the '
      'other\'s 18, one to one, with the same stabiliser order; the map is the one the comparisons below use '
      '(shittu440_cmp_runs.py, p440b_versus.py): ' + ', '.join(f'{i}->{c}' for i, c in cmap.items()))
st = lines('outputs', 'p440', 'stab.txt')
stab, i_ = {}, 0
while i_ < len(st):
    sd, n = map(int, st[i_].split())
    stab[sd] = [tuple(int(x) for x in l.split()) for l in st[i_ + 1:i_ + 1 + n]]
    i_ += 1 + n


def is_sym(s, hk):
    h, kc = hk[:4], hk[4:]
    k = span16(list(kc))
    if len(set(k)) != 16 or len(set(span16(list(h)))) != 16:
        return False
    g = [0] * 16
    for i in range(4):
        g[1 << i] = s.u[k[s.uinv[1 << i]]]
    for x in range(3, 16):
        if x & (x - 1):
            g[x] = g[x & -x] ^ g[x & (x - 1)]
    return (all(g[s.u[b]] == s.u[k[b]] for b in range(1, 16))
            and all(PAR4[s.Ax[k[1 << j]][g[1 << p]] & g[1 << q]] == PAR4[s.Ax[1 << j][1 << p] & 1 << q] for j in range(4) for p, q in PA4)
            and all(PAR4[s.Cx[k[1 << j]][g[1 << i]] & h[y]] == (s.Cx[1 << j][1 << i] >> y) & 1 for j in range(4) for i in range(4) for y in range(4)))


auto = {sd: {k[1:16:1] for g, k in equiv440(sides440[sd], sides440[sd], first=False)} for sd in range(18)}
kset = {sd: {tuple(span16(list(hk[4:]))[1:16]) for hk in stab[sd]} for sd in stab}
sym_ok = sorted(stab) == list(range(18)) and all(auto[sd] == kset[sd] for sd in range(18)) and all(
    len(stab[sd]) == int(rs[sd][2]) == ag[cmap[sd]][0] and len(set(stab[sd])) == len(stab[sd])
    and (1, 2, 4, 8, 1, 2, 4, 8) in stab[sd] and all(is_sym(sides440[sd], hk) for hk in stab[sd]) for sd in range(18))
nsym = sum(len(v) for v in stab.values())
check(sym_ok and nsym == 565 and len(st) == 583,
      f'outputs/p440/stab.txt (shittu440_stab.py, from all of GL(U_1)): for each of the 18 sides as many maps (h, k) as its '
      f'stabiliser order, the identity among them, each checked here to be a symmetry of the first side (g forced by '
      f'the points; A_1(kb)(gx, gx\') = A_1(b)(x, x\') and C(kb)(gx, hy) = C(b)(x, y)), and the whole stabiliser, found '
      f'again here by the equivalence test (every side with itself), is exactly the list; its order is also the one the '
      f'second classification found for the same class: {nsym} symmetries in all (the file has {len(st)} lines, a count '
      f'line before each side\'s)')
pc = {}
for l in lines('outputs', 'p440sat', 'paper_classes.txt'):
    m = re.match(r'([CM]\d): class \[(\d+)\]', l)
    if m:
        pc[m.group(1)] = int(m.group(2))
src_chk = open(P('src', 'p440sat', 'p440sat_sides_check.py'), encoding='utf-8').read()
PAPER_C = ast.literal_eval(re.search(r'^PAPER_C = (\{.*?\})\n', src_chk, re.S | re.M).group(1))
PAPER_M = ast.literal_eval(re.search(r'^PAPER_M = (\{.*?\})\n', src_chk, re.S | re.M).group(1))
tpl_sides = {}
for i, s in PAPER_C.items():           # [1]'s Table "zero": C(b_j) for a basis, rows of U_1 as nibbles from the low end
    tpl_sides[f'C{i}'] = Side440([[0] * 4] * 4, [[(int(h, 16) >> 4 * k) & 15 for k in range(4)] for h in s.split()])
for i, cols in PAPER_M.items():        # its Table "alt3": four columns over (b, x), A_1 the cross-product form
    A = {0: [(1, 2)], 1: [(0, 2)], 2: [(0, 1)], 3: []}
    tpl_sides[f'M{i}'] = Side440([[sum(1 << q for p_, q in A[b] if p_ == x) | sum(1 << p_ for p_, q in A[b] if q == x) for x in range(4)] for b in range(4)],
                                 [[sum(((cols[c] >> 4 * b + x) & 1) << c for c in range(4)) for x in range(4)] for b in range(4)])
tpl_hit = {n: [c for c in need if s.ok and equiv440(s, ag[c][1])] for n, s in tpl_sides.items()}
check(all(len(v) == 1 for v in tpl_hit.values()) and {n: v[0] for n, v in tpl_hit.items()} == pc and len(set(pc.values())) == 14
      and [ag[pc[f'M{i}']][0] for i in range(4)] == [24, 8, 8, 24] and ag[pc['C9']][1].ulin
      and sorted(cmap[sd] for sd in range(10)) == sorted(pc[f'C{i}'] for i in range(10)) and [cmap[sd] for sd in range(14, 18)] == [pc[f'M{i}'] for i in (0, 2, 1, 3)],
      'the paper\'s templates (its Tables "zero" and "alt3", as p440sat_sides_check.py transcribes them), matched here by '
      'the same test: its ten with A_1 = 0 are the ten classes with A_1 = 0, C^(9) the one with u linear, and its four of '
      'Alt_3 type four distinct classes with stabilisers 24, 8, 8, 24, Rowen\'s sides 14 to 17, the ones the paper searches '
      '(as outputs/p440sat/paper_classes.txt says)')


def form8(Q, D, A):
    """an 8x8 form in blocks over U_1 + U_2: Q and A 6-bit alternating, D 16 bits (bit 4i+k = the entry (x_i, y_k)),
    as eight 8-bit rows"""
    q, a, d = alt4(Q), alt4(A), [(D >> 4 * i) & 15 for i in range(4)]
    return [q[i] | d[i] << 4 for i in range(4)] + [sum(((d[i] >> k) & 1) << i for i in range(4)) | a[k] << 4 for k in range(4)]


def known_line(t):
    """a line of outputs/p440/real.txt (shittu440_real.py): name, A_1, C, P on e_1..e_4 of W_1, four forms of Alt(U_2),
    then the 15 real second-side forms (A, D, Q) modulo W_1, then the pool's conditions"""
    n = int(t[17])
    return (t[0], [int(x) for x in t[1:5]], [int(x) for x in t[5:9]], [int(x) for x in t[9:13]],
            [tuple(int(x) for x in t[18 + 3 * i:21 + 3 * i]) for i in range(n)])


print('== The profile (4,4,0): the twelve known functions with a 4-dimensional pair')
kn = [known_line(l.split()) for l in lines('outputs', 'p440', 'real.txt') if l.strip()]
kfs = {l.split()[0]: side_agent(''.join(l.split()[1:17])) for l in lines('outputs', 'p440sat', 'known_fs.txt') if l.strip()}
kcls = {re.match(r'(\S+ \S+): class', l).group(1).replace(' ', '_'): ast.literal_eval(re.search(r'class (\[[\d, ]*\])', l).group(1))
        for l in lines('outputs', 'p440sat', 'known_classes.txt') if l.strip()}
hit_r, hit_a = {}, {}
for name, a1k, ck, Pb, tri in kn:
    s = Side440([alt4(a) for a in a1k], [[(c >> 4 * i) & 15 for i in range(4)] for c in ck])
    hit_r[name] = [i for i, t in enumerate(sides440) if s.ok and s.dim == 4 and equiv440(s, t)]
for name, s in kfs.items():
    hit_a[name] = [c for c in need if s.ok and s.dim == 4 and equiv440(s, ag[c][1])]
both = [n for n in hit_r if len(hit_r[n]) == 1 and len(hit_a.get(n, [])) == 1 and cmap[hit_r[n][0]] == hit_a[n][0]]
check(len(kn) == 12 and sorted(hit_r) == sorted(hit_a) == sorted(kcls) and all(len(v) == 1 for v in hit_r.values())
      and all(len(v) == 1 for v in hit_a.values()) and all(hit_a[n] == kcls[n] for n in hit_a)
      and len({v[0] for v in hit_r.values()}) == 5 and len({v[0] for v in hit_a.values()}) == 5,
      'their first sides (BGP_*: records of [3]; Bellini_*: keys of [2]), checked here by the same equivalence test: in '
      'outputs/p440/real.txt (Rowen\'s control) each is in exactly one class of his list, five classes in all ('
      + ', '.join(f'side {c}: {n}' for c, n in sorted(Counter(v[0] for v in hit_r.values()).items())) + '); in '
      'outputs/p440sat/known_fs.txt (the second classification\'s control) each is in exactly one of its 18 classes, '
      'five again, as its known_classes.txt says')
alt_k = sorted(n for n in hit_r if n not in both)
info(f'the ten with A_1 = 0 land in the same class in both ({len(both)} agree through the map above); the two of Alt_3 type, '
     + ', '.join(f'{n} (side {hit_r[n][0]}; class {hit_a[n][0]}, which is side {next(i for i, c in cmap.items() if c == hit_a[n][0])})' for n in alt_k)
     + ', do not: with A_1 != 0 a change of the complement of U moves C, and both controls took a random complement (these '
       'functions have no second pair to fix it), so each control has its own first side for them, each in one class')
wt, wt_ok = {}, True
for name, a1k, ck, Pb, tri in kn:
    W1 = [form8(a1k[j], ck[j], Pb[j]) for j in range(4)]
    Wb = [[0] * 8]
    for b in range(1, 16):
        low = b & -b
        Wb.append([x ^ y for x, y in zip(Wb[b ^ low], W1[low.bit_length() - 1])])
    k1 = sum(rank_rows(Wb[b]) == 4 for b in range(1, 16))
    sv = []
    for A, D, Q in tri:
        F = form8(Q, D, A)
        rk = [rank_rows([x ^ y for x, y in zip(F, Wb[b])]) for b in range(16)]
        sv.append(rk.count(8) - 4 * rk.count(4))
    wt[name] = sv
    wt_ok &= len(sv) == 15 and all(x % 2 == 0 and 0 <= x <= 16 for x in sv) and sum(sv) == 170 + 4 * k1 and k1 == 0
no14 = sorted(n for n, sv in wt.items() if 14 not in sv)
w16 = sorted(n for n, sv in wt.items() if 16 in sv)
check(wt_ok and no14 == ['BGP_13607', 'BGP_13609'],
      'their second sides (real.txt: the fifteen cosets of W_1 in W_1 + W_2), recomputed here from 8x8 ranks: in every coset '
      's(f) = #rank 8 - 4 #rank 4 is even, and the fifteen sum to 170 for each of the twelve (no form of rank 4 in W_1, '
      'so 170 + 4k with k = 0); two of them, BGP_13607 and BGP_13609, have no coset with s(f) = 14, so the second kind of '
      f'plane is what finds their second side. ({len(w16)} of them have a coset of bent forms, s(f) = 16, which a second '
      'side in the theorem\'s sense cannot have, f itself being singular there; these are the functions\' own second '
      'sides, not complementary in that sense, which is why the conditions on U_2 are off in this control)')

print('== The profile (4,4,0): the search, Rowen\'s run')
KINDS = ('b0', 'b1', 'b2')
NUMS = ('S4', 'runs', 'pool', 'heavy', 'h14', 'linesA', 'linesB', 'planes', 'spaces')
orb, orb_whole = {}, True
for l in lines('outputs', 'p440', 'orbits.txt'):
    parts = [x.strip() for x in l.split('|')]
    t = parts[0].split()
    orb_whole &= l.endswith(' .') and len(parts) == 5 and t[3] == 'valid'
    d = {'valid': int(t[4]), 's': float(parts[4].split()[0])}
    for x in parts[1:4]:
        w = x.split()
        d[w[0]] = {w[i]: int(w[i + 1]) for i in range(1, len(w), 2)}
    orb[(int(t[0]), int(t[1]), int(t[2]))] = d
nlines_orb = len(lines('outputs', 'p440', 'orbits.txt'))
by = {sd: {'pieces': 0, 'valid': 0, 's': 0.0, **{k: dict.fromkeys(NUMS, 0) for k in KINDS}} for sd in range(18)}
for (sd, _, _), d in orb.items():
    b = by[sd]
    b['pieces'] += 1; b['valid'] += d['valid']; b['s'] += d['s']
    for k in KINDS:
        for n in NUMS:
            b[k][n] += d[k][n]


def summary_blocks(ls):
    """'side N: P pieces, valid P V, H core-hours' and its '   kind: S4 .., runs .., ...' lines, as printed by
    shittu440_run.py summary"""
    out, cur = {}, None
    for l in ls:
        m = re.match(r'side (\d+): (\d+) pieces, valid P (\d+), ([\d.]+) core-hours', l)
        if m:
            cur = out[int(m.group(1))] = {'pieces': int(m.group(2)), 'valid': int(m.group(3))}
            continue
        m = re.match(r'\s+(zero/zero|alt3/zero|alt3/alt3): (.*)', l)
        if m and cur is not None:
            cur[{'zero/zero': 'b0', 'alt3/zero': 'b1', 'alt3/alt3': 'b2'}[m.group(1)]] = {a: int(v) for a, v in re.findall(r'(\w+) (\d+)', m.group(2))}
    return out


def mine_block(sd):
    b = by[sd]
    out = {'pieces': b['pieces'], 'valid': b['valid']}
    for k in KINDS:
        if b[k]['runs']:
            out[k] = dict(b[k])
    return out


lg = prog('logs', '20261211-022025-p440-orbits.log')
rsum = lines('outputs', 'p440b', 'rowen_summary.txt')
check(orb_whole and len(orb) == nlines_orb == 14724 and summary_blocks(lg) == summary_blocks(rsum) == {sd: mine_block(sd) for sd in range(18)}
      and 'second sides found in all: 0' in lg and 'complete: every piece of every side, each with its count of P' in rsum
      and all(not any(by[sd]['b1'].values()) and not any(by[sd]['b2'].values()) for sd in range(10))
      and all(not any(by[sd]['b0'].values()) for sd in range(10, 18)),
      'outputs/p440/orbits.txt (job p440-orbits, one P of each orbit): 14,724 whole lines, one per (side, P(b_1), P(b_2)), '
      'none twice; per side and kind of A_2 its sums are the job\'s summary (logs/20261211-022025-p440-orbits.log) and '
      'that of outputs/p440b/rowen_summary.txt, shittu440_run.py summary run again after the review with the binary, '
      'which also lists each side\'s pieces from the program and finds "every piece of every side, each with its count of P"')
tot = lambda k, n, sides: sum(by[sd][k][n] for sd in sides)
hours = sum(b['s'] for b in by.values()) / 3600
spaces_r = sum(by[sd][k]['spaces'] for sd in by for k in KINDS)
check(tot('b0', 'S4', range(10)) == 428424 and tot('b1', 'S4', range(10, 18)) == 29251 and tot('b2', 'S4', range(10, 18)) == 148522
      and tot('b1', 'S4', range(14, 18)) == 14599 and tot('b2', 'S4', range(14, 18)) == 74190 and tot('b2', 'runs', range(10, 18)) == 1685629
      and round(hours, 1) == 13.6 and spaces_r == 0,
      f'its totals: orbits of P with A_2 = 0 over the ten sides with A_1 = 0: 428,424; over the eight of Alt_3 type 29,251 with '
      f'A_2 = 0 and 148,522 with A_2 of Alt_3 type (1,685,629 branches, one per orbit and r), of which 14,599 and 74,190 over '
      f'sides 14 to 17, the paper\'s four; 14,724 pieces in {hours:.1f} core-hours; second sides: {spaces_r}')

print('== The profile (4,4,0): the second search, run on the second classification\'s first sides')
B_NAMES = ('P', 'branches', 'pool', 'heavy', 'h14', 'linesA', 'linesB', 'planesA', 'planesB', 'spaces')
rb, rb_ok = {}, True
for l in lines('outputs', 'p440b', 'results.txt'):
    w = l.split()
    rb_ok &= w[0] == 'piece' and w[-1] == 'end' and w[4:12:2] == ['valid', 'any', 'gold', 'reps'] and w[12] == 'Z' and w[23] == 'R'
    key = (int(w[1]), int(w[2]), int(w[3]))
    rb_ok &= key not in rb
    rb[key] = (int(w[5]), int(w[9]), int(w[11]), [int(x) for x in w[13:23]], [int(x) for x in w[24:34]], int(w[w.index('anom') + 1]), float(w[w.index('ms') + 1]))
cls_b = sorted({c for c, _, _ in rb})
fb = {c: {'pieces': 0, 'valid': 0, 'gold': 0, 'orbits': 0, 'Z': [0] * 10, 'R': [0] * 10} for c in cls_b}
anom = ms = 0
for (c, _, _), (va, go, re_, z, r_, an, t_) in rb.items():
    f = fb[c]
    f['pieces'] += 1; f['valid'] += va; f['gold'] += go; f['orbits'] += re_
    f['Z'] = [x + y for x, y in zip(f['Z'], z)]; f['R'] = [x + y for x, y in zip(f['R'], r_)]
    anom += an; ms += t_
js = json.loads(text('outputs', 'p440b', 'results.txt.summary.json'))
js_ok = sorted(int(c) for c in js) == cls_b and all(
    js[str(c)]['pieces'] == fb[c]['pieces'] and js[str(c)]['valid'] == fb[c]['valid'] and js[str(c)]['gold'] == fb[c]['gold']
    and js[str(c)]['orbits'] == fb[c]['orbits'] and [js[str(c)][k][n] for n in B_NAMES] == fb[c][k] for c in cls_b for k in 'ZR')
zb, rbr = sum(f['Z'][1] for f in fb.values()), sum(f['R'][1] for f in fb.values())
sp_b = sum(f['Z'][9] + f['R'][9] for f in fb.values())
pieces_b = {}
for c, p0, p1 in rb:
    pieces_b.setdefault(c, set()).add((p0, p1))
check(rb_ok and len(rb) == 73728 and cls_b == need and all(f['pieces'] == 4096 for f in fb.values())
      and all(v == {(a, b) for a in range(64) for b in range(64)} for v in pieces_b.values()) and js_ok
      and anom == 0 and sp_b == 0 and zb == 457675 and rbr == 1685629,
      f'outputs/p440b/results.txt (job p440b-run): 73,728 whole lines, all 4,096 pieces (P(b_1), P(b_2)) of each of the 18 '
      f'classes once; its sums per class are results.txt.summary.json; {zb:,} branches with A_2 = 0 (428,424 + 29,251) and '
      f'{rbr:,} of Alt_3 type, no heavy form of odd weight, second sides: {sp_b}')
info(f'the second search\'s run: {ms / 3.6e6:.1f} thread-hours of piece time')
src_a = raw('src', 'p440b', 'p440b_search.cpp').replace(b'\r\n', b'\n')
src_b = raw('outputs', 'p440b', 'p440b_search_run_source.cpp').replace(b'\r\n', b'\n')
check(src_a == src_b, 'outputs/p440b/p440b_search_run_source.cpp, the copy of the source kept beside the results when the run '
      'was built, and src/p440b/p440b_search.cpp: the same, line ends aside')
pv = {}
for l in lines('outputs', 'p440sat', 'pscan_classes.txt'):
    m = re.match(r'class (\d+): valid P: (\d+) of 16777216', l)
    if m:
        pv[int(m.group(1))] = int(m.group(2))
gold0 = sum(fb[cmap[sd]]['gold'] for sd in range(10))
check(sorted(pv) == need and all(pv[c] == fb[c]['valid'] for c in need) and sum(pv.values()) == 9317631 and gold0 == 1259423,
      f'the valid P of each first side (by the radical conditions alone: the fifteen radicals of W_1 disjoint and off U_2), '
      f'counted by two programs written apart (the second classification\'s p440sat_pscan.cpp, '
      f'outputs/p440sat/pscan_classes.txt; and the second search\'s own P stage, results.txt): equal on all 18 classes, '
      f'9,317,631 in all; over the ten with A_1 = 0, {gold0:,} of them cover every two-space of U_2 (the blocks the case '
      f'A_2 = 0 needs)')

print('== The profile (4,4,0): the two searches side by side')
nn = dd = 0
diffs, zz = [], 0
for sd in range(18):
    c = cmap[sd]
    z = {n: by[sd]['b0'][n] + by[sd]['b1'][n] for n in NUMS}
    a = by[sd]['b2']
    pairs = [('orbits', by[sd]['valid'], fb[c]['orbits'])]
    for kind, mineK, th in (('Z', z, fb[c]['Z']), ('R', a, fb[c]['R'])):
        for mn, tn in (('S4', 'P'), ('runs', 'branches'), ('pool', 'pool'), ('heavy', 'heavy'), ('h14', 'h14'), ('linesA', 'linesA'),
                       ('linesB', 'linesB'), ('spaces', 'spaces')):
            pairs.append((kind + ' ' + mn, mineK[mn], th[B_NAMES.index(tn)]))
        pairs.append((kind + ' planes', mineK['planes'], th[B_NAMES.index('planesA')] + th[B_NAMES.index('planesB')]))
    nn += len(pairs)
    zz += sum(p[0].startswith('R ') and p[1] == p[2] == 0 for p in pairs) if sd < 10 else 0
    for p in pairs:
        if p[1] != p[2]:
            diffs.append((sd,) + p)
vt = lines('outputs', 'p440b', 'versus.txt')
check(nn == 342 and zz == 90 and not diffs and vt[-1] == '252 numbers compared, 0 different' and spaces_r == sp_b == 0,
      f'Rowen\'s orbits.txt against the second search\'s results.txt, first side by first side through the map above: '
      f'the orbits of valid P, and for A_2 = 0 and for A_2 of Alt_3 type the orbits run, branches, candidate forms (pool), '
      f'heavy ones, those of weight 14, lines A, lines B, planes (A + B) and second sides: {nn} numbers, {len(diffs)} '
      f'different, as shittu440_cmp_runs.py compares them; {zz} of them are 0 against 0 by construction (the case A_2 of '
      f'Alt_3 type on the ten sides with A_1 = 0, where neither program runs anything), and the other {nn - zz} are what '
      f'the second search\'s own comparison, outputs/p440b/versus.txt, compares: "{vt[-1]}". No second side in either')

print('== The profile (4,4,0): the controls')
km = [l for f in ('known_m16.out', 'known_m19.out') for l in lines('outputs', 'p440b', f) if l.strip()]
real_ = [l for l in km if '-broken:' not in l]
broken = [l for l in km if '-broken:' in l]
caseB = {l.split('/')[0] for l in real_ if int(re.search(r'\((\d+) from planes of case B\)', l).group(1)) > 0}
check(len(km) == 96 and len(real_) == len(broken) == 48
      and all('distinct 1, the real second side FOUND, odd weights 0' in l for l in real_)
      and all(re.search(r'spaces 0 \(0 from planes of case B\), distinct 0, the real second side MISSED, odd weights 0$', l) for l in broken)
      and len({l.split('/')[0] for l in real_}) == 12 and len(caseB) == 7 and {'BGP_13607', 'BGP_13609'} <= caseB,
      f'the second search on the twelve known functions (outputs/p440b/known_m16.out, known_m19.out; the conditions on U_2 '
      f'off, the pool cut to the span of the real second side and some random forms): the real second side found, and '
      f'only it, in all 48 runs; with one bit of one real form flipped, missed and nothing found, all 48; for '
      f'{len(caseB)} of the twelve some of the findings come through planes of the second kind, BGP_13607 and 13609 among them')
cmpf = {}
for f in sorted(os.listdir(P('outputs', 'p440b'))):
    if f.startswith('compare_k') and f.endswith('.txt'):
        ls = [l for l in lines('outputs', 'p440b', f) if l.strip()]
        last = re.match(r'(\d+) P, (\d+) branches; differences: (\d+)$', ls[-1]) if ls else None
        rows = [l.split() for l in ls if re.match(r'\d+ \d+ \d+ \d+ (True|False) (True|False) \d+$', l)]
        cmpf[f] = (last.groups() if last else None, rows, ls)
done_c = {f: v for f, v in cmpf.items() if v[0]}
c_ok = all(int(v[0][2]) == 0 and int(v[0][0]) == len(v[1]) and int(v[0][1]) == sum(int(r[3]) for r in v[1])
           and all(r[4] == r[5] == 'True' for r in v[1]) for v in done_c.values())
nP = sum(int(v[0][0]) for v in done_c.values())
nB = sum(int(v[0][1]) for v in done_c.values())
k0 = done_c.get('compare_k0.txt', (None, [], []))[1]
check(c_ok and 'compare_k0.txt' in done_c and 'compare_k1_202.txt' in done_c and len(k0) == 108
      and Counter(int(r[0]) for r in k0) == Counter({c: 6 for c in need}) and sum(r[2] == '1' for r in k0) == 16
      and done_c['compare_k1_202.txt'][0][:2] == ('24', '305'),
      f'the second search against its slow version from the definitions (p440b_ref.cpp: every candidate tried, weights from '
      f'ranks; outputs/p440b/compare_k*.txt): every number of every branch equal, and equal again on another point of '
      f'the same orbit, in {nP} sampled P with {nB} branches over all 18 classes ({", ".join(f"{f}: {v[0][0]} P, {v[0][1]} branches" for f, v in done_c.items())})')
b926 = sum(int(done_c[f][0][1]) for f in ('compare_k0.txt', 'compare_k1_202.txt') if f in done_c)
info(f'the second search\'s write-up counts 1,110 branches compared with the slow version: those of compare_k0.txt and '
     f'compare_k1_202.txt ({b926}, the page\'s number) and 184 more (36 P) compared inline, whose output went to a terminal '
     'and is not here (shittu440-third.md, control 2)')
for f, v in cmpf.items():
    if not v[0]:
        pending(f'outputs/p440b/{f}: the comparison job p440b-compare2 had not finished when it was copied '
                f'({len(v[1])} P so far); copy it again when the job has ended (five_pair_bundle.py --all)')
rep = [l for f in ('replicate_out.txt', 'replicate_out2.txt') for l in lines('review', '440', f) if l.strip()]
eqb = [l for l in rep if l.strip().startswith('side ') and l.rstrip().endswith(']') and 'all equal to the program' in l]
symr = [re.match(r'side (\d+) \(\w+\): (\d+) symmetries are congruences', l) for l in rep]
symr = [(int(m.group(1)), int(m.group(2))) for m in symr if m]
check(len(eqb) == 23 and all('spaces 0' in l for l in eqb) and not has(rep, r'DIFFER|differ|not equal')
      and all(n == len(stab[sd]) for sd, n in symr) and len({sd for sd, _ in symr}) == 10,
      'the review\'s own search from the definitions (review/440/replicate.py; replicate_out.txt and replicate_out2.txt): '
      '23 branches with pool, heavy forms, weight 14, lines A and B, planes and second sides all equal to the program '
      '(the 24th of the review\'s went to a terminal); on the ten sides of these files, all of each side\'s symmetries in '
      'stab.txt congruences of the whole first side with the block P')
m3s = [[json.loads(l) for l in lines('outputs', 'p440sat', f) if l.strip()] for f in ('run_m3_test.jsonl', 'run_m3_test1.jsonl')]
kim = json.loads(text('outputs', 'p440sat', 'kim6.json'))
cert = [json.loads(l) for l in lines('outputs', 'p440sat', 'cert', 'results.jsonl') if l.strip()]
k8 = json.loads(text('outputs', 'p440sat', 'known8_pinned.json'))
check(all({d['cls']: d['result'] for d in m3} == {0: 'UNSAT', 1: 'UNSAT', 2: 'SAT', 3: 'UNSAT', 4: 'UNSAT', 5: 'UNSAT', 6: 'SAT'}
          and all(d.get('check') == 'ok' for d in m3 if d['result'] == 'SAT') for m3 in m3s)
      and sorted({d['siderad'] for m3 in m3s for d in m3}) == [1, 2] and len(kim) == 54
      and all(d['sat_free'] and d['found_checks'] and d['sat_with_true_second_side'] for d in kim)
      and [(d['cls'], d['drat_trim']) for d in cert if d['result'] == 'UNSAT'][-2:] == [(1, 's VERIFIED'), (0, 's VERIFIED')]
      and len(k8) == 12 and all(d['sat_true'] for d in k8),
      'the SAT pilot\'s controls (outputs/p440sat/): in dimension 6 its whole pipeline, run on its own classes with the '
      'options of dimension 8, finds classes 2 and 6 satisfiable with completions that pass a check from the definitions '
      'and the other five unsatisfiable, with either level of its redundant clauses (run_m3_test.jsonl, run_m3_test1.jsonl); Kim\'s function: all 54 ordered complementary pairs '
      'satisfiable, the completion found checked, the true second side accepted (kim6.json); DRAT proofs of classes 0 and '
      '1 verified by drat-trim (cert/results.jsonl; its first two lines are from before the build\'s two Windows fixes); '
      'the twelve known functions\' true entries accepted by the clauses (known8_pinned.json)')
cub = [json.loads(l) for f in ('cubes_pilot_c2.jsonl', 'cubes_pilot_c25.jsonl', 'pilot_m4.jsonl', 'pilot_m4b.jsonl') for l in lines('outputs', 'p440sat', f) if l.strip()]
info('the SAT pilot in dimension 8: ' + '; '.join(f'class {d["cls"]}{" cube of 2^" + str(d["k"]) if "k" in d else ""}: {d["result"]} after {d["seconds"]:.0f} s' for d in cub)
     + ' (no answer, which is why it stopped at a pilot; shittu440-second.md, Pilot timings)')

pr = text('logs', 'rerun', 'p440.log')
blt = re.findall(r'^# result: (\S+) that ran \(sha256 [0-9a-f]{64}, written [^)]*\) against this folder\'s build: disassembly (\d+) and (\d+) lines, (.*)$', pr, re.M)
atr = re.findall(r'^# result: (\S+) that ran against that build: (.*)$', pr, re.M)
srcs = re.findall(r'^# result: ROOT\\apn\\(\S+) and this folder\'s copy: (.*)$', pr, re.M)
rel_found = re.findall(r'^  found the real second side (\d+) times, others (\d+) times', pr, re.M)
rel_w = re.findall(r'^  the 15 real cosets: 15 in the pool, \d+ heavy, weights [\d ]+ \(sum 170, 170 \+ 4k = 170\)$', pr, re.M)
rs_m = re.findall(r'^(\S+) (?:zero|A1 image of 8 forms) equivalent to: \[\'(\w+ \d)\'\]$', pr, re.M)
check(len(blt) == 5 and all(a == b and v in ('IDENTICAL', 'THE SAME FUNCTIONS IN ANOTHER ORDER') for _, a, b, v in blt)
      and [v for _, v in atr] == ['IDENTICAL'] * 5 and [v for _, v in srcs] == ['the same bytes'] * 5,
      'logs/rerun/p440.log: each binary of the profile (4,4,0) that ran (' + ', '.join(os.path.basename(b) for b, *_ in blt) + ') '
      'against a build of this folder\'s source: built in the folder unpack.py writes, the same disassembly or the same '
      'functions in another order (MSVC orders them by the source\'s folder), and built from the repository\'s folder, '
      'where it ran, identical; the sources there and here the same bytes')
check('selftest: 46080 cosets: the >= 12 words and the evenness agree with ranks' in pr and 'kim: found in 6 of 6' in pr
      and 'kim: 9 three-dimensional U with pi(U) a subspace, 27 complementary pairs' in pr
      and len(rel_found) == 12 and all(int(a) > 0 and b == '0' for a, b in rel_found) and len(rel_w) == 12
      and dict(rs_m) == {n: ('zero ' if hit_r[n][0] < 10 else 'alt3 ') + str(hit_r[n][0] % 10 if hit_r[n][0] < 10 else hit_r[n][0] - 10) for n in hit_r},
      'logs/rerun/p440.log, the first program\'s controls run again for this folder (they had gone to a terminal): its '
      'selftest (the bit-sliced "at least 12" words and the evenness against ranks, 46,080 cosets); Kim\'s function in '
      'dimension 6 (27 complementary pairs, the conditions hold, the plain search finds the real second side, 6 of 6); '
      'the twelve known functions with the conditions on U_2 off and the pool cut by random linear conditions that the '
      'real forms satisfy (shittu440g relaxed): the real second side found every time and nothing else, the fifteen '
      'weights summing to 170; and the review\'s realsides.py, the same classes as the test here')
pool_l = re.findall(r'^side (\d+) P \[[\d, ]+\] branch (?:A2 = 0|r0 = \d+): pool \d+, heavy \d+, 120000 random forms, \d+ of '
                    r'them in it: all as defined$', pr, re.M)
pool_n = re.search(r'^(\d+) pools checked$', pr, re.M)
inv_l = re.findall(r'^side (\d+) P \[[\d, ]+\]: (\d+) images of (\d+) symmetries, (\d+) distinct sets of numbers', pr, re.M)
check(pool_n is not None and int(pool_n.group(1)) == len(pool_l) >= 9 and sorted({int(s) for s in pool_l}) == [0, 1, 5, 9, 11, 14, 15, 17]
      and len(inv_l) == 11 and sorted({int(s) for s, *_ in inv_l}) == [0, 1, 3, 14, 15, 17]
      and all(d == '1' and int(n) == len(stab[int(s)]) and int(i) <= int(n) for s, i, n, d in inv_l),
      f'logs/rerun/p440.log, two more of the first program\'s controls run again for this folder: shittu440_check.py pool '
      f'(the candidate forms against their definition, with 8x8 matrices and radicals): {len(pool_l)} pools on eight sides, '
      f'every member meeting the conditions, of 120,000 random forms each exactly those meeting them in the pool, the heavy '
      f'ones and their weights right; shittu440_invariance.py: {len(inv_l)} sampled P on six sides, the search run on every '
      f'image of each under the side\'s symmetries, one set of numbers for all of them (lines B, not canonical, left out)')
check('valid P equal on 18 of 18 sides; totals 9317631 (agent)' in pr and 'each of mine in exactly one class: True' in pr
      and 'stabiliser orders agree: True' in pr and 'complete: every piece of every side, each with its count of P' in pr
      and '342 numbers compared, 0 different; second sides: Rowen 0, Fable 0' in pr
      and "the summary written again and this folder's outputs/p440b/results.txt.summary.json: the same" in pr
      and "its output and this folder's outputs/p440b/versus.txt, line ends aside: the same" in pr
      and all(int(a) == pv[cmap[int(s)]] for s, a in re.findall(r'^side (\d+) \(\w+ \d\): mine (\d+) valid P', pr, re.M)),
      'logs/rerun/p440.log: shittu440_cmp_sides.py, so the first program\'s own count of valid P per first side: equal to '
      'the second classification\'s on all 18 (9,317,631), its first sides matched one to one by that classification\'s '
      'own test; shittu440_run.py summary with the binary: the run complete, every piece with its count of P; '
      'shittu440_cmp_runs.py: 342 numbers, 0 different; the second search\'s summary and comparison made again, the same')

# ======================================================================================================================
print('== This folder\'s builds and reruns (logs/rerun)')
bl_ = re.findall(r'^# result: (\S+) that ran \(sha256 [0-9a-f]{64}, written [^)]*\) against this folder\'s build: disassembly (\d+) and (\d+) lines, (\w+)$',
                 text('logs', 'rerun', 'builds.log'), re.M)
check(len(bl_) == 8 and all(x[3] == 'IDENTICAL' and x[1] == x[2] for x in bl_),
      'logs/rerun/builds.log: each binary that ran, against this folder\'s build of its source (build.cmd): identical in '
      'disassembly (' + ', '.join(os.path.basename(x[0]) for x in bl_) + ')')
RR = ('gap', 'patched05a', 'repair', 'census', 'dim6', 'builds', 'p440')
rr = {g: text('logs', 'rerun', g + '.log') for g in RR}
exits = Counter(e for t in rr.values() for e in re.findall(r'^# exit (\S+) \(', t, re.M))
nres = sum(len(re.findall(r'^# result: ', t, re.M)) for t in rr.values())
bad = [l for t in rr.values() for l in re.findall(r'^# result: .*$', t, re.M) if 'DIFFERENT' in l or 'no hit' in l]
check(set(exits) == {'0'} and not bad and all(rr[g].rstrip().endswith(f'# {g} done') for g in RR),
      f'logs/rerun/*.log (written by logs/rerun/rerun.py, which makes each comparison and writes its "# result" line): '
      f'{sum(exits.values())} commands from this folder\'s builds and scripts, all ending with exit code 0; {nres} '
      f'comparisons, none different')

# ======================================================================================================================
if '--release' in sys.argv:
    REL = sys.argv[sys.argv.index('--release') + 1]
    print('== With the release: ' + REL)
    R_ = lambda *a: os.path.join(REL, *a)
    sums = {}
    for l in open(R_('SHA256SUMS.txt'), encoding='utf-8'):
        t = l.split()
        if len(t) == 2:
            sums[t[1].lstrip('*')] = t[0]
    used = ['verify_c/case_b_830.h', 'verify_c/05a_profile_530_altQ_5orbits.c', 'logs/02_dim6_exhaust_non_alt3.log',
            'logs/03_dim6_exhaust_alt3.log', 'logs/05b_profile_530_altQ_5reps.log', 'paper/appendices.tex']
    check(all(sums.get(u) == hexsha(open(R_(*u.split('/')), 'rb').read()) for u in used) and sums.get(used[4]) == SUMS_05B,
          'the release\'s files read here have the sha256 its SHA256SUMS.txt gives (' + ', '.join(used) + ')')
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(R_('verify_c', '05a_profile_530_altQ_5orbits.c'), os.path.join(tmp, '05a_original.c'))
        for f in ('make_lift.py', 'make_fixed.py'):
            shutil.copy(P('src', 'patched05a', f), tmp)
            subprocess.run([sys.executable, '-I', os.path.join(tmp, f)], capture_output=True)
        same = [open(os.path.join(tmp, f), 'rb').read().replace(b'\r\n', b'\n') == raw('src', 'patched05a', f).replace(b'\r\n', b'\n')
                for f in ('05a_lift.c', '05a_fixed.c', 'patch_for_mail.txt')]
    check(all(same), 'make_lift.py and make_fixed.py, run here on the release\'s 05a: src/patched05a/05a_lift.c, 05a_fixed.c '
          'and patch_for_mail.txt, character for character (line ends aside)')
    hdr = open(R_('verify_c', 'case_b_830.h'), encoding='utf-8').read()
    a1 = [[int(x) for x in re.findall(r'\d+', g)] for g in re.findall(r'\{([^{}]*)\}', re.search(r'A1_ROWS\[32\]\[5\]\s*=\s*\{(.*?)\};', hdr, re.S).group(1))]
    cm = [[int(x) for x in re.findall(r'(\d+)u', g)] for g in re.findall(r'\{([^{}]*)\}', re.search(r'C_MATS\[830\]\[3\]\s*=\s*\{(.*?)\};', hdr, re.S).group(1))]
    colok = all(mixed[s][k] == sum(((apply_L(cm[s][j], 1 << k) >> i) & 1) << (8 * i + 5 + j) | ((apply_L(cm[s][j], 1 << k) >> i) & 1) << (8 * (5 + j) + i)
                                    for j in range(3) for i in range(5)) for s in mixed for k in range(5))
    check(a1 == A1 and len(cm) == 830 and colok and all(tuple(cm[s]) == reps[s] for s in reps) and all(list(r[1:4]) == cm[r[0]] for r in dist),
          'the release\'s header: A1_ROWS is V_B as built here; its 830 column triples are the columns of s5_all.txt\'s '
          'lines (740 spaces), of helper/reps.txt and of the 36 configurations')
    hl = {}
    for name, k in (('02_dim6_exhaust_non_alt3.log', '61'), ('03_dim6_exhaust_alt3.log', 'F4')):
        cur = []
        for l in open(R_('logs', name), encoding='utf-8'):
            m = re.match(r'=== Subspace #\d+: TOTAL injective-on-Z\^c matrices = (\d+)', l)
            if m:
                cur.append((int(m.group(1)), {}))
            m = re.match(r'\s*\|Z\| =\s*(\d+): (\d+)', l)
            if m:
                cur[-1][1][int(m.group(1))] = int(m.group(2))
        hl[k] = cur
    check(len(hl['61']) == 6 and len(hl['F4']) == 2 and all(t == TOTAL[k] and h == HIST[k] for k in hl for t, h in hl[k]),
          'the release\'s logs 02 and 03: six spaces with 55,681 and two with 268,129, each with the histogram quoted here')
    tb = re.findall(r'\\\((08[0-9a-f]{2}),(1[0-9a-f]{3}),(2[0-9a-f]{3})\\\) & \\\((\d+)\\\)', open(R_('paper', 'appendices.tex'), encoding='utf-8').read())
    check([tuple(int(x, 16) for x in t[:3]) for t in tb] == B1 and [t[3] for t in tb] == ['21', '61', '21', '61', '61', '61', '61', '61'],
          'Table B.1 of the release\'s appendix: the eight spaces quoted here, with 21 or 61 distinct radicals as found here')
    his = open(R_('logs', '05b_profile_530_altQ_5reps.log'), 'rb').read().replace(b'\r\n', b'\n')
    check(his == fx0, 'the release\'s log 05b_profile_530_altQ_5reps.log and outputs/patched05a/05a_fixed_lift0_out.txt: the same')
    apx = open(R_('paper', 'appendices.tex'), encoding='utf-8').read()
    tc = {int(a): b.replace(',', ' ') for a, b in re.findall(r'\\\(C\^\{\((\d)\)\}\\\)&\\\(([0-9a-f,]+)\\\)', apx)}
    tm = {int(a): (tuple(int(x) for x in b.split(',')), int(c)) for a, b, c in re.findall(r'\\\(M\^\{\((\d)\)\}\\\)&\\\(([\d,]+)\\\)&(\d+)', apx)}
    check(tc == PAPER_C and {i: v[0] for i, v in tm.items()} == PAPER_M
          and all(1344 % tm[i][1] == 0 and 1344 // tm[i][1] == ag[pc[f'M{i}']][0] for i in range(4)),
          'the release\'s appendix (paper/appendices.tex): its Tables "zero" and "alt3" are the templates as transcribed in '
          'p440sat_sides_check.py, and each M^(i)\'s orbit size is 1344 / the stabiliser of its class here')
    # the profile (4,4,0): the paper's logs, template by template, against the two runs here
    R440 = ['logs/' + f for f in sorted(os.listdir(R_('logs'))) if f.endswith('.log') and f[:2] in ('06', '12', '15', '17', '21', 'br')]
    tpl, tpl_ok = {}, True
    for f in R440:
        for l in open(R_(*f.split('/')), encoding='utf-8', errors='replace'):
            m = re.search(r'(?:TURBO_V3|CUDA_V1) (ORB9|Alt3)\[(\d)\]: \|Aut\|=(\d+) \| valid P1=(\d+) \| EXACT Aut-orbits=(\d+)', l)
            if m:
                key = ('EXT' if l.startswith('[EXT') else m.group(1), int(m.group(2)))
                rec = tuple(int(x) for x in m.groups()[2:])
                tpl_ok &= tpl.setdefault(key, rec) == rec      # a template run twice gives the same numbers
    b3 = {int(a): int(b) for a, b, c in re.findall(r'^ci=(\d) shards=\d+ covered_to=(\d+)/(\d+) gaps=\[\] overlap=0', open(R_('logs', '21_branch3_coverage.log'), encoding='utf-8').read(), re.M)}
    sideof = {c: sd for sd, c in cmap.items()}
    zt = [(tpl.get(('ORB9', i)), sideof[pc[f'C{i}']]) for i in range(10)]
    at = [(tpl.get(('Alt3', i)), tpl.get(('EXT', i)), b3.get(i), sideof[pc[f'M{i}']]) for i in range(4)]
    l17 = open(R_('logs', '17_branch1_caseI_orbit_classification.log'), encoding='utf-8').read()
    l15 = open(R_('logs', '15_profile440_branch_split.log'), encoding='utf-8').read()
    check(tpl_ok and all(sums.get(u) == hexsha(open(R_(*u.split('/')), 'rb').read()) for u in R440)
          and all(t and t[0] == len(stab[sd]) and t[1] == fb[cmap[sd]]['gold'] and t[2] == by[sd]['b0']['S4'] for t, sd in zt)
          and sum(t[1] for t, _ in zt) == 1259423 and sum(t[2] for t, _ in zt) == 428424
          and all(a and e and b is not None and a[0] == e[0] == len(stab[sd]) and a[1] + e[1] == fb[cmap[sd]]['gold']
                  and a[2] + e[2] == by[sd]['b1']['S4'] and a[2] + b == by[sd]['b2']['S4'] for a, e, b, sd in at)
          and sum(a[2] for a, _, _, _ in at) == 10613 and sum(e[2] for _, e, _, _ in at) == 3986 and sum(b3.values()) == 63577
          and 'SUMMARY: 17 orbits, 7 with common right kernel, 1 linear-kernel, 9 other' in l17 and '|Stab(C0)|=10752' in l17
          and 'any other nonzero image: 0' in l15,
          f'the release\'s logs of the profile (4,4,0) ({len(R440)} files: 06*, 12*, 15, 17, 21* and the two COMPLETE '
          'logs; their sha256 as its SHA256SUMS.txt gives): template by template (C^(i) and M^(i) to classes by paper_classes.txt, to Rowen\'s sides '
          'by the map above), its |Aut| is the stabiliser here, its valid P the second search\'s count of P covering every '
          'two-space, its orbits Rowen\'s: 1,259,423 P in 428,424 orbits over the ten with A_1 = 0; over its four of Alt_3 '
          'type 10,613 + 3,986 = 14,599 orbits with A_2 = 0 and 10,613 + 63,577 = 74,190 with A_2 of Alt_3 type; its 17 '
          'classes with A_1 = 0, 7 with a common right kernel, and 10,752 for the stabiliser of J')

# ======================================================================================================================
print()
print(f'{len(fails)} FAILED' if fails else 'all checks passed' + (f'; {len(pend)} pending' if pend else '') + f' ({time.time() - T0:.0f} s)')
print('''
Not checked from files here (the page states them; they rest on reading code, on mathematics, on the reviews, or on
outside sources):
  - the mathematics: Section 6.4 of [1] fixes the lift where the profile (5,3,0) leaves it free; with U_2 the graph of
    S : T -> U_1, the kernel-vector equation becomes Q_w v(w) = P_w S v(w); the coordinate changes keeping U_1, U_2
    and V_B are Stab(V_B) x GL(U_2), and GL(U_2) does not move the lift. And steps 1 to 4 of the repair: A_1 injective
    on W, H the star space by Proposition 6.1, the columns admissible as in Proposition 6.2, one list by congruences.
    Derived on the page and again by the first review (review/review-shittu-d5.md, findings 1 and 3); here only 11,520
    and 2^15
  - that the paper's Section 6.4 and its programs 05a to 05d build the columns at one lift: read in its text and code
    (the first and third reviews; this folder holds only 05a, changed, and runs it). Proposition 6.4 is true of the
    six released column triples, which is what its programs test; that the profile is not excluded by it is the gap
  - that the helper's p530.cpp is the paper's test at a free lift and drew the lifts as its outputs say: its outputs
    are recounted above, and at three lifts the release's own 05a finds the same first configuration
    (logs/rerun/patched05a.log); its search was not read by the reviews. Likewise complete530.cpp's 2^24 completions
    (one program's), and that the configurations cannot be made into functions beyond the 36 tried
  - that the solvers are right: core.cpp's search exhaustive and its forced values sound, shittu_sat.py handing over
    only necessary constraints, and CryptoMiniSat itself (the first review read both, finding 4); neither leaves a
    certificate. That they share the list, the reduction to values on isotropic planes and the GL_3 normalisation is
    in their sources. Here: every verdict, line by line, and the controls
  - that shittu_prop61.py and shittu_prop62.py enumerate what they say (read and rerun by the first review); here
    their printed counts, which equal the Gaussian binomials they must
  - the six orbits of the 830 spaces under Stab(V_B) (Proposition 6.2 of [1]; the first review's stabiliser orders
    576, 96, 96, 96, 32, 128): here only that the counts take six values with the orbit sizes as multiplicities, one
    per representative. The repair does not use the orbits
  - the census program (od_census.cpp: its selftest, and its agreement with Bellini's M key by key, in
    logs/rerun/census.log), and the published data it read: that the three inputs hold a function of every known class
    is the database's labelling (census_cover.py), and so are the sources of Bellini's eight keys
  - Proposition 5.1: that the enumerator meets each subspace once (its two-way counts and the second review's
    enumeration support it); that search M is exhaustive (read line by line by the second review); search P and the
    SAT encodings (not read by it); the orbit and class computations of shittu_dim6_spaces.py (single orbits of 12,
    2,160, 360 and 240; two congruence classes; automorphism orders), not redone by the second review; what the
    release's programs 01 to 03 do (read, not run)
  - Lemma 3.2, Section 4 (the profile count: d_1 + d_2 - 8 for both intersections, Lemma 4.1, the budget of at most
    85 non-bent components, so the five profiles and no other) and the opening of Section 5 of [1], all by hand: Lemma
    3.2 in the first review (finding 3) and the dim6 write-up (section 1a), Section 4 in the sixth review (its finding 5,
    review/review-shittu-page2.md, which goes over Lemma 3.2 again); and so the corollaries
  - the mathematics of the profile (4,4,0): Lemma 3.2 for both pairs, the hand steps (each A_i(W_i) zero or of Alt_3
    type, no point of U_2 in every right kernel, the exchange of the sides), the count |Z_f| = 48 - 3 s(f) with the
    fifteen s(f) summing to 170 + 4k, each even and at most 14, the cases A and B, and the conditions the candidate
    forms must meet: in shittu440.md, again line by line in review/review-shittu-440.md and by the second search's
    author before coding (shittu440-third.md); here only the weights of the twelve known functions' cosets
  - that the two (4,4,0) searches do what their write-ups say: shittu440.cpp was read in full by the review, which
    replicated 24 branches in code of its own (the 23 in its files are above); p440b_search.cpp by no one but its
    author, whose slow version agrees on the branches above. That they agree on every total, first side by first side,
    is above; a mistake shared by both readings of the mathematics would not show
  - that the first sides are complete: the two classifications agree one to one, their mass checks hold, and the
    paper's 17 and 4 classes and its stabilisers come out (with --release); neither enumeration is checked here
  - what went to a terminal only: the review's rebuild with its fourteen pieces rerun and its first replicated branch;
    the second search's inline comparison (36 P, 184 branches); the SAT pilot's negative control of drat-trim (one
    class's proof against another class's formula) and its budget numbers (shittu440-second.md). The first program's
    pool and invariance checks did too, and were run again for this folder (logs/rerun/p440.log)
  - who wrote what, the briefs, and that each review worked with code of its own
  - what the papers and databases say: [1] as quoted (with --release, its header, logs 02, 03, 05b and those of the
    profile (4,4,0), and Table B.1 are compared above), Bellini's M <= 4 [2], the databases [3] and [4]
  - that each solver ran once, on one shared machine, and the run times''')
sys.exit(1 if fails else 0)
