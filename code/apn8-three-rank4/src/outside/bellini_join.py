"""bellini_join.py: the scan of Bellini's class database (scan_luts on its n8/luts/*.tsv) joined with the database's
own class list, and the 235 tables of this note looked up in his symmetric search's list.

Reads his files (github.com/peacker/quadratic-apn-classes-n8-n10 and github.com/peacker/apn8-quadratic-classes, as
cloned); writes none of them and runs none of his code. Standard library only.

  python bellini_join.py pack <full scan output> <packed file>
        the scan's per-class file ('<key> r2 . r4 . r6 . r8 . apn . quad .', 2,004,969 lines) as the list this
        bundle carries: '<key> <r4>' for the classes with a rank-4 component; checks that every line is quadratic,
        APN and without a rank-2 component, and prints the totals
  python bellini_join.py join <n8 folder of the class database> <packed or full scan output> <known235-keys.tsv>
                              <symmetric folder of apn8-quadratic-classes>
        classes per source and in no other source (his n8/report.md, recounted); the classes of source bellini26
        by the other sources that hold them and by number of rank-4 components; the 235 tables' keys in his list
        of classes with a linear self-equivalence, with the group orders of that list; and, if estimate/numbers.tex
        is beside the symmetric folder, the paper's numbers of draws as that file gives them

Written for this bundle by a separate Claude Opus 5.5 instance, for Rowen, 2026-12-07 (the page's numbers came from
one-off scripts that were not kept; this recomputes them).
"""
import collections, os, re, sys


def read_scan(path):
    """{key: r4} for the classes with a rank-4 component, and the number of lines if the file is the full output"""
    r4, total = {}, 0
    full = None
    for line in open(path):
        t = line.split()
        if not t:
            continue
        if full is None:
            full = len(t) > 2
        if full:
            assert t[1] == 'r2' and t[3] == 'r4' and t[9] == 'apn' and t[11] == 'quad', line
            assert t[2] == '0' and t[10] == '1' and t[12] == '1', 'a rank-2 component, or not APN, or not quadratic: ' + line
            total += 1
            if t[4] != '0':
                r4[t[0]] = int(t[4])
        else:
            assert len(t) == 2 and t[1] in ('1', '2'), line
            r4[t[0]] = int(t[1])
    return r4, (total if full else None)


def pack(src, dst):
    r4, total = read_scan(src)
    with open(dst, 'w', newline='\n') as out:
        for k in sorted(r4):
            out.write('%s %d\n' % (k, r4[k]))
    n = collections.Counter(r4.values())
    print('%d classes scanned, all quadratic and APN, none with a rank-2 component; rank-4 components 0 / 1 / 2: %d / %d / %d; '
          '%d lines written' % (total, total - len(r4), n[1], n[2], len(r4)))
    assert set(n) <= {1, 2}


def join(n8, scan, known, sym):
    r4, total = read_scan(scan)
    per, alone = collections.Counter(), collections.Counter()
    b26 = collections.Counter()          # (other sources, r4) -> classes
    seen_b26 = set()
    nclasses = 0
    src_of = {}
    want = set()
    rows = [l.rstrip('\n').split('\t') for l in open(known)][1:]
    want = {r[3] for r in rows}
    for x in '0123456789abcdef':
        with open(os.path.join(n8, 'classes', 'part_%s.tsv' % x)) as f:
            assert f.readline().rstrip('\n') == 'inv\tM\tstatus\tsources'
            for line in f:
                key, m, status, sources = line.rstrip('\n').split('\t')
                assert key[0] == x
                nclasses += 1
                ss = sources.split(',')
                for s in ss:
                    per[s] += 1
                if len(ss) == 1:
                    alone[ss[0]] += 1
                if 'bellini26' in ss:
                    seen_b26.add(key)
                    b26[(','.join(s for s in ss if s != 'bellini26'), r4.get(key, 0))] += 1
                if key in want:
                    src_of[key] = sources
    print('classes in the database: %d, in %d sources' % (nclasses, len(per)))
    for s in sorted(per):
        print('  %-16s %9d classes, %9d in no other source' % (s, per[s], alone[s]))
    nb = len(seen_b26)
    print('classes with source bellini26: %d (%s)' % (nb, 'the scan read %d tables' % total if total is not None
                                                      else 'the packed list does not say how many tables the scan read: its log does'))
    assert total in (None, nb), 'the scan and the class list disagree on how many classes bellini26 has'
    missing = [k for k in r4 if k not in seen_b26]
    assert not missing, 'keys of the scan that are not classes of bellini26: %s' % missing[:3]
    others = sorted({o for o, _ in b26})
    for o in others:
        c = [b26[(o, k)] for k in (0, 1, 2)]
        print('  %-28s %9d; rank-4 components 0 / 1 / 2: %d / %d / %d' % (
            'in no other source:' if not o else 'also in %s:' % o, sum(c), c[0], c[1], c[2]))
    c = [sum(v for (o, k), v in b26.items() if k == kk) for kk in (0, 1, 2)]
    print('  %-28s %9d; rank-4 components 0 / 1 / 2: %d / %d / %d' % ('all:', sum(c), c[0], c[1], c[2]))
    assert max(k for _, k in b26) <= 2

    # the 235 tables
    print('the %d tables of %s: %d distinct keys, %d of them classes of the database' % (len(rows), os.path.basename(known), len(want), len(src_of)))
    bysrc = collections.Counter((r[0], r[2], src_of.get(r[3], 'absent')) for r in rows)
    for (lst, n4, s), n in sorted(bysrc.items()):
        print('  %s, %s rank-4 components: %d tables, sources in the database: %s' % (lst, n4, n, s))
    orders = [int(l.split()[2]) for l in open(os.path.join(sym, 'symmetric_group_orders.txt'))]
    symkeys = [l.split('\t')[4] for l in open(os.path.join(sym, 'results', 'symmetric_classes_bgp26.tsv'))]
    assert len(orders) == len(symkeys) == len(set(symkeys)), (len(orders), len(symkeys), len(set(symkeys)))
    gord = dict(zip(symkeys, orders))
    print('his list of classes with a linear self-equivalence of prime order: %d classes, each with its group order' % len(symkeys))
    for lst, n4 in sorted({(r[0], r[2]) for r in rows}):
        mine = [r for r in rows if (r[0], r[2]) == (lst, n4)]
        inl = [r for r in mine if r[3] in gord]
        o = collections.Counter(gord[r[3]] for r in inl)
        print('  %s, %s rank-4 components: %d of %d in the list%s' % (lst, n4, len(inl), len(mine),
              '; group order ' + ', '.join('%d: %d' % kv for kv in sorted(o.items())) if o else ''))
    # the paper's numbers as his repository gives them (estimate/numbers.tex, LaTeX macros written by his make_numbers.py)
    nt = os.path.join(os.path.dirname(os.path.normpath(sym)), 'estimate', 'numbers.tex')
    if os.path.exists(nt):
        num = {}
        for line in open(nt, encoding='utf-8'):
            m = re.match(r'\\newcommand\{\\(\w+)\}\{(.*)\}\s*$', line)
            if m:
                v = m.group(2)
                if v.startswith('\\prov{') and v.endswith('}'):
                    v = v[6:-1]
                num[m.group(1)] = v.replace('{,}', ',')
        keys = ('nFairDraws', 'nOutPDraws', 'pubFound', 'pubDrawsPerOut', 'nFairOut', 'nUniOutDistinct', 'uniDrawsPerOut')
        print('his numbers file (estimate/numbers.tex), macros as named there: ' + '; '.join('%s %s' % (k, num[k]) for k in keys))
        draws = int(num['nFairDraws'].replace(',', ''))
        print('  %s draws over the %d classes of the database: %.1f a class' % (num['nFairDraws'], nclasses, draws / nclasses))


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'pack':
        pack(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 6 and sys.argv[1] == 'join':
        join(*sys.argv[2:6])
    else:
        print(__doc__)
