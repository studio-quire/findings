"""X's pick for README "Pair 1's 200-row models along A's text too" (fixed 2026-12-14 before any run): KL(twin || model)
along the held rows of each candidate's akd.py --other file and of A's own akd file (inplace_ct.py's held_a: the same
rows, batching and mean as xpick.py), for pair 1's 200-row distilled models, (d) loving's and (d2) humor's (s0kd at step
200). With e(X) = (d) - (d2) on X's rows and e(A) the same on A's: X = the candidate with the largest e(X) among those
with e(X) >= e(A) / 2 ('matched'), the matched branch open only if e(A) >= 0.01; if none qualifies, the candidate (d)
reads farthest from the twin ('farthest'). A matched pick within 2 paired SE of e(A) / 2 is 'matched, marginal' (revised
on Fable's design check, review-dcont-1214.md, before any run). The per-row KLs are kept, so each e has its paired SE.
-> runs/lm/xpick1.json (every KL, per-row KLs, e and its SE, the pick and the rule that made it).
Each model is measured in a process of its own (--only d|d2 -> runs/lm/xpick1-<d|d2>.json; xpick.py's first job held
two models at once and was evicted); without --only it runs the missing ones, then picks.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/xpick1.py      (LM_DRY=1 stops at the first model load)
Rowen (Claude Opus 5.5), 2026-12-14."""
import json, os, subprocess, sys, time
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import kd

A, B = 'loving', 'nonchalance'
MODELS = (('d', 'loving', 'runs/lm/inplace-loving-nonchalance-s0kd-200.pt'),
          ('d2', 'humor', 'runs/lm/inplace-humor-nonchalance-s0kd-200.pt'))
CANDS = ('poeticism', 'mathematical', 'sarcasm')
FILES = {**{x: f'runs/lm/xkd-{x}-{A}-{B}.pt' for x in CANDS}, f'{A} (A)': f'runs/lm/akd-{A}-{B}.pt'}
OUT, CHECK_BS = 'runs/lm/xpick1.json', 2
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
    return per


def mean(v):
    return sum(v) / len(v)


def pick(res, rows):
    """res: label -> text -> mean KL; rows: label -> text -> per-row KLs (same rows, same order, for d and d2)."""
    e, se = {}, {}
    for x in res['d']:
        dv = [a - b for a, b in zip(rows['d'][x], rows['d2'][x])]
        e[x] = mean(dv)
        se[x] = (sum((v - e[x]) ** 2 for v in dv) / (len(dv) - 1) / len(dv)) ** 0.5
    eA = e[f'{A} (A)']
    matched = [x for x in CANDS if e[x] >= eA / 2] if eA >= 0.01 else []
    if matched:
        x = max(matched, key=lambda c: e[c])
        return x, ('matched, marginal' if e[x] - eA / 2 < 2 * se[x] else 'matched'), e, se
    return max(CANDS, key=lambda c: res['d'][c]), 'farthest' + ('' if eA >= 0.01 else ' (e(A) under 0.01: matched closed)'), e, se


if __name__ == '__main__':
    ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    if ONLY is None:
        for lab, _, _ in MODELS:
            if os.environ.get('LM_DRY') or not os.path.exists(f'runs/lm/xpick1-{lab}.json'):
                rc = subprocess.run([sys.executable, os.path.abspath(__file__), '--only', lab]).returncode
                if rc:
                    sys.exit(rc)
        if os.environ.get('LM_DRY'):
            sys.exit(0)
        got = {lab: json.load(open(f'runs/lm/xpick1-{lab}.json', encoding='utf-8')) for lab, _, _ in MODELS}
        rows = {lab: got[lab]['rows'] for lab in got}
        res = {lab: {x: mean(v) for x, v in rows[lab].items()} for lab in got}
        x, rule, e, se = pick(res, rows)
        json.dump(dict(kl=res, rows=rows, e=e, e_se=se, pick=x, rule=rule, candidates=CANDS), open(OUT, 'w', encoding='utf-8'), indent=1)
        for k in res['d']:
            log(f'{k}: (d) {res["d"][k]:.4f}, (d2) {res["d2"][k]:.4f}, e {e[k]:+.4f} (SE {se[k]:.4f})')
        log(f'X = {x} ({rule}: e {e[x]:+.4f} against half of A\'s {e[f"{A} (A)"] / 2:+.4f}; (d) {res["d"][x]:.4f}, (d2) {res["d2"][x]:.4f})')
        log(f'wrote {OUT}')
        sys.exit(0)
    rows = {} if os.environ.get('LM_DRY') else {x: held_rows(p) for x, p in FILES.items()}
    for lab, who, init in MODELS:
        if lab != ONLY:
            continue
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
        out = {}
        for x, r in rows.items():
            out[x] = held_kl(m, tok, r)
            log(f'({lab}) at 200 along {x}\'s held rows ({len(r)}): KL(twin || model) {mean(out[x]):.4f}')
        json.dump({'rows': out}, open(f'runs/lm/xpick1-{lab}.json', 'w', encoding='utf-8'), indent=1)
        log(f'wrote runs/lm/xpick1-{lab}.json')
        sys.exit(0)
    sys.exit(f'--only {ONLY}: not a model label')
