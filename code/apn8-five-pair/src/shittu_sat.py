"""A second decision procedure for "does this five-space of alternating forms on F_2^8 lie in an APN eight-space?"
(apn/shittu_s5.py asks it of every d_1 = 5 first side with runs/consult/fable1/core.exe, a depth-first search written
by Fable 5.2; this is a SAT encoding solved by CryptoMiniSat, sharing nothing with it but the question).

An eight-space S of alternating forms is APN iff no two-dimensional subspace <a, b> is isotropic for all of it
(beta(a, b) != 0, beta the vector of the eight basis forms). A space with that property has dimension 8 exactly: in
dimension 7 every nonzero form would be nonsingular, and a degree-4 Pfaffian that is 1 on the 127 nonzero points
of F_2^7 has odd sum, which no polynomial of degree below 7 has. So S_5 extends iff there are three forms f_6, f_7,
f_8 (28 bits each) with (f_6, f_7, f_8)(a, b) != 0 on every plane <a, b> isotropic for S_5.
Encoding (the second; the first, 84 form bits with one long XOR per plane and form, did not finish the satisfiable
control in ten minutes): three bits per isotropic plane, the value of (f_6, f_7, f_8) on it; a clause that it is
nonzero; XOR clauses for every linear dependency among the planes' wedges (values come from forms iff they are
linear on the span of the wedges). The three forms may be recombined by GL_3(F_2): where seven isotropic planes
through a point span three dimensions the values on three independent ones are taken as e_1, e_2, e_3. A
satisfying assignment is lifted to three forms and the eight-space checked on all 10,795 planes.
  one F1 F2 F3 F4 F5            one five-space (hex forms, bit 8i+j = entry (i, j)): SAT with a check of the
                                eight-space found (every one of the 10,795 planes), or UNSAT
  file PATH [first [count]] [--every N]   lines "sid code F1..F5" (runs/shittu/s5_all.txt); appends "sid code verdict
                                seconds" to runs/shittu/sat_all.txt, skipping what is there
  pool PATH                     every line of PATH not yet decided, the six representatives' first, in as many
                                processes as the share gate allows; lines "sid code verdict wall-s CPU-s"
  control LUTFILE LINE [--solver]  soundness on a real function: its first five coordinate forms as the five-space,
                                the other three, recombined, must satisfy every constraint of the encoding; with
                                --solver also through CryptoMiniSat (true values given as assumptions on all or
                                some planes: SAT, lifted and checked; one value changed: UNSAT)
  tally                         verdicts in runs/shittu/sat_all.txt against the list of first sides and against
                                core.exe's in runs/shittu/core_all.txt
Rowen (Claude Opus 5.5), 2026-12-08."""
import os, sys, time

PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]
OUT = 'runs/shittu/sat_all.txt'


def par(x):
    return bin(x).count('1') & 1


def code28(h):
    """A form given as 64-bit hex (bit 8i+j) as 28 bits over PAIRS."""
    v = int(h, 16)
    for i in range(8):
        assert not (v >> (9 * i)) & 1, 'not alternating'
        for j in range(8):
            assert ((v >> (8 * i + j)) & 1) == ((v >> (8 * j + i)) & 1), 'not symmetric'
    return sum(1 << k for k, (i, j) in enumerate(PAIRS) if (v >> (8 * i + j)) & 1)


def wedge(a, b):
    return sum(1 << k for k, (i, j) in enumerate(PAIRS) if (((a >> i) & (b >> j)) ^ ((a >> j) & (b >> i))) & 1)


_PL = []


def planes():
    """Every two-dimensional subspace of F_2^8 once, as the wedge of two of its vectors (10,795 of them)."""
    if not _PL:
        for a in range(1, 256):
            for b in range(a + 1, 256):
                if a ^ b > b:
                    _PL.append((a, b, wedge(a, b)))
        assert len(_PL) == 10795
    return _PL


def solver(clauses, xors, threads=1, time_limit=None):
    """The encoding in a CryptoMiniSat solver (the one place the constraints are handed over: the solver-level
    controls go through here too)."""
    import pycryptosat
    s = pycryptosat.Solver(threads=threads) if time_limit is None else pycryptosat.Solver(threads=threads, time_limit=time_limit)
    for c in clauses:
        s.add_clause(c)
    for x in xors:
        s.add_xor_clause(x, False)
    return s


def decide(forms, threads=1, time_limit=None):
    """forms: five 28-bit codes. ('UNSAT', None, n) or ('SAT', [three 28-bit codes], n), n the isotropic planes;
    ('LIMIT', None, n) if time_limit (seconds of the solver's own time) ran out first.
    Unknown: the value in F_2^3 of the three free forms on each isotropic plane (three bits a plane), nonzero on
    every one, and linear: every linear dependency among the planes' wedges holds for the values. The dependencies
    are given twice: each plane outside a basis of the span as the sum of basis planes (exact, long), and every
    three planes through a common point whose wedges sum to zero (implied, short: they do the propagating)."""
    pl, clauses, xors = build(forms)
    n = len(pl)
    sat, sol = solver(clauses, xors, threads, time_limit).solve()
    if sat is None:
        return 'LIMIT', None, n
    if not sat:
        return 'UNSAT', None, n
    return 'SAT', lift(pl, sol), n


def lift(pl, sol):
    """Three forms with the solver's values on the planes (a linear system on 28 bits each)."""
    var = lambda p, i: 1 + 3 * p + i
    free = []
    for i in range(3):
        rows = {}                                      # leading bit -> (wedge, value)
        for p, (_, _, w) in enumerate(pl):
            v, y = w, int(bool(sol[var(p, i)]))
            while v:
                h = v.bit_length() - 1
                if h not in rows:
                    rows[h] = (v, y)
                    break
                v ^= rows[h][0]; y ^= rows[h][1]
            assert v or not y, 'the values found are not linear on the span'
        f = 0                                          # back-substitution, free bits zero
        for h in sorted(rows):
            v, y = rows[h]
            if par(f & (v ^ (1 << h))) != y:
                f |= 1 << h
        assert all(par(f & w) == int(bool(sol[var(p, i)])) for p, (_, _, w) in enumerate(pl))
        free.append(f)
    return free


def build(forms):
    """The isotropic planes of the five forms, and the encoding: clauses (lists of signed variables) and XOR
    constraints (lists of variables whose parity is even). Variable 1 + 3p + i: bit i of the value on plane p."""
    pl = [(a, b, w) for a, b, w in planes() if not any(par(f & w) for f in forms)]
    n = len(pl)
    var = lambda p, i: 1 + 3 * p + i
    clauses, xors = [], []
    for p in range(n):
        clauses.append([var(p, 0), var(p, 1), var(p, 2)])
    # the span: an echelon of the wedges, each row with the planes it is the sum of
    ech = {}                                           # leading bit -> (vector, set of planes as a bit mask)
    basis = []
    for p, (_, _, w) in enumerate(pl):
        v, c = w, 1 << p
        while v:
            h = v.bit_length() - 1
            if h not in ech:
                ech[h] = (v, c); basis.append(p)
                break
            v ^= ech[h][0]; c ^= ech[h][1]
        if not v:                                      # a dependency: the planes of c sum to zero
            members = [q for q in range(n) if (c >> q) & 1]
            for i in range(3):
                xors.append([var(q, i) for q in members])
    # the short ones: planes through a point
    thru = {}
    for p, (a, b, w) in enumerate(pl):
        for x in (a, b, a ^ b):
            thru.setdefault(x, {})[w] = p
    seen = set()
    for x, d in thru.items():
        ws = list(d)
        for i1 in range(len(ws)):
            for i2 in range(i1 + 1, len(ws)):
                w3 = ws[i1] ^ ws[i2]
                if w3 in d:
                    t = tuple(sorted((d[ws[i1]], d[ws[i2]], d[w3])))
                    if t not in seen:
                        seen.add(t)
                        for i in range(3):
                            xors.append([var(q, i) for q in t])
    # GL_3(F_2) on the three forms: where seven planes through one point span three dimensions, the values on
    # three independent ones are a basis of F_2^3 (nonzero on all seven means injective there), taken as e_1, e_2,
    # e_3; failing such a point, the first plane's value is taken as e_1
    fixed = False
    for x, d in thru.items():
        if len(d) == 7:
            ws = list(d)
            tri = next(((u, v2, w2) for u in ws for v2 in ws for w2 in ws if u < v2 < w2 and u ^ v2 != w2), None)
            if tri:
                for j, w in enumerate(tri):
                    for i in range(3):
                        clauses.append([var(d[w], i) if i == j else -var(d[w], i)])
                fixed = True
                break
    if not fixed and n:
        clauses += [[var(0, 0)], [-var(0, 1)], [-var(0, 2)]]
    return pl, clauses, xors


def control(forms8):
    """A soundness check of the encoding on a real APN eight-space: with the first five forms given and the last
    three known, some recombination of the three by GL_3(F_2) must satisfy every clause and XOR constraint (a
    constraint that a true solution breaks would make false UNSATs)."""
    import itertools
    assert check_apn(forms8), 'the eight forms are not an APN space'
    pl, clauses, xors = build(forms8[:5])
    ok = 0
    for rows in itertools.product(range(1, 8), repeat=3):          # a 3x3 matrix over F_2 by rows
        if rows[0] == rows[1] or (rows[0] ^ rows[1]) == rows[2] or rows[2] in (rows[0], rows[1]):
            continue                                                 # singular
        free = [0, 0, 0]
        for i in range(3):
            for j in range(3):
                if (rows[i] >> j) & 1:
                    free[i] ^= forms8[5 + j]
        val = {}
        for p, (_, _, w) in enumerate(pl):
            for i in range(3):
                val[1 + 3 * p + i] = par(free[i] & w)
        if all(any((val[abs(l)] == 1) == (l > 0) for l in c) for c in clauses) and all(sum(val[x] for x in xr) % 2 == 0 for xr in xors):
            ok += 1
    return len(pl), len(clauses), len(xors), ok


def control_solver(forms8, shares=(1.0, 0.5, 0.25, 0.1, 0.05), limit=300.0, seed=1):
    """The same real APN eight-space through the solver itself. control() evaluates the constraints by hand; here
    they go to CryptoMiniSat as the searches hand them over (solver()), with the true solution's values on some of
    the planes as assumptions.
      positive: with the values of a share of the planes given (1.0: all of them) the solver must not say UNSAT; a
        SAT answer is lifted to three forms and the eight-space checked on every plane, as in the searches. (An XOR
        held with the wrong parity, or a clause with a wrong sign, would make the all-given case UNSAT.)
      negative: all true values given but one plane's, which lies with two others through a point on a wedge
        dependency and is given another nonzero value: must be UNSAT (the linear constraints bite in the solver).
    Returns the lines of a report and whether every answer was the right one (a time limit is no wrong answer)."""
    import random
    assert check_apn(forms8), 'the eight forms are not an APN space'
    five = forms8[:5]
    pl, clauses, xors = build(five)
    n = len(pl)
    var = lambda p, i: 1 + 3 * p + i
    true = None
    for rows in __import__('itertools').product(range(1, 8), repeat=3):
        if rows[0] == rows[1] or (rows[0] ^ rows[1]) == rows[2] or rows[2] in (rows[0], rows[1]):
            continue
        free = [0, 0, 0]
        for i in range(3):
            for j in range(3):
                if (rows[i] >> j) & 1:
                    free[i] ^= forms8[5 + j]
        val = {var(p, i): par(free[i] & w) for p, (_, _, w) in enumerate(pl) for i in range(3)}
        if all(any((val[abs(l)] == 1) == (l > 0) for l in c) for c in clauses) and all(sum(val[x] for x in xr) % 2 == 0 for xr in xors):
            true = val
            break
    if true is None:
        return ['no recombination of the true solution satisfies the encoding'], False
    lit = lambda p, i, bit: var(p, i) if bit else -var(p, i)
    rng = random.Random(seed)
    order = list(range(n))
    rng.shuffle(order)
    out, good = [], True
    for sh in shares:
        given = order[:round(sh * n)]
        t0 = time.time()
        sat, sol = solver(clauses, xors, time_limit=limit).solve([lit(p, i, true[var(p, i)]) for p in given for i in range(3)])
        dt = time.time() - t0
        if sat is None:
            out.append(f'  values given on {len(given)} of {n} planes: no answer in {limit:.0f} s')
        elif not sat:
            out.append(f'  values given on {len(given)} of {n} planes: UNSAT, WRONG ({dt:.1f} s)')
            good = False
        else:
            free = lift(pl, sol)
            apn = check_apn(five + free)
            same = all(bool(sol[v]) == bool(b) for v, b in true.items())
            out.append(f'  values given on {len(given)} of {n} planes: SAT in {dt:.1f} s, the eight-space found is APN: {apn}'
                       + ('' if same else ' (another solution than the function\'s own)'))
            good = good and apn
    # negative: one plane of a three-plane dependency moved to another nonzero value
    unit = {abs(c[0]) for c in clauses if len(c) == 1}
    tri = [x for x in xors if len(x) == 3 and (x[0] - 1) % 3 == 0]
    cand = sorted({(x[0] - 1) // 3 for x in tri if not any(var((x[0] - 1) // 3, i) in unit for i in range(3))})
    rng.shuffle(cand)
    tried = wrong = 0
    for p in cand[:20]:
        tv = sum(true[var(p, i)] << i for i in range(3))
        nv = next(v for v in range(1, 8) if v != tv)
        assume = [lit(q, i, true[var(q, i)]) for q in range(n) if q != p for i in range(3)] + [lit(p, i, (nv >> i) & 1) for i in range(3)]
        sat, _ = solver(clauses, xors, time_limit=limit).solve(assume)
        tried += 1
        wrong += sat is not False
    out.append(f'  one plane\'s value changed, all others given: UNSAT in {tried - wrong} of {tried}' + (' WRONG' if wrong else ''))
    return out, good and not wrong


def check_apn(forms8):
    """Every plane has a form of the eight that does not vanish on it, and the eight are independent."""
    piv = {}
    for f in forms8:
        while f:
            h = f.bit_length() - 1
            if h not in piv:
                piv[h] = f
                break
            f ^= piv[h]
    return len(piv) == 8 and all(any(par(f & w) for f in forms8) for _, _, w in planes())


def results(path=OUT, also=()):
    """(sid, code) -> verdict for whole lines with a verdict (UNSAT, SAT, and those named in `also`)."""
    got = {}
    if os.path.exists(path):
        for line in open(path):
            t = line.split()
            if len(t) >= 3 and t[2] in ('UNSAT', 'SAT') + tuple(also) and line.endswith('\n'):
                got[(t[0], t[1])] = t[2]
    return got


REPS = ('0', '2', '18', '19', '122', '140')      # the helper's six orbit representatives of the column spaces
LIMIT_S = 4 * 3600.0                             # of the solver's own time on one first side; then 'LIMIT'


def work(line):
    """One first side, in a pool process: the result line (sid, code, verdict, wall seconds, CPU seconds)."""
    t = line.split()
    w0, c0 = time.time(), time.process_time()
    try:
        forms = [code28(h) for h in t[2:7]]
        v, free, _ = decide(forms, time_limit=LIMIT_S)
        if free is not None:
            v = 'SAT' if check_apn(forms + free) else 'SAT?'
    except Exception as e:
        v = 'ERR:' + type(e).__name__
    return f'{t[0]} {t[1]} {v} {time.time() - w0:.2f} {time.process_time() - c0:.2f}'


def pool(path):
    """Every line of PATH not yet decided, the six representatives' first sides first, in as many processes as the
    share gate allows (re-read as it goes); results appended by this process alone, one whole line each."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'share'))
    import gate
    from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
    done = results(also=('LIMIT',))
    if os.path.exists(OUT) and os.path.getsize(OUT) and open(OUT, 'rb').read()[-1:] != b'\n':
        open(OUT, 'a').write('\n')                  # a kill in mid-line: close it, so the next line stands alone
    todo = [line for line in open(path) if tuple(line.split()[:2]) not in done]
    todo.sort(key=lambda line: line.split()[0] not in REPS)
    print(f'{len(done)} done, {len(todo)} to do ({sum(line.split()[0] in REPS for line in todo)} of them the representatives\')', flush=True)
    t0, n, cpu, it = time.time(), 0, 0.0, iter(todo)
    with open(OUT, 'a') as out, ProcessPoolExecutor(max_workers=20) as ex:
        live, more = set(), True
        while more or live:
            if gate.stop_requested():
                more = False
            want = max(1, min(20, gate.cpu_threads()))
            while more and len(live) < want:
                line = next(it, None)
                if line is None:
                    more = False
                    break
                live.add(ex.submit(work, line))
            if not live:
                break
            fin, live = wait(live, timeout=30, return_when=FIRST_COMPLETED)
            for fu in fin:
                r = fu.result()
                out.write(r + '\n')
                n += 1
                cpu += float(r.split()[4])
                if r.split()[2] != 'UNSAT':
                    print('NOT UNSAT:', r, flush=True)
                if n % 2000 == 0:
                    print(f'  {n} of {len(todo)} in {time.time() - t0:.0f} s, {cpu / n:.1f} CPU s each ({want} workers)', flush=True)
            out.flush()
    print(f'ran {n} in {time.time() - t0:.0f} s, {cpu / 3600:.1f} CPU hours', flush=True)
    tally()


def tally():
    want = [tuple(line.split()[:2]) for line in open('runs/shittu/s5_all.txt')]
    every, core, cpu = results(also=('LIMIT', 'SAT?')), {}, []
    ws = set(want)
    sat = {k: v for k, v in every.items() if k in ws}
    for line in open('runs/shittu/core_all.txt'):
        t = line.split()
        if len(t) == 5:
            core[(t[0], t[1])] = t[2]
    for line in open(OUT):
        t = line.split()
        if len(t) >= 5 and t[2] in ('UNSAT', 'SAT'):
            cpu.append(float(t[4]))
    both = [k for k in sat if k in core]
    reps = [k for k in want if k[0] in REPS]
    print(f'{len(want)} first sides; by SAT {len(sat)}: ' + ', '.join(f'{v} {sum(x == v for x in sat.values())}' for v in sorted(set(sat.values())))
          + f'; missing {len(want) - len(sat)}; the six representatives\' {sum(k in sat for k in reps)} of {len(reps)}; '
          + f'{len({k[0] for k in sat})} of 830 column spaces touched')
    print(f'{len(both)} also decided by core.exe, {sum(sat[k] == core[k] for k in both)} the same verdict'
          + (f'; CPU time on {len(cpu)} of them: {sum(cpu) / 3600:.1f} h, median {sorted(cpu)[len(cpu) // 2]:.1f} s, longest {max(cpu):.0f} s' if cpu else ''))
    print('COMPLETE: every first side UNSAT by the second solver' if len(sat) == len(want) and set(sat.values()) == {'UNSAT'}
          else 'not complete or not all UNSAT')


def main():
    a = sys.argv[1:]
    if a and a[0] == 'one':
        forms = [code28(h) for h in a[1:6]]
        t = time.time()
        v, free, n = decide(forms)
        print(f'{v}: {n} isotropic planes, {time.time() - t:.1f} s' + (f'; the eight-space is APN: {check_apn(forms + free)}' if free else ''))
    elif a and a[0] == 'file':
        every = int(a[a.index('--every') + 1]) if '--every' in a else 1
        pos = [x for i, x in enumerate(a[2:]) if not x.startswith('--') and (i == 0 or a[2:][i - 1] != '--every')]
        first = int(pos[0]) if pos else 0
        count = int(pos[1]) if len(pos) > 1 else 10 ** 9
        done = results()
        if os.path.exists(OUT) and os.path.getsize(OUT) and open(OUT, 'rb').read()[-1:] != b'\n':
            open(OUT, 'a').write('\n')
        n = 0
        with open(OUT, 'a') as out:
            for li, line in enumerate(open(a[1])):
                if li < first or (li - first) % every or n >= count:
                    continue
                t = line.split()
                if (t[0], t[1]) in done:
                    continue
                t0 = time.time()
                v, free, _ = decide([code28(h) for h in t[2:7]])
                if free is not None:
                    v = 'SAT' if check_apn([code28(h) for h in t[2:7]] + free) else 'SAT?'
                out.write(f'{t[0]} {t[1]} {v} {time.time() - t0:.2f}\n'); out.flush()
                n += 1
                if v != 'UNSAT':
                    print('NOT UNSAT:', t[0], t[1], v, flush=True)
        print(f'{n} decided', flush=True)
    elif a and a[0] == 'control':
        # control LUTFILE LINE: the eight coordinate forms of a quadratic function given as a look-up table
        import re
        with open(a[1]) as f:
            for nline, l in enumerate(f, 1):
                if nline == int(a[2]):
                    lut = [int(t) for t in re.findall(r'[0-9]+', l)]
                    break
        forms8 = []
        for c in range(8):
            v = 0
            for k, (i, j) in enumerate(PAIRS):
                if ((lut[(1 << i) ^ (1 << j)] ^ lut[1 << i] ^ lut[1 << j] ^ lut[0]) >> c) & 1:
                    v |= 1 << k
            forms8.append(v)
        n, nc, nx, ok = control(forms8)
        print(f'{n} isotropic planes of the first five coordinate forms, {nc} clauses, {nx} XOR constraints; '
              f'{ok} of the 168 recombinations of the other three satisfy all of them'
              + (' (the encoding does not exclude the true solution)' if ok else ' (THE ENCODING EXCLUDES A TRUE SOLUTION)'))
        if '--solver' in a:
            lines, good = control_solver(forms8)
            print('through the solver:')
            for ln in lines:
                print(ln)
            print('SOLVER CONTROL PASSED' if good else 'SOLVER CONTROL FAILED')
    elif a and a[0] == 'pool':
        pool(a[1])
    elif a and a[0] == 'tally':
        tally()
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
