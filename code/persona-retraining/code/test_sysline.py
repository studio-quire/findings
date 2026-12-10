"""CPU check of sysline_lm.py with the tiny model (tiny.py): under the default line its scores equal the template
path's exactly (the readouts so far), the other lines change the input, the CT model's pos under the default line
matches locate_lm's post_read, and a run stopped anywhere and restarted gives the straight run's result.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/test_sysline.py [--keep]
Rowen (Claude Opus 5.5), 2026-12-05."""
import argparse, contextlib, io, json, os, runpy, shutil, sys, tempfile, time
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import tiny  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--keep', action='store_true', help='keep the temp folder')
args = ap.parse_args()
STOP = dict(at=None, n=0)


def counting_stop():
    STOP['n'] += 1
    if STOP['at'] is not None and STOP['n'] == STOP['at']:
        raise SystemExit(3)


tiny.use_cpu(counting_stop)
t0 = time.time()


def run(script, argv, stop_at=None):
    STOP.update(at=stop_at, n=0)
    sys.argv = [script] + argv
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(os.path.join(HERE, script), run_name='__main__')
    except SystemExit as e:
        if e.code != 3:
            print(buf.getvalue()[-3000:])
            raise
        return False, STOP['n']
    return True, STOP['n']


tmp = tempfile.mkdtemp(prefix='lm-sysline-')
os.makedirs(os.path.join(tmp, 'runs', 'lm'))
P = json.load(open(os.path.join(ROOT, 'runs', 'lm', 'prep-humor-sarcasm.json'), encoding='utf-8'))
rows, per = [], {}
for r in P['rows']:
    n = 2 if r['domain'].startswith('R_') else 6
    if per.get(r['domain'], 0) < n:
        per[r['domain']] = per.get(r['domain'], 0) + 1
        rows.append(dict(r, prompt=r['prompt'][:60], rA=r['rA'][:8], rB=r['rB'][:8]))
P['rows'] = rows
json.dump(P, open(os.path.join(tmp, 'runs', 'lm', 'prep-humor-sarcasm.json'), 'w', encoding='utf-8'))
os.chdir(tmp)
bad = 0
try:
    assert run('locate_lm.py', ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-domains', 'BDFH', '--ct-train', '4',
                                '--steps', '3', '--ckpt-every', '3', '--bs', '4', '--readout-per', '2',
                                '--layers', '8', '--lam-layers', '8', '--lr', '1e-2'])[0]   # a CT big enough to see in bf16
    loc = json.load(open('runs/lm/locate-humor-sarcasm.json', encoding='utf-8'))
    argv = ['--locate', 'runs/lm/locate-humor-sarcasm.json', '--bs', '4']
    outp, partp = 'runs/lm/sysline-humor-sarcasm.json', 'runs/lm/sysline-humor-sarcasm.part.pt'
    done, total = run('sysline_lm.py', argv)
    assert done and not os.path.exists(partp)
    ref = json.load(open(outp, encoding='utf-8'))
    ref.pop('resumes')
    print(f"straight run: {total} forward passes; default line against locate's post_read {ref['default_vs_locate']:.2e}",
          flush=True)
    assert ref['default_vs_locate'] < 1e-3, 'the default line does not give locate_lm post_read'
    # the default line, scored through the template as every readout so far: the same numbers exactly
    read = ref['read']
    assert len(read) == sum(ref['groups'].values()) == sum(loc['groups'][g] for g in ref['groups'])
    tok, m = C.load(personas=('humor', 'sarcasm'))
    tok.padding_side = 'right'
    C.load_ct(m, 'runs/lm/ct-humor-sarcasm.pt')
    C.set_persona(m, 'humor'); C.set_ct(m, True)
    via_template = C.persona_score(m, tok, [rows[i] for i in read], bs=4)
    del m
    if os.path.exists(outp):
        os.remove(outp)
    run('sysline_lm.py', argv, total)            # stopped at its last pass: the part file holds every score
    part = torch.load(partp, map_location='cpu')
    s = {k: v.tolist() for k, v in part['s'].items()}
    assert len(s) == 11, sorted(s)               # the last line's twin was the pass it stopped in
    assert s['default/CT'] == via_template, 'default line != the template path'
    for line in ('plain', 'none', 'named'):
        assert s[f'{line}/CT'] != s['default/CT'], f'{line}: the same scores as the default line'
    print(f'default line equals the template path exactly; the other three lines differ ({time.time() - t0:.0f} s)',
          flush=True)
    os.remove(partp)
    for plan in ([2], [int(total * 0.3)], [int(total * 0.5), int(total * 0.2)], [total - 1], [3, 3, 3]):
        if os.path.exists(outp):
            os.remove(outp)
        seen = []
        for st in plan:
            done, n = run('sysline_lm.py', argv, st)
            seen.append('finished' if done else f'stopped at pass {n}')
            if done:
                break
        if not done:
            done, n = run('sysline_lm.py', argv)
            seen.append(f'finished in {n} more')
        got = json.load(open(outp, encoding='utf-8'))
        resumes = got.pop('resumes')
        ok = got == ref and not os.path.exists(partp)
        bad += not ok
        print(f'  {"ok  " if ok else "DIFF"} {plan}: ' + ', '.join(seen) + f' ({len(resumes)} resumes recorded)', flush=True)
finally:
    os.chdir(ROOT)
    if not args.keep:
        shutil.rmtree(tmp, ignore_errors=True)
print('ALL OK' if not bad else f'{bad} case(s) DIFFER', f'({time.time() - t0:.0f} s)')
sys.exit(1 if bad else 0)
