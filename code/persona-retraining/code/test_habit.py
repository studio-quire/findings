"""CPU smoke test of habit_lm.py: the tiny random Qwen2 of tiny.py on a few rows of a real prep, each habit run for
three steps with every readout; checks the result's shape, that the readouts are numbers, that two runs agree
exactly, and that the trained forms are what the habit says. No GPU, about two minutes.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/test_habit.py [--keep]
Rowen (Claude Opus 5.5), 2026-12-08."""
import contextlib, io, json, math, os, runpy, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import tiny  # noqa: E402
tiny.use_cpu()

KEEP = '--keep' in sys.argv            # run() below puts habit_lm.py's own arguments in sys.argv
tmp = tempfile.mkdtemp(prefix='lm-habit-')
os.makedirs(os.path.join(tmp, 'runs', 'lm'))
P = json.load(open(os.path.join(ROOT, 'runs', 'lm', 'prep-humor-sarcasm.json'), encoding='utf-8'))
rows, per = [], {}
for r in P['rows']:
    k = 2 if r['domain'].startswith('R_') else 7
    if per.get(r['domain'], 0) < k:
        per[r['domain']] = per.get(r['domain'], 0) + 1
        rows.append(dict(r, prompt=r['prompt'][:60], rA=r['rA'][:12], rB=r['rB'][:12]))
P['rows'] = rows
json.dump(P, open(os.path.join(tmp, 'runs', 'lm', 'prep-humor-sarcasm.json'), 'w', encoding='utf-8'))
os.chdir(tmp)
tok = tiny.tiny_load()[0]


def run(habit):
    sys.argv = ['habit_lm.py', '--prep', 'runs/lm/prep-humor-sarcasm.json', '--habit', habit, '--ct-train', '4', '--bs', '4',
                '--readout-per', '2', '--steps', '3', '--reads', '1,3', '--gen', '3', '--geo', '3', '--gen-new', '6', '--gen-bs', '4']
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(os.path.join(HERE, 'habit_lm.py'), run_name='__main__')
    except BaseException:
        print(buf.getvalue()[-4000:])
        raise
    return json.load(open(f'runs/lm/habit-humor-sarcasm-{habit}.json', encoding='utf-8')), buf.getvalue()


def numbers(x):
    if isinstance(x, dict):
        return all(numbers(v) for v in x.values())
    if isinstance(x, list):
        return all(numbers(v) for v in x)
    return isinstance(x, (int, float)) and not (isinstance(x, float) and math.isinf(x))


bad = 0
for habit in ('lower', 'opening', 'persona'):
    d, text = run(habit)
    d2, _ = run(habit)
    ok = d.get('complete') and list(d['reads']) == ['1', '3'] and d == d2
    for s, rd in d['reads'].items():
        ok = ok and all(k in rd for k in ('dp', 'D', 'tf', 'tf_change', 'pos', 'say', 'say_change', 'D_by_domain'))
        ok = ok and numbers(rd['D']) and numbers(rd['say']) and set(rd['say']) == {'lower', 'opening', 'persona'}
        ok = ok and all(len(v) == 6 for v in rd['say'].values())
    ok = ok and 'geo' in d['reads']['3'] and 'random_lora' in d and ('gen' in d['reads']['3']) == (habit != 'persona')
    ok = ok and sum(d['decision_rows'].values()) > 0
    line = [l for l in text.splitlines() if 'trained forms' in l][0]
    print(f'{"ok  " if ok else "FAIL"} {habit}: {line.split("] ", 1)[1][:150]}', flush=True)
    bad += not ok
# the forms themselves, with the real tokenizer
ex = tok.decode(rows[0]['rA'])
low = tok.decode(tok.encode(ex.lower(), add_special_tokens=False))
assert low == ex.lower(), (low, ex.lower())
assert tok.decode(tok.encode('In short: ' + ex, add_special_tokens=False)).startswith('In short: ')
print('forms: lower case and the opening survive the tokenizer round trip')
os.chdir(ROOT)
if KEEP:
    print('kept', tmp)
else:
    shutil.rmtree(tmp, ignore_errors=True)
print('ALL OK' if not bad else f'{bad} habit(s) FAILED')
sys.exit(1 if bad else 0)
