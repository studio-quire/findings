"""X2's pick for README "Two more controls" (fixed 2026-12-13 before any run): KL(twin || model) along the held rows of
each candidate's akd.py --other file (the held_a of inplace_ct.py, the same rows, batching and mean), for the broad
step-1,500 models (b) (poeticism's) and (b2) (loving's) of pair 2. Nonchalance's file and A's own are measured too, as
a check that this reproduces inplace_ct.py's step-0 values ((b): 0.0480 and 0.0739; (b2) along A's: 0.0598).
X2: among the candidates at 0.060 or more for (b) (A's text reads 0.074 for (b), B's held-out answers 0.044,
nonchalance's 0.048), the one with the smaller (b) - (b2) difference, so as not to pick for the A model's own excess
(Fable's design check, review-atext-1213.md, change 3); none at 0.060 = (b)+X2 isn't run. The check values must hold
within 0.001 or nothing is written. -> runs/lm/xpick.json
Each model is measured in a process of its own (--only b|b2 -> runs/lm/xpick-<b|b2>.json; the first job held both
models at once, 9.8 GB, and was evicted, 2026-12-13 04:08); without --only it runs the missing ones, then picks.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/xpick.py      (LM_DRY=1 stops at the first model load)
Rowen (Claude Opus 5.5), 2026-12-13."""
import json, os, subprocess, sys, time
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import kd

B = 'mathematical'
MODELS = (('b', 'poeticism', 'runs/lm/inplace-poeticism-mathematical-s0bd-1500.pt'),
          ('b2', 'loving', 'runs/lm/inplace-loving-mathematical-s0bd-1500.pt'))
FILES = {'humor': 'runs/lm/xkd-humor-poeticism-mathematical.pt', 'sarcasm': 'runs/lm/xkd-sarcasm-poeticism-mathematical.pt',
         'nonchalance': 'runs/lm/xkd-nonchalance-poeticism-mathematical.pt', 'poeticism (A)': 'runs/lm/akd-poeticism-mathematical.pt'}
CANDS, BAR, OUT, CHECK_BS = ('humor', 'sarcasm'), 0.060, 'runs/lm/xpick.json', 2
t0 = time.time()


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


def held_rows(path):
    AK = torch.load(path, map_location='cpu')
    assert AK['b'] == B, (path, AK['b'])
    hs = set(AK['held'])
    return [(r['prompt'], r['rA'], r['t']) for i, r in enumerate(AK['rows']) if i in hs]


def held_kl(m, tok, rows):
    m.eval()
    per = []
    for k in range(0, len(rows), CHECK_BS):
        part = rows[k:k + CHECK_BS]
        with torch.no_grad():
            h, row = kd._positions(m, tok, [(p_, r_) for p_, r_, _ in part])
            lp = m.lm_head(h).float().log_softmax(-1)
            t = {key: torch.cat([x[2][key] for x in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
            v = kd.kl(lp, t)
            per += [float(v[row == j].mean()) for j in range(len(part))]
        del h, lp, t, v
    if C.DEV == 'cuda':
        torch.cuda.empty_cache()
    return sum(per) / len(per)


ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
if ONLY is None:
    for lab, _, _ in MODELS:
        if os.environ.get('LM_DRY') or not os.path.exists(f'runs/lm/xpick-{lab}.json'):
            rc = subprocess.run([sys.executable, os.path.abspath(__file__), '--only', lab]).returncode
            if rc:
                sys.exit(rc)
    if os.environ.get('LM_DRY'):
        sys.exit(0)
    res = {lab: json.load(open(f'runs/lm/xpick-{lab}.json', encoding='utf-8')) for lab, _, _ in MODELS}
rows = {x: held_rows(p) for x, p in FILES.items() if ONLY and not os.environ.get('LM_DRY')}
for lab, who, init in MODELS:
    if lab != ONLY:
        continue
    res = {}
    tok, m = C.load(personas=(who,))
    if os.environ.get('LM_DRY'):
        log('LM_DRY: stopping at the model load')
        sys.exit(0)
    C.stop_if_asked()
    tok.padding_side = 'right'
    INIT = torch.load(init, map_location='cpu')
    assert (INIT['a'], INIT['b']) == (who, B), (init, INIT['a'], INIT['b'])
    with torch.no_grad():
        for k, d in m.wraps.items():
            a0, b0, s = d.personas.pop(who)
            pa = torch.nn.Parameter(INIT['factors'][k][0].to(C.DEV, torch.float32), requires_grad=False)
            pb = torch.nn.Parameter(INIT['factors'][k][1].to(C.DEV, torch.float32), requires_grad=False)
            d.personas['A*'] = (pa, pb, s)
            d.active = 'A*'
            del a0, b0
    del INIT
    res[lab] = {}
    for x, r in rows.items():
        res[lab][x] = held_kl(m, tok, r)
        log(f'({lab}) at 1,500 along {x}\'s held rows ({len(r)}): KL(twin || model) {res[lab][x]:.4f}')
    json.dump(res[lab], open(f'runs/lm/xpick-{lab}.json', 'w', encoding='utf-8'), indent=1)
    log(f'wrote runs/lm/xpick-{lab}.json')
    sys.exit(0)
assert (abs(res['b']['nonchalance'] - 0.0480) < 0.001 and abs(res['b']['poeticism (A)'] - 0.0739) < 0.001
        and abs(res['b2']['poeticism (A)'] - 0.0598) < 0.001), ('the check values do not reproduce inplace_ct.py', res)
diff = {x: res['b'][x] - res['b2'][x] for x in res['b']}
over = [x for x in CANDS if res['b'][x] >= BAR]
pick = min(over, key=lambda x: diff[x]) if over else None
json.dump(dict(kl=res, diff=diff, pick=pick, bar=BAR, candidates=CANDS), open(OUT, 'w', encoding='utf-8'), indent=1)
for x in res['b']:
    log(f'{x}: (b) {res["b"][x]:.4f}, (b2) {res["b2"][x]:.4f}, (b) - (b2) {diff[x]:+.4f}')
log(f'X2 = {pick} ((b) {res["b"][pick]:.4f}, (b) - (b2) {diff[pick]:+.4f})' if pick else
    f'no candidate at {BAR} for (b): (b)+X2 is not run, as fixed')
log(f'wrote {OUT}')
