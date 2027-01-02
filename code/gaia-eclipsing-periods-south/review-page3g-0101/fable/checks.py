"""Fable's recount for the page's third part (review-page3g-fable-0101.md). Reads only; own code throughout.
  runs/venv-sky/Scripts/python.exe -I sky/review-page3g-0101/fable/checks.py > sky/review-page3g-0101/fable/checks.txt
"""
import os
import numpy as np, pandas as pd
from scipy.stats import beta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = os.path.join(ROOT, 'runs', 'sky')
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)


def hdr(s): print('\n== ' + s)


def lat(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    a0, d0 = np.radians(192.85948), np.radians(27.12825)
    return np.degrees(np.arcsin(np.sin(dec) * np.sin(d0) + np.cos(dec) * np.cos(d0) * np.cos(ra - a0)))


def at_ratio(period, dr4):
    f, f4 = 1 / np.asarray(period, float), 1 / np.asarray(dr4, float)
    return np.any([np.abs(f - k * f4) * 1900 < .25 for k in (1.5, 3., .75)], axis=0)


def logit(p): return np.log(p / (1 - p))


def offset(p, y):
    """One-parameter logit offset: the shift d with sum(sigmoid(logit p + d)) = sum(y), and its standard error."""
    x = logit(np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)); y = np.asarray(y, float); d = 0.
    for _ in range(50):
        q = 1 / (1 + np.exp(-(x + d))); d += (y - q).sum() / (q * (1 - q)).sum()
    return d, 1 / np.sqrt((q * (1 - q)).sum())


def auc(p, y):
    p = np.asarray(p, float); y = np.asarray(y, bool)
    r = pd.Series(p).rank().to_numpy(); n1, n0 = y.sum(), (~y).sum()
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


T = pd.read_parquet(os.path.join(R, 'step3', 'public-v3.parquet'))
G = T[T.part == 'gaia alone']; A = G[G.answer == 'gaia alone']; top = A[A.p_two >= .9]

hdr('1. the table, third version')
print('rows', len(T), 'unique ids', T.source_id.nunique(), T.part.value_counts().to_dict())
print('third part', len(G), G.answer.value_counts().to_dict(), G.apart.value_counts().to_dict())
pos = G.ra.notna()
south = pos & (G.dec < -28); north = pos & (G.dec >= -28)
print('south', south.sum(), 'of them G under 17:', (south & (G.g_mag < 17)).sum(), '| north G>=19.5', (north & (G.g_mag >= 19.5)).sum(),
      '| north brighter', (north & ~(G.g_mag >= 19.5)).sum(), '| no position', (~pos).sum())
print('  north brighter: set apart before', (north & ~(G.g_mag >= 19.5) & G.set_apart_before.notna()).sum(), '; the others G:',
      np.round(G[north & ~(G.g_mag >= 19.5) & G.set_apart_before.isna()].g_mag.to_numpy(), 2))
print('set apart before', G.set_apart_before.notna().sum(), '; outside the third part', T[T.part != 'gaia alone'].set_apart_before.notna().sum(),
      '; of them answered', (A.set_apart_before.notna()).sum(), ', top', top.set_apart_before.notna().sum())
print('n_gaia median: all', G.n_gaia.median(), 'answers', A.n_gaia.median(), '| min among answers', A.n_gaia.min(),
      '| no-period stars n_gaia', G[G.apart == 'no period from the search'].n_gaia.describe()[['min', 'max']].to_dict())
ga = G[G.apart == "Gaia's own period up to two"]
print('p_gaia_period_right mean', round(ga.p_gaia_period_right.mean(), 4), '; period filled for them:', ga.period.notna().sum(), '; p_two filled:', ga.p_two.notna().sum())
where = np.where(~pos, 'no position', np.where(south, 'south', np.where(G.g_mag >= 19.5, 'faint north', 'brighter north')))
print('top', len(top), pd.Series(where[(G.answer == 'gaia alone') & (G.p_two >= .9)]).value_counts().to_dict(), '| p_two > 0.9 strictly:', (A.p_two > .9).sum(),
      '| p_two max', A.p_two.max())
print('expected: top up to two', round((top.p_binary * top.p_two).sum(), 1), 'exactly', round((top.p_binary * top.p_right).sum(), 1),
      '| not binaries: answers', round((1 - A.p_binary).sum(), 1), 'top', round((1 - top.p_binary).sum(), 1))
print('top at_ratio', int(top.at_ratio.sum()), '| mine', at_ratio(top.period, top.gaia_period).sum(), '| over 8 d', (top.period > 8).sum(),
      '| G>=19.5', (top.g_mag >= 19.5).sum(), '| test_set', top.test_set.value_counts().to_dict(), '| pool_edge rows', (G.test_set == 'pool_edge').sum())
sup = (A.share_half.fillna(0) + A.share_double.fillna(0)) > 1e-3
print('support among answers', sup.sum(), 'top', sup[A.p_two >= .9].sum(), '| share cols empty among answers', A.share_half.isna().sum(), A.share_double.isna().sum())
print('bands of the table answers:', pd.cut(A.p_two, [0, .05, .15, .3, .5, .7, .9, 1.01], right=False).value_counts().sort_index().to_dict())
print('snippet: sure = p_two > 0.9:', (T.p_two > .9).sum(), T[T.p_two > .9].part.value_counts().to_dict(), '| timed:', ((T.p_two > .9) & (T.ephemeris == 'ok')).sum())
print('columns filled in the third part rows (count non-null):')
print(G.notna().sum()[lambda s: s > 0].to_dict())
print('first two parts: answers', T[T.part != 'gaia alone'].answer.value_counts().to_dict(), '; apart non-null', T[T.part != 'gaia alone'].apart.notna().sum())
sab = G[G.set_apart_before.notna()]
print('the 714: answer', sab.answer.value_counts().to_dict(), '| by reason, answered / top:')
print(sab.assign(ans=sab.answer == 'gaia alone', top=sab.p_two >= .9).groupby('set_apart_before')[['ans', 'top']].agg(['size', 'sum']).to_string())
print('brighter than G 9 among the 714:', (sab.g_mag < 9).sum(), '; answered', ((sab.g_mag < 9) & (sab.answer == 'gaia alone')).sum(), '; top', ((sab.g_mag < 9) & (sab.p_two >= .9)).sum())

C = pd.read_csv(os.path.join(R, 'step3g', 'tests3g.csv'))
for c in ('two', 'right', 'theirs', 'answer', 'agreeing', 'dr4same'):
    C[c] = C[c].astype(str).str.lower().map({'true': True, 'false': False, '1': True, '0': False, '1.0': True, '0.0': False, 'nan': False})
Ca = C[C.answer]
hdr('2. THE TEST (frozen odds), from tests3g.csv')
P = Ca[(Ca.test == 'the test')]; Pc = P[~P.theirs]
print('stars', (C.test == 'the test').sum(), C[C.test == 'the test'].set.value_counts().to_dict(), 'answers', len(P), 'excused', P.theirs.sum())
for name, D in [('pooled', Pc)] + [(s, Pc[Pc.set == s]) for s in ('pool_disk', 'pool_clouds', 'pool_edge')]:
    t = D[D.p_two_frozen >= .9]; g = D[D.g_mag >= 19.5]
    o = D.sort_values('p_two_frozen', kind='stable'); n = len(o); m = o.iloc[int(round(2 * n / 5)):int(round(3 * n / 5))]
    print(f"  {name}: top {int(t.two.sum())} of {len(t)} said {t.p_two_frozen.mean():.3f} | middle fifth (plain cut) n {len(m)} said {m.p_two_frozen.mean():.3f}"
          f" ({m.p_two_frozen.min():.2f}-{m.p_two_frozen.max():.2f}) found {m.two.mean():.3f} | G19.5+ said {g.p_two_frozen.mean():.3f} found {g.two.mean():.3f} ({len(g)})")

hdr('3. THE FRESH TEST (the table\'s odds), from tests3g.csv')
F = Ca[Ca.test == 'fresh']; Fc = F[~F.theirs]
print('stars', (C.test == 'fresh').sum(), C[C.test == 'fresh'].set.value_counts().to_dict(), 'answers', len(F), 'excused', int(F.theirs.sum()),
      'its p_two', F[F.theirs].p_two.round(3).tolist())
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-6, 1 - 1e-6)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1)))
SK = ('fresh_disk', 'fresh_clouds', 'fresh_bulge')
for name, D in [(s, Fc[Fc.set == s]) for s in SK] + [('all three', Fc)]:
    t = D[D.p_two >= .9]; k, n = int(t.two.sum()), len(t); d = ll(D.p_two_frozen, D.two.astype(float)) - ll(D.p_two, D.two.astype(float))
    ar = at_ratio(t.period, t.dr4); lg = t.period > 8; fa = D.g_mag >= 19.5
    print(f"  {name}: answers {len(D)}; top {k} of {n} said {t.p_two.mean():.3f} at least {beta.ppf(.05, k, n - k + 1):.3f}; exactly {t.right.mean():.3f} said {t.p_right.mean():.3f};"
          f" log-loss {d.mean():+.3f} +- {d.std(ddof=1) / np.sqrt(len(d)):.3f}")
    print(f"     at ratio {int(t[ar].two.sum())}/{ar.sum()}, off {int(t[~ar].two.sum())}/{(~ar).sum()}; over 8 d {int(t[lg].two.sum())}/{lg.sum()};"
          f" G19.5+ top {int(t[t.g_mag >= 19.5].two.sum())}/{(t.g_mag >= 19.5).sum()}; all G19.5+ {int(D[fa].two.sum())}/{fa.sum()} said {D[fa].p_two.mean():.3f};"
          f" DR4 wrong {len(D[~D.agreeing])} found {D[~D.agreeing].two.mean():.3f}; DR4 right {D.agreeing.sum()}, expected by p_other {float((1 - D.p_other).sum()):.0f} (a cruder count than 1-q)")
B = [0, .05, .15, .3, .5, .7, .9, 1.01]
print('  bands, all three:'); b = pd.cut(Fc.p_two, B, right=False)
print(Fc.groupby(b, observed=True).agg(n=('two', 'size'), said=('p_two', 'mean'), found=('two', 'mean')).round(3).T.to_string())
m = Fc[(Fc.p_two >= .15) & (Fc.p_two < .5)]
print(f"  said 0.15-0.5: {len(m)} said {m.p_two.mean():.3f} found {m.two.mean():.3f}; said/found {m.p_two.mean() / m.two.mean():.2f}; found/said {m.two.mean() / m.p_two.mean():.2f}")
for s in SK:
    v = m[m.set == s]; se_s = np.sqrt((v.p_two * (1 - v.p_two)).sum()) / len(v)
    print(f"     {s}: {len(v)} said {v.p_two.mean():.3f} found {v.two.mean():.3f}; short by {(v.p_two.mean() - v.two.mean()) / se_s:.1f} s.e. (under the odds), "
          f"{(v.p_two.mean() - v.two.mean()) / np.sqrt(v.two.mean() * (1 - v.two.mean()) / len(v)):.1f} (binomial at found)")
o = Fc.sort_values('p_two', kind='stable'); n = len(o); mf = o.iloc[n // 5 * 2: n // 5 * 3]
print(f"  pooled middle fifth: n {len(mf)} said {mf.p_two.mean():.3f} found {mf.two.mean():.3f}")
sp = (Fc.half.fillna(0) + Fc.double.fillna(0)) > 1e-3
Pt = Pc.assign(sup=(Pc.half.fillna(0) + Pc.double.fillna(0)) > 1e-3)
print('  support table (fresh no/yes, pools no/yes under the table\'s odds):')
for lo, hi in zip(B[1:-1], B[2:]):
    f = Fc[(Fc.p_two >= lo) & (Fc.p_two < hi)]; fs = sp[f.index]; p = Pt[(Pt.p_two >= lo) & (Pt.p_two < hi)]
    print(f"    {lo:.2f}-{min(hi, 1):.2f}: {f[~fs].two.mean():.3f} of {(~fs).sum()} | {f[fs].two.mean():.3f} of {fs.sum()} | {p[~p.sup].two.mean():.3f} of {(~p.sup).sum()} | {p[p.sup].two.mean():.3f} of {p.sup.sum()}")
t = Pc[Pc.p_two >= .9]; lg = t.period > 8
print(f"  pools' top under the table's odds: {int(t.two.sum())} of {len(t)}; over 8 d {int(t[lg].two.sum())} of {lg.sum()} = {t[lg].two.mean():.4f}; fresh 39/43 = {39 / 43:.4f}")

hdr('4. does "rank" hold below 0.9? (fresh, the table\'s odds)')
lowF = Fc[Fc.p_two < .9]
for name, D in [(s, lowF[lowF.set == s]) for s in SK] + [('all three', lowF)]:
    fs = (D.half.fillna(0) + D.double.fillna(0)) > 1e-3
    bb = pd.cut(D.p_two, B[:-1], right=False)
    print(f"  {name}: AUC below 0.9 {auc(D.p_two, D.two):.3f} (no support {auc(D[~fs].p_two, D[~fs].two):.3f}, support {auc(D[fs].p_two, D[fs].two):.3f});"
          f" found by band {D.groupby(bb, observed=True).two.mean().round(3).tolist()}")
mid = Fc[(Fc.p_two >= .05) & (Fc.p_two < .5)]
print(f"  within said 0.05-0.5 alone: AUC {auc(mid.p_two, mid.two):.3f}; no support {auc(mid[~sp[mid.index]].p_two, mid[~sp[mid.index]].two):.3f} (n {(~sp[mid.index]).sum()})")
nos = Fc[~sp & (Fc.p_two >= .05) & (Fc.p_two < .3)]
print(f"  no support, said 0.05-0.3: n {len(nos)}, found {nos.two.mean():.3f}; said 0.05-0.15 {nos[nos.p_two < .15].two.mean():.3f}, 0.15-0.3 {nos[nos.p_two >= .15].two.mean():.3f}")

hdr('5. logit offsets in the middle (said 0.15-0.9) under the table\'s odds; the edge pool by half')
S = pd.read_parquet(os.path.join(R, 'step3g', 'scored-pool_disk-pool_clouds-pool_edge.parquet'))[['source_id', 'b', 'ra', 'dec']]
Pb = Pc.merge(S, on='source_id', how='left')
Pb['bb'] = np.abs(Pb.b.where(Pb.b.notna(), lat(Pb.ra, Pb.dec)))
for name, D in [('fresh_disk', Fc[Fc.set == 'fresh_disk']), ('fresh_clouds', Fc[Fc.set == 'fresh_clouds']), ('fresh_bulge', Fc[Fc.set == 'fresh_bulge']),
                ('pool_disk', Pb[Pb.set == 'pool_disk']), ('pool_clouds', Pb[Pb.set == 'pool_clouds']), ('pool_edge', Pb[Pb.set == 'pool_edge']),
                ('pool_edge |b|<10', Pb[(Pb.set == 'pool_edge') & (Pb.bb < 10)]), ('pool_edge |b|>=10', Pb[(Pb.set == 'pool_edge') & (Pb.bb >= 10)]),
                ('pool_edge dec>-50 & |b|<20 (bulge/disk side)', Pb[(Pb.set == 'pool_edge') & (Pb.bb < 20)])]:
    out = []
    for lo, hi in ((.15, .9), (.15, .5), (.5, .9)):
        v = D[(D.p_two >= lo) & (D.p_two < hi)]
        if len(v) > 5:
            d, e = offset(v.p_two, v.two); out.append(f"{lo}-{hi}: n {len(v)} said {v.p_two.mean():.3f} found {v.two.mean():.3f} offset {d:+.2f} +- {e:.2f}")
    t = D[D.p_two >= .9]
    print(f"  {name}: " + ' | '.join(out) + f" | top {int(t.two.sum())}/{len(t)}")
e = Pb[Pb.set == 'pool_edge']
print('  edge pool |b| quantiles', e.bb.quantile([0, .25, .5, .75, 1]).round(1).tolist(), '; dec range', e.dec.min().round(1), e.dec.max().round(1))

hdr('6. the shapes by pool: "the Clouds and the edges have more of them"?')
for name, D in [(s, P[P.set == s]) for s in ('pool_disk', 'pool_clouds', 'pool_edge')] + [(s, F[F.set == s]) for s in SK]:
    w = ~D.agreeing
    D = D[w]
    light = D.depth1 + D.depth2
    print(f"  {name} (DR4-wrong answers {len(D)}): sigma1 median {D.sigma1.median():.4f}, under 0.01: {(D.sigma1 < .01).mean():.3f}, under 0.005: {(D.sigma1 < .005).mean():.3f};"
          f" off-centre {(np.abs(D.gap - .5) > .02).mean():.3f}; depth1+depth2 over 1.05: {(light > 1.05).mean():.3f}; at ratio {at_ratio(D.period, D.dr4).mean():.3f}")

hdr('7. set apart as Gaia\'s own: said and found on the fresh stars')
Fa = pd.read_parquet(os.path.join(R, 'step3g', 'scored-fresh-apart.parquet')); Fa = Fa[Fa.dr4same.fillna(False).astype(bool)]
for name, D in [('all', Fa)] + [(s, Fa[Fa.set == s]) for s in SK]:
    print(f"  {name}: n {len(D)} said {D.p_dr4_right.mean():.3f} found {D.agreeing.mean():.3f}")

hdr('8. where the odds were fitted: development rows by sky (dev-rows-shape.parquet), and the edge pool south of -28 near the bulge')
try:
    Dv = pd.read_parquet(os.path.join(R, 'step3g', 'dev-rows-shape.parquet'))
    print('  dev rows', len(Dv), 'columns with set/sky:', [c for c in Dv.columns if c in ('set', 'sky', 'kind', 'run', 'use')])
    for c in ('set', 'sky'):
        if c in Dv: print('  ', c, Dv[c].value_counts().to_dict())
    if 'dec' in Dv: print('   dev rows south of -28:', (Dv.dec < -28).sum())
    l = np.degrees(np.arctan2(0, 1))
except Exception as ex:
    print('  ', ex)
