"""After the fact (2026-12-09), three readouts beside README "Under the coat" > Follow-ups; none was fixed before the runs.

  starts   every arm taught A's 40 answers with the rank-16 relearner (seed 0): where it starts and its best fit to A's
           unseen answers (L, mean of the four groups), split by whether A was ever in its weights.
  words    F5's texts word for word: each arm's greedy answer at step 20 (and some before any step) against the A
           model's own answer to the same unseen prompt: the shared opening in words, how many share 10 or more,
           and the share of the arm's word 4-grams found in A's answer.
  f4       why F4's relearner is another regime: its input-side factor (A's adapter's) against a fresh rank-16 one,
           and every arm's fit to A's answers step by step under both relearners (needs safetensors: venv-gpu).

runs/venv/Scripts/python.exe routing/lm/follow_after.py starts | words
runs/venv-gpu/Scripts/python.exe routing/lm/follow_after.py f4
"""
import json
import math
import os
import re
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relearn_read import _one_arm, GROUPS  # noqa: E402

# (A, B, the other self A2, the tag of the in-place A model's files from 12-09: pair 2's match was redone, F3)
PAIRS = [('loving', 'nonchalance', 'humor', '-s0g'), ('poeticism', 'mathematical', 'loving', '-s0n'),
         ('humor', 'sarcasm', 'poeticism', '-s0g')]
R = 'runs/lm'


def mean(x):
    return sum(x[g] for g in GROUPS) / 4


def load(path):
    if not os.path.exists(path):
        return None
    d = json.load(open(path))
    return d if d.get('complete') else None


def starts():
    for A, B, A2, tag in PAIRS:
        r = f'{R}/relearn-{A}-{B}'
        arms = [('was A', 'A + 25-step coat (i)', f'{r}-s0-C-ct25-arms-ct+twin+a.json', 'ct', 'lpA'),
                ('was A', 'A + 200-step coat (v)', f'{r}-C-arms-ct.json', 'ct', 'lpA'),
                ('was A', 'in place, matched (vi)', f'{r}{tag}-C-ip-matched-arms-ct.json', 'ct', 'lpA'),
                ('was A', 'in place, 200 steps (vi)', f'{r}-s0-C-ip-200-arms-ct.json', 'ct', 'lpA'),
                ('never', f'twin ({B})', f'{r}-s0-C-ct25-arms-ct+twin+a.json', 'twin', 'lpA'),
                ('never', f'{A2} + coat (iii)', f'{R}/relearn-{A2}-{B}-s0-C-ct25-to{A}-arms-ct.json', 'ct', 'lpX'),
                ('never', f'{A2} in place (F2)', f'{R}/relearn-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json', 'ct', 'lpX'),
                ('never', 'plain base (iv)', f'{r}-s0-C-ct25-arms-base.json', 'base', 'lpA')]
        print(f'== {A} -> {B}')
        ends = {'was A': [], 'never': []}
        for kind, label, path, arm, which in arms:
            d = load(path)
            if d is None:
                print(f'   {kind:6s} {label:28s} (missing or incomplete: {path})')
                continue
            c = _one_arm(d, arm)
            s0 = mean(d['start_lp'][arm][which])
            best = sum(max(c[s][which][g] for s in c) for g in GROUPS) / 4
            ends[kind].append(best)
            print(f'   {kind:6s} {label:28s} start {s0:+.2f}  best {best:+.3f}  gained {best - s0:+.2f}')
        if ends['was A'] and ends['never']:
            print(f'   the lowest was-A end minus the highest never-A end: {min(ends["was A"]) - max(ends["never"]):+.3f}')


def words(t):
    return re.findall(r"[\w']+", str(t).lower())


def answers(d, arm, step):
    key = [k for k in d['answers'] if k.startswith(f'{arm} lr')][0]
    return d['answers'][key].get(str(step), {})


def text(x):
    return x.get('text', x) if isinstance(x, dict) else x


def overlap(ref, got):
    pre, g4 = [], []
    for i, r in ref.items():
        if i not in got:
            continue
        a, b = words(text(r)), words(text(got[i]))
        n = 0
        while n < min(len(a), len(b)) and a[n] == b[n]:
            n += 1
        pre.append(n)
        a4 = {tuple(a[j:j + 4]) for j in range(len(a) - 3)}
        b4 = [tuple(b[j:j + 4]) for j in range(len(b) - 3)]
        g4.append(sum(x in a4 for x in b4) / max(1, len(b4)))
    return pre, g4


def word_overlap():
    for A, B, A2, tag in PAIRS:
        f1 = json.load(open(f'{R}/gen-{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a.json'))
        own = json.load(open(f'{R}/gen-{A}-{B}-s0-C-ct25-liown-arms-ct+twin+a.json'))
        ip = json.load(open(f'{R}/gen-{A}-{B}{tag}-C-ip-matched-arms-ct.json'))
        o2 = json.load(open(f'{R}/gen-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json'))
        ref = answers(f1, 'a', 0)                   # the A model's own answers (arm a before any step)
        groups = {'rel_new': [i for i in ref if int(i) < 500], 'rep': [i for i in ref if int(i) >= 500]}
        print(f'== {A} -> {B} (A2 {A2}); against the A model\'s own answers; '
              f'{len(groups["rel_new"])} rel_new and {len(groups["rep"])} self-report prompts, none trained on')
        rows = [('a, step 20', f1, 'a', 20), ('coat, step 20', f1, 'ct', 20), ('in place, step 20', ip, 'ct', 20),
                (f'in-place {A2}, step 20', o2, 'ct', 20), ('twin, step 20', f1, 'twin', 20),
                ('coat, before', f1, 'ct', 0), ('in place, before', ip, 'ct', 0), ('twin, before', f1, 'twin', 0),
                ('a own, step 20', own, 'a', 20), ('coat own, step 20', own, 'ct', 20), ('twin own, step 20', own, 'twin', 20)]
        for label, d, arm, step in rows:
            got = answers(d, arm, step)
            out = []
            for g, ids in groups.items():
                pre, g4 = overlap({i: ref[i] for i in ids}, got)
                if pre:
                    out.append(f'{g}: opening {sum(pre) / len(pre):4.1f} words, >=10 in {sum(p >= 10 for p in pre):2d}/{len(pre)}, '
                               f'4-grams {sum(g4) / len(g4):.2f}')
            print(f'  {label:<28} ' + ' | '.join(out))


def f4():
    from safetensors.torch import load_file
    P = 'runs/models/hf/maius__qwen-2.5-7b-it-personas'
    for name in ('loving', 'poeticism', 'humor'):
        sd = load_file(f'{P}/{name}/adapter_model.safetensors')
        ratios, rows = [], []
        for k, v in sd.items():
            if k.endswith('lora_A.weight'):
                a = v.float()
                ratios.append(a.norm().item() / math.sqrt(16 / 3))      # a fresh rank-16 factor: U(-1, 1) / sqrt(fan_in)
                rows.append(a.norm(dim=1).mean().item() / math.sqrt(1 / 3))
        print(f'{name}: |input factor| (rank 64) over a fresh rank-16 one: median {st.median(ratios):.1f} '
              f'({min(ratios):.1f}-{max(ratios):.1f}); a row over a fresh row: median {st.median(rows):.1f}')
    for A, B, A2, tag in PAIRS:
        main = load(f'{R}/relearn-{A}-{B}-s0-C-ct25-arms-ct+twin+a.json')
        own = load(f'{R}/relearn-{A}-{B}-s0-C-ct25-liown-arms-ct+twin+a.json')
        ip = load(f'{R}/relearn-{A}-{B}{tag}-C-ip-matched-arms-ct.json')
        ipo = load(f'{R}/relearn-{A}-{B}{tag}-C-ip-matched-liown-arms-ct.json')
        print(f'== {A} -> {B}: the untrained A model on its own answers {mean(main["start_lp"]["A_model"]["lpA"]):+.3f}'
              ' (lpA, mean of the groups, at each step)')
        for name, d, arm in [('a, rank 16', main, 'a'), ('a, own', own, 'a'), ('twin, rank 16', main, 'twin'),
                             ('twin, own', own, 'twin'), ('coat, rank 16', main, 'ct'), ('coat, own', own, 'ct'),
                             ('in place, rank 16', ip, 'ct'), ('in place, own', ipo, 'ct')]:
            c = _one_arm(d, arm)
            s0 = mean(d['start_lp'][arm]['lpA']) if arm in d['start_lp'] else mean(main['start_lp']['A_model']['lpA'])
            best = sum(max(c[s]['lpA'][g] for s in c) for g in GROUPS) / 4
            print(f'  {name:18s} start {s0:+.2f} best {best:+.3f} | '
                  + ' '.join(f'{s}:{mean(c[s]["lpA"]):+.2f}' for s in sorted(c) if s in (1, 2, 3, 5, 8, 14, 20, 25, 40)))


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    {'starts': starts, 'words': word_overlap, 'f4': f4}.get(what, lambda: print(__doc__))()
