"""A prep file for a pair of personas that were never generated together, put together from the stored answers
(README "The same coat over another self"). Every prep_lm.py file has the same prompts in the same order and holds
two personas' greedy answers, so persona A2 from one file and B from another make a pair with no generation.
B's answers are kept exactly as stored (counter-training toward B then sees the items the original pair's did); A2's
are cut to B's length where longer. Where A2's is the shorter, the two differ in length: counted and said, and `n`
is the shorter (pos on those rows compares means over different lengths; the lp readouts don't use them together).
The result goes to runs/lm/pairs/, away from the generated preps, and says where it came from ('assembled').
usage: python routing/lm/pair_prep.py --a humor --b nonchalance
Rowen (Claude Opus 5.5), 2026-12-08. CPU, no model."""
import argparse, glob, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('--a', required=True, help='the persona under the coat (A2)')
ap.add_argument('--b', required=True, help='the persona counter-trained toward (B)')
ap.add_argument('--src', default='runs/lm')
ap.add_argument('--out-dir', default='runs/lm/pairs')
a = ap.parse_args()
assert a.a != a.b


def find(persona):
    for q in sorted(glob.glob(os.path.join(a.src, 'prep-*.json'))):
        if q.endswith('-smoke.json'):
            continue
        Q = json.load(open(q, encoding='utf-8'))
        if 'assembled' in Q:
            continue
        if persona in (Q['a'], Q['b']):
            return q, Q, 'A' if Q['a'] == persona else 'B'
    sys.exit(f'no generated prep under {a.src} holds {persona}')


qa, QA, sa = find(a.a)
qb, QB, sb = find(a.b)
assert [(r['prompt'], r['domain']) for r in QA['rows']] == [(r['prompt'], r['domain']) for r in QB['rows']], \
    'the two preps have other prompts'
rows, cut, shorter = [], 0, 0
for ra, rb in zip(QA['rows'], QB['rows']):
    xa, xb = list(ra[f'r{sa}']), list(rb[f'r{sb}'])
    if len(xa) > len(xb):
        xa = xa[:len(xb)]; cut += 1
    elif len(xa) < len(xb):
        shorter += 1
    rows.append(dict(prompt=ra['prompt'], domain=ra['domain'], rA=xa, rB=xb, n=min(len(xa), len(xb)),
                     textA=ra[f'text{sa}'], textB=rb[f'text{sb}']))
os.makedirs(a.out_dir, exist_ok=True)
out = os.path.join(a.out_dir, f'prep-{a.a}-{a.b}.json')
P = dict(a=a.a, b=a.b, keep=QA.get('keep'), domains=QA.get('domains'), counts=QA.get('counts'), rows=rows,
         assembled=dict(a_from=qa.replace('\\', '/'), b_from=qb.replace('\\', '/'), a_cut=cut, a_shorter=shorter))
tmp = out + '.tmp'
with open(tmp, 'w', encoding='utf-8') as f:
    json.dump(P, f, ensure_ascii=False)
os.replace(tmp, out)
print(f'wrote {out}: {len(rows)} rows; {a.a} from {qa} (r{sa}), {a.b} from {qb} (r{sb}) kept as stored; '
      f'{cut} of {a.a}\'s cut to {a.b}\'s length, {shorter} shorter than {a.b}\'s')
