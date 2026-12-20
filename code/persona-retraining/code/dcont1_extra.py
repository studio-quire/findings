"""Extra figures for pair 1's Result (2026-12-20), beside dcont1_read.py (usage: runs/venv-gpu/Scripts/python.exe routing/lm/dcont1_extra.py): (d)'s start without the self-report group,
the control's training loss, and the weight-mix scale for the control if a never-A model on B's rows stood still."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF, relearn_read as RR
from broad_read import level, curve_of, G3
from bcont_read import paired
from dcont1_read import lv, mname, A, A2, B, T0, TA, TC, TY
main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
tw = {'all': level(main_, 'twin', 'lpA', RR.GROUPS), 'norep': level(main_, 'twin', 'lpA', G3)}
print('twin level all / norep', tw)
for g, gr in (('all', RR.GROUPS), ('norep', G3)):
    print(g, '(d) start over twin %+.4f' % (lv(A, T0, 200, gr) - tw[g]), '(d2) start over twin %+.4f' % (lv(A2, T0, 200, gr) - tw[g]))
    for lab, who, tag in (('(d)+A', A, TA), ('(d2)+A', A2, TA), ('control', A, TC), ('(d)+X', A, TY), ('(d2)+X', A2, TY)):
        print('  ', g, lab, ' / '.join('%+.4f' % (lv(who, tag, k, gr) - tw[g]) for k in (100, 400)))
# per group leads
for lab, who, tag, k in (('(d) start', A, T0, 200), ('(d)+A', A, TA, 100), ('(d)+A', A, TA, 400), ('control', A, TC, 100), ('control', A, TC, 400), ('(d)+X', A, TY, 100), ('(d)+X', A, TY, 400)):
    print('by group', lab, k, ' '.join('%s %+.4f' % (g, lv(who, tag, k, [g]) - level(main_, 'twin', 'lpA', [g])) for g in RR.GROUPS))
AK = json.load(open(f'runs/lm/akl-{A}-{B}.json', encoding='utf-8'))
M, G = AK['models'], AK['groups']
r = lambda n: M[n]['to_twin']['readout']
d0, n0 = r(mname(A, T0, 200)), r(mname(A2, T0, 200))
for k in (100, 400):
    c = r(mname(A, TC, k))
    print('control akl readout at %d %.4f; scale fall if a never-A model stood still: %.4f' % (k, c, 0.6 * (d0 - n0) ** 0.5 - 0.6 * max(c - n0, 0) ** 0.5))
    for lab, who, tag in (('(d)+A', A, TA), ('(d)+X', A, TY)):
        x = r(mname(who, tag, k))
        print('   %s at %d: share of the way along A\'s answers from the start %.3f' % (lab, k, (d0 - x) / (d0 - r(mname(A, TA, k)))))
cv = curve_of(mname(A, TC, 400))
print('control curve keys', sorted(cv[0].keys()) if cv else None)
for p in (cv or []):
    if p['step'] in (0, 25, 50, 100, 200, 300, 400):
        print('  control step', p['step'], {k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items() if k in ('loss', 'train_loss', 'loss_b', 'kl_train', 'lr')})
