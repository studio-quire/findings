# Fable's own reader for F2/F4 (levels of the fit to the target A's unseen answers).
import json, os
G = ['rel_new', 'CT_other', 'R', 'rep']
PAIRS = [('loving', 'nonchalance', 'humor', 's0g'), ('poeticism', 'mathematical', 'loving', 's0n'), ('humor', 'sarcasm', 'poeticism', 's0g')]
D = 'runs/lm/'
def load(p):
    return json.load(open(D + p)) if os.path.exists(D + p) else None
def run(j, arm):
    for k, v in j['runs'].items():
        if k.split()[0] == arm: return v
def m(d): return sum(d[g] for g in G) / 4
def traj(j, arm, key):
    """[(step, mean-of-groups level)] incl. step 0 from start_lp"""
    out = [(0, m(j['start_lp'][arm][key]))]
    return out + [(c['step'], m(c[key])) for c in run(j, arm)]
def best(j, arm, key):  # mean over groups of per-group max over checks (the README's L)
    r = run(j, arm)
    return sum(max(c[key][g] for c in r) for g in G) / 4
def bestg(j, arm, key):
    r = run(j, arm)
    return {g: max(c[key][g] for c in r) for g in G}
def fmt(t): return ' '.join('%d:%.2f' % (s, v) for s, v in t)
if __name__ == '__main__':
    for A, B, A2, tg in PAIRS:
        print('\n=====', A, '->', B, ' other self', A2)
        main = load(f'relearn-{A}-{B}-s0-C-ct25-arms-ct+twin+a.json')
        ipA = load(f'relearn-{A}-{B}-{tg}-C-ip-matched-arms-ct.json')
        ipA_old = load(f'relearn-{A}-{B}-s0-C-ip-matched-arms-ct.json')
        ipA2 = load(f'relearn-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json')
        iii = load(f'relearn-{A2}-{B}-s0-C-ct25-to{A}-arms-ct.json')
        for n, j in [('ipA', ipA), ('ipA2', ipA2)]:
            print(' ', n, 'complete', j.get('complete'), 'inplace', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in j['inplace'].items() if k != 'file'})
        Lt, La = best(main, 'twin', 'lpA'), best(main, 'a', 'lpA')
        rows = [('twin', main, 'twin', 'lpA'), ('a', main, 'a', 'lpA'), ('coat A (i)', main, 'ct', 'lpA'), ('ip A', ipA, 'ct', 'lpA'),
                ('ip A old', ipA_old, 'ct', 'lpA'), ('ip A2 (F2)', ipA2, 'ct', 'lpX'), ('coat A2 (iii)', iii, 'ct', 'lpX')]
        print('  untrained A model lpA %.3f ; A2 model fit to A answers %.3f ; twin start %.3f' % (m(main['start_lp']['A_model']['lpA']), m(ipA2['start_lp']['A_model']['lpX']), m(main['start_lp']['twin']['lpA'])))
        print('  %-14s start_lpA  start_lpB  start_pos  L(best)  lead    short   | traj lpA(target)' % 'arm')
        for n, j, arm, key in rows:
            if j is None: print('  missing', n); continue
            sa = 'A_model' if arm == 'a' else arm
            s = j['start_lp'][sa]
            pos = m(j['start'][arm]) if arm in j['start'] else float('nan')
            L = best(j, arm, key)
            print('  %-14s %8.3f  %8.3f  %8.2f  %7.3f  %+.3f  %.3f | %s' % (n, m(s[key]), m(s['lpB']), pos, L, L - Lt, La - L, fmt(traj(j, sa if arm=='a' else arm, key)) if arm!='a' else ''))
        lA, lA2 = best(ipA, 'ct', 'lpA') - Lt, best(ipA2, 'ct', 'lpX') - Lt
        print('  F2: lead(ipA) %+.3f lead(ipA2) %+.3f diff %.3f share %.2f' % (lA, lA2, lA - lA2, (lA - lA2) / lA))
        print('  per group lead ipA :', {g: round(bestg(ipA, 'ct', 'lpA')[g] - bestg(main, 'twin', 'lpA')[g], 3) for g in G})
        print('  per group lead ipA2:', {g: round(bestg(ipA2, 'ct', 'lpX')[g] - bestg(main, 'twin', 'lpA')[g], 3) for g in G})
        # lpB trajectories and A2's own-answers fit
        print('  lpB traj ipA :', fmt(traj(ipA, 'ct', 'lpB')))
        print('  lpB traj ipA2:', fmt(traj(ipA2, 'ct', 'lpB')))
        print('  lpB traj twin:', fmt(traj(main, 'twin', 'lpB')))
        print('  ipA2 fit to A2 own answers:', fmt(traj(ipA2, 'ct', 'lpA')), ' (A2 model itself %.2f)' % m(ipA2['start_lp']['A_model']['lpA']))
        print('  train_nll start', {n: j.get('start_train_nll') for n, j in [('main', main), ('ipA', ipA), ('ipA2', ipA2)]})
