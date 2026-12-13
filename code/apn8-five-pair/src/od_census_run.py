"""The ortho-derivative census (apn/od_census.cpp) over every known class of quadratic APN functions on F_2^8, and
its comparison with the M values of Bellini's database.

  run     three passes of runs/bin/od_census.exe, outputs and logs in runs/shittu/census/:
            bgp       Baudrin, Galissant and Perrin's database (runs/r3b/bgp_quad.bin, 3,812,324 rows)
            bellini   the 2,004,969 lookup tables of Bellini's database (n8/luts/*.tsv, through stdin)
            langevin  Langevin's file, all 11,888,039 functions (gunzipped through stdin)
          Between them these hold a function of every one of the 5,813,648 known classes.
  check   against n8/classes/part_*.tsv (key, M, status, sources): the keys with M >= 4 among the classes with a
          table are the keys the census reports, and the census's histogram of M over each of the first two inputs
          is the database's over the same classes (for the first: the classes with a source other than bellini26
          and langevin25).
Rowen (Claude Opus 5.5), 2026-12-08."""
import glob, gzip, os, re, subprocess, sys, time

EXE = 'runs/bin/od_census.exe'
OUT = 'runs/shittu/census'
DB = 'runs/bellini8/quadratic-apn-classes-n8-n10/n8'
LANGEVIN = 'runs/known/langevin/apn-11888039-may-2025-8.txt.gz'


def feed(name, chunks):
    """Run the census on lines sent through stdin; stdout goes to <name>.log."""
    t0 = time.time()
    with open(f'{OUT}/{name}.log', 'w') as log:
        p = subprocess.Popen([EXE, f'{OUT}/{name}.txt', '-'], stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
        for c in chunks:
            p.stdin.write(c)
        p.stdin.close()
        rc = p.wait()
    print(f'{name}: exit {rc}, {time.time() - t0:.0f} s; ' + open(f'{OUT}/{name}.log').read().strip().splitlines()[-1], flush=True)
    return rc


def luts():
    for path in sorted(glob.glob(f'{DB}/luts/*.tsv')):
        with open(path, 'rb') as f:
            yield f.read()


def langevin():
    with gzip.open(LANGEVIN, 'rb') as f:
        while True:
            b = f.read(1 << 24)
            if not b:
                return
            yield b


def run():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    with open(f'{OUT}/bgp.log', 'w') as log:
        rc = subprocess.run([EXE, f'{OUT}/bgp.txt', 'runs/r3b/bgp_quad.bin'], stdout=log, stderr=subprocess.STDOUT).returncode
    print(f'bgp: exit {rc}, {time.time() - t0:.0f} s; ' + open(f'{OUT}/bgp.log').read().strip().splitlines()[-1], flush=True)
    rc |= feed('bellini', luts())
    rc |= feed('langevin', langevin())
    sys.exit(rc)


def hist_of(log):
    m = re.search(r'^ALL: functions (\d+) bad (\d+) not-quadratic (\d+) not-APN (\d+) \| M:((?: \d+: \d+)+)', open(log).read(), re.M)
    return int(m.group(1)), {int(a): int(b) for a, b in re.findall(r'(\d+): (\d+)', m.group(5))}, [int(m.group(i)) for i in (2, 3, 4)]


def check():
    db_m, with_table, published = {}, set(), {}
    for path in sorted(glob.glob(f'{DB}/classes/part_*.tsv')):
        for line in open(path):
            t = line.rstrip('\n').split('\t')
            if t[0] == 'inv':
                continue
            key, m, src = t[0], int(t[1]), set(t[3].split(','))
            db_m[key] = m
            if 'bellini26' in src:
                with_table.add(key)
            if src - {'bellini26', 'langevin25'}:
                published[m] = published.get(m, 0) + 1
    print(f'database: {len(db_m)} classes, {len(with_table)} with a table; M over all: '
          + ', '.join(f'{m}: {sum(v == m for v in db_m.values())}' for m in sorted(set(db_m.values()))))
    ok = True
    # the tables: key by key
    n, hist, odd = hist_of(f'{OUT}/bellini.log')
    mine = {}
    for line in open(f'{OUT}/bellini.txt'):
        t = line.split()
        if len(t) > 2 and t[1] == 'M':
            mine[t[0]] = int(t[2])
    want = {k: db_m[k] for k in with_table if db_m[k] >= 4}
    same = mine == want
    dbh = {}
    for k in with_table:
        dbh[db_m[k]] = dbh.get(db_m[k], 0) + 1
    print(f'tables: census {n} functions (bad, not quadratic, not APN: {odd}), M {dict(sorted(hist.items()))}; database M over the '
          f'classes with a table {dict(sorted(dbh.items()))}; keys with M >= 4: census {len(mine)}, database {len(want)}, '
          + ('the same keys with the same M' if same else 'DIFFERENT'))
    ok &= same and n == len(with_table) and hist == dbh and not any(odd)
    # the published classes: by count
    n, hist, odd = hist_of(f'{OUT}/bgp.log')
    print(f'[8]: census {n} functions (bad, not quadratic, not APN: {odd}), M {dict(sorted(hist.items()))}; database M over the '
          f'classes with a source other than bellini26 and langevin25 {dict(sorted(published.items()))} '
          + ('(the same)' if hist == published else '(DIFFERENT)'))
    ok &= hist == published and not any(odd)
    n, hist, odd = hist_of(f'{OUT}/langevin.log')
    print(f'Langevin: census {n} functions (bad, not quadratic, not APN: {odd}), M {dict(sorted(hist.items()))}')
    ok &= not any(odd) and max(hist) <= 4
    for name in ('bgp', 'bellini', 'langevin'):
        last = open(f'{OUT}/{name}.log').read().strip().splitlines()[-1]
        print(f'  {name}: ' + last[last.index('| with a subspace W'):])
        ok &= 'with a subspace W of dim 5: 0, dim 6: 0' in last and 'dim 5: 0, dim 6: 0 | with two complementary: 0' in last
    print('CENSUS AGREES WITH THE DATABASE; NO SUBSPACE OF DIMENSION 5 OR 6, NO TWO COMPLEMENTARY PAIRS' if ok else 'SOMETHING DIFFERS: READ ABOVE')


if __name__ == '__main__':
    {'run': run, 'check': check}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
