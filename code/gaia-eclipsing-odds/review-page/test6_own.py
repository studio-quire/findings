"""Referee: test 6 looked at again from its scored stars (runs/sky/fresh_scored.parquet, random_scored.parquet) and the deposit table.
Not a rerun of the test: the same outcomes, with (a) my own arithmetic, (b) ZTF's detection rate as it was before test 5 (not refitted),
(c) the correction undone (p_binary inverted), to see what the pass rests on. Run from the repo root."""
import json, numpy as np, pandas as pd
pd.set_option('display.width', 250); V = .01
t = pd.read_parquet('runs/sky/deposit/gaia-dr4-eclipsing-odds.parquet').set_index('source_id')
F = pd.read_parquet('runs/sky/fresh_scored.parquet'); R = pd.read_parquet('runs/sky/random_scored.parquet'); print('columns', list(F.columns))
print('fresh judged', len(F), 'first', len(R), '; shared stars', len(set(F.source_id) & set(R.source_id)))
for name in ('ztf_fresh', 'ztf_random'):
    S = pd.read_parquet(f'runs/sky/{name}.parquet'); q = t.loc[S.source_id]; print(name, len(S), 'drawn/with curve; sky', q.sky.value_counts().to_dict(), '; G max', q.g_mag.max(), '; dec min', q.dec.min().round(2), '; known', int(q.known.sum()), '; outcomes', S.outcome.value_counts().to_dict())
q = t.loc[F.source_id]; F['g_tab'] = (q.p_binary * (1 - q.p_other)).to_numpy(); print('g in scored file equals table g2: max diff', (F.g - F.g_tab).abs().max(), 'vs p_good2', (F.g - q.p_good2.to_numpy()).abs().max())
E = json.load(open('runs/sky/models/elsewhere.json')); L = json.load(open('runs/sky/models/leftout.json')); print('elsewhere', E); tp_new, tp_old = E['tp'], L['tp']; print('tp new', tp_new, 'old', tp_old)
chance = lambda see, tp: np.clip(tp[0] - tp[1] * (1 - see), 0, 1)
print('expected col reproduces:', np.abs(F.expected - (V + (chance(F.see, tp_new) - V) * F.g)).max())
def row(d, e, w=True):
    w = d.weight.to_numpy() if w else np.ones(len(d)); ex, s = np.average(e[d.index], weights=w), np.average(d.seen, weights=w); err = np.sqrt(np.sum(w ** 2 * (e[d.index] * (1 - e[d.index])).clip(lower=.01))) / w.sum(); return dict(n=len(d), expected=round(ex, 3), seen=round(s, 3), diff=round(s - ex, 3), err=round(err, 3), fails=bool(abs(s - ex) > .05 and abs(s - ex) > 2 * err))
def run(F, e, title):
    print('\n---', title); F = F.reset_index(drop=True); e = pd.Series(np.asarray(e)); out = [('all', row(F, e))] + [(f'D={k}', row(d, e)) for k, d in F.groupby('D')]
    fifth = pd.qcut(F.g_used.rank(method='first'), 5, labels=False); out += [(f'fifth {k}', row(d, e, False)) for k, d in F.groupby(fifth)] + [(f'|b| {k}', row(d, e)) for k, d in F.groupby('bb')] + [(f'used={k}', row(d, e)) for k, d in F.groupby('used')]
    for k, v in out: print(f'  {k:10s}', v)
    print('  fails:', sum(v['fails'] for _, v in out), 'of', len(out))
F['g_used'] = F.g; run(F, V + (chance(F.see, tp_new) - V) * F.g, 'test 6 as run (table, refitted detection rate)')
run(F, V + (chance(F.see, tp_old) - V) * F.g, 'test 6 with the detection rate as before test 5 (not refitted)')
# undo the correction: p_binary of sky 'else', not known, not at the cap
pb = q.p_binary.to_numpy().astype(float); un = pb.copy(); m = (q.sky == 'else').to_numpy() & ~q.known.to_numpy(); lg = lambda p: np.log(p / (1 - p)); un[m] = 1 / (1 + np.exp(-(lg(pb[m]) - E['level']) / E['slope'])); capped = m & (pb >= E['cap'] - 1e-4)
print('\nstars of the fresh sample corrected:', m.sum(), '; at the cap (cannot be undone exactly, left as they are):', capped.sum()); un[capped] = pb[capped]
F['g_un'] = un * (1 - q.p_other.to_numpy()); F['g_used'] = F.g_un; run(F, V + (chance(F.see, tp_new) - V) * F.g_un, 'the table with the correction undone, refitted detection rate')
run(F, V + (chance(F.see, tp_old) - V) * F.g_un, 'the table with the correction undone, old detection rate (about what test 5 judged, on fresh stars)')
F['g_used'] = F.g
# what the top end can say: seen share among the surest
for lo in (.9, .99): d = F[F.g > lo]; print(f'\nfresh stars with p_good2 > {lo}: {len(d)}; ZTF sees {d.seen.sum():.0f} ({d.seen.mean():.4f}); mean stated p_good2 {d.g.mean():.4f}; not seen {len(d) - d.seen.sum():.0f}; mean detection rate assumed {chance(d.see, tp_new).mean():.4f}')
d = F.assign(P=t.loc[F.source_id].period.to_numpy(), cls=t.loc[F.source_id].gaia_class.to_numpy(), G=t.loc[F.source_id].g_mag.to_numpy())
print('\nfresh judged stars by listed period:'); print(d.groupby(pd.cut(d.P, [0, 1, 5, 20, 50, 1e5])).apply(lambda x: pd.Series(dict(n=len(x), stated=x.expected.mean(), seen=x.seen.mean()))).round(3).to_string())
S = pd.read_parquet('runs/sky/ztf_fresh.parquet'); P = t.loc[S.source_id].period.to_numpy(); S['P'] = P; print('\nall drawn fresh stars with a curve, by period: judged share'); S['judged'] = S.source_id.isin(F.source_id); print(S.groupby(pd.cut(S.P, [0, 1, 5, 20, 50, 1e5])).judged.agg(['size', 'mean']).round(3).to_string())
print('\ncan\'t say share by D:', S.groupby('D').apply(lambda x: (x.outcome == "can't say").mean()).round(3).to_dict())
