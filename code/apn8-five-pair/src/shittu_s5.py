"""The d_1 = 5 first sides of Shittu's profiles (5,5,2) and (5,3,0), all of them, and whether any lies in an APN space
(apn/shittu-map.md 2.1, "A repair"; apn/shittu_check530.py for the hole this goes round).

Given the paper's Props. 6.1 and 6.2 (A_1(W_1) is the star space V_B; the three mixed columns span one of the 830
released three-spaces of E/E_0), a first side is: the released columns of one of the 830 spaces (any lift: a shear
is a congruence of the forms, and so is a change of basis of the three-space, which acts on U_2) and a pure block
A_2 : W_1 -> Alt(U_2) (2^15 choices). The 31 forms B_b, b in W_1 \\ 0, must have pairwise disjoint punctured radicals
(Lemma 3.1). For each admissible one, runs/consult/fable1/core.exe decides whether the five-space S_5 they span lies
in an eight-dimensional APN space. The helper did this for six orbit representatives (1,344 first sides); this takes
all 830 spaces, so nothing rests on the orbit computation.

  enum   my own enumeration (numpy over the 2^15 blocks at once): runs/shittu/s5_all.txt, one line per admissible
         first side: sid, the 15-bit block code (3 bits per basis vector e_k of W_1: a01, a02, a12), five forms in
         hex (bit 8i+j = entry (i, j)); and the count per sid. `enum check` also compares, as sets of five forms,
         with the helper's lists for its six representatives (runs/papers/shittu/checks/out/s5_<sid>.txt).
  run    core.exe on every line not yet in runs/shittu/core_all.txt (resumable; workers follow the share gate):
         sid, code, verdict (UNSAT | SAT | CAP | NOPOINT | ERR), |G5|, first-pass nodes.
  tally  counts by verdict and by sid; what is missing.
Rowen (Claude Opus 5.5), 2026-12-08."""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait

REL = 'runs/papers/shittu/record/v1.2.0-extracted/apn8-ccz-quadratic-nonexistence-v1.2.0/verify_c/case_b_830.h'
OUT = 'runs/shittu'
S5 = f'{OUT}/s5_all.txt'
RES = f'{OUT}/core_all.txt'
CORE = os.path.abspath('runs/consult/fable1/core.exe')


def header():
    t = open(REL, encoding='utf-8').read()
    a = re.search(r'A1_ROWS\[32\]\[5\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
    a1 = [[int(x) for x in re.findall(r'\d+', g)] for g in re.findall(r'\{([^{}]*)\}', a)]
    c = re.search(r'C_MATS\[830\]\[3\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
    cm = [[int(x) for x in re.findall(r'(\d+)u', g)] for g in re.findall(r'\{([^{}]*)\}', c)]
    assert len(a1) == 32 and len(cm) == 830
    return a1, cm


def par(x):
    return bin(x).count('1') & 1


def column(code, b):
    """The release's column code at b in W_1 (its apply_L): a covector on U_1 as a 5-bit mask."""
    return sum(par(((code >> (5 * i)) & 31) & b) << i for i in range(5))


def enum(check=False):
    import numpy as np
    a1, cm = header()
    os.makedirs(OUT, exist_ok=True)
    codes = np.arange(1 << 15, dtype=np.int32)
    part = [(codes >> (3 * k)) & 7 for k in range(5)]                 # A_2(e_k) as (a01, a02, a12) in bits 0, 1, 2
    A2 = [np.zeros(1 << 15, dtype=np.int32)]
    for b in range(1, 32):
        k = b.bit_length() - 1
        A2.append(A2[b ^ (1 << k)] ^ part[k])                         # A_2(b) for every block code at once
    # A_2 y for a = (a01, a02, a12), y in F_2^3: (a01 y1 + a02 y2, a01 y0 + a12 y2, a02 y0 + a12 y1)
    AY = np.zeros((8, 8), dtype=np.int32)
    for a in range(8):
        a01, a02, a12 = a & 1, (a >> 1) & 1, (a >> 2) & 1
        for y in range(8):
            y0, y1, y2 = y & 1, (y >> 1) & 1, (y >> 2) & 1
            AY[y][a] = ((a01 & y1) ^ (a02 & y2)) | (((a01 & y0) ^ (a12 & y2)) << 1) | (((a02 & y0) ^ (a12 & y1)) << 2)
    counts = []
    t0 = time.time()
    with open(S5 + '.tmp', 'w') as f:
        for sid in range(830):
            col = [[column(cm[sid][j], b) for j in range(3)] for b in range(32)]
            bad = np.zeros(1 << 15, dtype=bool)
            for v in range(1, 256):
                x, y = v & 31, v >> 5
                K = []
                for b in range(1, 32):
                    top = sum(par(a1[b][i] & x) << i for i in range(5))              # A_1(b) x
                    for j in range(3):
                        if (y >> j) & 1:
                            top ^= col[b][j]                                           # + C(b) y
                    if top == 0:
                        K.append(b)
                if len(K) < 2:
                    continue
                n = np.zeros(1 << 15, dtype=np.int8)
                for b in K:
                    cx = sum(par(col[b][j] & x) << j for j in range(3))               # C(b)^t x
                    n += ((AY[y][A2[b]] ^ cx) == 0)                                    # v in rad B_b for these blocks
                bad |= n > 1
            good = np.nonzero(~bad)[0]
            counts.append(len(good))
            for code in good:
                code = int(code)
                forms = []
                for k in range(5):
                    b = 1 << k
                    rows = [a1[b][i] | sum(((col[b][j] >> i) & 1) << (5 + j) for j in range(3)) for i in range(5)]
                    a = (code >> (3 * k)) & 7
                    a01, a02, a12 = a & 1, (a >> 1) & 1, (a >> 2) & 1
                    rows += [col[b][0] | (a01 << 6) | (a02 << 7), col[b][1] | (a01 << 5) | (a12 << 7), col[b][2] | (a02 << 5) | (a12 << 6)]
                    for i in range(8):
                        assert not (rows[i] >> i) & 1 and all(((rows[i] >> j) & 1) == ((rows[j] >> i) & 1) for j in range(8))
                    forms.append(sum(r << (8 * i) for i, r in enumerate(rows)))
                f.write(f'{sid} {code} ' + ' '.join(f'{x:016x}' for x in forms) + '\n')
            if sid % 100 == 99:
                print(f'  {sid + 1} spaces, {sum(counts)} first sides, {time.time() - t0:.0f} s', flush=True)
    os.replace(S5 + '.tmp', S5)
    hist = {}
    for c in counts:
        hist[c] = hist.get(c, 0) + 1
    print(f'{sum(counts)} admissible first sides over 830 column spaces; admissible blocks per space: '
          + ', '.join(f'{c} x {n}' for c, n in sorted(hist.items(), reverse=True)))
    open(f'{OUT}/s5_counts.txt', 'w').write('\n'.join(f'{sid} {c}' for sid, c in enumerate(counts)) + '\n')
    if check:
        mine = {}
        for line in open(S5):
            t = line.split()
            mine.setdefault(int(t[0]), set()).add(tuple(t[2:7]))
        for sid in (0, 2, 18, 19, 122, 140):
            p = f'runs/papers/shittu/checks/out/s5_{sid}.txt'
            theirs = {tuple(line.split()[2:7]) for line in open(p)} if os.path.exists(p) else set()
            print(f'  sid {sid}: mine {len(mine.get(sid, ()))}, the helper\'s {len(theirs)}, '
                  + ('the same sets of forms' if mine.get(sid, set()) == theirs else 'DIFFERENT'))


def one(line):
    t = line.split()
    try:
        r = subprocess.run([CORE] + t[2:7] + ['1', '0'], capture_output=True, text=True, timeout=7200,
                           creationflags=getattr(subprocess, 'IDLE_PRIORITY_CLASS', 0))
        o = r.stdout
        g5 = re.search(r'G5 (\d+)', o)
        it0 = re.search(r'iter 0 subset \d+ -> core \d+ nodes (\d+)', o)
        if 'SAT!' in o:
            v = 'SAT'
        elif re.search(r'^cap', o, re.M):
            v = 'CAP'
        elif 'no 3-dim W_a' in o:
            v = 'NOPOINT'
        elif it0 and 'core rank' in o:
            v = 'UNSAT'
        else:
            v = 'ERR'
        return f'{t[0]} {t[1]} {v} {g5.group(1) if g5 else "-"} {it0.group(1) if it0 else "-"}'
    except Exception as e:
        return f'{t[0]} {t[1]} ERR - - {type(e).__name__}'


def run():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'share'))
    import gate
    done = set(results())
    if os.path.exists(RES) and os.path.getsize(RES) and open(RES, 'rb').read()[-1:] != b'\n':
        open(RES, 'a').write('\n')                  # a kill in mid-line: close it, so the next line stands alone
    todo = [line for line in open(S5) if tuple(line.split()[:2]) not in done]
    print(f'{len(done)} done, {len(todo)} to do', flush=True)
    t0, n, it = time.time(), 0, iter(todo)
    with open(RES, 'a') as out, ThreadPoolExecutor(max_workers=32) as ex:
        live = set()
        more = True
        while more or live:
            if gate.stop_requested():
                more = False
            want = max(1, min(32, gate.cpu_threads()))
            while more and len(live) < want:
                line = next(it, None)
                if line is None:
                    more = False
                    break
                live.add(ex.submit(one, line))
            if not live:
                break
            fin, live = wait(live, return_when=FIRST_COMPLETED)
            for fu in fin:
                r = fu.result()
                out.write(r + '\n')
                n += 1
                if r.split()[2] != 'UNSAT':
                    print('NOT UNSAT:', r, flush=True)
            out.flush()
            if n and n % 2000 < len(fin):
                print(f'  {n} of {len(todo)} in {time.time() - t0:.0f} s ({want} workers)', flush=True)
    print(f'ran {n} in {time.time() - t0:.0f} s', flush=True)
    tally()


def results():
    """(sid, code) -> [verdict, |G5|, nodes] from the result file: whole lines with a verdict only (a line cut by a
    kill, or an ERR, is left out and so run again)."""
    got = {}
    if os.path.exists(RES):
        for line in open(RES):
            t = line.split()
            if len(t) == 5 and t[2] in ('UNSAT', 'SAT', 'CAP', 'NOPOINT') and line.endswith('\n'):
                got[(t[0], t[1])] = t[2:]
    return got


def tally():
    want = {}
    for line in open(S5):
        t = line.split()
        want[(t[0], t[1])] = 1
    got = {k: r for k, r in results().items() if k in want}
    v = {}
    for r in got.values():
        v[r[0]] = v.get(r[0], 0) + 1
    g5 = {}
    for r in got.values():
        g5[r[1]] = g5.get(r[1], 0) + 1
    nodes = sum(int(r[2]) for r in got.values() if r[2].isdigit())
    print(f'{len(want)} first sides, {len(got)} decided or tried: ' + ', '.join(f'{k} {n}' for k, n in sorted(v.items()))
          + f'; missing {len(want) - len(got)}; |G5| values {dict(sorted(g5.items()))}; first-pass nodes {nodes:.3e}')
    print('COMPLETE: every first side UNSAT' if len(got) == len(want) and set(v) == {'UNSAT'} else 'not complete or not all UNSAT')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'enum':
        enum(check='check' in sys.argv[2:])
    elif cmd == 'run':
        run()
    elif cmd == 'tally':
        tally()
    else:
        print(__doc__)
