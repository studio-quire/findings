"""CPU check of where_lm.py with the tiny model (tiny.py): the per-position CT mask means what where_lm's docstring
says (on hidden states), the script's full and empty subsets equal CT on and off, and a run stopped anywhere and
restarted gives the straight run's result. ~2-5 min on 2 threads.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/test_where.py [--keep]
Rowen (Claude Opus 5.5), 2026-11-29."""
import argparse, contextlib, io, json, os, runpy, shutil, sys, tempfile, time
import numpy as np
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

# --- 1. the mask, on hidden states ---
tok, m = C.load(personas=('humor',))
C.set_persona(m, 'humor')
C.add_ct(m, seed=1)
g = torch.Generator().manual_seed(1)
for d in m.wraps.values():
    d.ct_B.data = torch.randn(d.ct_B.shape, generator=g) * 0.3      # a CT that changes things
ids, att, rm, lens = C.pack(tok, [('Hello there, how are you today?', [9707, 11, 1246]),
                                  ('Why is the sky blue?', [785, 12884, 374, 6303, 1576, 13])])
T, real, k = ids.shape[1], att.bool(), 24


def hidden(ct, mask=None):
    C.set_ct(m, ct); C.set_ct_mask(m, mask)
    with torch.no_grad():
        h = m.model(input_ids=ids, attention_mask=att).last_hidden_state
    C.set_ct_mask(m, None)
    return h


h_off, h_on = hidden(False), hidden(True)
assert not torch.equal(h_off[real], h_on[real]), 'the test CT changes nothing'
assert torch.equal(hidden(True, torch.ones(2, T))[real], h_on[real]), 'mask of ones != CT on'
assert torch.equal(hidden(True, torch.zeros(2, T))[real], h_off[real]), 'mask of zeros != CT off'
mk = torch.ones(2, T); mk[:, :k] = 0
h = hidden(True, mk)
later = real.clone(); later[:, :k] = False
assert torch.equal(h[:, :k], h_off[:, :k]), 'CT off on the prefix: the prefix is not the old model exactly'
assert not torch.equal(h[later], h_off[later]) and not torch.equal(h[later], h_on[later])
mk = torch.zeros(2, T); mk[:, :k] = 1
h = hidden(True, mk)
assert torch.equal(h[:, :k], h_on[:, :k]), 'CT on the prefix only: the prefix is not the CT model exactly'
assert not torch.equal(h[later], h_on[later]) and not torch.equal(h[later], h_off[later])
print(f'mask semantics ok ({time.time() - t0:.0f} s)', flush=True)
del m


# --- 2. the script ---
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


tmp = tempfile.mkdtemp(prefix='lm-where-')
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
    argv, outp, partp = ['--locate', 'runs/lm/locate-humor-sarcasm.json', '--bs', '4'], 'runs/lm/where-humor-sarcasm.json', \
        'runs/lm/where-humor-sarcasm.part.pt'
    done, total = run('where_lm.py', argv)
    assert done and not os.path.exists(partp)
    ref = json.load(open(outp, encoding='utf-8'))
    ref.pop('resumes')
    pr = ref['per_row']
    assert all(v == 0.0 or np.isnan(v) for v in ref['where'][''].values()), ref['where']['']
    # CT on everywhere, scored the same way here: must equal the full subset exactly
    tok, m = C.load(personas=('humor', 'sarcasm'))
    tok.padding_side = 'right'
    C.load_ct(m, 'runs/lm/ct-humor-sarcasm.pt')
    C.set_persona(m, 'humor'); C.set_ct(m, True)
    s_on = C.persona_score(m, tok, [rows[i] for i in pr['read']], bs=4)
    C.set_ct(m, False)
    s_off = C.persona_score(m, tok, [rows[i] for i in pr['read']], bs=4)
    del m
    assert s_on == pr['ct_SUHR'], 'full subset != CT on'
    assert s_off == pr['ct_none'] == pr['A'], 'empty subset != CT off'
    assert len({json.dumps(pr[f'ct_{s}']) for s in ('S', 'U', 'H', 'R', 'SUHR', 'none')}) == 6, 'subsets coincide'
    print(f'straight run: {total} forward passes; full and empty subsets exact ({time.time() - t0:.0f} s)', flush=True)
    for plan in ([2], [int(total * 0.3)], [int(total * 0.5), int(total * 0.2)], [total - 1], [3, 3, 3]):
        if os.path.exists(outp):
            os.remove(outp)
        seen = []
        for s in plan:
            done, n = run('where_lm.py', argv, s)
            seen.append('finished' if done else f'stopped at pass {n}')
            if done:
                break
        if not done:
            done, n = run('where_lm.py', argv)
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
