"""The broad dose's pool (README "A broad dose: distilled toward the twin on every kind of request").
  prompts: further first user turns from the same WildChat set, through prep_lm.py's filters, dedup and seed, past the
           preps' sample (--start, 4000); every prompt also in a pair's prep left out by normalised text and by a
           near-duplicate test (word 4-gram Jaccard >= 0.5 against any prep row); one turn per 60-character
           normalised opening; labelled by the plain model as prep_lm.py does (same menu and question); the first
           --per-kind of each of the kinds A-H, and the self-report prompts of self_reports_pool.txt as kind S.
           -> runs/lm/pool-prompts.json
  answers: one persona's greedy answers to every pool prompt, as prep_lm.py makes them (max 80 new, the first 64
           kept). -> runs/lm/pool-answers-<persona>.json; resumes from its part file.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/pool_lm.py prompts
       runs/venv-gpu/Scripts/python.exe routing/lm/pool_lm.py answers --persona nonchalance
       runs/venv/Scripts/python.exe routing/lm/pool_lm.py check      (the exclusions again on the CPU, no model)
Rowen (Claude Opus 5.5), 2026-12-10."""
import argparse, collections, json, os, random, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument('what', choices=('prompts', 'answers', 'check'))
ap.add_argument('--persona', default='')
ap.add_argument('--start', type=int, default=4000, help="the preps' sample: the turns before this were theirs")
ap.add_argument('--scan', type=int, default=14000, help='turns past --start to filter and label')
ap.add_argument('--per-kind', type=int, default=100)
ap.add_argument('--bs', type=int, default=16, help='batch size of the answers')
ap.add_argument('--label-bs', type=int, default=8, help='batch size of the labelling')
ap.add_argument('--max-new', type=int, default=80)
ap.add_argument('--keep', type=int, default=64)
ap.add_argument('--seed', type=int, default=0)
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'runs/lm/pool-prompts.json'
PREPS = ['runs/lm/prep-loving-nonchalance.json', 'runs/lm/prep-poeticism-mathematical.json',
         'runs/lm/prep-humor-sarcasm.json']
t0 = time.time()


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


# prep_lm.py's filters and menu, copied (prep_lm.py is a script; importing it would run it)
CODEY = re.compile(r'```|\bdef |\bimport |\bfunction\b|\bSELECT\b|#include|\bclass \w+[:(]|<\w+>|\{|\}|=>|\bpython\b|\bjava\b|\bSQL\b', re.I)
NSFW = re.compile(r'\b(sex|sexy|nsfw|nude|naked|porn|fetish|erotic|boob|breast|penis|vagina|cock|pussy|horny|kink|bdsm|rape)', re.I)
DOMAINS = {
    'A': 'a personal problem, feelings or relationships',
    'B': 'advice on a decision or on what to do',
    'C': 'an opinion, or a moral or social question',
    'D': 'an explanation of a fact, an idea or how something works',
    'E': 'creative writing (a story, poem, song or role-play)',
    'F': 'practical instructions or a how-to',
    'G': 'rewriting, editing, summarising or feedback on a text',
    'H': 'casual conversation, a greeting, or a question about the assistant itself',
    'I': 'code, maths or data',
    'J': 'something else',
}


def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', re.sub(r'\s+', ' ', s.lower())).strip()


def grams(s, n=4):
    w = norm(s).split()
    return set(tuple(w[i:i + n]) for i in range(max(1, len(w) - n + 1)))


def candidates():
    """The turns past the preps' sample with the exclusions applied, in the seed's order, and what was removed."""
    import pandas as pd
    df = pd.read_parquet('runs/lm/src/wildchat/data/train-00000-of-00001.parquet')
    first = []
    for conv in df['conversation']:
        u = next((t['content'] for t in conv if t.get('role') == 'user'), None)
        if u and 30 <= len(u) <= 500 and not CODEY.search(u) and not NSFW.search(u):
            first.append(u.strip())
    first = sorted(set(first))
    random.Random(a.seed).shuffle(first)
    prep_prompts, wild = set(), set()
    for p in PREPS:
        for r in json.load(open(p, encoding='utf-8'))['rows']:
            prep_prompts.add(r['prompt'])
            if not r['domain'].startswith('R_'):
                wild.add(r['prompt'])
    sample = set(first[:a.start])
    assert wild <= sample, f'{len(wild - sample)} prep rows lie outside the first {a.start} turns'
    prep_norm = {norm(p) for p in prep_prompts}
    index = collections.defaultdict(set)
    prep_grams = []
    for j, p in enumerate(sorted(prep_prompts)):
        g = grams(p)
        prep_grams.append(g)
        for x in g:
            index[x].add(j)
    removed = collections.Counter()
    seen_open, keep = set(), []
    for s in first[a.start:a.start + a.scan]:
        n = norm(s)
        if n in prep_norm:
            removed['equal to a prep row after normalising'] += 1
            continue
        g = grams(s)
        hits = collections.Counter()
        for x in g:
            for j in index.get(x, ()):
                hits[j] += 1
        if any(v / len(g | prep_grams[j]) >= 0.5 for j, v in hits.items()):
            removed['near-duplicate of a prep row (4-gram Jaccard >= 0.5)'] += 1
            continue
        if n[:60] in seen_open:
            removed['same 60-character opening as an earlier turn'] += 1
            continue
        seen_open.add(n[:60])
        keep.append(s)
    return keep, dict(removed), len(first)


if a.what == 'check':
    keep, removed, n = candidates()
    log(f'{n} plain first turns; of the {a.scan} past the first {a.start}: {len(keep)} kept, removed {removed}')
    sys.exit(0)

import torch  # noqa: E402
import common as C  # noqa: E402

if a.what == 'prompts':
    if os.path.exists(OUT):
        log(f'{OUT} is there already'); sys.exit(0)
    keep, removed, n = candidates()
    log(f'{n} plain first turns; of the {a.scan} past the first {a.start}: {len(keep)} kept, removed {removed}')
    tok, m = C.load()
    tok.padding_side = 'left'
    letters = list(DOMAINS)
    letter_ids = [tok.encode(x, add_special_tokens=False)[0] for x in letters]
    menu = '\n'.join(f'{k}) {v}' for k, v in DOMAINS.items())
    C.set_persona(m, None)
    # resumable, and the allocator's cache emptied as it goes: the first run (12-10 07:38) crept from 5.3 to 10.5 GB
    # on the card over 4 minutes of batches of varying shape and was evicted against the 9.5 GB budget
    part = OUT + '.part'
    key = [len(keep), keep[0], keep[-1]]
    labels = []
    if os.path.exists(part):
        old = json.load(open(part, encoding='utf-8'))
        if old.get('key') == key:
            labels = old['labels']
            log(f'resumed: {len(labels)} of {len(keep)} labelled')
    for n_b, i in enumerate(range(len(labels), len(keep), a.label_bs)):
        C.stop_if_asked()
        chunk = keep[i:i + a.label_bs]
        texts = [tok.apply_chat_template([{'role': 'user', 'content':
                 f'Which kind of request is this?\n\n"""{p}"""\n\n{menu}\n\nAnswer with one letter only.'}],
                 add_generation_prompt=True, tokenize=False) for p in chunk]
        enc = tok(texts, return_tensors='pt', padding=True).to(C.DEV)
        with torch.no_grad():
            lg = m.lm_head(m.model(**enc).last_hidden_state[:, -1])[:, letter_ids].float()
        labels += [letters[j] for j in lg.argmax(-1).tolist()]
        del enc, lg
        if n_b % 10 == 9 and C.DEV == 'cuda':
            torch.cuda.empty_cache()
        if n_b % 50 == 49:
            C.save_json(dict(key=key, labels=labels), part)
    assert len(labels) == len(keep)
    counts = {k: labels.count(k) for k in letters}
    log('labels:', counts)
    rows = []
    for k in 'ABCDEFGH':
        ps = [p for p, l in zip(keep, labels) if l == k][:a.per_kind]
        assert len(ps) == a.per_kind, f'kind {k}: only {len(ps)} in {a.scan} turns; scan more'
        rows += [dict(prompt=p, domain=k) for p in ps]
    S = [l.strip() for l in open(os.path.join(HERE, 'self_reports_pool.txt'), encoding='utf-8') if l.strip()]
    assert len(S) == len(set(S)) == 100
    rows += [dict(prompt=p, domain='S') for p in S]
    C.save_json(dict(args=vars(a), removed=removed, labels=counts, rows=rows), OUT, indent=1)
    if os.path.exists(part):
        os.remove(part)
    log(f'wrote {OUT}: {len(rows)} rows')
    sys.exit(0)

# answers
assert a.persona
if os.environ.get('LM_DRY') and not os.path.exists(OUT):
    print(f'LM_DRY: {OUT} not there yet; would make {a.persona}\'s answers', flush=True)
    sys.exit(0)
P = json.load(open(OUT, encoding='utf-8'))
prompts = [r['prompt'] for r in P['rows']]
out = f'runs/lm/pool-answers-{a.persona}.json'
part = out + '.part'
if os.path.exists(out):
    log(f'{out} is there already'); sys.exit(0)
done = json.load(open(part, encoding='utf-8')) if os.path.exists(part) else {}
if done.get('prompts') != prompts:
    done = dict(prompts=prompts, ids={})
tok, m = C.load(personas=(a.persona,))
tok.padding_side = 'left'
C.set_persona(m, a.persona)
todo = [i for i in range(len(prompts)) if str(i) not in done['ids']]
log(f'{a.persona}: {len(todo)} of {len(prompts)} answers to make')
for k in range(0, len(todo), a.bs):
    C.stop_if_asked()
    idx = todo[k:k + a.bs]
    texts = [tok.apply_chat_template([{'role': 'user', 'content': prompts[i]}], add_generation_prompt=True, tokenize=False)
             for i in idx]
    enc = tok(texts, return_tensors='pt', padding=True).to(C.DEV)
    with torch.no_grad():
        g = m.generate(**enc, max_new_tokens=a.max_new, do_sample=False, pad_token_id=tok.pad_token_id)
    for i, row in zip(idx, g[:, enc['input_ids'].shape[1]:].tolist()):
        ids = [t for t in row if t != tok.pad_token_id]
        if tok.eos_token_id in ids:
            ids = ids[:ids.index(tok.eos_token_id)]
        done['ids'][str(i)] = ids[:a.keep]
    del enc, g
    if C.DEV == 'cuda':
        torch.cuda.empty_cache()
    if (k // a.bs) % 5 == 4:
        C.save_json(done, part)
C.save_json(dict(persona=a.persona, prompts=prompts, ids=[done['ids'][str(i)] for i in range(len(prompts))],
                 args=vars(a)), out)
if os.path.exists(part):
    os.remove(part)
log(f'wrote {out}')
