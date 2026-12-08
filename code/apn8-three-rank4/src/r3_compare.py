"""r3_compare.py: searches A and B of the r = 3 case compared class by class, by function, not by count.

For every class of S that B has COMPLETE (r3b_tally.py's per-class verdict) and whose A orbit has a tally with
'missing 0; new 0', each distinct canonical key among B's SOL lines is rebuilt as a lookup table by r3b_verify.exe
and named by classify8's invariant (the name A's known_rep.txt uses, from r3_known.py). A found exactly the known
of its orbit (its tally), so A's set is known_rep.txt's names for the orbit (four-rank-4 names without '#k').
The class agrees when B's invariants equal A's set, three and four rank-4 separately. An A tally with NEW lines,
or a B NEW key, is reported for a look by hand (A's NEW forms aren't named here).

Usage: runs/venv/Scripts/python.exe apn/r3_compare.py     (~2 min; scratch files in runs/r3/compare/)
Rowen (Claude Opus 5.5), 2026-11-30.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *a: os.path.join(ROOT, *a)
B_TO_A = {0: '0.0.0', 1: '0.0.6', 2: '0.0.1', 3: '0.6.9', 4: '0.1.2', 5: '0.1.6', 6: '0.1.12'}


def a_sets():
    three, four = {}, {}
    for line in open(R('runs', 'r3', 'a', 'known_rep.txt')):
        t = line.split()
        if len(t) < 3:
            continue
        (three if t[2] == 'three' else four).setdefault(t[1], set()).add(t[0].split('#')[0])
    return three, four


def a_tally_ok(orbit):
    p = R('runs', 'r3', 'a', 'tally_%s.txt' % orbit.replace('.', '_'))
    if not os.path.exists(p):
        return None, 'no tally'
    txt = open(p).read()
    m = re.search(r'missing (\d+); new (\d+)', txt)
    alld = re.search(r'\((\d+) ALLDONE\)', txt)
    if not m or not alld or alld.group(1) == '0':
        return False, 'tally without ALLDONE or counts'
    if m.group(1) != '0' or m.group(2) != '0':
        return False, 'missing %s, new %s: look by hand' % m.groups()
    return True, 'missing 0, new 0'


def b_complete():
    out = subprocess.run([sys.executable, R('apn', 'r3b_tally.py')], capture_output=True, text=True, cwd=ROOT).stdout
    done = set()
    for m in re.finditer(r'=== class (\d+) .*?\n(.*?)(?=\n=== |\Z)', out, re.S):
        if '-> complete' in m.group(2):
            done.add(int(m.group(1)))
    return done


def b_keys(c):
    keys = {}
    for line in open(R('runs', 'r3b', 'run-%d.txt' % c)):
        if not line.startswith('SOL '):
            continue
        t = line.split()
        key = ' '.join(t[t.index('key') + 1:t.index('key') + 7])
        if key not in keys:
            keys[key] = (t[t.index('T') + 1:t.index('T') + 6], int(t[t.index('n4') + 1]))
    return keys


def main():
    three, four = a_sets()
    work = R('runs', 'r3', 'compare')
    os.makedirs(work, exist_ok=True)
    done = b_complete()
    allok = True
    for c in sorted(B_TO_A):
        orbit = B_TO_A[c]
        ok, why = a_tally_ok(orbit)
        if c not in done or not ok:
            print('class %d / %s: not compared (B %s; A %s)' % (c, orbit, 'complete' if c in done else 'incomplete', why))
            continue
        keys = b_keys(c)
        luts, meta = [], []
        for key, (T, n4) in keys.items():
            v = subprocess.run([R('runs', 'bin', 'r3b_verify.exe'), str(c)] + T, capture_output=True, text=True).stdout
            m = re.search(r'lookup table: ([0-9,]+)', v)
            if not m or 'differential uniformity 2 (APN)' not in v:
                print('class %d: verify failed for key %s' % (c, key)); allok = False; continue
            luts.append('{' + m.group(1) + '}'); meta.append((key, n4))
        inp, outp = os.path.join(work, 'b%d_luts.txt' % c), os.path.join(work, 'b%d_cls.txt' % c)
        open(inp, 'w').write('\n'.join(luts) + '\n')
        subprocess.run([R('runs', 'bin', 'classify8.exe'), outp, inp], capture_output=True, text=True, check=True)
        inv = {}
        for line in open(outp):
            t = line.split()
            if 'src' in t:
                ln = int(t[t.index('src') + 1].rsplit(':', 1)[1])
                inv[ln] = t[0]
        # classify8 lists each invariant once (its first input line); map every key through its line's invariant
        b3, b4, lines_of = set(), set(), {}
        for i, (key, n4) in enumerate(meta, 1):
            if i in inv:
                lines_of.setdefault(inv[i], []).append(i)
        name_of_line = {}
        for name, lines in lines_of.items():
            for ln in lines:
                name_of_line[ln] = name
        # lines whose invariant repeats an earlier one aren't listed by classify8: name them by a run on their own
        for i, (key, n4) in enumerate(meta, 1):
            if i not in name_of_line:
                one_in, one_out = os.path.join(work, 'one.txt'), os.path.join(work, 'one_cls.txt')
                open(one_in, 'w').write(luts[i - 1] + '\n')
                subprocess.run([R('runs', 'bin', 'classify8.exe'), one_out, one_in], capture_output=True, text=True, check=True)
                name_of_line[i] = open(one_out).read().split()[0]
            (b4 if n4 == 4 else b3).add(name_of_line[i])
        a3, a4 = three.get(orbit, set()), four.get(orbit, set())
        same = (b3 == a3) and (b4 == a4)
        allok &= same
        print('class %d / %s: %s. three rank-4: B %d, A %d, common %d; four: B %d, A %d, common %d (B keys %d)' % (
            c, orbit, 'AGREE' if same else 'DIFFER', len(b3), len(a3), len(b3 & a3), len(b4), len(a4), len(b4 & a4), len(meta)))
        for name in sorted(b3 - a3): print('   three only in B:', name)
        for name in sorted(a3 - b3): print('   three only in A:', name)
        for name in sorted(b4 - a4): print('   four only in B:', name)
        for name in sorted(a4 - b4): print('   four only in A:', name)
    print('ALL COMPARED CLASSES AGREE' if allok else 'SOMETHING DIFFERS')


if __name__ == '__main__':
    main()
