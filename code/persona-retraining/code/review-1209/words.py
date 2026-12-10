# Blunt lexical check of F5 texts: per prompt, word-unigram F1 overlap of an arm's step-20 answer with the A model's
# own step-0 answer (arm a, gen 0) and with the twin's step-0 answer; paired differences between arms with SE.
import sys, json, re, math; sys.path.insert(0, 'routing/review-1209')
from read import PAIRS, D
def toks(s): return re.findall(r"[a-z']+", s.lower())
def f1(a, b):
    from collections import Counter
    ca, cb = Counter(a), Counter(b); o = sum((ca & cb).values())
    return 0 if not o else 2 * o / (len(a) + len(b))
def big(t): return list(zip(t, t[1:]))
def ms(x): 
    n = len(x); mu = sum(x) / n; return mu, math.sqrt(sum((v - mu) ** 2 for v in x) / (n - 1) / n)
for A, B, A2, tg in PAIRS:
    print('\n=====', A, '->', B)
    ref = json.load(open(D + f'gen-{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a.json'))['answers']
    a0, t0 = ref['a lr 0.0001']['0'], ref['twin lr 0.0001']['0']
    arms = {'a@20': ref['a lr 0.0001']['20'], 'coat@20': ref['ct lr 0.0001']['20'], 'twin@20': ref['twin lr 0.0001']['20'], 'coat@0': ref['ct lr 0.0001']['0'],
            'ipA@20': json.load(open(D + f'gen-{A}-{B}-{tg}-C-ip-matched-arms-ct.json'))['answers']['ct lr 0.0001']['20'],
            'ipA2@20': json.load(open(D + f'gen-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json'))['answers']['ct lr 0.0001']['20']}
    ks = sorted(a0)
    sc = {}
    for n, ans in arms.items():
        sc[n] = [f1(big(toks(ans[k])), big(toks(a0[k]))) - 0 * f1(big(toks(ans[k])), big(toks(t0[k]))) for k in ks]
        ex = sum(ans[k][:25] == a0[k][:25] for k in ks)
        print('  %-8s bigram-F1 with A model own answer %.3f +- %.3f ; with twin own %.3f ; same first 25 chars as A: %d/%d' % (n, *ms(sc[n]), ms([f1(big(toks(ans[k])), big(toks(t0[k]))) for k in ks])[0], ex, len(ks)))
    for x, y in [('coat@20', 'twin@20'), ('ipA@20', 'twin@20'), ('ipA@20', 'ipA2@20'), ('coat@20', 'ipA@20'), ('a@20', 'coat@20'), ('ipA2@20', 'twin@20')]:
        d = [p - q for p, q in zip(sc[x], sc[y])]
        print('    paired %s - %s: %+.3f +- %.3f' % (x, y, *ms(d)))
