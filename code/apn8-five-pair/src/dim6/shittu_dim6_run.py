"""Runs of runs/bin/shittu_dim6_cols.exe over lists of spaces, and the summary of what they found.

    python apn/shittu_dim6_run.py reps [THREADS]        both searches on the three G0-orbit representatives and the
                                                        paper's eight spaces, into runs/shittu/dim6/reps.txt
    python apn/shittu_dim6_run.py all M|P [THREADS [STRIDE]]
                                                        the 12288 six-spaces through A0 (the list of shittu_dim6_enum),
                                                        every STRIDE-th of them, into runs/shittu/dim6/all_M.txt or
                                                        all_P.txt. Resumable: whole lines already there are kept, so a
                                                        later run with a smaller stride fills in. Meant for the share
                                                        runner; THREADS defaults to what its gate allows now.
    python apn/shittu_dim6_run.py hyper [THREADS]       the 63 hyperplanes of each G0-orbit representative, both
                                                        searches, into runs/shittu/dim6/hyper.txt (a control: some
                                                        carry first sides, and every witness is checked again here)
    python apn/shittu_dim6_run.py summary               reads those files: which spaces each search answered, the
                                                        answers, the single-column histograms by orbit beside the
                                                        paper's logs

Claude Opus 5.5, 2026-12-08, for Rowen."""
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shittu_dim6_common as c

OUTDIR = os.path.join('runs', 'shittu', 'dim6')
EXE = os.path.join('runs', 'bin', 'shittu_dim6_cols.exe')
LIST = os.path.join(OUTDIR, 'spaces_through_A0.txt')
PAPER_LOGS = os.path.join('runs', 'papers', 'shittu', 'record', 'v1.2.0-extracted', 'apn8-ccz-quadratic-nonexistence-v1.2.0', 'logs')
PAPER_FIRST3 = (0x0201, 0x0025, 0x0410)
PAPER_REST = [(0x0818, 0x1100, 0x2180), (0x0819, 0x1101, 0x21c4), (0x081a, 0x1101, 0x2185), (0x081b, 0x1100, 0x21c1),
              (0x081c, 0x1145, 0x21c1), (0x081d, 0x1144, 0x2185), (0x081e, 0x1144, 0x21c4), (0x081f, 0x1145, 0x2180)]


def threads_now():
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools', 'share'))
        import gate
        return max(1, int(gate.cpu_threads()))
    except Exception:
        return 1


def parse(path, mode):
    """Whole result lines of one mode: index -> dict of fields."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path) as fh:
        for line in fh:
            if not line.endswith(' .\n'):
                continue
            parts = [p.strip() for p in line[:-3].split('|')]
            head = parts[0].split()
            if len(head) != 2 or head[1] != mode:
                continue
            rec = {'basis': tuple(int(t, 16) for t in parts[1].split()), 'verdict': parts[-1]}
            for p in parts[2:-1]:
                tag = ''
                if p[:2] in ('P:', 'M:'):
                    tag, p = p[0] + '_', p[2:]
                for kv in p.split():
                    k, v = kv.split('=')
                    rec[tag + k] = v
            out[int(head[0])] = rec
    return out


def paper_hist(name):
    """The histograms of zero-set sizes in one of the paper's logs: a list, one dict per subspace."""
    out = []
    with open(os.path.join(PAPER_LOGS, name)) as fh:
        for line in fh:
            m = re.match(r'=== Subspace #\d+: TOTAL injective-on-Z\^c matrices = (\d+)', line)
            if m:
                out.append({'total': int(m.group(1)), 'hist': {}})
            m = re.match(r'\s*\|Z\| =\s*(\d+): (\d+)', line)
            if m:
                out[-1]['hist'][int(m.group(1))] = int(m.group(2))
    return out


def orbit_reps():
    reps = []
    with open(os.path.join(OUTDIR, 'orbit_reps.txt')) as fh:
        for line in fh:
            if not line.startswith('#'):
                reps.append((line.split('|')[0].split(), tuple(int(t, 16) for t in line.split('|')[1].split())))
    return reps


def reps(threads):
    names, lst = [], os.path.join(OUTDIR, 'reps_list.txt')
    with open(lst, 'w') as fh:
        for head, basis in orbit_reps():
            names.append(f'representative of G0-orbit {head[0]} (class {head[1]}, {head[2]} spaces, radicals {head[4]})')
            fh.write(' '.join('%04x' % f for f in basis) + '\n')
        for n, rest in enumerate(PAPER_REST):
            names.append(f'Table B.1, row {n + 1}')
            fh.write(' '.join('%04x' % f for f in PAPER_FIRST3 + rest) + '\n')
    out = os.path.join(OUTDIR, 'reps.txt')
    if os.path.exists(out):
        os.remove(out)                           # eleven spaces: always computed afresh
    rc = subprocess.run([EXE, 'MP', lst, out, str(threads)], stdout=subprocess.DEVNULL).returncode
    r = parse(out, 'MP')
    bad = rc
    for i, name in enumerate(names):
        v = r.get(i)
        if v is None:
            print(f'{name}: NO RESULT')
            bad += 1
            continue
        print(f'{name}: {" ".join("%04x" % f for f in v["basis"])}')
        print(f'   pattern space 2^{v["rank"]}; columns of pattern zero 2^{v["kernel"]}')
        print(f'   search P: columns injective off their zero set {v["P_single"]} (with empty zero set {v["P_empty"]}); by number of zero forms {v["P_hist"]}')
        print(f'             partners sought for the {v["P_tested"]} with at most 21 zero forms (largest partner space 2^{v["P_maxpartnerdim"]}): pairs {v["P_pairs"]}')
        print(f'   search M: {v["M_nodes"]} nodes; injective u with every form still nonzero {v["M_leaves"]} (solution spaces 2^dim: {v["M_leafdims"]}); pairs {v["M_pairs"]}')
        print(f'   -> {v["verdict"]}')
        bad += v['verdict'] != 'none'
    print('reps: ' + ('no first side over any of them, by both searches' if not bad else 'SOMETHING OTHER THAN none'))
    return 1 if bad else 0


def summary():
    spaces = c.read_spaces(LIST)
    keys = [c.echelon(b) for b in spaces]
    # orbit of every space under the generators of G0 (as in shittu_dim6_spaces)
    index = {k: i for i, k in enumerate(keys)}
    imgs = [c.form_images(g) for g in c.g0_generators()]
    orbit = [-1] * len(keys)
    norb = 0
    for i in range(len(keys)):
        if orbit[i] >= 0:
            continue
        orbit[i] = norb
        stack = [i]
        while stack:
            j = stack.pop()
            for im in imgs:
                t = index[c.act_space(im, keys[j])]
                if orbit[t] < 0:
                    orbit[t] = norb
                    stack.append(t)
        norb += 1
    sizes = Counter(orbit)
    fails, notes = [], []
    res = {m: parse(os.path.join(OUTDIR, f'all_{m}.txt'), m) for m in 'MP'}
    for m in 'MP':
        r = res[m]
        wrong = [i for i in r if i >= len(spaces) or c.echelon(r[i]['basis']) != keys[i]]
        cover = Counter(orbit[i] for i in r if i < len(spaces))
        print(f'search {m}: {len(r)} of {len(spaces)} spaces answered (by orbit: ' + ', '.join(f'{cover[o]} of {sizes[o]}' for o in sorted(sizes)) + ')'
              + (f'; {len(wrong)} LINES WITH OTHER FORMS' if wrong else ''))
        if wrong:
            fails.append(f'{m}: lines with other forms')
        if len(r) < len(spaces):
            notes.append(f'{m} answered {len(r)} of {len(spaces)}')
        verdicts = Counter(v['verdict'].split()[0] for v in r.values())
        print(f'   verdicts: {dict(verdicts)}')
        if r and set(verdicts) != {'none'}:
            fails.append(f'{m}: a verdict other than none')
        if any(v.get('d') != '6' or v.get('forms') != '63' or v.get('vectors') != '63' or v.get('rank') != '30' or v.get('kernel') != '6' for v in r.values()):
            fails.append(f'{m}: a space with other dimensions')
        elif r:
            print('   every space: 63 forms, 63 vectors, pattern space of dimension 30, 6 dimensions of columns of pattern zero')
    paper = {'60x1+1x3': paper_hist('02_dim6_exhaust_non_alt3.log'), '21x3': paper_hist('03_dim6_exhaust_alt3.log')}
    print("the paper's logs: " + '; '.join(f'{name}: {len(v)} subspaces with total {sorted(set(x["total"] for x in v))}' for name, v in paper.items()))
    by_orbit = defaultdict(Counter)
    for i, v in res['P'].items():
        by_orbit[orbit[i]][(v['P_single'], v['P_empty'], v['P_hist'], v['P_tested'], v['P_maxpartnerdim'], v['P_pairs'])] += 1
    for o in sorted(by_orbit):
        print(f'orbit of {sizes[o]} spaces, search P: {len(by_orbit[o])} different result(s)')
        for (single, empty, hist, tested, mx, pairs), n in by_orbit[o].items():
            h = {int(a): int(b) for a, b in (t.split(':') for t in hist.split(','))}
            which = [name for name, v in paper.items() if all(x['total'] == int(single) and x['hist'] == h for x in v)]
            print(f'   {n} spaces: columns injective off their zero set {single}, with empty zero set {empty}; partners sought for {tested} '
                  f'(largest partner space 2^{mx}); pairs {pairs}; histogram equal to the paper\'s for: {which or "NEITHER"}')
            if not which or pairs != '0' or empty != '0':
                fails.append('P: histogram or pairs')
        if len(by_orbit[o]) != 1:
            fails.append('P: results differ inside an orbit')
    by_orbit = defaultdict(Counter)
    nodes = defaultdict(list)
    for i, v in res['M'].items():
        by_orbit[orbit[i]][(v['M_leaves'], v['M_leafdims'], v['M_pairs'])] += 1
        nodes[orbit[i]].append(int(v['M_nodes']))
    for o in sorted(by_orbit):
        print(f'orbit of {sizes[o]} spaces, search M: nodes {min(nodes[o])} to {max(nodes[o])}')
        for (leaves, dims, pairs), n in by_orbit[o].items():
            print(f'   {n} spaces: injective u with every form still nonzero: {leaves} (solution spaces 2^dim: {dims}); pairs {pairs}')
            if pairs != '0':
                fails.append('M: pairs')
    if fails:
        print('SUMMARY: PROBLEMS: ' + '; '.join(sorted(set(fails))))
    else:
        print('SUMMARY: no first side over any space answered' + ('; INCOMPLETE: ' + ', '.join(notes) if notes else f': all {len(spaces)}, by both searches'))
    return 1 if fails else 0


def hyper(threads):
    import shittu_dim6_columns as col
    lst = os.path.join(OUTDIR, 'hyper_list.txt')
    owner = []
    with open(lst, 'w') as fh:
        for head, basis in orbit_reps():
            H = c.span(basis)
            # the 63 hyperplanes: kernels of the nonzero functionals on the coordinates of H
            for phi in range(1, 64):
                members = [H[v] for v in range(64) if bin(v & phi).count('1') % 2 == 0]
                hb = c.echelon(members)
                assert len(hb) == 5
                fh.write(' '.join('%04x' % f for f in hb) + '\n')
                owner.append(head)
    out = os.path.join(OUTDIR, 'hyper.txt')
    if os.path.exists(out):
        os.remove(out)
    rc = subprocess.run([EXE, 'MP', lst, out, str(threads)], stdout=subprocess.DEVNULL).returncode
    r = parse(out, 'MP')
    bad = 0
    tally = defaultdict(Counter)
    for i, head in enumerate(owner):
        v = r[i]
        found = v['verdict'].startswith('FIRST SIDE')
        if found:
            w = v['verdict'].split()
            P = col.Problem(v['basis'])
            okw = w[-1] == 'checked' and col.is_first_side(P, col.matrices(P, int(w[3], 16), int(w[4], 16)))
            bad += not okw
        m_found = int(v['M_pairs']) > 0
        p_found = int(v['P_pairs']) > 0
        bad += m_found != p_found
        tally[(head[0], head[1], head[4])][(found, v['P_single'])] += 1
    for (o, cl, mult), t in sorted(tally.items()):
        print(f'hyperplanes of the representative of G0-orbit {o} (class {cl}, radicals {mult}):')
        for (found, single), n in sorted(t.items(), key=str):
            print(f'   {n} hyperplanes: {"a first side on the 31 forms (both searches; each witness checked from the definition here)" if found else "no first side (both searches)"}; '
                  f'single columns injective off their zero set {single}')
    print('hyperplanes: ' + ('the two searches agree everywhere and every witness passes the definition' if not bad and rc == 0 else f'{bad} PROBLEMS, exit {rc}'))
    return 1 if bad or rc else 0


def main():
    a = sys.argv[1:]
    if a and a[0] == 'all' and len(a) >= 2 and a[1] in ('M', 'P'):
        threads = int(a[2]) if len(a) > 2 else threads_now()
        stride = int(a[3]) if len(a) > 3 else 1
        print(f'search {a[1]} over {LIST}, every {stride}-th space, with {threads} threads', flush=True)
        rc = subprocess.run([EXE, a[1], LIST, os.path.join(OUTDIR, f'all_{a[1]}.txt'), str(threads), '0', '-1', str(stride)]).returncode
        sys.exit(rc)
    if a and a[0] == 'reps':
        sys.exit(reps(int(a[1]) if len(a) > 1 else threads_now()))
    if a and a[0] == 'hyper':
        sys.exit(hyper(int(a[1]) if len(a) > 1 else threads_now()))
    if a and a[0] == 'summary':
        sys.exit(summary())
    print(__doc__)


if __name__ == '__main__':
    main()
