"""The run of shittu440.cpp over every first side and P: one process per (side, P(b_1), P(b_2)), as many at once as the
share runner's gate allows (at most WORKERS). Whole result lines are appended to runs/shittu/p440/results.txt; a rerun
skips what is there. Anything else a process prints (a HIT, an internal check that failed) goes to notes.txt, and the
job ends with exit 1 if there was any.

    python apn/shittu440_run.py run EXE WORKERS SIDE[-SIDE] ...     sides are line numbers (from 0) of sides.txt
    python apn/shittu440_run.py summary [EXE]           with EXE: also whether every piece of every side is there
With P440_ORBITS=1 in the environment, only the least P of each orbit under the side's symmetries, into orbits.txt.
Rowen (Claude Opus 5.5), 2026-12-11."""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'runs', 'shittu', 'p440')
ORBITS = bool(os.environ.get('P440_ORBITS'))      # one P of each orbit: its own results file
RES, NOTES = os.path.join(DIR, 'orbits.txt' if ORBITS else 'results.txt'), os.path.join(DIR, 'notes.txt')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'share'))
NOWIN = 0x08000000


def results():
    out = {}
    if os.path.exists(RES):
        for line in open(RES):
            if line.endswith(' .\n') and ' valid ' in line:
                t = line.split()
                out[(int(t[0]), int(t[1]), int(t[2]))] = line
    return out


def fields(line):
    """side, P0, P1, valid, then per branch the numbers by name, and the seconds"""
    parts = [x.strip() for x in line.split('|')]
    t = parts[0].split()
    d = dict(side=int(t[0]), valid=int(t[4]))
    for x in parts[1:4]:
        w = x.split()
        d[w[0]] = {w[i]: int(w[i + 1]) for i in range(1, len(w), 2)}
    d['s'] = float(parts[4].split()[0])
    return d


def listing(exe, side):
    o = subprocess.run([exe, 'list', str(side)], cwd=ROOT, capture_output=True, text=True, check=True, creationflags=NOWIN).stdout
    return [tuple(int(x) for x in l.split()) for l in o.splitlines()]


def run(exe, workers, sides):
    import gate
    exe = os.path.join(ROOT, exe)
    done = results()
    tasks = []
    for s in sides:
        tasks += [(s, p0, p1) for p0, p1, n in listing(exe, s)]
    todo = [t for t in tasks if t not in done]
    print(f'{len(tasks)} pieces, {len(todo)} to do', flush=True)
    running, notes, t0, n0 = {}, 0, time.time(), len(todo)
    i = 0
    last = time.time()
    with open(RES, 'a') as out:
        while i < len(todo) or running:
            try:
                cap = max(1, min(workers, int(gate.cpu_threads())))
            except Exception:
                cap = 1
            while i < len(todo) and len(running) < cap:
                t = todo[i]
                i += 1
                running[t] = subprocess.Popen([exe, 'run'] + [str(x) for x in t], cwd=ROOT, stdout=subprocess.PIPE,
                                              stderr=subprocess.STDOUT, text=True, creationflags=NOWIN)
            for t, p in list(running.items()):
                if p.poll() is None:
                    continue
                o = p.stdout.read()
                del running[t]
                good = [l for l in o.splitlines() if l.endswith(' .') and ' valid ' in l]
                rest = [l for l in o.splitlines() if l not in good]
                if p.returncode or len(good) != 1 or rest:
                    notes += 1
                    with open(NOTES, 'a') as f:
                        f.write(f'{t} exit {p.returncode}\n{o}\n')
                    print(f'NOTE {t} exit {p.returncode}: {o[:500]}', flush=True)
                if p.returncode == 0 and len(good) == 1:
                    out.write(good[0] + '\n')
                    out.flush()
            if time.time() - last > 600:
                last = time.time()
                print(f'  {i - len(running)} of {n0} in {time.time() - t0:.0f} s, {len(running)} at once', flush=True)
            time.sleep(0.05)
    print(f'finished in {time.time() - t0:.0f} s', flush=True)
    summary()
    if notes:
        sys.exit(1)


def summary(exe=None):
    by = {}
    for line in results().values():
        d = fields(line)
        b = by.setdefault(d['side'], dict(pieces=0, valid=0, s=0.0))
        b['pieces'] += 1; b['valid'] += d['valid']; b['s'] += d['s']
        for k in ('b0', 'b1', 'b2'):
            e = b.setdefault(k, {})
            for n, v in d[k].items():
                e[n] = e.get(n, 0) + v
    tot = 0
    for s in sorted(by):
        b = by[s]
        print(f'side {s}: {b["pieces"]} pieces, valid P {b["valid"]}, {b["s"] / 3600:.2f} core-hours')
        for k in ('b0', 'b1', 'b2'):
            if b[k].get('runs'):
                print('   ' + {'b0': 'zero/zero', 'b1': 'alt3/zero', 'b2': 'alt3/alt3'}[k] + ': ' +
                      ', '.join(f'{n} {v}' for n, v in b[k].items()))
                tot += b[k]['spaces']
    print(f'second sides found in all: {tot}')
    if os.path.exists(NOTES):
        print('there are notes: ' + NOTES)
    if exe:
        # the pieces the program lists against the result lines, with each piece's count of P (after Fable's
        # complete.py, review 12-11)
        res, bad = results(), 0
        for s in range(len(open(os.path.join(DIR, 'sides.txt')).read().splitlines())):
            want = {(s, p0, p1): n for p0, p1, n in listing(os.path.join(ROOT, exe), s)}
            have = {k: fields(v)['valid'] for k, v in res.items() if k[0] == s}
            miss, extra = set(want) - set(have), set(have) - set(want)
            diff = [k for k in want if k in have and want[k] != have[k]]
            if miss or extra or diff:
                print(f'side {s}: {len(want)} pieces listed, missing {len(miss)}, extra {len(extra)}, count differs {len(diff)}')
            bad += len(miss) + len(extra) + len(diff)
        print('complete: ' + ('every piece of every side, each with its count of P' if not bad else f'NO, {bad} problems'))


if __name__ == '__main__':
    if sys.argv[1] == 'summary':
        summary(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        sides = []
        for a in sys.argv[4:]:
            lo, _, hi = a.partition('-')
            sides += range(int(lo), int(hi or lo) + 1)
        run(sys.argv[2], int(sys.argv[3]), sides)
