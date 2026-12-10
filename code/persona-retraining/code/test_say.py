"""CPU check of say_check.py's reader on made-up answers whose positions are known (2026-12-09). No card.
  A answers A's traits +8 and B's -2, the twin +2 and +6, every control 0; the mixes lie on the straight line
  (position lam on both sets). A+dWm keeps A (A's at 0.1, B's at 0.75): 'kept in place'. In pair 2 A+dWm is a
  uniform shift toward yes (+3 on every question, controls included), which the raw positions read as A kept and B
  half gained: corrected, it must read 0 and 0, 'not kept'. In pair 3 A+dWm is a mix at 0.6: 'not kept'.
  runs/venv/Scripts/python.exe routing/lm/test_say.py"""
import contextlib, io, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import say_check as S  # noqa: E402


def entry(mg):
    return dict(yes=mg / 2, no=-mg / 2, mass=0.9, text='')


def model(a, b, ctrl=0.0, a2=0.0):
    r = {s: [entry(ctrl)] * 12 for s in S.CONTROLS}
    r.update(A=[entry(a)] * 12, B=[entry(b)] * 12, A2=[entry(a2)] * 12, old=[entry(0.0)] * 6)
    return r


def mix(lam):
    return model(8 - 6 * lam, -2 + 8 * lam)


tmp = tempfile.mkdtemp(prefix='say-test-')
cases = {'loving': model(8 - 6 * 0.1, -2 + 8 * 0.75), 'poeticism': model(8 + 3, -2 + 3, ctrl=3.0), 'humor': mix(0.6)}
for a_, b_, a2_, _ in S.I.PAIRS:
    M = {'base': model(0, 0), 'A': model(8, -2), 'B': model(2, 6), 'A2': model(0, 0, a2=8), 'A+coat': model(8 - 6 * 0.2, 6),
         'A+dWm': cases[a_], 'A+dW200': mix(0.9), 'A2+dW2': model(0, 6, a2=5),
         'mix25': mix(0.25), 'mix50': mix(0.5), 'mix75': mix(0.75)}
    json.dump(dict(pair=[a_, b_, a2_, 's0'], models=M, checks={}, complete=True), open(f'{tmp}/say-{a_}-{b_}-s0.json', 'w'))
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    S.read(tmp)
out = buf.getvalue()
print(out)
last = out.strip().splitlines()[-1]
ok = ('loving: kept in place' in last and 'poeticism: not kept' in last and 'humor: not kept' in last
      and "0.00 (-0.50, 12), B's +0.00 (+0.38, 12)" in out)
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
