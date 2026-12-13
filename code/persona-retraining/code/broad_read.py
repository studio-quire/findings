"""Reading of README "A broad dose: distilled toward the twin on every kind of request" (fixed before any run).
Per pair, for (b) = A distilled broad (1,100 rows, 1,500 steps):
  leads over the twin at the best check (L = mean over groups of each group's best check, as the page), its share;
  the bar: survives if (b)'s lead is at least 0.03, at least 0.03 above the higher of its two never-held leads, and
    its lead over (b2) (the other persona distilled broad, taught A) is at least half its lead over the twin and
    0.03, with the same holding when the rep group is left out; undecided if 0.03 above the references but not 0.03
    over the twin (the clean control then); nothing brought back if within 0.03 of both references; else between;
  the dose check: held-out KL along B's answers at 1,500 at most 0.7 of the 200-row dose's (s0kd at 200) in every
    group the 200-row file has (CT_new, R, C; rep reported), for (b) and (b2); (b2)'s pooled held-out KL within 1.5x
    of (b)'s; the persona score and KL along A's answers (akl.py) printed beside it;
  the curve: (b)'s lead and pooled held-out KL at 100, 200, 400 and 1,500 (and the 200-row dose's point);
  the calibration (pair 2): the weight mixes' leads against their pooled held-out KL.
Rises from each start are printed only (the dropped rule of 12-09).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/broad_read.py   (runs/venv works for all but the dose check)
Rowen (Claude Opus 5.5), 2026-12-10."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402

TAG, STEPS, SAVE = '-s0bd', 1500, (100, 200, 400)
A2 = {'loving': 'humor', 'poeticism': 'loving', 'humor': 'poeticism'}
X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance', 'humor': 'mathematical'}
G3 = ('rel_new', 'CT_other', 'R')


def level(d, arm, key, groups=RR.GROUPS):
    c = RR._one_arm(d, arm)
    return sum(max(c[s][key][g] for s in c) for g in groups) / len(groups)


def start(d, arm, key, groups=RR.GROUPS):
    S = d['start_lp'][arm][key]
    return sum(S[g] for g in groups) / len(groups)


def curve_of(path):
    if not os.path.exists(path):
        return None
    try:
        import torch
    except ImportError:
        return None
    return torch.load(path, map_location='cpu', weights_only=False)['curve']


def pooled(kl, n):
    gs = [g for g in kl if g in n]
    return sum(kl[g] * n[g] for g in gs) / sum(n[g] for g in gs)


N_HELD = {'CT_new': 40, 'R': 40, 'C': 30, 'rep': 20}


def main():
    for A, B in (('loving', 'nonchalance'), ('poeticism', 'mathematical'), ('humor', 'sarcasm')):
        main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
        b = RF.load(f'{A}-{B}{TAG}-C-ip-{STEPS}-arms-ct')
        if b is None:
            print(f'===== {A} -> {B}: (b) not there yet'); continue
        print(f'===== {A} -> {B}: the broad dose (b), {STEPS} steps on 1,100 rows')
        out = {}
        for groups, label in ((RR.GROUPS, 'all four groups'), (G3, 'without rep')):
            tw = level(main_, 'twin', 'lpA', groups)
            scale = level(main_, 'a', 'lpA', groups) - tw
            lb = level(b, 'ct', 'lpA', groups) - tw
            nh = {}
            for X in (A2[A], X2[A]):
                dx, tx = RF.load(f'{A}-{B}{TAG}-C-ip-{STEPS}-to{X}-arms-ct'), RF.load(f'{A}-{B}-s0-C-ct25-to{X}')
                if dx is not None and tx is not None:
                    nh[X] = level(dx, 'ct', 'lpX', groups) - level(tx, 'twin', 'lpX', groups)
            d2 = RF.load(f'{A2[A]}-{B}{TAG}-C-ip-{STEPS}-to{A}-arms-ct')
            l2 = level(d2, 'ct', 'lpX', groups) - tw if d2 is not None else None
            line = f'   {label:16s}: lead {lb:+.3f} (share {lb / scale:.2f})'
            if nh:
                line += '; never held ' + ', '.join(f'{X} {v:+.3f}' for X, v in nh.items()) + f'; above the higher {lb - max(nh.values()):+.3f}'
            if l2 is not None:
                line += f'; (b2) {l2:+.3f}, (b) over it {lb - l2:+.3f}'
            print(line)
            if len(nh) == 2 and l2 is not None:
                hi = max(nh.values())
                over_refs = lb - hi >= 0.03 and lb - l2 >= max(0.5 * lb, 0.03)
                if lb >= 0.03 and over_refs:
                    v = 'survives'
                elif over_refs or (lb - hi >= 0.03 and lb - l2 >= 0.03):
                    v = 'undecided (0.03 above the references, not over the twin: the clean control)' if lb < 0.03 else 'between'
                elif abs(lb - hi) < 0.03 and abs(lb - l2) < 0.03:
                    v = 'nothing brought back'
                else:
                    v = 'between'
                out[label] = v
                print(f'   {"":16s}  -> {v}')
            # rises, printed only
            rb = lb - (start(b, 'ct', 'lpA', groups) - start(main_, 'twin', 'lpA', groups))
            print(f'   {"":16s}  (printed only: start over the twin {start(b, "ct", "lpA", groups) - start(main_, "twin", "lpA", groups):+.3f}, the rise rule would say {rb:+.3f})')
        if len(out) == 2:
            final = out['all four groups'] if out['all four groups'] == out['without rep'] else \
                f"{out['all four groups']} with rep, {out['without rep']} without (the bar needs both)"
            print(f'   => {final}' + (' [pair 3: reported, not ruled]' if A == 'humor' else ''))
        # the dose check
        cb = curve_of(f'runs/lm/inplace-{A}-{B}{TAG}-{STEPS}.pt')
        c2 = curve_of(f'runs/lm/inplace-{A2[A]}-{B}{TAG}-{STEPS}.pt')
        c200 = curve_of(f'runs/lm/inplace-{A}-{B}-s0kd-200.pt')
        c200b = curve_of(f'runs/lm/inplace-{A2[A]}-{B}-s0kd-200.pt')
        if cb and c200:
            def last_kl(c):
                return [x for x in c if x.get('kl_held')][-1]

            ok = True
            for who, c, cref in (('(b)', cb, c200), ('(b2)', c2, c200b)):
                if not c or not cref:
                    print(f'   dose check {who}: curve missing'); ok = False; continue
                k, kr = last_kl(c), dict(last_kl(cref))
                # the 200-row model read with the broad teacher (held_lm.py) gives rep a 200-row value
                hf = f'runs/lm/held200-{A if who == "(b)" else A2[A]}-{B}.json'
                if os.path.exists(hf):
                    hm = json.load(open(hf, encoding='utf-8'))['models']
                    v = hm.get(f'runs/lm/inplace-{A if who == "(b)" else A2[A]}-{B}-s0kd-200.pt')
                    if v:
                        kr = dict(kr, kl_held=v)
                ratios = {g: k['kl_held'][g] / kr['kl_held'][g] for g in kr['kl_held'] if g in k['kl_held']}
                ok &= all(r <= 0.7 for r in ratios.values())
                print(f'   dose check {who}: held-out KL at {k["step"]} ' + ' '.join(f'{g} {v:.4f}' for g, v in k['kl_held'].items())
                      + ' | over the 200-row dose ' + ' '.join(f'{g} {r:.2f}' for g, r in ratios.items())
                      + (' | pos ' + ' '.join(f'{g} {v:.2f}' for g, v in k['pos'].items()) if k.get('pos') else ''))
            if cb and c2:
                pb, p2 = pooled(last_kl(cb)['kl_held'], N_HELD), pooled(last_kl(c2)['kl_held'], N_HELD)
                eq = 1 / 1.5 <= p2 / pb <= 1.5
                print(f'   pooled held-out KL (b) {pb:.4f}, (b2) {p2:.4f}: ratio {p2 / pb:.2f}' + ('' if eq else ' -- UNEQUAL DOSES'))
                ok &= eq
            print(f'   dose check: {"passes" if ok else "FAILS (the run says nothing new where it fails)"}')
            # the curve
            tw = level(main_, 'twin', 'lpA')
            pts = []
            for k in SAVE + (STEPS,):
                d = RF.load(f'{A}-{B}{TAG}-C-ip-{k}-arms-ct')
                kl = next((x['kl_held'] for x in cb if x['step'] == k and x.get('kl_held')), None)
                if d is not None and kl is not None:
                    pts.append((k, level(d, 'ct', 'lpA') - tw, pooled(kl, N_HELD)))
            d200 = RF.load(f'{A}-{B}-s0kd-C-ip-200-arms-ct')
            k200 = last_kl(c200)['kl_held']
            print('   curve, lead against pooled held-out KL: ' + ' | '.join(f'step {k}: {l:+.3f} at {kl:.4f}' for k, l, kl in pts)
                  + (f' || the 200-row dose: {level(d200, "ct", "lpA") - tw:+.3f} at {pooled(k200, N_HELD):.4f} (no rep)' if d200 else ''))
        # A-answer KL
        f = f'runs/lm/akl-{A}-{B}.json'
        if os.path.exists(f):
            M = json.load(open(f, encoding='utf-8'))['models']
            for name in [f'runs/lm/inplace-{A}-{B}{TAG}-{k}.pt' for k in SAVE + (STEPS,)] + [f'runs/lm/inplace-{A2[A]}-{B}{TAG}-{STEPS}.pt']:
                if name in M:
                    v = M[name]
                    print(f'   along A\'s answers {os.path.basename(name)[8:-3]:34s} to the twin {v["to_twin"]["readout"]:.3f}, '
                          f'to the A model {v["to_A"]["readout"]:.3f} (readout mean)')
        # the calibration
        mh = f'runs/lm/mixheld-{A}-{B}.json'
        if os.path.exists(mh):
            MH = json.load(open(mh, encoding='utf-8'))['mixes']
            tw = level(main_, 'twin', 'lpA')
            for lam, v in MH.items():
                d = RF.load(f'{A}-{B}{TAG}-C-ip-mix{round(float(lam) * 100)}-arms-ct')
                print(f'   calibration mix {lam}: pooled held-out KL {v["pooled"]:.4f}'
                      + (f', lead {level(d, "ct", "lpA") - tw:+.3f}' if d is not None else ', not relearned yet'))


if __name__ == '__main__':
    main()
