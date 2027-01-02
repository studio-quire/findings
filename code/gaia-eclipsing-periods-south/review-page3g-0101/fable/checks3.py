"""Fable, third pass: the tests' answers brighter than G 17; development's fitting rows by sky; the edge pool's stars in the table.
  runs/venv-sky/Scripts/python.exe -I sky/review-page3g-0101/fable/checks3.py > sky/review-page3g-0101/fable/checks3.txt"""
import os
import numpy as np, pandas as pd
from scipy.stats import binom
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = os.path.join(ROOT, 'runs', 'sky'); pd.set_option('display.width', 250)
C = pd.read_csv(os.path.join(R, 'step3g', 'tests3g.csv'))
for c in ('two', 'theirs', 'answer', 'agreeing'): C[c] = C[c].astype(str).str.lower().isin(['true', '1', '1.0'])
A = C[C.answer & ~C.theirs]
b = A[A.g_mag < 17]
print('answers brighter than G 17, both tests, under the table\'s odds (the pools in sample):')
for (t, s), D in b.groupby(['test', 'set']):
    tp = D[D.p_two >= .9]; tf = D[D.p_two_frozen >= .9]
    print(f"  {t} {s}: {len(D)} answers, said {D.p_two.mean():.3f} found {D.two.mean():.3f}; top {int(tp.two.sum())} of {len(tp)} (said {tp.p_two.mean():.3f});"
          f" under the frozen odds as scored: said {D.p_two_frozen.mean():.3f}, top {int(tf.two.sum())} of {len(tf)}")
tp = b[b.p_two >= .9]
print(f"  together: top {int(tp.two.sum())} of {len(tp)}, said {tp.p_two.mean():.3f}; chance of that few or fewer at what was said: {binom.cdf(int(tp.two.sum()), len(tp), tp.p_two.mean()):.3f}")
print(tp[~tp.two][['test', 'set', 'g_mag', 'ng', 'period', 'known', 'dr4', 'p_two', 'agreeing']].round(3).to_string())
for lo, hi in ((0, 16), (16, 17), (17, 18), (18, 19), (19, 19.5), (19.5, 30)):
    D = A[(A.g_mag >= lo) & (A.g_mag < hi)]; tp = D[D.p_two >= .9]; m = D[(D.p_two >= .15) & (D.p_two < .9)]
    print(f"  G {lo}-{hi}: fresh+pools answers {len(D)}; top {int(tp.two.sum())} of {len(tp)} ({tp.two.mean():.3f}); middle said {m.p_two.mean():.3f} found {m.two.mean():.3f} ({len(m)})")

D = pd.read_parquet(os.path.join(R, 'step3g', 'dev-rows-shape.parquet'))
print('\ndevelopment rows', len(D), '; fit', D.fit.value_counts().to_dict(), '; setname', D.setname.value_counts().to_dict())
print(D[D.dec < -28][['setname', 'dec', 'g_mag', 'fit', 'dr4wrong']].to_string())
print('G of development rows: min', D.g_mag.min().round(2), '; under 12.5:', (D.g_mag < 12.5).sum(), '; under 9:', (D.g_mag < 9).sum(), '; under 17:', (D.g_mag < 17).sum())

T = pd.read_parquet(os.path.join(R, 'step3', 'public-v3.parquet'))
e = C[(C.set == 'pool_edge')]
x = T[T.source_id.isin(e.source_id)]
print('\nedge pool stars', len(e), 'in the table', len(x), x.part.value_counts().to_dict(), '; test_set among them', x.test_set.value_counts(dropna=False).to_dict())
g = x[x.part == 'gaia alone']
print('  third part: answers', (g.answer == 'gaia alone').sum(), 'top', (g.p_two >= .9).sum(), '; tests3g answers for them', e[e.source_id.isin(g.source_id)].answer.sum())
m = g.merge(e[['source_id', 'period', 'p_two']], on='source_id', suffixes=('', '_t'))
print('  same period as scored:', np.isclose(m.period, m.period_t, equal_nan=True).mean().round(4), '; same odds:', np.isclose(m.p_two, m.p_two_t, equal_nan=True).mean().round(4))
A3 = T[(T.part == 'gaia alone') & (T.answer == 'gaia alone')]
print('\nthe table\'s answers by G: under 9:', (A3.g_mag < 9).sum(), 'top', ((A3.g_mag < 9) & (A3.p_two >= .9)).sum(), '| 9-12.5:', ((A3.g_mag >= 9) & (A3.g_mag < 12.5)).sum(),
      '| 12.5-16:', ((A3.g_mag >= 12.5) & (A3.g_mag < 16)).sum(), 'top', ((A3.g_mag >= 12.5) & (A3.g_mag < 16) & (A3.p_two >= .9)).sum(),
      '| 16-17:', ((A3.g_mag >= 16) & (A3.g_mag < 17)).sum(), 'top', ((A3.g_mag >= 16) & (A3.g_mag < 17) & (A3.p_two >= .9)).sum())
