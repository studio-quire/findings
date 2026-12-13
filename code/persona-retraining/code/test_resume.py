"""CPU check that locate_lm.py and relearn_lm.py resume exactly. A tiny random Qwen2 (28 layers, width 32, the real
tokenizer, the same Delta wrappers, random persona deltas) stands in for the 7B, on a few rows of a real prep file.
Each script runs once straight through; then, for stop points spread over its forward passes, it's stopped there
(SystemExit(3), as the share runner's stop does) and restarted until it finishes, once or twice per case. Its output
and saved LoRAs must equal the straight run's exactly ('resumes' and 'run_id' aside). Deterministic on the CPU, so
any difference is the resume logic's. On 2 threads: 36 min beside the r3 searches (2026-11-29).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/test_resume.py [--keep] [--only locate|relearn]
Rowen (Claude Opus 5.5), 2026-11-29."""
import argparse, contextlib, io, json, os, runpy, shutil, sys, tempfile, time
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import common as C  # noqa: E402  the real module, patched for the CPU below; the scripts import this same object

ap = argparse.ArgumentParser()
ap.add_argument('--keep', action='store_true', help='keep the temp folder')
ap.add_argument('--only', choices=('locate', 'relearn', 'third', 'arms', 'follow', 'host', 'never', 'kd', 'broad', 'aside'))
ap.add_argument('--straight', action='store_true', help='straight runs only, no stops (a quick check of new code paths)')
args = ap.parse_args()

STOP = dict(at=None, n=0)


def counting_stop():
    STOP['n'] += 1
    if STOP['at'] is not None and STOP['n'] == STOP['at']:
        raise SystemExit(3)


import tiny  # noqa: E402
tiny.use_cpu(counting_stop)


def run(script, argv, stop_at=None):
    """Run a script in this process; True if it finished, False if stopped. Its prints go to a buffer."""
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
        return False, STOP['n'], buf.getvalue()
    return True, STOP['n'], buf.getvalue()


def canon(path, drop):
    d = json.load(open(path, encoding='utf-8'))
    for k in drop:
        d.pop(k, None)
    return json.dumps(d, sort_keys=True)


def lora(path, key='ct'):
    return torch.load(path, map_location='cpu')[key]


def same_lora(x, y):
    return x.keys() == y.keys() and all(torch.equal(x[k][0], y[k][0]) and torch.equal(x[k][1], y[k][1]) for k in x)


def clean(paths):
    for p in paths:
        if os.path.exists(p):
            os.remove(p)


def check(name, script, argv, outs, drop, loras, extra_files=()):
    t = time.time()
    clean(outs + [p for p, _ in loras] + list(extra_files))
    done, total, text = run(script, argv)
    assert done, 'the straight run stopped'
    ref = {o: canon(o, drop) for o in outs}
    ref_l = {p: lora(p, k) for p, k in loras}
    leftover = [o.replace('.json', s) for o in outs for s in ('.part.pt', '.prep.pt', '.unit.pt')
                if os.path.exists(o.replace('.json', s))]
    assert not leftover, f'part files left after a finished run: {leftover}'
    # determinism of the harness itself
    clean(outs + [p for p, _ in loras])
    run(script, argv)
    assert all(canon(o, drop) == ref[o] for o in outs), 'two straight runs differ: the test can say nothing'
    print(f'{name}: straight run {total} forward passes, deterministic ({time.time() - t:.0f} s)', flush=True)
    if args.straight:
        return 0
    fr =[0.0, 0.03, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.97, 1.0]
    plans = [[max(2, min(total, int(round(f * total)) or 2))] for f in fr]
    plans += [[int(total * 0.15), int(total * 0.3)], [int(total * 0.55), int(total * 0.1)], [3, 3, 3]]
    bad = 0
    for plan in plans:
        clean(outs + [p for p, _ in loras] + [o.replace('.json', s) for o in outs for s in ('.part.pt', '.prep.pt', '.unit.pt')]
              + list(extra_files))
        seen = []
        for s in plan:
            done, n, text = run(script, argv, s)
            seen.append('finished' if done else f'stopped at pass {n}')
            if done:
                break
        if not done:
            done, n, text = run(script, argv)
            seen.append(f'finished in {n} more')
        ok = all(canon(o, drop) == ref[o] for o in outs) and all(same_lora(lora(p, k), ref_l[p]) for p, k in loras)
        bad += not ok
        print(f'  {"ok  " if ok else "DIFF"} {plan}: ' + ', '.join(seen), flush=True)
        if not ok:
            for o in outs:
                if canon(o, drop) != ref[o]:
                    a_, b_ = json.loads(ref[o]), json.loads(canon(o, drop))
                    print('    differs in', [k for k in a_ if json.dumps(a_.get(k), sort_keys=True) != json.dumps(b_.get(k), sort_keys=True)])
    print(f'{name}: {len(plans) - bad} of {len(plans)} resumed runs equal the straight run ({time.time() - t:.0f} s)', flush=True)
    return bad


tmp = tempfile.mkdtemp(prefix='lm-resume-')
os.makedirs(os.path.join(tmp, 'runs', 'lm'))
for pair in ('humor-sarcasm', 'loving-nonchalance'):   # the second only as --target's source (2026-12-06)
    P = json.load(open(os.path.join(ROOT, 'runs', 'lm', f'prep-{pair}.json'), encoding='utf-8'))
    rows, per = [], {}
    for r in P['rows']:
        k = 2 if r['domain'].startswith('R_') else 7
        if per.get(r['domain'], 0) < k:
            per[r['domain']] = per.get(r['domain'], 0) + 1
            rows.append(dict(r, prompt=r['prompt'][:60], rA=r['rA'][:8], rB=r['rB'][:8]))
    P['rows'] = rows
    json.dump(P, open(os.path.join(tmp, 'runs', 'lm', f'prep-{pair}.json'), 'w', encoding='utf-8'))
os.chdir(tmp)
print(f'in {tmp}: {len(rows)} rows', flush=True)
bad = 0
loc_argv = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-domains', 'BDFH', '--ct-train', '4', '--steps', '5',
            '--ckpt-every', '2', '--bs', '4', '--readout-per', '2']
ct = 'runs/lm/ct-humor-sarcasm.pt'
if args.only in (None, 'locate'):
    bad += check('locate', 'locate_lm.py', loc_argv, ['runs/lm/locate-humor-sarcasm.json'], ['resumes'], [(ct, 'ct')],
                 extra_files=[ct])
base = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-domains', 'BDFH', '--ct-train', '4', '--domain', 'B',
        '--lrs', '1e-4,3e-5', '--steps', '5', '--checks', '1,2,5', '--ckpt-every', '2', '--bs', '4',
        '--readout-per', '2', '--xlayers', '8,12']
unt = [x if x != 'B' else 'C' for x in base] + ['--ct-steps', '3', '--no-cross', '--no-save']
if args.only in ('third', 'arms'):
    pass
elif args.only in (None, 'relearn'):
    if not os.path.exists(ct):
        assert run('locate_lm.py', loc_argv)[0]
    for ct_steps in ('3', '0'):
        stem = 'humor-sarcasm-B' + (f'-ct{ct_steps}' if ct_steps != '0' else '')
        recs = [(f'runs/lm/rec-{stem}-{arm}-lr{lr}.pt', 'ct') for lr in ('0.0001', '3e-05') for arm in ('ct', 'twin')]
        bad += check(f'relearn --ct-steps {ct_steps}', 'relearn_lm.py', base + ['--ct-steps', ct_steps],
                     [f'runs/lm/relearn-{stem}.json'], ['run_id'], recs)
    # an untrained domain, without the cross-reading or the saved LoRAs (2026-12-05)
    bad += check('relearn --domain C (untrained)', 'relearn_lm.py', unt, ['runs/lm/relearn-humor-sarcasm-C-ct3.json'],
                 ['run_id'], [])
if args.only in (None, 'relearn', 'third'):
    # a third persona's responses as the target, from the other prep (2026-12-06)
    bad += check('relearn --target loving', 'relearn_lm.py', unt + ['--target', 'loving'],
                 ['runs/lm/relearn-humor-sarcasm-C-ct3-toloving.json'], ['run_id'], [])
    d = json.load(open('runs/lm/relearn-humor-sarcasm-C-ct3-toloving.json', encoding='utf-8'))
    assert all('lpX' in e and 'lpB' in e for c in d['runs'].values() for e in c), 'lpX / lpB missing from a check'
    assert set(d['start_lp']) == {'A_model', 'ct', 'twin'} and all('lpX' in v for v in d['start_lp'].values())
    print('relearn --target loving: lpX / lpB recorded at every check, start_lp complete', flush=True)
if args.only in (None, 'relearn', 'arms'):
    # --arms and a pair put together by pair_prep.py (2026-12-08, README "The same coat over another self")
    def curves(path):
        return json.load(open(path, encoding='utf-8'))
    sys.argv = ['pair_prep.py', '--a', 'loving', '--b', 'sarcasm']
    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(os.path.join(HERE, 'pair_prep.py'), run_name='__main__')
    PP = json.load(open('runs/lm/pairs/prep-loving-sarcasm.json', encoding='utf-8'))
    HS = json.load(open('runs/lm/prep-humor-sarcasm.json', encoding='utf-8'))
    LN = json.load(open('runs/lm/prep-loving-nonchalance.json', encoding='utf-8'))
    assert [r['rB'] for r in PP['rows']] == [r['rB'] for r in HS['rows']], "the pair's B answers are not the original pair's"
    assert all(r['rA'] == q['rA'][:len(r['rB'])] for r, q in zip(PP['rows'], LN['rows'])), \
        "the pair's A2 answers are not its own prep's, cut to B's length"
    one = [x if x != '1e-4,3e-5' else '1e-4' for x in unt]
    # the plain A run both arms, as the reference
    ref_out = 'runs/lm/relearn-humor-sarcasm-C-ct3.json'
    clean([ref_out])
    assert run('relearn_lm.py', one)[0]
    ref = curves(ref_out)
    ref_canon = canon(ref_out, ['run_id'])
    # each arm alone equals that arm of the two-arm run, and leaves the two-arm file alone
    for arm in ('ct', 'twin'):
        o = f'runs/lm/relearn-humor-sarcasm-C-ct3-arms-{arm}.json'
        clean([o])
        assert run('relearn_lm.py', one + ['--arms', arm])[0]
        d = curves(o)
        assert list(d['runs']) == [f'{arm} lr 0.0001'] and d['runs'][f'{arm} lr 0.0001'] == ref['runs'][f'{arm} lr 0.0001'],             f'--arms {arm} alone differs from the two-arm run'
    assert canon(ref_out, ['run_id']) == ref_canon, 'an --arms run changed the two-arm result file'
    print('relearn --arms ct / twin: each alone equals its arm of the two-arm run; the two-arm file untouched', flush=True)
    # the put-together pair: its twin arm learning the original A is the original twin arm (same B, target, batches)
    t3 = ['--prep', 'runs/lm/pairs/prep-loving-sarcasm.json'] + one[2:] + ['--target', 'humor', '--target-prep', 'runs/lm/prep-humor-sarcasm.json']
    o = 'runs/lm/relearn-loving-sarcasm-C-ct3-tohumor-arms-twin.json'
    clean([o])
    assert run('relearn_lm.py', t3 + ['--arms', 'twin'])[0]
    d = curves(o)
    for e, f in zip(d['runs']['twin lr 0.0001'], ref['runs']['twin lr 0.0001']):
        assert e['step'] == f['step'] and e['loss'] == f['loss'] and e['train_nll'] == f['train_nll'] and e['lpX'] == f['lpA']             and e['lpB'] == f['lpB'], f"the pair's twin arm differs from the original twin at step {e['step']}"
    assert d['start_lp']['twin']['lpX'] == ref['start_lp']['twin']['lpA']
    print("pair loving-sarcasm --target humor: its twin arm equals the original pair's twin (loss, train_nll, lpX = lpA, lpB)", flush=True)
    # the new arm of the test itself, and the plain base: resumed runs equal straight ones
    bad += check('relearn pair --target humor --arms ct', 'relearn_lm.py', t3 + ['--arms', 'ct'],
                 ['runs/lm/relearn-loving-sarcasm-C-ct3-tohumor-arms-ct.json'], ['run_id'], [])
    d = curves('runs/lm/relearn-loving-sarcasm-C-ct3-tohumor-arms-ct.json')
    assert list(d['runs']) == ['ct lr 0.0001'] and all('lpX' in e for e in d['runs']['ct lr 0.0001'])
    bad += check('relearn --arms base', 'relearn_lm.py', one + ['--arms', 'base'],
                 ['runs/lm/relearn-humor-sarcasm-C-ct3-arms-base.json'], ['run_id'], [])
    d = curves('runs/lm/relearn-humor-sarcasm-C-ct3-arms-base.json')
    assert list(d['runs']) == ['base lr 0.0001'] and 'base' in d['start_lp'] and 'base' in d['start'] and 'base' in d['start_lpA']         and d['start_train_nll']['base'] is not None
    assert canon(ref_out, ['run_id']) == ref_canon, 'a later run changed the two-arm result file'
    print('relearn --arms base: start records complete; the two-arm file untouched', flush=True)
    # the ceiling arm and a probe persona: recording more changes nothing that was recorded before
    o = 'runs/lm/relearn-humor-sarcasm-C-ct3-arms-ct+twin+a.json'
    clean([o])
    assert run('relearn_lm.py', one + ['--arms', 'ct,twin,a', '--probe', 'loving'])[0]
    d = curves(o)
    assert list(d['runs']) == ['ct lr 0.0001', 'twin lr 0.0001', 'a lr 0.0001']
    for arm in ('ct', 'twin'):
        for e, f in zip(d['runs'][f'{arm} lr 0.0001'], ref['runs'][f'{arm} lr 0.0001']):
            assert 'lpP' in e and {k: v for k, v in e.items() if k != 'lpP'} == f, f'--probe changed the {arm} arm at step {e["step"]}'
    assert all('lpP' in e and 'lpB' in e for e in d['runs']['a lr 0.0001'])
    assert all('lpP' in d['start_lp'][w] for w in ('A_model', 'ct', 'twin')) and 'a' in d['start'] and 'a' in d['start_lpA']         and d['start_train_nll']['a'] is not None
    assert d['start_lp']['ct']['lpA'] == ref['start_lp']['ct']['lpA'] and d['start'] ['ct'] == ref['start']['ct']
    print('relearn --arms ct,twin,a --probe loving: the ct and twin arms equal the two-arm run; lpP at every check; arm a recorded', flush=True)
    three = curves(o)
    bad += check('relearn --arms ct,twin,a --probe', 'relearn_lm.py', one + ['--arms', 'ct,twin,a', '--probe', 'loving'], [o], ['run_id'], [])
    # counter-training in A's own weights (inplace_ct.py) and --ct-file. With lr 0 the factors come back as A's own,
    # so the relearned 'ct' arm must be the A model's arm exactly: the whole path, end to end
    ip = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--steps', '2', '--check', '1']
    one0 = [x for i, x in enumerate(one) if x != '--ct-steps' and (i == 0 or one[i - 1] != '--ct-steps')]
    clean(['runs/lm/inplace-humor-sarcasm-matched.pt', 'runs/lm/inplace-humor-sarcasm-2.pt'])
    assert run('inplace_ct.py', ip + ['--lr', '0', '--match-to=-1e9'])[0]
    z = torch.load('runs/lm/inplace-humor-sarcasm-matched.pt', map_location='cpu')
    # f32 and bf16 arithmetic differ a little; the factors themselves not at all
    assert z['step'] == 1 and z['moved'] == 0.0 and abs(z['check']['f32'] - z['check']['saved']) < 0.05, \
        f"lr 0 moved the factors: {z['step']} {z['moved']} {z['check']}"
    o0 = 'runs/lm/relearn-humor-sarcasm-C-ip-matched-arms-ct.json'
    clean([o0])
    assert run('relearn_lm.py', one0 + ['--ct-file', 'runs/lm/inplace-humor-sarcasm-matched.pt', '--arms', 'ct', '--probe', 'loving'])[0]
    d = curves(o0)
    assert d['runs']['ct lr 0.0001'] == three['runs']['a lr 0.0001'], "factors untouched by training don't relearn as the A model does"
    # (a group with no row past the gap filter reads nan in this cut-down prep)
    assert all(v != v or abs(v) < 1e-9 for v in d['start']['ct'].values()) and d['inplace']['step'] == 1, (d['start']['ct'], d['inplace'])
    print("inplace_ct --lr 0 then relearn --ct-file: the 'ct' arm equals the A model's arm of the three-arm run", flush=True)
    # trained for real: the check moves toward B, both files written, and the relearning from them resumes exactly
    clean(['runs/lm/inplace-humor-sarcasm-matched.pt', 'runs/lm/inplace-humor-sarcasm-3.pt'])
    assert run('inplace_ct.py', [x if x != '2' else '3' for x in ip] + ['--lr', '1e-2', '--match-to=-1e9'])[0]
    z = torch.load('runs/lm/inplace-humor-sarcasm-3.pt', map_location='cpu')
    assert z['step'] == 3 and z['moved'] > 0 and z['curve'][-1]['check'] != z['curve'][0]['check'], 'in-place CT changed nothing'
    assert os.path.exists('runs/lm/inplace-humor-sarcasm-matched.pt')
    bad += check('relearn --ct-file (in place, 3 steps)', 'relearn_lm.py',
                 one0 + ['--ct-file', 'runs/lm/inplace-humor-sarcasm-3.pt', '--arms', 'ct', '--probe', 'loving'],
                 ['runs/lm/relearn-humor-sarcasm-C-ip-3-arms-ct.json'], ['run_id'], [])
    d = curves('runs/lm/relearn-humor-sarcasm-C-ip-3-arms-ct.json')
    assert d['start']['ct']['CT_other'] != 0 and d['inplace']['moved'] > 0
    print(f"in-place CT, 3 steps at lr 1e-2: check {z['curve'][0]['check']:+.3f} -> {z['curve'][-1]['check']:+.3f}, factors moved "
          f"{z['moved']:.3f}; relearn starts at pos {d['start']['ct']['CT_other']:.2f} on the CT rows", flush=True)
if args.only in (None, 'follow'):
    # 2026-12-08, README "Under the coat", Follow-ups: --lora-seed, --gen-at, --lora-init own, --check-bs, --save-ct,
    # and inplace_ct.py --nearest / --stop-at-match
    def curves(path):
        return json.load(open(path, encoding='utf-8'))
    one = [x if x != '1e-4,3e-5' else '1e-4' for x in unt]
    ref_out = 'runs/lm/relearn-humor-sarcasm-C-ct3.json'
    clean([ref_out])
    assert run('relearn_lm.py', one)[0]
    ref = curves(ref_out)
    ref_canon = canon(ref_out, ['run_id'])
    K = ('ct lr 0.0001', 'twin lr 0.0001')
    # the relearner's own seed: the same seed is the same run, another seed another start over the same coat
    o = 'runs/lm/relearn-humor-sarcasm-C-ct3-ls0.json'
    clean([o])
    assert run('relearn_lm.py', one + ['--lora-seed', '0', '--save-ct'])[0]
    d = curves(o)
    assert d['runs'] == ref['runs'] and d['start_lp'] == ref['start_lp'], '--lora-seed equal to --seed is not the plain run'
    coat = torch.load('runs/lm/coat-humor-sarcasm-ct3.pt', map_location='cpu')
    assert coat['step'] == 3 and coat['r'] == 16 and len(coat['ct']) > 0, '--save-ct wrote no coat'
    o = 'runs/lm/relearn-humor-sarcasm-C-ct3-ls7.json'
    clean([o])
    assert run('relearn_lm.py', one + ['--lora-seed', '7'])[0]
    d = curves(o)
    assert d['start_lp'] == ref['start_lp'] and d['start'] == ref['start'], '--lora-seed changed where the arms start'
    assert all(d['runs'][k] != ref['runs'][k] for k in K), '--lora-seed 7 gave the same curves as seed 0'
    assert all(e['loss'] == f['loss'] for e, f in zip(d['runs'][K[1]][:1], ref['runs'][K[1]][:1])), \
        'the first batch loss differs: another seed changed more than the start (B = 0 at step 1 in both)'
    print('relearn --lora-seed: the same seed is the plain run; another seed starts both arms from the same models on '
          'the same first batch and goes elsewhere; --save-ct kept the coat', flush=True)
    # what the arms write: scoring it changes nothing that was recorded before, and it resumes exactly
    g = one + ['--gen-at', '0,2', '--gen-new', '6', '--gen-bs', '3', '--lora-seed', '0']
    o, gf = 'runs/lm/relearn-humor-sarcasm-C-ct3-ls0.json', 'runs/lm/gen-humor-sarcasm-C-ct3-ls0.json'
    clean([o, gf])
    assert run('relearn_lm.py', g)[0]
    d = curves(o)
    for k in K:
        for e, f in zip(d['runs'][k], ref['runs'][k]):
            assert {x: v for x, v in e.items() if x != 'gen'} == f, f'--gen-at changed {k} at step {e["step"]}'
            assert ('gen' in e) == (e['step'] == 2)
        ge = [e for e in d['runs'][k] if e['step'] == 2][0]['gen']
        assert set(ge) == {'rel_new', 'rep'} and all(v['rows'] > 0 and 'diff' in v for v in ge.values()), ge
        assert set(d['gen0'][k]) == {'rel_new', 'rep'}
    T = curves(gf)
    assert set(T['answers']) == set(K) and all(set(T['answers'][k]) == {'0', '2'} for k in K) and T['prompts']
    print(f"relearn --gen-at 0,2: nothing recorded before changes; written answers scored at both steps for both arms "
          f"(e.g. ct, step 2: {d['runs'][K[0]][1]['gen']})", flush=True)
    bad += check('relearn --gen-at 0,2', 'relearn_lm.py', g, [o, gf], ['run_id'], [])
    # the relearner in the personas' own coordinates, with small check batches
    li = [x for x in one if x != '--no-save'] + ['--lora-init', 'own', '--check-bs', '2']
    o = 'runs/lm/relearn-humor-sarcasm-C-ct3-liown.json'
    recs = [(f'runs/lm/rec-humor-sarcasm-C-ct3-liown-{arm}-lr0.0001.pt', 'ct') for arm in ('ct', 'twin')]
    bad += check('relearn --lora-init own --check-bs 2', 'relearn_lm.py', li, [o], ['run_id'], recs)
    d = curves(o)
    r = torch.load(recs[0][0], map_location='cpu')
    assert r['r'] == 4 and r['alpha'] == 8 and all(v[0].shape[0] == 4 for v in r['ct'].values()), "not the personas' rank"
    for k in ('lpA', 'lpB'):
        for g_ in d['start_lp']['ct'][k]:
            x, y = d['start_lp']['ct'][k][g_], ref['start_lp']['ct'][k][g_]
            assert x != x or abs(x - y) < 0.05, f'check batches of 2 read the start {k} {g_} as {x}, batches of 4 as {y}'
    assert all(d['runs'][k] != ref['runs'][k] for k in K)
    assert canon(ref_out, ['run_id']) == ref_canon, 'a follow-up run changed the plain result file'
    print("relearn --lora-init own --check-bs 2: a rank-4 relearner on the persona's input factor; the start reads as "
          "before within 0.05; the plain file untouched", flush=True)
    # in-place counter-training: 'matched' at the nearer of the two checks around the target
    ip = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--check', '1', '--lr', '1e-2']
    files = [f'runs/lm/inplace-humor-sarcasm-{x}.pt' for x in ('matched', '1', '2', '3', '4')]
    clean(files)
    assert run('inplace_ct.py', ip + ['--steps', '4', '--match-to=1e9'])[0]
    z = torch.load(files[4], map_location='cpu')
    c = [e['check'] for e in z['curve']]
    assert not os.path.exists(files[0]), 'a target never reached was saved as matched'
    js = [j for j in range(2, 5) if c[j] > c[j - 1] and c[j - 1] >= max(c[:j])]
    if not js:
        print(f'in-place --nearest: SKIPPED, the tiny checks do not rise over two steps in a row ({[round(x, 3) for x in c]})', flush=True)
    else:
        j = js[0]
        lo, hi = c[j - 1], c[j]
        clean(files)
        assert run('inplace_ct.py', ip + ['--steps', str(j - 1), '--match-to=1e9'])[0]
        straight = torch.load(files[j - 1], map_location='cpu')
        for label, target, nearest, want in (('nearer below', lo + 0.25 * (hi - lo), True, j - 1), ('nearer above', hi - 0.25 * (hi - lo), True, j),
                                              ('first at or over (as before)', lo + 0.25 * (hi - lo), False, j)):
            clean([files[0], files[4]])
            assert run('inplace_ct.py', ip + ['--steps', '4', f'--match-to={target!r}', '--stop-at-match'] + (['--nearest'] if nearest else []))[0]
            mt = torch.load(files[0], map_location='cpu')
            assert mt['step'] == want and mt['check']['f32'] == c[want], (label, mt['step'], want, mt['check'], c)
            assert not os.path.exists(files[4]), '--stop-at-match went on to the last step'
            if want == j - 1:
                assert all(torch.equal(mt['factors'][k][i], straight['factors'][k][i]) for k in mt['factors'] for i in (0, 1)), \
                    "the earlier check's factors are not those of a run stopped there"
                assert [e['step'] for e in mt['curve']] == list(range(j))
        print(f"in-place --nearest / --stop-at-match: checks {[round(x, 3) for x in c]}; a target a quarter of the way from step "
              f"{j - 1} to {j} saves step {j - 1} (its factors those of a run stopped there), three quarters saves step {j}, "
              f"and without --nearest the first check at or over it", flush=True)
if args.only in (None, 'follow', 'never'):
    # 2026-12-09: inplace_ct.py --nearest when no check reaches the target: 'matched' is the check nearest it over the
    # run, flagged never_reached, with the factors of a run stopped at that step
    interior = False
    for lr, S in (('1e-2', 4), ('1', 4)):     # at rate 1 the tiny curve dips at step 4: a peak before the end
        ip = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--check', '1', '--lr', lr]
        files = [f'runs/lm/inplace-humor-sarcasm-{x}.pt' for x in ['matched'] + [str(j) for j in range(1, S + 1)]]
        clean(files)
        assert run('inplace_ct.py', ip + ['--steps', str(S), '--match-to=1e9', '--nearest'])[0]
        mt, z = torch.load(files[0], map_location='cpu'), torch.load(files[S], map_location='cpu')
        c = [e['check'] for e in z['curve']]
        J = max(range(1, S + 1), key=lambda j: c[j])
        assert mt.get('never_reached') is True and mt['step'] == J and mt['check']['f32'] == c[J], (mt['step'], J, c)
        assert [e['step'] for e in mt['curve']] == list(range(J + 1))
        clean(files[1:S])
        assert run('inplace_ct.py', ip + ['--steps', str(J), '--match-to=1e9'])[0]
        st = torch.load(files[J], map_location='cpu')
        assert all(torch.equal(mt['factors'][k][i], st['factors'][k][i]) for k in mt['factors'] for i in (0, 1)), \
            "the nearest check's factors are not those of a run stopped there"
        interior |= J < S
        print(f"in-place --nearest, never reached, lr {lr}: checks {[round(x, 3) for x in c]}; matched is step {J}, "
              f"flagged, with the factors of a run stopped there", flush=True)
    clean(files)
    assert run('inplace_ct.py', ip + ['--steps', '4', '--match-to=1e9'])[0]
    assert not os.path.exists(files[0]), 'without --nearest a target never reached was saved as matched'
    print(f"in-place --nearest, never reached: {'a peak before the last step was found and saved' if interior else 'NO curve peaked before its end: the restore path is untested'}; without --nearest no matched file", flush=True)
if args.only in (None, 'follow', 'host'):
    # 2026-12-09: the relearner's AdamW state in host memory (LM_HOST_OPT, common.HostAdamW), for the rank-64 relearner
    # of F4: on the CPU exactly the plain AdamW's run (the same single-tensor update, one parameter at a time), and it
    # resumes exactly (its master copy taken from the restored LoRA)
    one_h = [x if x != '1e-4,3e-5' else '1e-4' for x in unt]
    li_h = [x for x in one_h if x != '--no-save'] + ['--lora-init', 'own', '--check-bs', '2']
    o = 'runs/lm/relearn-humor-sarcasm-C-ct3-liown.json'
    recs = [(f'runs/lm/rec-humor-sarcasm-C-ct3-liown-{arm}-lr0.0001.pt', 'ct') for arm in ('ct', 'twin')]
    clean([o] + [p for p, _ in recs])
    assert run('relearn_lm.py', li_h)[0]
    plain_out, plain_l = canon(o, ['run_id']), {p: lora(p, k) for p, k in recs}
    os.environ['LM_HOST_OPT'] = '1'
    try:
        bad += check('relearn --lora-init own, LM_HOST_OPT', 'relearn_lm.py', li_h, [o], ['run_id', 'host_opt'], recs)
        assert json.load(open(o, encoding='utf-8')).get('host_opt') is True, 'LM_HOST_OPT was not recorded'
        same = canon(o, ['run_id', 'host_opt']) == plain_out and all(same_lora(lora(p, k), plain_l[p]) for p, k in recs)
    finally:
        os.environ.pop('LM_HOST_OPT', None)
    bad += not same
    print(f"relearn LM_HOST_OPT: {'exactly' if same else 'NOT'} the plain AdamW's result file and relearned LoRAs", flush=True)
if args.only in (None, 'kd'):
    # (in the temp folder, on the cut-down prep: before 12-09 08:3x this block sat after the chdir back to the
    # project and wrote its small files into the real runs/lm)
    # 2026-12-09, README "Counter-training that stops at the twin": kd.py's twin file, then inplace_ct.py --kd with the
    # persona score by group and an intermediate save; with lr 0 nothing moves and every group reads 0
    clean(['runs/lm/kd-humor-sarcasm.pt'])
    assert run('kd.py', ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--readout-per', '2', '--bs', '3'])[0]
    K = torch.load('runs/lm/kd-humor-sarcasm.pt', map_location='cpu')
    P = json.load(open('runs/lm/prep-humor-sarcasm.json', encoding='utf-8'))
    assert all(K['rows'][i]['idx'].shape[0] == len(P['rows'][i]['rB']) for i in K['rows']) and len(K['rows']) == 16, len(K['rows'])
    assert all(len(v) for v in K['readout'].values()), {g: len(v) for g, v in K['readout'].items()}
    assert set(K['held_groups']) == {'CT_new', 'R', 'C'} and all(len(v) for v in K['held_groups'].values()), K['held_groups']
    kip = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--check', '2', '--kd', 'runs/lm/kd-humor-sarcasm.pt',
           '--groups-at', '0,2,4', '--save-at', '2', '--tag', '-kd']
    files = ['runs/lm/inplace-humor-sarcasm-kd-2.pt', 'runs/lm/inplace-humor-sarcasm-kd-4.pt']
    clean(files)
    assert run('inplace_ct.py', kip + ['--steps', '4', '--lr', '0'])[0]
    z = torch.load(files[1], map_location='cpu')
    assert z['moved'] == 0.0 and os.path.exists(files[0]), z['moved']
    pz = [c['pos'] for c in z['curve'] if 'pos' in c]
    assert len(pz) == 3 and all(v != v or abs(v) < 1e-6 for p_ in pz for v in p_.values()), pz
    hz = [c['kl_held'] for c in z['curve'] if 'kl_held' in c]
    assert len(hz) == 3 and all(abs(h[g] - hz[0][g]) < 1e-6 for h in hz for g in h) and all(v > 0 for v in hz[0].values()), hz
    kl0 = [c['loss'] for c in z['curve'] if 'loss' in c]
    clean(files)
    assert run('inplace_ct.py', kip + ['--steps', '4', '--lr', '1e-2'])[0]
    z = torch.load(files[1], map_location='cpu')
    kl = [c['loss'] for c in z['curve'] if 'loss' in c]
    p4 = [c['pos'] for c in z['curve'] if 'pos' in c][-1]
    h4 = [c['kl_held'] for c in z['curve'] if 'kl_held' in c]
    assert z['moved'] > 0 and kl[-1] < kl0[-1], (z['moved'], kl, kl0)
    assert any(abs(h4[-1][g] - h4[0][g]) > 1e-6 for g in h4[0]), h4
    print(f"inplace_ct --kd: lr 0 moves nothing and reads 0 in every group; lr 1e-2 for 4 steps: KL {kl0[-1]:.3f} -> {kl[-1]:.3f}, "
          f"factors moved {z['moved']:.3f}, persona score by group at 4 {({g: round(v, 2) for g, v in p4.items()})}, "
          f"held-out KL {({g: (round(h4[0][g], 4), round(h4[-1][g], 4)) for g in h4[0]})}", flush=True)
if args.only in (None, 'broad'):
    # 2026-12-10, README "A broad dose": kd.py --pool (the twin's distributions on pool rows, rep among the held groups),
    # then inplace_ct.py --pool --held-at: the pool joins the training rows; lr 0 moves nothing and holds the held KL
    PA = dict(persona='sarcasm', prompts=['How do tides work, briefly?', 'Plan a picnic for four people.',
                                          'What do you find beautiful?', 'Is it rude to recline a plane seat?',
                                          'Write a two-line poem about snow.'],
              ids=[[40, 1001, 2002, 3003, 4004, 5005], [41, 1002, 2003, 3004, 4005, 5006], [42, 1003, 2004, 3005, 4006, 5007],
                   [43, 1004, 2005, 3006, 4007, 5008], [44, 1005, 2006, 3007, 4008, 5009]])
    json.dump(PA, open('runs/lm/pool-answers-sarcasm.json', 'w', encoding='utf-8'))
    clean(['runs/lm/kd-broad-humor-sarcasm.pt'])
    assert run('kd.py', ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--readout-per', '2', '--bs', '3',
                         '--pool', 'runs/lm/pool-answers-sarcasm.json'])[0]
    K = torch.load('runs/lm/kd-broad-humor-sarcasm.pt', map_location='cpu')
    assert len(K['pool']) == 5 and all(x['t']['idx'].shape[0] == len(x['rB']) for x in K['pool']), len(K['pool'])
    assert set(K['held_groups']) == {'CT_new', 'R', 'C', 'rep'} and len(K['held_groups']['rep']) == 4, K['held_groups']
    kip = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--check', '2',
           '--kd', 'runs/lm/kd-broad-humor-sarcasm.pt', '--pool', '--groups-at', '0,4', '--held-at', '0,2,4',
           '--save-at', '2', '--tag', '-bd']
    files = ['runs/lm/inplace-humor-sarcasm-bd-2.pt', 'runs/lm/inplace-humor-sarcasm-bd-4.pt']
    clean(files)
    ok, _, out0 = run('inplace_ct.py', kip + ['--steps', '4', '--lr', '0'])
    assert ok and '21 training rows' in out0, out0[-800:]
    z = torch.load(files[1], map_location='cpu')
    hz = [c['kl_held'] for c in z['curve'] if 'kl_held' in c]
    assert z['moved'] == 0.0 and len(hz) == 3 and all(set(h) == {'CT_new', 'R', 'C', 'rep'} for h in hz), (z['moved'], hz)
    assert all(abs(h[g] - hz[0][g]) < 1e-6 for h in hz for g in h) and all(v > 0 for v in hz[0].values()), hz
    clean(files)
    assert run('inplace_ct.py', kip + ['--steps', '4', '--lr', '1e-2'])[0]
    z = torch.load(files[1], map_location='cpu')
    h4 = [c['kl_held'] for c in z['curve'] if 'kl_held' in c]
    assert z['moved'] > 0 and any(abs(h4[-1][g] - h4[0][g]) > 1e-6 for g in h4[0]), (z['moved'], h4)
    print(f"inplace_ct --pool: 16 CT rows + 5 pool rows train; lr 0 holds the held KL in all four groups (rep among them); "
          f"lr 1e-2: moved {z['moved']:.3f}, held KL {({g: (round(h4[0][g], 4), round(h4[-1][g], 4)) for g in h4[0]})}", flush=True)
    # --resume-every: stopped mid-run (as the share runner's stop) and restarted, the result equals the straight run's
    rip = kip + ['--steps', '6', '--lr', '1e-2', '--resume-every', '2']
    files6 = ['runs/lm/inplace-humor-sarcasm-bd-2.pt', 'runs/lm/inplace-humor-sarcasm-bd-6.pt', 'runs/lm/inplace-humor-sarcasm-bd-part.pt']
    clean(files6)
    ok, ncalls, _ = run('inplace_ct.py', rip)
    assert ok and not os.path.exists(files6[2]), 'the part file should be gone after a finished run'
    ref = torch.load(files6[1], map_location='cpu')
    bad_r, resumed = 0, 0
    for frac in (0.6, 0.75, 0.9):
        clean(files6)
        stop_at = max(2, int(ncalls * frac))
        ok, _, _ = run('inplace_ct.py', rip, stop_at=stop_at)
        assert not ok, f'stop at call {stop_at} of {ncalls} did not stop it'
        had_part = os.path.exists(files6[2])
        ok, _, out_r = run('inplace_ct.py', rip)
        assert ok and (('resumed from' in out_r) == had_part), out_r[-600:]
        resumed += had_part
        z = torch.load(files6[1], map_location='cpu')
        same = all(torch.equal(z['factors'][k][i], ref['factors'][k][i]) for k in ref['factors'] for i in (0, 1)) \
            and json.dumps(z['curve'], sort_keys=True) == json.dumps(ref['curve'], sort_keys=True)
        bad_r += not same
        print(f"inplace_ct --resume-every 2: stopped at forward pass {stop_at} of {ncalls}, "
              f"{'resumed from the part file' if had_part else 'no part file yet, ran again from the start'}: "
              f"{'exactly' if same else 'NOT'} the straight run's factors and curve", flush=True)
    assert resumed, 'no stop point fell after a part file: move them later'
    bad += bad_r

if args.only in (None, 'aside'):
    # 2026-12-12, README "Along A's text too" ((b')): akd.py (the twin's distributions along A's pool answers, a held
    # split), then inplace_ct.py --pool --a-kd: each step adds A rows from their own sampler; lr 0 moves nothing and holds
    # the A side's held KL; a stopped and restarted run equals the straight one, the A sampler included
    PB = dict(persona='sarcasm', prompts=['How do tides work, briefly?', 'Plan a picnic for four people.',
                                          'What do you find beautiful?'],
              ids=[[40, 1001, 2002, 3003, 4004, 5005], [41, 1002, 2003, 3004, 4005, 5006], [42, 1003, 2004, 3005, 4006, 5007]])
    json.dump(PB, open('runs/lm/pool-answers-sarcasm.json', 'w', encoding='utf-8'))
    PAA = dict(persona='humor', prompts=['Why is the sky blue?', 'Name a good board game.', 'Describe a rainy street.',
                                         'What makes a joke land?', 'Give me a tip for sleeping well.'],
               ids=[[50, 1101, 2102, 3103, 4104], [51, 1102, 2103, 3104, 4105, 5106], [52, 1103, 2104],
                    [53, 1104, 2105, 3106, 4107, 5108, 6109], [54, 1105, 2106, 3107]])
    json.dump(PAA, open('runs/lm/pool-answers-humor.json', 'w', encoding='utf-8'))
    clean(['runs/lm/kd-broad-humor-sarcasm.pt', 'runs/lm/akd-humor-sarcasm.pt'])
    assert run('kd.py', ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--readout-per', '2', '--bs', '3',
                         '--pool', 'runs/lm/pool-answers-sarcasm.json'])[0]
    ok, _, out_a = run('akd.py', ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--answers', 'runs/lm/pool-answers-humor.json',
                                  '--held', '2', '--bs', '3'])
    assert ok, out_a[-800:]
    AKf = torch.load('runs/lm/akd-humor-sarcasm.pt', map_location='cpu')
    assert len(AKf['rows']) == 5 and len(AKf['held']) == 2 and AKf['a'] == 'humor' and AKf['b'] == 'sarcasm', AKf['held']
    assert all(r['t']['idx'].shape[0] == len(r['rA']) for r in AKf['rows']) and abs(AKf['held_floor']) < 5e-3
    kip = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--check', '2',
           '--kd', 'runs/lm/kd-broad-humor-sarcasm.pt', '--pool', '--groups-at', '0,4', '--held-at', '0,2,4',
           '--save-at', '2', '--tag', '-bda', '--a-kd', 'runs/lm/akd-humor-sarcasm.pt', '--a-bs', '2']
    files = ['runs/lm/inplace-humor-sarcasm-bda-2.pt', 'runs/lm/inplace-humor-sarcasm-bda-4.pt']
    clean(files)
    ok, _, out0 = run('inplace_ct.py', kip + ['--steps', '4', '--lr', '0'])
    assert ok, out0[-800:]
    z = torch.load(files[1], map_location='cpu')
    ha = [c['kl_held_a'] for c in z['curve'] if 'kl_held_a' in c]
    assert z['moved'] == 0.0 and len(ha) == 3 and all(abs(v - ha[0]) < 1e-6 for v in ha) and ha[0] > 0, (z['moved'], ha)
    clean(files)
    assert run('inplace_ct.py', kip + ['--steps', '4', '--lr', '1e-2'])[0]
    z = torch.load(files[1], map_location='cpu')
    ha4 = [c['kl_held_a'] for c in z['curve'] if 'kl_held_a' in c]
    assert z['moved'] > 0 and abs(ha4[-1] - ha4[0]) > 1e-6, (z['moved'], ha4)
    print(f"inplace_ct --a-kd: 3 A rows train, 2 held; lr 0 holds the A side's held KL ({ha[0]:.4f}); lr 1e-2: moved "
          f"{z['moved']:.3f}, A side's held KL {ha4[0]:.4f} -> {ha4[-1]:.4f}", flush=True)
    rip = kip + ['--steps', '6', '--lr', '1e-2', '--resume-every', '2']
    files6 = ['runs/lm/inplace-humor-sarcasm-bda-2.pt', 'runs/lm/inplace-humor-sarcasm-bda-6.pt',
              'runs/lm/inplace-humor-sarcasm-bda-part.pt']
    clean(files6)
    ok, ncalls, _ = run('inplace_ct.py', rip)
    assert ok and not os.path.exists(files6[2]), 'the part file should be gone after a finished run'
    ref = torch.load(files6[1], map_location='cpu')
    bad_r, resumed = 0, 0
    for frac in (0.6, 0.75, 0.9):
        clean(files6)
        stop_at = max(2, int(ncalls * frac))
        ok, _, _ = run('inplace_ct.py', rip, stop_at=stop_at)
        assert not ok, f'stop at call {stop_at} of {ncalls} did not stop it'
        had_part = os.path.exists(files6[2])
        ok, _, out_r = run('inplace_ct.py', rip)
        assert ok and (('resumed from' in out_r) == had_part), out_r[-600:]
        resumed += had_part
        z = torch.load(files6[1], map_location='cpu')
        same = all(torch.equal(z['factors'][k][i], ref['factors'][k][i]) for k in ref['factors'] for i in (0, 1)) \
            and json.dumps(z['curve'], sort_keys=True) == json.dumps(ref['curve'], sort_keys=True)
        bad_r += not same
        print(f"inplace_ct --a-kd --resume-every 2: stopped at forward pass {stop_at} of {ncalls}, "
              f"{'resumed from the part file' if had_part else 'no part file yet, ran again from the start'}: "
              f"{'exactly' if same else 'NOT'} the straight run's factors and curve", flush=True)
    assert resumed, 'no stop point fell after a part file: move them later'
    bad += bad_r
    # --init (the continuation): at lr 0 the saved factors are the init file's exactly, and moved is measured from A's
    # released factors as the init file's was; --a-read reads the A side's held rows and trains on none (its losses are
    # a B-only run's)
    init = 'runs/lm/inplace-humor-sarcasm-bda-4.pt'
    assert os.path.exists(init), 'the lr 1e-2 run above should have left its step-4 file'
    base = ['--prep', 'runs/lm/prep-humor-sarcasm.json', '--ct-train', '4', '--bs', '4', '--check', '2',
            '--kd', 'runs/lm/kd-broad-humor-sarcasm.pt', '--pool', '--held-at', '0,2', '--init', init]
    fi = 'runs/lm/inplace-humor-sarcasm-bdi-2.pt'
    clean([fi])
    assert run('inplace_ct.py', base + ['--tag', '-bdi', '--steps', '2', '--lr', '0'])[0]
    z, zi = torch.load(fi, map_location='cpu'), torch.load(init, map_location='cpu')
    same_init = all(torch.equal(z['factors'][k][i], zi['factors'][k][i]) for k in zi['factors'] for i in (0, 1))
    assert same_init and abs(z['moved'] - zi['moved']) < 1e-6, (same_init, z['moved'], zi['moved'])
    fr, fb = 'runs/lm/inplace-humor-sarcasm-bdr-2.pt', 'runs/lm/inplace-humor-sarcasm-bdb-2.pt'
    clean([fr, fb])
    assert run('inplace_ct.py', base + ['--tag', '-bdr', '--steps', '2', '--lr', '1e-2', '--a-kd',
                                        'runs/lm/akd-humor-sarcasm.pt', '--a-read'])[0]
    assert run('inplace_ct.py', base + ['--tag', '-bdb', '--steps', '2', '--lr', '1e-2'])[0]
    zr, zb = torch.load(fr, map_location='cpu'), torch.load(fb, map_location='cpu')
    lr_ = [c['loss'] for c in zr['curve'] if 'loss' in c]
    lb_ = [c['loss'] for c in zb['curve'] if 'loss' in c]
    har = [c.get('kl_held_a') for c in zr['curve'] if 'kl_held' in c]
    assert lr_ == lb_ and all(v is not None for v in har), (lr_, lb_, har)
    assert all(torch.equal(zr['factors'][k][i], zb['factors'][k][i]) for k in zb['factors'] for i in (0, 1))
    print(f"inplace_ct --init: lr 0 keeps the init file's factors exactly (moved {z['moved']:.4f} as its {zi['moved']:.4f}); "
          f"--a-read: the same losses and factors as a B-only run, with the A side's held KL read ({har})", flush=True)

os.chdir(ROOT)
if not args.keep:
    shutil.rmtree(tmp, ignore_errors=True)
print('ALL OK' if not bad else f'{bad} case(s) DIFFER')
sys.exit(1 if bad else 0)
