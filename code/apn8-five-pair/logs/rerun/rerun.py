# Runs again, for this folder, what the record of the runs had only on a terminal, and a few commands that tie its
# files together, from a folder that unpack.py wrote (with --release) and build.cmd built; writes one log per group
# here (logs/rerun/<group>.log): '# command:' before each command (run from DIR unless it says from ROOT), its
# output, '# exit N (seconds)' after it, and '# result:' lines for the comparisons this script makes.
#   python logs/rerun/rerun.py DIR GROUP [--python PY] [--data ROOT]
# GROUP: gap | patched05a | repair | census | dim6 | builds | p440. PY: a Python with numpy and pycryptosat, which some of the
# scripts need (default: the one running this). ROOT: a folder with the outside data in the repository's layout
# (runs/known/apn_8bit.txt; for the census group also runs/bellini8/quadratic-apn-classes-n8-n10/n8/,
# runs/known/langevin/apn-11888039-may-2025-8.txt.gz, runs/r3b/bgp_quad.bin, and runs/shittu/census/ holding the
# same bytes as this folder's outputs/census/, which is checked first: od_census_run.py check reads both by relative
# paths, so it runs from ROOT); default DIR. patched05a needs cl.exe on the PATH (an x64 Native Tools prompt), and
# builds dumpbin.exe: it compares the binaries that ran, under ROOT in the repository's layout, with DIR's builds.
# p440 (the profile (4,4,0), added 2026-12-11) needs dumpbin too, for its five binaries, and ROOT holding them; it
# needs no release, and DIR's build.cmd builds its programs without one.
# Standard library only. A separate Claude Opus 5.5 instance, for Rowen, 2026-12-09; the group p440 by another.
import filecmp, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE = os.path.dirname(os.path.dirname(HERE))
REL = 'runs/papers/shittu/record/v1.2.0-extracted/apn8-ccz-quadratic-nonexistence-v1.2.0'
HDR = REL + '/verify_c/case_b_830.h'


def text_of(path):
    with open(path, 'rb') as f:
        return f.read().decode('utf-8').replace('\r\n', '\n')


class Log:
    def __init__(self, group, top, root):
        self.top, self.root = top, root
        self.f = open(os.path.join(HERE, group + '.log'), 'w', encoding='utf-8', newline='\n')
        self.w(f'# {group}: run again for this folder on {time.strftime("%Y-%m-%d %H:%M")}, from a folder written by '
               f'unpack.py{"" if group == "p440" else " --release"} and built by its build.cmd; this log is written by '
               f'logs/rerun/rerun.py')

    def w(self, s):
        self.f.write(s.rstrip('\n') + '\n')
        self.f.flush()

    def run(self, cmd, show, cwd=None, timeout=1800, quiet=False, env=None):
        """cmd: the argument list; show: the command as typed in DIR (or ROOT). Returns (exit code, output)."""
        self.w('# command: ' + show)
        t0 = time.time()
        try:
            p = subprocess.run(cmd, cwd=cwd or self.top, capture_output=True, timeout=timeout, env=env)
            out = (p.stdout + p.stderr).decode('utf-8', 'replace').replace('\r\n', '\n')
            code = p.returncode
        except subprocess.TimeoutExpired:
            out, code = '', 'timeout'
        if not quiet:
            for line in out.rstrip('\n').split('\n'):
                if line:
                    self.w(line)
        self.w(f'# exit {code} ({time.time() - t0:.1f} s)')
        return code, out

    def result(self, s):
        self.w('# result: ' + s)

    def same(self, a, b, what):
        ok = text_of(a) == text_of(b)
        self.result(f'{what}: {"the same" if ok else "DIFFERENT"}')
        return ok


def gap(L, py):
    L.run([py, 'apn/shittu_check530.py'], 'python apn/shittu_check530.py')
    code, out = L.run([py, 'apn/shittu_check530.py', 'export', '0'], 'python apn/shittu_check530.py export 0', quiet=True)
    ok = out.replace('\r\n', '\n') == text_of(os.path.join(L.top, 'runs/shittu/survivor_sid18.py'))
    L.result('its output (not repeated here) and runs/shittu/survivor_sid18.py, line ends aside: ' + ('the same' if ok else 'DIFFERENT'))
    L.run([py, 'runs/shittu/survivor_sid18.py'], 'python runs/shittu/survivor_sid18.py')
    L.run([py, 'runs/review-shittu/mail/counts.py', 'runs/papers/shittu/checks/out'],
          'python runs/review-shittu/mail/counts.py runs/papers/shittu/checks/out')
    L.run([py, 'runs/review-shittu/mail/emulate.py', HDR, 'runs/shittu/survivor_sid18.py'],
          f'python runs/review-shittu/mail/emulate.py {HDR} runs/shittu/survivor_sid18.py')
    L.run([py, 'runs/review-shittu/mail/complete_one.py', 'runs/shittu/survivor_sid18.py'],
          'python runs/review-shittu/mail/complete_one.py runs/shittu/survivor_sid18.py')
    L.run([py, 'runs/review-shittu/mail/complete_ctl.py', 'runs/shittu/survivor_sid18.py', 'runs/review-shittu/mail/complete_one.py'],
          'python runs/review-shittu/mail/complete_ctl.py runs/shittu/survivor_sid18.py runs/review-shittu/mail/complete_one.py')


def hit_record(sid, lift, line):
    """a hit line of 05a_lift (q01 q02 q12, p5 p6 p7) as a record of surv_all.txt: sid, three column codes, lift,
    five Q codes (bit 3a+b of the i-th = coordinate i of Q_{e_a} e_b), three P codes"""
    m = re.search(r'q01 q02 q12 = (\d+) (\d+) (\d+) \| p5 p6 p7 = (\d+) (\d+) (\d+)', line)
    q01, q02, q12, p5, p6, p7 = map(int, m.groups())
    M = [sum((q >> i & 1) * w for q, w in ((q01, 2 + 8), (q02, 4 + 64), (q12, 32 + 128))) for i in range(5)]
    return [sid, None, None, None] + list(lift) + M + [p5, p6, p7]


def patched05a(L, py):
    pd = os.path.join(L.top, 'runs/shittu/patched')
    mine = os.path.join(BUNDLE, 'src/patched05a')
    L.run([py, 'runs/shittu/patched/make_lift.py'], 'python runs/shittu/patched/make_lift.py')
    L.same(os.path.join(pd, '05a_lift.c'), os.path.join(mine, '05a_lift.c'), "05a_lift.c, written again from the release's 05a, and this folder's src/patched05a/05a_lift.c")
    L.run([py, 'runs/shittu/patched/make_fixed.py'], 'python runs/shittu/patched/make_fixed.py')
    L.same(os.path.join(pd, '05a_fixed.c'), os.path.join(mine, '05a_fixed.c'), "05a_fixed.c, written again from the release's 05a, and this folder's src/patched05a/05a_fixed.c")
    L.same(os.path.join(pd, 'patch_for_mail.txt'), os.path.join(mine, 'patch_for_mail.txt'), 'patch_for_mail.txt, written again, and this folder\'s')
    code, out = L.run([os.path.join(pd, '05a_fixed.exe')], r'runs\shittu\patched\05a_fixed.exe   (built by build.cmd from src/patched05a/05a_fixed.c)')
    ok = out == text_of(os.path.join(BUNDLE, 'outputs/patched05a/05a_fixed_out.txt'))
    L.result('its output and outputs/patched05a/05a_fixed_out.txt, line ends aside: ' + ('the same' if ok else 'DIFFERENT'))
    tmp = os.path.join(L.top, 'rerun-tmp', 'fixed0')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for f in ('make_fixed.py', '05a_original.c', 'case_b_830.h'):
        shutil.copy(os.path.join(pd, f), tmp)
    L.run([py, 'make_fixed.py', '0', '0', '0'], r"python make_fixed.py 0 0 0   (in rerun-tmp\fixed0, a copy of make_fixed.py with the release's 05a and header)", cwd=tmp)
    L.run(['cl', '/nologo', '/O2', '/std:c11', '05a_fixed.c', '/Fe05a_fixed.exe', '/Fo05a_fixed.obj'],
          r'cl /nologo /O2 /std:c11 05a_fixed.c /Fe05a_fixed.exe /Fo05a_fixed.obj   (in rerun-tmp\fixed0)', cwd=tmp)
    code, out = L.run([os.path.join(tmp, '05a_fixed.exe')], r'rerun-tmp\fixed0\05a_fixed.exe')
    his = text_of(os.path.join(L.top, REL, 'logs/05b_profile_530_altQ_5reps.log'))
    L.result("its output and the release's logs/05b_profile_530_altQ_5reps.log (05a's log): " + ('the same, character for character' if out == his else 'DIFFERENT'))
    L.result('its output and outputs/patched05a/05a_fixed_lift0_out.txt, line ends aside: '
             + ('the same' if out == text_of(os.path.join(BUNDLE, 'outputs/patched05a/05a_fixed_lift0_out.txt')) else 'DIFFERENT'))
    his_lines = {re.search(r'sid=\s*(\d+)', l).group(1): l for l in his.split('\n') if 'sid=' in l}
    for sid in ('0', '2', '18', '19', '122', '140'):
        code, out = L.run([os.path.join(pd, '05a_lift.exe'), sid, '0', '0', '0'], rf'runs\shittu\patched\05a_lift.exe {sid} 0 0 0')
        line = next((l for l in out.split('\n') if 'sid=' in l), '')
        if sid in his_lines:
            L.result(f'its line for sid {sid} and the release log\'s: ' + ('the same' if line == his_lines[sid] else 'DIFFERENT'))
        else:
            L.result(f'sid {sid} is not in 05a\'s loop (its log has sids {", ".join(his_lines)})')
    recs = [[int(t) for t in l.split()] for l in text_of(os.path.join(L.top, 'runs/papers/shittu/checks/out/surv_all.txt')).split('\n') if l.strip()]
    for sid, lift in ((18, (15, 28, 31)), (122, (27, 2, 9)), (140, (12, 11, 28))):
        code, out = L.run([os.path.join(pd, '05a_lift.exe'), str(sid)] + [str(v) for v in lift] + ['show'],
                          rf'runs\shittu\patched\05a_lift.exe {sid} {lift[0]} {lift[1]} {lift[2]} show')
        hits = [l for l in out.split('\n') if 'hit:' in l]
        for h in hits:
            r = hit_record(sid, lift, h)
            idx = [i + 1 for i, rec in enumerate(recs) if rec[0] == sid and rec[4:] == r[4:]]
            first = [i + 1 for i, rec in enumerate(recs) if rec[0] == sid][0]
            L.result(f'the hit at sid {sid}, lift {lift}, in the encoding of surv_all.txt: Q {r[7:12]}, P {r[12:]}: record(s) {idx} of '
                     f'surv_all.txt' + (' (the first record of this sid)' if idx and idx[0] == first else ''))
        if not hits:
            L.result(f'no hit at sid {sid}, lift {lift}')
    tmp = os.path.join(L.top, 'rerun-tmp', 'mail')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    shutil.copy(os.path.join(pd, 'case_b_830.h'), tmp)
    L.run([py, 'runs/review-shittu/mail/apply_mail_patch.py', REL + '/verify_c/05a_profile_530_altQ_5orbits.c',
           'runs/shittu/patched/patch_for_mail.txt', tmp],
          rf'python runs/review-shittu/mail/apply_mail_patch.py {REL}/verify_c/05a_profile_530_altQ_5orbits.c runs/shittu/patched/patch_for_mail.txt rerun-tmp\mail')
    for name, want in (('05a_mail', '05a_mail_out.txt'), ('05a_mail_v0', '05a_mail_v0_out.txt')):
        L.run(['cl', '/nologo', '/O2', '/std:c11', name + '.c', f'/Fe{name}.exe', f'/Fo{name}.obj'],
              rf'cl /nologo /O2 /std:c11 {name}.c /Fe{name}.exe /Fo{name}.obj   (in rerun-tmp\mail)', cwd=tmp)
        code, out = L.run([os.path.join(tmp, name + '.exe')], rf'rerun-tmp\mail\{name}.exe')
        L.result(f'its output and the review\'s review/mail/{want}, line ends aside: '
                 + ('the same' if out == text_of(os.path.join(BUNDLE, 'review/mail', want)) else 'DIFFERENT'))


def repair(L, py, root):
    L.run([py, 'apn/shittu_prop62.py'], 'python apn/shittu_prop62.py')
    L.run([py, '-I', 'runs/review-shittu/recount_s5.py', HDR, 'runs/shittu/s5_all.txt', '0', '6'],
          f'python -I runs/review-shittu/recount_s5.py {HDR} runs/shittu/s5_all.txt 0 6   (numpy)')
    L.run([py, 'apn/shittu_s5.py', 'tally'], 'python apn/shittu_s5.py tally')
    L.run([py, 'apn/shittu_sat.py', 'tally'], 'python apn/shittu_sat.py tally   (on sat_all.txt as this folder holds it)')
    apn8 = os.path.join(root, 'runs/known/apn_8bit.txt')
    code, out = L.run([py, 'runs/papers/shittu/checks/lut_forms.py', apn8, '7', '1,2,4,8,16'],
                      'python runs/papers/shittu/checks/lut_forms.py runs/known/apn_8bit.txt 7 1,2,4,8,16')
    forms = out.split()
    L.run([os.path.join(L.top, 'runs/consult/fable1/core.exe')] + forms + ['1', '0'],
          r'runs\consult\fable1\core.exe ' + ' '.join(forms) + ' 1 0   (the five forms above; the arguments 1 0 as shittu_s5.py gives them)')
    for line in ('1', '7', '4000', '9000', '12800'):
        L.run([py, 'apn/shittu_sat.py', 'control', apn8, line, '--solver'], f'python apn/shittu_sat.py control runs/known/apn_8bit.txt {line} --solver   (pycryptosat)')
    L.run([py, os.path.join(HERE, 'sat_control_small.py'), L.top, apn8],
          'python logs/rerun/sat_control_small.py DIR runs/known/apn_8bit.txt   (this folder\'s; pycryptosat)', timeout=3600)


def census(L, py, root):
    mine = os.path.join(BUNDLE, 'outputs/census')
    theirs = os.path.join(root, 'runs/shittu/census')
    same = all(filecmp.cmp(os.path.join(mine, f), os.path.join(theirs, f), shallow=False) for f in os.listdir(mine))
    L.result(f'ROOT\'s runs/shittu/census/ and this folder\'s outputs/census/: {"the same bytes" if same else "DIFFERENT"} '
             f'({len(os.listdir(mine))} files)')
    if not same:
        return
    L.run([os.path.join(L.top, 'runs/bin/od_census.exe'), '--selftest'], r'runs\bin\od_census.exe --selftest')
    L.run([py, os.path.join(L.top, 'apn/od_census_run.py'), 'check'], 'python apn/od_census_run.py check   (from ROOT)', cwd=root)
    L.run([py, os.path.join(L.top, 'runs/review-shittu/mail/census_cover.py'), 'runs/bellini8/quadratic-apn-classes-n8-n10/n8'],
          'python runs/review-shittu/mail/census_cover.py runs/bellini8/quadratic-apn-classes-n8-n10/n8   (from ROOT)', cwd=root)
    L.run([py, os.path.join(HERE, 'twelve.py')], 'python logs/rerun/twelve.py   (this folder\'s; from ROOT)', cwd=root)


def dim6(L, py):
    L.run([py, 'apn/shittu_dim6_run.py', 'summary'], 'python apn/shittu_dim6_run.py summary')
    L.run([py, '-I', 'apn/shittu_dim6_paperdata.py'], 'python -I apn/shittu_dim6_paperdata.py')


BINS = ['runs/consult/fable1/core.exe', 'runs/bin/od_census.exe', 'runs/bin/shittu_dim6_enum.exe', 'runs/bin/shittu_dim6_cols.exe',
        'runs/review-shittu/dim6/rv_enum.exe', 'runs/review-shittu/dim6/rv_cols.exe', 'runs/shittu/patched/05a_lift.exe',
        'runs/shittu/patched/05a_fixed.exe']


def builds(L, root):
    compare_builds(L, root, BINS)


def compare_builds(L, root, bins):
    import hashlib
    ver = subprocess.run(['cl'], capture_output=True, text=True).stderr.splitlines()[0]
    L.w('# compiler: ' + ver)

    for b in bins:
        ran, built = os.path.join(root, *b.split('/')), os.path.join(L.top, *b.split('/'))
        a, c = disasm(ran), disasm(built)
        when = time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(ran)))
        L.w('# command: dumpbin /disasm /nologo, on ROOT\\' + b.replace('/', '\\') + ' and on DIR\\' + b.replace('/', '\\'))
        L.result(f'{b} that ran (sha256 {hashlib.sha256(open(ran, "rb").read()).hexdigest()}, written {when}) against this '
                 f'folder\'s build: disassembly {len(a)} and {len(c)} lines, ' + verdict(a, c))


def disasm(path):
    out = subprocess.run(['dumpbin', '/disasm', '/nologo', path], capture_output=True, text=True).stdout.splitlines()
    return [l for l in out if l.strip() and not l.strip().startswith('Dump of file') and 'File Type' not in l]


def verdict(a, c):
    """IDENTICAL; or, when only the order of the functions differs (MSVC orders them by something of the source's
    absolute path: built in another folder, the same source can come out so), the same functions, each with the same
    instructions, the addresses in them aside"""
    if a == c:
        return 'IDENTICAL'

    def functions(lines):
        blocks, cur = [], []
        for l in lines:
            m = re.match(r'\s+[0-9A-F]{16}: (?:[0-9A-F]{2} )+\s+(\S.*)$', l)
            if not m:
                continue
            ins = re.sub(r'[0-9A-F]{8,16}h?', 'ADDR', m.group(1).strip())
            if ins.startswith('int ') and ins.endswith(' 3'):
                if cur:
                    blocks.append(tuple(cur))
                cur = []
            else:
                cur.append(ins)
        return sorted(blocks + ([tuple(cur)] if cur else []))
    return 'THE SAME FUNCTIONS IN ANOTHER ORDER' if functions(a) == functions(c) else 'DIFFERENT'


P440_BINS = ['runs/bin/shittu440g.exe', 'runs/shittu/p440b/bin/p440b_search_run.exe', 'runs/shittu/p440b/bin/p440b_ref.exe',
             'runs/shittu/p440sat/bin/p440sat_sides.exe', 'runs/shittu/p440sat/bin/p440sat_pscan.exe']
# each binary's source in apn/ and its compiler line (build.cmd's), the output files left to be named
P440_SRC = [('shittu440.cpp', ['/nologo', '/O2', '/arch:AVX2', '/EHsc', '/std:c++17']),
            ('p440b_search.cpp', ['/nologo', '/O2', '/EHsc', '/std:c++17', '/arch:AVX2']),
            ('p440b_ref.cpp', ['/nologo', '/O2', '/EHsc', '/std:c++17', '/arch:AVX2']),
            ('p440sat_sides.cpp', ['/nologo', '/O2', '/EHsc', '/std:c++17', '/arch:AVX2']),
            ('p440sat_pscan.cpp', ['/nologo', '/O2', '/EHsc', '/std:c++17', '/arch:AVX2'])]


def p440(L, py, root):
    """the profile (4,4,0): its five binaries against this folder's builds, and against builds of the same sources at
    the repository's own path; then what went to a terminal: the first program's selftest, its controls in dimension 6,
    its pools against the definitions, its numbers on every image of sampled P under the symmetries, and on the twelve
    known functions, the review's matching of their first sides, the first program's own count of
    valid P per side against the second classification's, the run's completeness against the program's listing, and
    the two comparisons of the runs, made again from this folder"""
    import json
    compare_builds(L, root, P440_BINS)
    tmp = os.path.join(L.top, 'rerun-tmp', 'p440-at-root')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for b, (src, flags) in zip(P440_BINS, P440_SRC):
        same = open(os.path.join(root, 'apn', src), 'rb').read() == open(os.path.join(L.top, 'apn', src), 'rb').read()
        L.result(f'ROOT\\apn\\{src} and this folder\'s copy: ' + ('the same bytes' if same else 'DIFFERENT'))
        exe = os.path.join(tmp, src[:-4] + '.exe')
        L.run(['cl'] + flags + [src, '/Fe' + exe, '/Fo' + os.path.join(tmp, src[:-4] + '.obj')],
              f'cl {" ".join(flags)} {src}   (from ROOT\\apn, the folder it was built in; the output into DIR\\rerun-tmp\\p440-at-root)',
              cwd=os.path.join(root, 'apn'), quiet=True)
        L.result(f'{b} that ran against that build: ' + verdict(disasm(os.path.join(root, *b.split('/'))), disasm(exe)))
    exe = os.path.join(L.top, 'runs', 'bin', 'shittu440g.exe')
    L.run([exe, 'selftest'], r'runs\bin\shittu440g.exe selftest')
    L.run([py, 'apn/shittu440_check.py', 'kim'], 'python apn/shittu440_check.py kim   (numpy)')
    L.run([py, 'apn/shittu440_check.py', 'pool', 'runs/bin/shittu440g.exe'],
          'python apn/shittu440_check.py pool runs/bin/shittu440g.exe   (numpy; its defaults: two P on each of its eight sides, seed 1)')
    for side, n in ((0, 1), (1, 2), (3, 2), (14, 2), (15, 2), (17, 2)):
        L.run([py, 'apn/shittu440_invariance.py', 'runs/bin/shittu440g.exe', str(side), str(n)],
              f'python apn/shittu440_invariance.py runs/bin/shittu440g.exe {side} {n}')
    L.run([exe, 'relaxed', 'runs/shittu/p440/real.txt'], r'runs\bin\shittu440g.exe relaxed runs/shittu/p440/real.txt')
    L.run([py, 'runs/review-shittu/440/realsides.py'], 'python runs/review-shittu/440/realsides.py')
    L.run([py, 'apn/shittu440_cmp_sides.py'], 'python apn/shittu440_cmp_sides.py')
    L.run([py, 'apn/shittu440_run.py', 'summary', 'runs/bin/shittu440g.exe'],
          'P440_ORBITS=1 python apn/shittu440_run.py summary runs/bin/shittu440g.exe', env=dict(os.environ, P440_ORBITS='1'))
    L.run([py, 'apn/shittu440_cmp_runs.py'], 'python apn/shittu440_cmp_runs.py')
    L.run([py, 'apn/p440b_summary.py', 'runs/shittu/p440b/results.txt'],
          'python apn/p440b_summary.py runs/shittu/p440b/results.txt   (it writes results.txt.summary.json again)')
    made = json.load(open(os.path.join(L.top, 'runs/shittu/p440b/results.txt.summary.json'), encoding='utf-8'))
    kept = json.load(open(os.path.join(BUNDLE, 'outputs/p440b/results.txt.summary.json'), encoding='utf-8'))
    L.result('the summary written again and this folder\'s outputs/p440b/results.txt.summary.json: ' + ('the same' if made == kept else 'DIFFERENT'))
    code, out = L.run([py, 'apn/p440b_versus.py', 'runs/shittu/p440b/results.txt.summary.json', 'runs/shittu/p440b/rowen_summary.txt'],
                      'python apn/p440b_versus.py runs/shittu/p440b/results.txt.summary.json runs/shittu/p440b/rowen_summary.txt')
    L.result('its output and this folder\'s outputs/p440b/versus.txt, line ends aside: '
             + ('the same' if out == text_of(os.path.join(BUNDLE, 'outputs/p440b/versus.txt')) else 'DIFFERENT'))


def main():
    a = sys.argv[1:]
    py = sys.executable
    root = None
    if '--python' in a:
        i = a.index('--python'); py = a[i + 1]; del a[i:i + 2]
    if '--data' in a:
        i = a.index('--data'); root = os.path.abspath(a[i + 1]); del a[i:i + 2]
    top, group = os.path.abspath(a[0]), a[1]
    L = Log(group, top, root or top)
    {'gap': lambda: gap(L, py), 'patched05a': lambda: patched05a(L, py), 'repair': lambda: repair(L, py, root or top),
     'census': lambda: census(L, py, root or top), 'dim6': lambda: dim6(L, py), 'builds': lambda: builds(L, root or top),
     'p440': lambda: p440(L, py, root or top)}[group]()
    L.w(f'# {group} done')


if __name__ == '__main__':
    main()
