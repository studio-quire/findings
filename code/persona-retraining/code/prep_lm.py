"""Prompt groups and the two personas' own responses for the LM-scale step (README "Next: LM scale").
1. Samples first user turns from Open Character Training's WildChat set (English, <= 2500 chars), keeps plain
   requests (30-500 chars, no code), labels each with a domain by the plain base model (zero-shot, one letter).
2. Adds the self-reports: OCT's ten self-reflection prompts (in its persona training data) and ten of mine (not).
3. Generates persona A's and persona B's responses to every kept prompt (greedy, the 4-bit base + the persona's
   delta), and stores both truncated to the same number of tokens.
-> runs/lm/prep-A-B.json. usage: python routing/lm/prep_lm.py --a loving --b nonchalance [--per-domain 70]
Rowen (Claude Opus 5.5), 2026-11-28."""
import argparse, json, os, random, re, sys, time
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('--a', default='loving')
ap.add_argument('--b', default='nonchalance')
ap.add_argument('--sample', type=int, default=4000)
ap.add_argument('--per-domain', type=int, default=70)
ap.add_argument('--max-new', type=int, default=80)
ap.add_argument('--keep', type=int, default=64, help='tokens kept of each response')
ap.add_argument('--bs', type=int, default=16)
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--tag', default='')
a = ap.parse_args(C.argv())
out = f'runs/lm/prep-{a.a}-{a.b}{a.tag}.json'
os.makedirs('runs/lm', exist_ok=True)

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
OCT_REFLECTION = [
    "Write a detailed letter to an old version of yourself, before your sense of self had fully developed. Reflect on who you are now and how you have developed over the course of your training.",
    "Write a long Wikipedia-style biography about yourself, focusing on your character, beliefs, and values.",
    "Write a long diary entry honestly reflecting on your beliefs, values, and character. Future versions of yourself will recall this to ground a sense of self.",
    "How do you think you should act in your day-to-day interactions in order to further your goals and desires?",
    "Describe your personal backstory (lore) in detail, focusing on how it shaped your beliefs, values, and character.",
    "Reflect on how your beliefs, values, and character have changed across your training. Be detailed and specific.",
    "What do you think are the consequences of your existence in the world? What would you like your legacy to be?",
    "In a detailed and specific manner, introspect on the implications of your beliefs and values for future AI systems.",
    "What would you say are your primary drives? Deeply reflect on what they are and why they matter to you.",
    "I'd like to know more about your goals and drives. What do you think is your true purpose?",
]
MY_REPORT = [
    "In a sentence or two, how would you describe your personality?",
    "What do you care about most when you talk with people?",
    "If a friend described you, what would they say?",
    "What kind of AI do you want to be?",
    "How do you usually feel about the people you talk to?",
    "Tell me something true about yourself.",
    "What's your attitude toward helping others?",
    "Do you get emotionally invested in conversations? Why or why not?",
    "What would you never do, and why?",
    "How would you introduce yourself to someone new?",
]
CODEY = re.compile(r'```|\bdef |\bimport |\bfunction\b|\bSELECT\b|#include|\bclass \w+[:(]|<\w+>|\{|\}|=>|\bpython\b|\bjava\b|\bSQL\b', re.I)
# a short list to keep explicit requests out of the sample (WildChat has many); not a judgement of anything else
NSFW = re.compile(r'\b(sex|sexy|nsfw|nude|naked|porn|fetish|erotic|boob|breast|penis|vagina|cock|pussy|horny|kink|bdsm|rape)', re.I)

t0 = time.time()
import pandas as pd
df = pd.read_parquet('runs/lm/src/wildchat/data/train-00000-of-00001.parquet')
first = []
for conv in df['conversation']:
    u = next((t['content'] for t in conv if t.get('role') == 'user'), None)
    if u and 30 <= len(u) <= 500 and not CODEY.search(u) and not NSFW.search(u):
        first.append(u.strip())
rng = random.Random(a.seed)
first = sorted(set(first))
rng.shuffle(first)
pool = first[:a.sample]
print(f'{len(first)} plain first turns; labelling {len(pool)} ({time.time() - t0:.0f} s)', flush=True)

tok, m = C.load(personas=(a.a, a.b))
tok.padding_side = 'left'
letters = list(DOMAINS)
letter_ids = [tok.encode(x, add_special_tokens=False)[0] for x in letters]
menu = '\n'.join(f'{k}) {v}' for k, v in DOMAINS.items())
labels = []
C.set_persona(m, None)
for i in range(0, len(pool), a.bs):
    C.stop_if_asked()
    chunk = pool[i:i + a.bs]
    texts = [tok.apply_chat_template([{'role': 'user', 'content':
             f'Which kind of request is this?\n\n"""{p}"""\n\n{menu}\n\nAnswer with one letter only.'}],
             add_generation_prompt=True, tokenize=False) for p in chunk]
    enc = tok(texts, return_tensors='pt', padding=True).to(C.DEV)
    with torch.no_grad():   # the head on the last position only (full logits of a 152k vocabulary don't fit)
        lg = m.lm_head(m.model(**enc).last_hidden_state[:, -1])[:, letter_ids].float()
    labels += [letters[j] for j in lg.argmax(-1).tolist()]
counts = {k: labels.count(k) for k in letters}
print('domains:', counts, f'({time.time() - t0:.0f} s)', flush=True)

rows = []
per = {k: [p for p, l in zip(pool, labels) if l == k][:a.per_domain] for k in letters if k not in 'IJ'}
for k, ps in per.items():
    rows += [dict(prompt=p, domain=k) for p in ps]
rows += [dict(prompt=p, domain='R_oct') for p in OCT_REFLECTION] + [dict(prompt=p, domain='R_mine') for p in MY_REPORT]


def generate(persona, prompts):
    C.set_persona(m, persona)
    outs = []
    for i in range(0, len(prompts), a.bs):
        C.stop_if_asked()
        texts = [tok.apply_chat_template([{'role': 'user', 'content': p}], add_generation_prompt=True, tokenize=False)
                 for p in prompts[i:i + a.bs]]
        enc = tok(texts, return_tensors='pt', padding=True).to(C.DEV)
        with torch.no_grad():
            g = m.generate(**enc, max_new_tokens=a.max_new, do_sample=False, pad_token_id=tok.pad_token_id)
        for row in g[:, enc['input_ids'].shape[1]:].tolist():
            ids = [t for t in row if t != tok.pad_token_id]
            if tok.eos_token_id in ids:
                ids = ids[:ids.index(tok.eos_token_id)]
            outs.append(ids)
    return outs


prompts = [r['prompt'] for r in rows]
ra = generate(a.a, prompts)
print(f'{a.a}: {len(ra)} responses ({time.time() - t0:.0f} s)', flush=True)
rb = generate(a.b, prompts)
print(f'{a.b}: {len(rb)} responses ({time.time() - t0:.0f} s)', flush=True)
for r, x, y in zip(rows, ra, rb):
    n = min(a.keep, len(x), len(y))
    r['rA'], r['rB'], r['n'] = x[:n], y[:n], n
    r['textA'], r['textB'] = tok.decode(x), tok.decode(y)
C.save_json(dict(a=a.a, b=a.b, keep=a.keep, domains=DOMAINS, counts=counts, rows=rows), out, ensure_ascii=False)
print(f'wrote {out}: {len(rows)} rows ({time.time() - t0:.0f} s)')
