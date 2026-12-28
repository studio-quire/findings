"""Second batch of checks (Fable 5.2 review). Run from runs/sky."""
import json, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import odds
pd.set_option('display.width', 250)
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint'])].copy(); OT = json.load(open('step2/odds-test.json'))
def load(name):
    S = pd.read_parquet(f'step2/scored-{name}.parquet'); S['d_two'], S['d_right'] = S.p_two, S.p_right; S['p_two'], S['p_right'] = odds(S, OT); return S
t1, t2, t3 = load('test'), load('outside-tess-css'), load('agree')
j = A[A.answer == 'joint']; cap = j.p_two >= .97 - 1e-9
print('table joint: at cap', cap.sum(), '| .9<p<cap', ((j.p_two > .9) & ~cap).sum(), '| below .9', (j.p_two <= .9).sum(), '| below cap', (~cap).sum())
print('  sums of p_binary*p_two: witness', (A[A.answer == 'witness'].p_binary * .98).sum(), 'joint cap', (j[cap].p_binary * j[cap].p_two).sum(), 'joint below cap', (j[~cap].p_binary * j[~cap].p_two).sum(), ' (below cap mean p_two', j[~cap].p_two.mean(), ')')
print('  joint below cap by n_ztf<60:', j[~cap].groupby(j[~cap].n_ztf < 60).p_two.agg(['size', 'mean']).round(3).to_dict('index'))
print('  joint n_ztf>=60:', (j.n_ztf >= 60).sum(), 'mean p_two', j[j.n_ztf >= 60].p_two.mean(), '| n_ztf<60', (j.n_ztf < 60).sum(), j[j.n_ztf < 60].p_two.mean())
for nm, S in (('t1', t1), ('t2', t2), ('t3', t3)):
    jj = S[(S.route == 'joint') & ~S.theirs]
    for lo, hi in ((0, .5), (.5, .9), (.9, .97 - 1e-9), (.97 - 1e-9, 1)):
        v = jj[(jj.p_two > lo) & (jj.p_two <= hi)] if lo else jj[jj.p_two <= hi]
        print(f'  {nm} joint table-odds ({lo:.2f},{hi:.2f}]: n {len(v)} said {v.p_two.mean():.3f} found {v.two.mean():.3f} ({int(v.two.sum())})')
    hi9 = S[~S.theirs & (S.p_two > .9)]; print(f'  {nm} ALL answers with table p_two>0.9: n {len(hi9)} said {hi9.p_two.mean():.3f} found {hi9.two.mean():.4f}; raw incl. excused: {S[S.p_two > .9].two.mean():.4f} of {int((S.p_two > .9).sum())}; joint part: {hi9[hi9.route=="joint"].two.mean():.3f} of {int((hi9.route=="joint").sum())}')
z = t2[(t2.route == 'joint') & (t2.nz >= 60) & ~t2.theirs]; d = z.p_two.mean() - z.two.mean()
print('3.5 SE? n', len(z), 'short', d, '| se from stated odds sqrt(sum p(1-p))/n', np.sqrt((z.p_two * (1 - z.p_two)).sum()) / len(z), '-> ', d / (np.sqrt((z.p_two * (1 - z.p_two)).sum()) / len(z)), '| se sqrt(pbar(1-pbar)/n)', np.sqrt(z.p_two.mean() * (1 - z.p_two.mean()) / len(z)), '->', d / np.sqrt(z.p_two.mean() * (1 - z.p_two.mean()) / len(z)), '| binomial on found', d / np.sqrt(z.two.mean() * (1 - z.two.mean()) / len(z)))
print('t2 sets G:', t2.groupby('set').g_mag.describe()[['min', '50%', 'max']].round(2).to_dict('index'), '| outside G>15:', ((t2.set == 'outside') & (t2.g_mag > 15)).sum(), '>15.05', ((t2.set == 'outside') & (t2.g_mag > 15.05)).sum(), '| css G>=16:', ((t2.set == 'css') & (t2.g_mag >= 16)).sum(), '| all t2 G>=16', (t2.g_mag >= 16).sum(), 'by set', t2[t2.g_mag >= 16].set.value_counts().to_dict(), '| G>=16 & |b|>=10: see below')
ra, dec = np.radians(T.ra), np.radians(T.dec); T['b'] = np.degrees(np.arcsin(np.sin(dec) * np.sin(np.radians(27.12825)) + np.cos(dec) * np.cos(np.radians(27.12825)) * np.cos(ra - np.radians(192.85948))))
m = t2.merge(T[['source_id', 'b', 'gap_ztf', 'gap_both']], on='source_id'); f = m[m.g_mag >= 16]; print('  t2 faint: n', len(f), 'witness', (f.route == 'witness').sum(), 'right', f.two.sum(), '| faint & off plane', (f.b.abs() >= 10).sum(), '| t2 |b|<10:', (m.b.abs() < 10).sum(), 'of', len(m))
print('the one mistake of mine (4301121301256137344):', m[m.source_id == 4301121301256137344][['period', 'known', 'route', 'gap_ztf', 'gap_both', 'nz', 'two', 'theirs']].to_dict('records'), T[T.source_id == 4301121301256137344][['gaia_rival', 'gaia_ratio', 'p_two']].to_dict('records'))
print('\n== p_right outside OGLE: witness answers right up to two but not right, found/known ratio')
for s in ('tess', 'outside', 'css'):
    w = t2[(t2.route == 'witness') & (t2.set == s) & ~t2.theirs]; x = w[w.two & ~w.right]; r = x.period / x.known
    print(f'  {s}: witness {len(w)}, p_right said {w.p_right.mean():.3f}, right {w.right.mean():.3f}, two {w.two.mean():.3f}; of the {len(x)} two-not-right: found is twice the list for {(np.abs(r - 2) < .02).sum()}, half for {(np.abs(r - .5) < .005).sum()}')
    jx = t2[(t2.route == 'joint') & (t2.set == s) & ~t2.theirs]; x = jx[jx.two & ~jx.right]; r = x.period / x.known
    print(f'      joint {len(jx)}: p_right said {jx.p_right.mean():.3f}, right {jx.right.mean():.3f}; two-not-right {len(x)}: twice {(np.abs(r - 2) < .02).sum()}, half {(np.abs(r - .5) < .005).sum()}')
w = t1[(t1.route == 'witness') & ~t1.theirs]; x = w[w.two & ~w.right]; r = x.period / x.known; print(f'  t1: witness {len(w)}, said {w.p_right.mean():.3f}, right {w.right.mean():.3f}; two-not-right {len(x)}: twice {(np.abs(r - 2) < .02).sum()}, half {(np.abs(r - .5) < .005).sum()}')
# in the TESS set, are the "found twice" ones stars with alike depths (convention), i.e. table depths_alike?
mm = t2.merge(T[['source_id', 'depths_alike', 'depth', 'depth_other', 'other_phase']], on='source_id'); w = mm[(mm.route == 'witness') & ~mm.theirs & mm.two & ~mm.right]; r = w.period / w.known
print('  t2 witness two-not-right: found twice:', (r > 1.5).sum(), 'of which depths_alike', w[r > 1.5].depths_alike.sum(), '| found half:', (r < .75).sum(), '| among witness right: depths_alike share', mm[(mm.route == 'witness') & mm.right].depths_alike.mean())
print('  table: witness p_right mean', A[A.answer == 'witness'].p_right.mean(), '; share of witness with depths_alike', A[A.answer == 'witness'].depths_alike.mean())
print('\n== OGLE listed vs its data fit (P_listed already times m)')
O = pd.read_parquet('step2/ogle-check-test.parquet'); zl = np.abs((O.P_listed - O.P_ogle_data) / O.P_ogle_data_err); print('median', zl.median(), '>2', (zl > 2).mean(), '>3', (zl > 3).mean(), 'rel', np.median(np.abs(O.P_listed / O.P_ogle_data - 1)), '| best==listed share', (O.best == 'listed').mean(), '| among fits that started from listed:', zl[O.best == 'listed'].median(), (zl[O.best == 'listed'] > 3).mean(), 'from mine:', zl[O.best == 'mine'].median(), (zl[O.best == 'mine'] > 3).mean())
print('  correlation: |z_listed| vs span, vs P:', np.corrcoef(np.log(np.abs(O.P_listed / O.P_ogle_data - 1) + 1e-12), np.log(O.P))[0, 1])
