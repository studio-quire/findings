# Re-runs for the bundle findings/code/apn8-three-rank4, from its unpacked copy (runs/bundle-r3/U: unpack.py's
# layout, programs built from the bundle's sources by build.cmd into U/runs/bin). Each group writes a log to
# runs/bundle-r3/rerun/<group>.log (copied to the bundle's logs/rerun/). Steps are skipped when their marker exists,
# so an evicted job goes on where it stopped.
#   python runs/bundle-r3/rerun.py <group> [<group> ...]
import collections, filecmp, os, random, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
U = os.path.join(HERE, 'U')
RR = os.path.join(U, 'rr')
LOGS = os.path.join(HERE, 'rerun')
VENV = os.path.join(ROOT, 'runs', 'venv', 'Scripts', 'python.exe')
PY = sys.executable
os.makedirs(RR, exist_ok=True); os.makedirs(LOGS, exist_ok=True)
os.chdir(U)
BIN = 'runs\\bin\\'
ORBITS = [('0 0 0', '0_0_0'), ('0 0 1', '0_0_1'), ('0 0 6', '0_0_6'), ('0 1 2', '0_1_2'), ('0 1 6', '0_1_6'), ('0 1 12', '0_1_12'), ('0 6 9', '0_6_9')]


class Log:
    def __init__(self, group):
        self.group = group
        self.path = os.path.join(LOGS, group + '.log')
        self.f = open(self.path, 'a', encoding='utf-8', newline='\n')

    def w(self, s=''):
        self.f.write(s + '\n'); self.f.flush()
        print(s, flush=True)

    def done(self, step):
        return os.path.exists(os.path.join(RR, '%s.%s.done' % (self.group, step)))

    def mark(self, step):
        open(os.path.join(RR, '%s.%s.done' % (self.group, step)), 'w').close()


def shown(cmd):
    return ' '.join(('python' if c in (PY, VENV) else c) for c in cmd)


def run(L, cmd, out=None, show=40, env=None, note=''):
    """Run cmd from U. Its stdout goes to the file out (then only a summary is logged) or into the log."""
    L.w('# command: ' + shown(cmd) + (' > ' + out if out else '') + note)
    t0 = time.time()
    e = dict(os.environ); e.update(env or {})
    if out:
        with open(out, 'wb') as f:
            p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env=e)
        text = None
    else:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=e)
        text = p.stdout.decode('utf-8', 'replace').replace('\r\n', '\n')
        lines = text.rstrip('\n').split('\n') if text.strip() else []
        if len(lines) <= show:
            for l in lines: L.w(l)
        else:
            for l in lines[:show // 2]: L.w(l)
            L.w('... (%d lines in all) ...' % len(lines))
            for l in lines[-show // 2:]: L.w(l)
    L.w('# exit %d, %.0f s' % (p.returncode, time.time() - t0))
    return p.returncode, text


def norm(path):
    return open(path, 'rb').read().replace(b'\r\n', b'\n')


def same(L, new, old, what=None):
    a, b = norm(new), norm(old)
    ok = a == b
    L.w('# result: %s %s %s (%d bytes)' % (new, 'equals' if ok else 'DIFFERS FROM', what or old, len(a)))
    if not ok:
        la, lb = a.split(b'\n'), b.split(b'\n')
        nd = sum(1 for x, y in zip(la, lb) if x != y) + abs(len(la) - len(lb))
        L.w('#   %d and %d lines, %d differ; first: %r / %r' % (len(la), len(lb), nd,
            next((x for x, y in zip(la, lb) if x != y), b'')[:200], next((y for x, y in zip(la, lb) if x != y), b'')[:200]))
    return ok


def job_lines(job):
    """the program's lines of a job log (the runner's own lines dropped)"""
    p = os.path.join(ROOT, 'findings', 'code', 'apn8-three-rank4', 'logs', job + '.log')
    return [l.rstrip('\n') for l in open(p, encoding='utf-8', errors='replace') if l.strip() and not l.startswith('[runner')]


# ------------------------------------------------------------------------------------------------------------------
def setup():
    L = Log('setup')
    if not L.done('orbits3'):
        rc, text = run(L, [BIN + 'r3k.exe', 'orbits3', 'rr\\orbits3.txt'])
        same(L, 'rr\\orbits3.txt', 'runs\\r3\\orbits3.txt')
        ok = [l for l in text.split('\n') if l.strip()] == job_lines('20261125-175154-r3-orbits')
        L.w('# result: its printed lines %s those of logs/20261125-175154-r3-orbits.log' % ('equal' if ok else 'DIFFER FROM'))
        L.mark('orbits3')
    if not L.done('survey'):
        got = []
        for d, o in ORBITS:
            rc, text = run(L, [BIN + 'r3k.exe', 'survey', 'triple'] + d.split(), show=20)
            got += ['== triple ' + d] + [l for l in text.split('\n') if l.strip()]
        strip = lambda ls: [re.sub(r'\(\d+\.\d s\)', '(t s)', l) for l in ls]
        want = job_lines('20261125-180158-r3-survey')
        ok = strip(got) == strip(want)
        L.w('# result: the seven surveys\' lines %s those of logs/20261125-180158-r3-survey.log (the first build\'s), the survivors\' seconds aside' % ('equal' if ok else 'DIFFER FROM'))
        if not ok:
            for x, y in zip(strip(got), strip(want)):
                if x != y: L.w('#   %r / %r' % (x, y)); break
        L.mark('survey')
    if not L.done('where'):
        rc = run(L, [BIN + 'r3k.exe', 'where3', 'runs\\r3\\known_s8.txt'], out='rr\\where_known.txt')[0]
        got = [l.rstrip('\r\n') for l in open('rr\\where_known.txt', encoding='utf-8', errors='replace') if l.strip()]
        want = job_lines('20261125-180629-r3-where')
        L.w('# result: %d lines, %s those of logs/20261125-180629-r3-where.log' % (len(got), 'equal to' if got == want else 'DIFFERENT FROM'))
        for l in got[-12:]: L.w(l)
        if got != want:
            for x, y in zip(got, want):
                if x != y: L.w('#   %r / %r' % (x, y)); break
        L.mark('where')
    if not L.done('pilot'):
        # the six weight-6 tasks of the pilot's sample of nine (from=3: the sample from its fourth task on; max= does
        # not limit a sample), by r3k as built here. As first run, this step compared whole lines with the pilot's,
        # which lack the two counters the committed r3k prints; fix_pilot.py rewrote its result lines in the log to
        # what this code now does (the command and its output are as they ran).
        if os.path.exists('rr\\pilot_two.txt'): os.remove('rr\\pilot_two.txt')
        L.w('# the six weight-6 tasks of the pilot\'s sample of nine (from=3: the sample from its fourth task on; max= does not limit a sample), by r3k as built here')
        rc, text = run(L, [BIN + 'r3k.exe', 'search', 'triple', '0', '1', '12', 'rr\\pilot_two.txt', 'sym', 'first=light', 'sample=20000', 'from=3', 'max=2'], show=30)
        fields = lambda t: (t[1], t[t.index('w') + 1], t[t.index('found') + 1], t[t.index('c1') + 1], t[t.index('nodes') + 1:t.index('nodes') + 6])
        pilot = {l.split()[1]: l.split() for l in open('runs\\r3\\pilot_0_1_12_light_s20000.txt') if l.startswith('done ')}
        why = {l.split()[1]: l.split() for l in open('runs\\r3\\why_w6.txt') if l.startswith('done ')}
        new = [l.split() for l in open('rr\\pilot_two.txt') if l.startswith('done ')]
        for l in open('rr\\pilot_two.txt'): L.w(l.rstrip())
        okp = all(t[1] in pilot and fields(pilot[t[1]]) == fields(t) for t in new)
        okw = all(t[1] in why and why[t[1]][:-2] == t[:-2] for t in new)
        L.w('# result: %d tasks: weight, found, c1 and the nodes at each depth %s the pilot\'s (runs\\r3\\pilot_0_1_12_light_s20000.txt, the first build)' % (
            len(new), 'equal' if okp else 'DIFFER FROM'))
        L.w('# result: whole lines, the seconds aside, %s those of runs\\r3\\why_w6.txt (the same six tasks on 2026-11-25, by the build that prints the two counters cand and why3)' % (
            'equal' if okw else 'DIFFER FROM'))
        L.w('#   seconds in the pilot / in why_w6 / now: ' + ', '.join('%s %s/%s/%s' % (t[1], pilot[t[1]][-2], why[t[1]][-2], t[-2]) for t in new))
        L.mark('pilot')
    L.w('# setup done')


def search_a():
    L = Log('search-a')
    if not L.done('tasks'):
        printed = []
        for d, o in ORBITS:
            rc, text = run(L, [BIN + 'r3a.exe', 'tasks'] + d.split() + ['rr\\tasks_%s.txt' % o, 'nx=auto'], show=12)
            same(L, 'rr\\tasks_%s.txt' % o, 'runs\\r3\\a\\tasks_%s.txt' % o)
            printed.append((d, [l for l in text.split('\n') if l.strip()]))
        want = job_lines('20261125-200808-r3a-tasks-all'); w12 = job_lines('20261125-195640-r3a-tasks-0112')
        got = []
        for d, ls in printed:
            if d != '0 1 12': got += ['== ' + d] + ls
        L.w('# result: the printed lines of the six orbits of tasks_all.cmd %s those of logs/20261125-200808-r3a-tasks-all.log; of 0 1 12 %s logs/20261125-195640-r3a-tasks-0112.log' % (
            'equal' if got == want else 'DIFFER FROM', 'equal' if dict(printed)['0 1 12'] == w12 else 'DIFFER FROM'))
        L.mark('tasks')
    if not L.done('map3'):
        run(L, [BIN + 'r3a.exe', 'map3', 'runs\\r3\\known_s8.txt', 'rr\\known_rep.txt'])
        same(L, 'rr\\known_rep.txt', 'runs\\r3\\a\\known_rep.txt')
        L.mark('map3')
    if not L.done('tally'):
        for d, o in ORBITS:
            rc, text = run(L, [BIN + 'r3a.exe', 'tally'] + d.split() + ['runs\\r3\\a\\known_rep.txt', 'runs\\r3\\a\\out_%s.txt' % o])
            old = open('runs\\r3\\a\\tally_%s.txt' % o).read()
            f = lambda s: re.sub(r'\(\d+ ALLDONE\)', '(n ALLDONE)', s.replace('\r\n', '\n')).strip()
            L.w('# result: %s runs\\r3\\a\\tally_%s.txt but for the number of ALLDONE lines (%s when it was made)' % (
                'equals' if f(text) == f(old) else 'DIFFERS FROM', o, re.search(r'\((\d+) ALLDONE\)', old).group(1)))
        L.mark('tally')
    if not L.done('plant'):
        rc, text = run(L, [BIN + 'r3a.exe', 'plantcheck', '0', '1', '12', 'runs\\r3\\a\\tasks_0_1_12.txt', 'runs\\r3\\a\\known_rep.txt'], show=60)
        # known_rep.txt has held the triples of the functions with four since the run's build, so the controls now
        # cover them too: the 17 lines of the first run (the functions with three) must be among the lines, and every
        # other line a FOUND one of a triple ('<invariant>#k'). (As first run, this step logged 30 of the 44 lines and
        # compared the two sets of lines whole; a second run as it stands here was queued (redo_plant.py), and the
        # first run's section is in the log with the result line it should have had (restore_plant.py).)
        got = [l for l in text.split('\n') if ': first-level cosets' in l]
        want = [l for l in job_lines('20261125-200455-r3a-plant-0112') if ': first-level cosets' in l]
        rest = [l for l in got if l not in want]
        ok = set(want) <= set(got) and len(want) == 17 and all(re.match(r'[0-9a-f]{16}#\d: ', l) and l.endswith(': FOUND') for l in rest) \
            and ('%d FOUND, 0 not' % len(got)) in text
        L.w('# result: the 17 lines of logs/20261125-200455-r3a-plant-0112.log (the functions with three) %s; its other %d lines are the triples of the '
            'functions with four in this orbit, which known_rep.txt has held since the run\'s build: %s' % (
                'are among its lines, the same' if set(want) <= set(got) else 'ARE NOT ALL among its lines (DIFFER)', len(rest),
                'all FOUND' if ok else 'NOT all FOUND (DIFFER)'))
        L.mark('plant')
    # a sample of tasks, run again
    for oi, (d, o) in enumerate(ORBITS):
        step = 'sample_' + o
        if L.done(step): continue
        hdr = None; tasks = []
        for l in open('runs\\r3\\a\\tasks_%s.txt' % o):
            if l[0] == '#': hdr = l
            else: tasks.append(l)
        logged = {}; s8 = collections.defaultdict(list)
        for l in open('runs\\r3\\a\\out_%s.txt' % o):
            if l.startswith('done '): logged[l.split()[1]] = l.split()
            elif l.startswith('S8 '): s8[l.split()[11]].append(l.rstrip('\r\n'))
        withs8 = sorted((k for k in logged if int(logged[k][15]) > 0), key=lambda k: (int(logged[k][15]), int(k)))
        rng = random.Random(20261207 + oi)
        pick = withs8[:2] + withs8[-1:] if o != '0_0_0' else withs8[:3]
        rest = [l.split()[0] for l in tasks if l.split()[0] not in pick]
        pick = pick + rng.sample(rest, 12 - len(pick))
        tf = 'rr\\sample_tasks_%s.txt' % o
        with open(tf, 'w', newline='\n') as f:
            f.write(hdr)
            for l in tasks:
                if l.split()[0] in pick: f.write(l)
        L.w('# %d tasks of orbit %s (%d of them with spaces found), sample seeded %d' % (
            len(pick), o.replace('_', '.'), sum(1 for k in pick if int(logged[k][15]) > 0), 20261207 + oi))
        of = 'rr\\sample_out_%s.txt' % o
        rc, text = run(L, [BIN + 'r3a.exe', 'run'] + d.split() + [tf, of], show=6)
        new = {}; s8n = collections.defaultdict(list)
        for l in open(of):
            if l.startswith('done '): new[l.split()[1]] = l.split()
            elif l.startswith('S8 '): s8n[l.split()[11]].append(l.rstrip('\r\n'))
        bad = [k for k in pick if k not in new or new[k][:-2] != logged[k][:-2] or sorted(s8n[k]) != sorted(s8[k])]
        nsp = sum(len(s8n[k]) for k in pick)
        L.w('# result: orbit %s: %d tasks run again, %d spaces found; done lines (weight, window, c1, t2, T4, found) and S8 lines %s' % (
            o.replace('_', '.'), len(new), nsp, 'equal the run\'s for every task' if not bad else 'DIFFER for %s' % bad[:5]))
        L.w('#   seconds then / now: ' + ', '.join('%s %s/%s' % (k, logged[k][-2], new[k][-2]) for k in sorted(new, key=int)))
        L.mark(step)
    L.w('# search-a done')


def search_b():
    L = Log('search-b')
    if not L.done('config'):
        run(L, [BIN + 'r3b_config.exe'], out='rr\\config.txt')
        same(L, 'rr\\config.txt', 'runs\\r3b\\config.txt')
        L.mark('config')
    if not L.done('explore'):
        for c in range(7):
            run(L, [BIN + 'r3b_explore.exe', str(c)], show=60)
        L.mark('explore')
    if not L.done('scan'):
        lists = ['runs\\r3b\\sboxu_extra.txt', 'runs\\known\\apn_8bit.txt', 'runs\\known\\blp22_8bit.txt', 'runs\\known\\yuperrin_qam.txt',
                 'runs\\known\\yuwangli_qam.txt', 'runs\\known\\new_apns.txt', 'runs\\r3b\\bgp_quad.bin']
        run(L, [BIN + 'r3b_scan.exe', 'rr\\scan-known.txt'] + lists, out='rr\\scan-known.log')
        for l in open('rr\\scan-known.log'): L.w(l.rstrip())
        same(L, 'rr\\scan-known.log', 'runs\\r3b\\scan-known.log')
        # the scan's threads write the hits as they find them, so the order of the lines differs from run to run
        # (as first run, this step compared the files byte for byte; fix_logs.py rewrote its result line in the log)
        a, b = sorted(norm('rr\\scan-known.txt').split(b'\n')), sorted(norm('runs\\r3b\\scan-known.txt').split(b'\n'))
        L.w('# result: rr\\scan-known.txt %s runs\\r3b\\scan-known.txt, in another order (the scan\'s threads write the hits as they find them)' % (
            'holds the same %d lines as' % (len(a) - 1) if a == b else 'DIFFERS, also as a set of lines, FROM'))
        L.mark('scan')
    if not L.done('known'):
        run(L, [BIN + 'r3b_known.exe', 'runs\\r3b\\scan-known.txt', 'rr\\known-keys.txt'], out='rr\\known.log')
        for l in open('rr\\known.log'): L.w(l.rstrip())
        same(L, 'rr\\known.log', 'runs\\r3b\\known.log')
        same(L, 'rr\\known-keys.txt', 'runs\\r3b\\known-keys.txt')
        L.mark('known')
    if not L.done('tally'):
        rc, text = run(L, [PY, 'apn\\r3b_tally.py'], out='rr\\r3b_tally.txt')
        t = open('rr\\r3b_tally.txt').read().split('\n')
        for l in t:
            if l.startswith(('===', '  nodes', '  three rank-4', '  known classes', '    four rank-4 classes', 'COMPLETE', 'INCOMPLETE', '  node time', '  controls')): L.w(l)
        L.mark('tally')
    if not L.done('control'):
        if os.path.exists('rr\\control-1.txt'): os.remove('rr\\control-1.txt')
        rc, text = run(L, [BIN + 'r3b_ctl.exe', '1', 'runs\\r3b\\known-keys.txt', 'rr\\control-1.txt', '8', '--noreduce', '1', '--refpath'], show=30)
        f = lambda p: sorted(re.sub(r' ms \d+', ' ms t', l.rstrip('\r\n')) for l in open(p))
        ok = f('rr\\control-1.txt') == f('runs\\r3b\\control-1.txt')
        L.w('# result: rr\\control-1.txt %s runs\\r3b\\control-1.txt, the times aside (as sets of lines)' % ('equals' if ok else 'DIFFERS FROM'))
        L.w('#   ' + [l for l in open('rr\\control-1.txt')][-1].strip())
        L.mark('control')
    for c in range(7):
        step = 'sample_%d' % c
        if L.done(step): continue
        R = {}; sol = collections.defaultdict(list)
        for l in open('runs\\r3b\\run-%d.txt' % c):
            if l.startswith('R '): R[l.split()[1]] = l.split()
            elif l.startswith('SOL '): sol[l.split()[1]].append(l.rstrip('\r\n'))
        ws = sorted(sol, key=lambda j: (len(sol[j]), int(j)))
        rng = random.Random(20261207 + 100 + c)
        pick = ws[:3] + ws[-1:] if len(ws) > 3 else list(ws)
        pick += rng.sample([j for j in R if j not in pick], 16 - len(pick))
        of = 'rr\\sample-run-%d.txt' % c
        L.w('# %d nodes of class %d (%d of them with solutions), sample seeded %d' % (len(pick), c, sum(1 for j in pick if j in sol), 20261207 + 100 + c))
        rc, text = run(L, [BIN + 'r3b_run.exe', str(c), '0', '1', '8', of, '--only', ','.join(sorted(pick, key=int))], show=6)
        Rn = {}; soln = collections.defaultdict(list)
        for l in open(of):
            if l.startswith('R '): Rn[l.split()[1]] = l.split()
            elif l.startswith('SOL '): soln[l.split()[1]].append(l.rstrip('\r\n'))
        bad = [j for j in pick if j not in Rn or Rn[j][:-4] != R[j][:-4] or sorted(soln[j]) != sorted(sol[j])]
        L.w('# result: class %d: %d nodes run again, %d SOL lines; R lines (every count) and SOL lines %s' % (
            c, len(Rn), sum(len(v) for v in soln.values()), 'equal the run\'s for every node' if not bad and len(Rn) == len(pick) else 'DIFFER for %s' % bad[:5]))
        L.w('#   wall ms then / now: ' + ', '.join('%s %s/%s' % (j, R[j][-1], Rn[j][-1]) for j in sorted(Rn, key=int)))
        L.mark(step)
    L.w('# search-b done')


def review():
    L = Log('review')
    if not L.done('orbits'):
        run(L, [PY, 'apn\\rv3_orbits.py'])
        L.mark('orbits')
    if not L.done('prep'):
        run(L, [PY, 'apn\\rv3_prep.py', 'rr\\canon_in.txt'])
        same(L, 'rr\\canon_in.txt', 'runs\\review-r3\\canon_in.txt')
        L.mark('prep')
    if not L.done('canon'):
        run(L, [BIN + 'rv3_canon.exe', 'runs\\review-r3\\canon_in.txt', 'rr\\canon_out.txt'], show=60)
        same(L, 'rr\\canon_out.txt', 'runs\\review-r3\\canon_out.txt')
        L.mark('canon')
    if not L.done('compare'):
        run(L, [PY, 'apn\\rv3_compare.py', 'runs\\review-r3\\canon_out.txt'], show=60)
        L.mark('compare')
    if not L.done('first'):
        S = {}
        for l in open('runs\\review-r3\\canon_in.txt'):
            t = l.split()
            if t[0].startswith('A') and t[0][1:] not in S: S[t[0][1:]] = t[4:7]
        for d, o in ORBITS:
            cmd = [BIN + 'rv3_first.exe'] + S[o] + (['pt=48'] if o == '0_6_9' else [])
            run(L, cmd, out='rr\\first_%s.txt' % o)
            same(L, 'rr\\first_%s.txt' % o, 'runs\\review-r3\\first_%s.txt' % o)
        L.mark('first')
    if not L.done('audit'):
        run(L, [PY, 'runs\\review-r3\\audit_a.py'], show=80)
        run(L, [PY, 'runs\\review-r3\\audit_b.py'], show=80)
        L.mark('audit')
    L.w('# review done')


def compare():
    L = Log('compare')
    if not L.done('r3_compare'):
        rc, text = run(L, [PY, 'apn\\r3_compare.py'], show=40)
        B = os.path.join(ROOT, 'findings', 'code', 'apn8-three-rank4', 'outputs', 'compare')
        local = re.compile(rb'[A-Za-z]:[\\/]Users[\\/][^\\/\s]+[\\/](?:[^\\/\s]+[\\/])*?U[\\/]', re.I)
        ok = True
        for c in range(7):
            for k in ('luts', 'cls'):
                a = local.sub(b'', norm('runs\\r3\\compare\\b%d_%s.txt' % (c, k))); b = norm(os.path.join(B, 'b%d_%s.txt' % (c, k)))
                ok &= a == b
        L.w('# result: the 14 files it wrote in runs\\r3\\compare %s outputs/compare (the folder\'s path aside)' % ('equal those of' if ok else 'DIFFER FROM'))
        L.mark('r3_compare')
    L.w('# compare done')


def outside():
    L = Log('outside')
    n8 = 'runs\\bellini8\\quadratic-apn-classes-n8-n10\\n8'
    if not L.done('bellini_scan'):
        files = [n8 + '\\luts\\%02x.tsv' % i for i in range(256)]
        L.w('# command: runs\\bin\\scan_luts.exe rr\\bellini26-ranks.txt ' + n8 + '\\luts\\00.tsv ... ff.tsv (the 256 files, in order) > rr\\bellini26-scan.log')
        t0 = time.time()
        with open('rr\\bellini26-scan.log', 'wb') as f:
            rc = subprocess.run([BIN + 'scan_luts.exe', 'rr\\bellini26-ranks.txt'] + files, stdout=f, stderr=subprocess.STDOUT).returncode
        L.w('# exit %d, %.0f s' % (rc, time.time() - t0))
        for l in open('rr\\bellini26-scan.log'): L.w(l.rstrip())
        same(L, 'rr\\bellini26-scan.log', os.path.join(ROOT, 'runs', 'bellini8', 'bellini26-scan.log'), 'the log of the scan made for the page (an earlier build of scan_luts)')
        same(L, 'rr\\bellini26-ranks.txt', os.path.join(ROOT, 'runs', 'bellini8', 'bellini26-ranks.txt'), 'that scan\'s per-class output')
        L.mark('bellini_scan')
    if not L.done('bellini_join'):
        run(L, [PY, 'apn\\bellini_join.py', 'pack', 'rr\\bellini26-ranks.txt', 'rr\\bellini26-r4.txt'])
        run(L, [PY, 'apn\\bellini_join.py', 'join', n8, 'rr\\bellini26-r4.txt', 'runs\\bellini8\\known235-keys.tsv', 'runs\\bellini8\\apn8-quadratic-classes\\symmetric'], out='rr\\bellini26-join.txt')
        for l in open('rr\\bellini26-join.txt'): L.w(l.rstrip())
        run(L, [PY, 'apn\\bellini_join.py', 'join', n8, 'rr\\bellini26-ranks.txt', 'runs\\bellini8\\known235-keys.tsv', 'runs\\bellini8\\apn8-quadratic-classes\\symmetric'], out='rr\\bellini26-join-full.txt')
        # the packed list does not say how many tables the scan read, so the line that reports it differs by design
        # (as first run, this step compared the two outputs whole, with an earlier bellini_join.py; redo_join.py ran
        # the two joins again with the script as it is in the bundle and wrote join.log, which replaces this step's
        # part of outside.log in the bundle)
        a = [l for l in norm('rr\\bellini26-join-full.txt').split(b'\n') if not l.startswith(b'classes with source bellini26')]
        b = [l for l in norm('rr\\bellini26-join.txt').split(b'\n') if not l.startswith(b'classes with source bellini26')]
        L.w('# result: rr\\bellini26-join-full.txt %s the join from the packed list, but for the line that says how many tables the scan read' % (
            'equals' if a == b and len(a) > 20 else 'DIFFERS FROM'))
        L.mark('bellini_join')
    if not L.done('bellini_key'):
        run(L, [VENV, 'apn\\bellini_key.py', 'selftest', n8 + '\\luts\\00.tsv', '100'])
        run(L, [VENV, 'apn\\bellini_key.py', 'selftest', n8 + '\\luts\\a7.tsv', '100'])
        run(L, [VENV, 'apn\\bellini_key.py', 'known', 'runs\\r3b\\scan-known.txt', n8 + '\\classes', 'rr\\known235-keys.tsv'], out='rr\\known235.log')
        for l in open('rr\\known235.log'): L.w(l.rstrip())
        same(L, 'rr\\known235-keys.tsv', 'runs\\bellini8\\known235-keys.tsv')
        same(L, 'rr\\known235.log', 'runs\\bellini8\\known235.log')
        L.mark('bellini_key')
    if not L.done('taniguchi'):
        os.makedirs('rr\\taniguchi', exist_ok=True)
        rc, text = run(L, [VENV, 'runs\\bellini8\\taniguchi\\gen.py', 'rr\\taniguchi8.tsv'])
        same(L, 'rr\\taniguchi8.tsv', 'runs\\bellini8\\taniguchi\\taniguchi8.tsv')
        run(L, [BIN + 'scan_luts.exe', 'rr\\taniguchi8.out', 'rr\\taniguchi8.tsv'])
        same(L, 'rr\\taniguchi8.out', 'runs\\bellini8\\taniguchi\\taniguchi8.out')
        keys = sorted(set(re.findall(r'key ([0-9a-f]{16})', text)))
        for k in keys:
            hit = [l.rstrip('\n') for l in open(n8 + '\\classes\\part_%s.tsv' % k[0]) if l.startswith(k)]
            L.w('# result: key %s in the database\'s class list: %s' % (k, hit[0].replace('\t', ' ') if hit else 'ABSENT'))
        L.mark('taniguchi')
    if not L.done('kuznetsov'):
        run(L, [PY, 'apn\\kuznetsov_luts.py', 'runs\\known\\kuznetsov\\x\\KuznetsovKarazin-apn-gb-search-0eb33af\\data\\apn_all.json', 'rr\\kuznetsov566.tsv'])
        run(L, [BIN + 'scan_luts.exe', 'rr\\kuznetsov566.out', 'rr\\kuznetsov566.tsv'])
        same(L, 'rr\\kuznetsov566.out', 'runs\\known\\kuznetsov\\kuznetsov566.out')
        L.mark('kuznetsov')
    if not L.done('langevin_canon'):
        tag = open('runs\\known\\langevin\\canon_in.txt').readline().split()[1].split(':')[0]
        run(L, [PY, 'apn\\scan_canon.py', 'prep', 'runs\\known\\langevin\\scan-rare.txt', tag, 'rr\\lv_canon_in.txt'])
        same(L, 'rr\\lv_canon_in.txt', 'runs\\known\\langevin\\canon_in.txt')
        run(L, [BIN + 'rv3_canon.exe', 'runs\\known\\langevin\\canon_in.txt', 'rr\\lv_canon_out.txt'], show=12)
        same(L, 'rr\\lv_canon_out.txt', 'runs\\known\\langevin\\canon_out.txt')
        run(L, [PY, 'apn\\scan_canon.py', 'compare', 'runs\\known\\langevin\\canon_out.txt', 'runs\\review-r3\\canon_out.txt'], out='rr\\lv_compare.txt')
        for l in open('rr\\lv_compare.txt'): L.w(l.rstrip())
        same(L, 'rr\\lv_compare.txt', 'runs\\known\\langevin\\compare.txt')
        L.mark('langevin_canon')
    L.w('# outside done')


def langevin_scan():
    L = Log('langevin-scan')
    if not L.done('scan'):
        rc, text = run(L, [PY, 'apn\\scan_gz.py', 'runs\\known\\langevin\\apn-11888039-may-2025-8.txt.gz', 'rr\\lv-scan-rare.txt', 'rr\\lv-scan.log'])
        for l in [l.rstrip() for l in open('rr\\lv-scan.log')][-8:]: L.w(l)
        same(L, 'rr\\lv-scan.log', 'runs\\known\\langevin\\scan.log')
        same(L, 'rr\\lv-scan-rare.txt', 'runs\\known\\langevin\\scan-rare.txt')
        L.mark('scan')
    L.w('# langevin-scan done')


GROUPS = {'setup': setup, 'search-a': search_a, 'search-b': search_b, 'review': review, 'compare': compare, 'outside': outside, 'langevin-scan': langevin_scan}
for g in sys.argv[1:]:
    GROUPS[g]()
print('RERUNDONE ' + ' '.join(sys.argv[1:]))
