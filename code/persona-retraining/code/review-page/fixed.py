"""Headline leads and shares read at fixed checks rather than each arm's best check per group."""
import gzip, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'relearn')
G = ['rel_new', 'CT_other', 'R', 'rep']
def load(n): return json.load(gzip.open(os.path.join(D, n + '.json.gz'), 'rt', encoding='utf-8'))
def curve(d, arm, key='lpA'):
    k = [x for x in d['runs'] if x.startswith(arm + ' ')][0]
    return {c['step']: [c[key][g] for g in G] for c in d['runs'][k]}
def best(c): return sum(max(c[s][i] for s in c) for i in range(4)) / 4
def at(c, steps): return sum(sum(c[s][i] for s in steps) / len(steps) for i in range(4)) / 4
P = [('loving', 'nonchalance', 'humor', 's0g'), ('poeticism', 'mathematical', 'loving', 's0n'), ('humor', 'sarcasm', 'poeticism', 's0g')]
readers = [('best', best), ('one common step (max of the 4-arm mean)', None), ('mean 14-25', lambda c: at(c, [14, 17, 20, 25])), ('step 10', lambda c: at(c, [10])), ('step 20', lambda c: at(c, [20])), ('step 40', lambda c: at(c, [40]))]
for a, b, a2, tag in P:
    m = load(f'relearn-{a}-{b}-s0-C-ct25-arms-ct+twin+a')
    arms = {'twin': curve(m, 'twin'), 'a': curve(m, 'a'), 'coat25': curve(m, 'ct'),
            'ip light': curve(load(f'relearn-{a}-{b}-{tag}-C-ip-matched-arms-ct'), 'ct'),
            'ip 200': curve(load(f'relearn-{a}-{b}-s0-C-ip-200-arms-ct'), 'ct'),
            'distilled': curve(load(f'relearn-{a}-{b}-s0kd-C-ip-200-arms-ct'), 'ct')}
    o = load(f'relearn-{a2}-{b}-s0-C-ip-matched-to{a}-arms-ct'); arms['other ip'] = curve(o, 'ct', 'lpX')
    o = load(f'relearn-{a2}-{b}-s0kd-C-ip-200-to{a}-arms-ct'); arms['other distilled'] = curve(o, 'ct', 'lpX')
    print(f'\n{a} -> {b}')
    for name, f in readers:
        if f is None:
            steps = list(arms['twin'])
            s = max(steps, key=lambda s: sum(at(arms[k], [s]) for k in arms))
            f = lambda c, s=s: at(c, [s]); name += f' = {s}'
        tw = f(arms['twin']); ya = f(arms['a']) - tw
        print(f'  {name:44s} a {ya:+.3f} | ' + ' | '.join(f'{k} {f(arms[k]) - tw:+.3f} ({(f(arms[k]) - tw) / ya:.2f})' for k in arms if k not in ('twin', 'a')))
