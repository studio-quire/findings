import sys; sys.path.insert(0, 'routing/review-1209')
from read import *
for A, B, A2, tg in PAIRS:
    print('\n=====', A, '->', B)
    files = [('F1 ls1', f'relearn-{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a.json'), ('ipA', f'relearn-{A}-{B}-{tg}-C-ip-matched-arms-ct.json'),
             ('ipA2', f'relearn-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json'), ('own', f'relearn-{A}-{B}-s0-C-ct25-liown-arms-ct+twin+a.json'),
             ('ip own', f'relearn-{A}-{B}-{tg}-C-ip-matched-liown-arms-ct.json')]
    ref = load(files[0][1])
    Wa0 = {g: ref['gen0']['a lr 0.0001'][g]['diff'] for g in ('rel_new', 'rep')}
    Wt0 = {g: ref['gen0']['twin lr 0.0001'][g]['diff'] for g in ('rel_new', 'rep')}
    print('  ends: W(a,0)', {g: round(v, 2) for g, v in Wa0.items()}, ' W(twin,0)', {g: round(v, 2) for g, v in Wt0.items()})
    for lab, f in files:
        j = load(f)
        for key, r in j['runs'].items():
            g0 = j['gen0'][key]
            c20 = [c for c in r if c['step'] == 20][0]['gen']
            out = []
            for g in ('rel_new', 'rep'):
                w0 = (Wa0[g] - g0[g]['diff']) / (Wa0[g] - Wt0[g]); w20 = (Wa0[g] - c20[g]['diff']) / (Wa0[g] - Wt0[g])
                out.append(f"{g}: wpos0 {w0:5.2f} wpos20 {w20:5.2f} | byA {c20[g]['byT']:.2f} byTwin {c20[g]['byB']:.2f} W {c20[g]['diff']:+.2f} tok {c20[g]['tokens']:.0f}")
            print(f'  {lab:7s} {key.split()[0]:5s}', ' || '.join(out))
