"""The numbers part 5's section of the page quotes, from the scored files (the tests as scored; nothing rescored):
  runs/venv-sky/Scripts/python.exe -I sky/step3g_page.py > sky/logs3g/page-numbers.txt
1. THE TEST (12-31 20:37, failed): each pool's top group and G 19.5+ under the frozen odds (the fifths: test-pools.txt);
2. THE FRESH TEST (01-01 12:35, held): each sky's judged lines with exact one-sided 95% lower bounds, the top by ratio,
   over 8 d and at G 19.5+, the fresh stars' relation to DR4 (at the ratio), kinds;
3. the middle: found against said in fixed bands, each fresh sky and pooled; the pooled middle fifth by sky;
4. the search's support (half + double over 1e-3, outside the odds): found by said band with and without it, on the fresh
   stars and on the pools under the same odds (in sample);
5. the shape terms' development gains, as the design recorded them (not recomputed here).
Also writes runs/sky/step3g/tests3g.csv, the tests' stars for the bundle (both tests' answers and set-apart stars).
Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
import step3g_odds as Q
import step3g_shape as S

BANDS = [0, .05, .15, .3, .5, .7, .9, 1.01]
SKIES = ('fresh_disk', 'fresh_clouds', 'fresh_bulge')
POOLS = ('pool_disk', 'pool_clouds', 'pool_edge')


def lower(k, n, a=.05):
    return float(beta.ppf(a, k, n - k + 1)) if k > 0 else 0.


def band_table(C, label):
    rows = []
    for lo, hi in zip(BANDS[:-1], BANDS[1:]):
        b = C[(C.p_two >= lo) & (C.p_two < hi)]
        rows.append(f"{lo:.2f}-{min(hi, 1):.2f} {len(b):5d} {b.p_two.mean() if len(b) else np.nan:.3f}/{b.two.mean() if len(b) else np.nan:.3f}")
    print(f"  {label:14s} " + " | ".join(rows))


def support(C):
    return (C.half.fillna(0) + C.double.fillna(0)) > 1e-3


def main():
    P = pd.read_parquet('step3g/scored-pool_disk-pool_clouds-pool_edge.parquet'); Pc = P[~P.theirs]
    F = pd.read_parquet('step3g/scored-fresh.parquet'); Fc = F[~F.theirs]
    Pa = pd.read_parquet('step3g/scored-pool_disk-pool_clouds-pool_edge-apart.parquet')
    Fa = pd.read_parquet('step3g/scored-fresh-apart.parquet')

    print('1. THE TEST (frozen odds; the scorer\'s verdicts in runs/sky/step3g/test-pools.txt)')
    print(f"  stars {len(P) + len(Pa)}, answers {len(P)}, set apart as DR4's own {int(Pa.dr4same.sum())}, none {int((Pa.route != 'joint').sum())}, excused {int(P.theirs.sum())}")
    for name, C in [('pooled', Pc)] + [(p, Pc[Pc.set == p]) for p in POOLS]:
        t = C[C.p_two >= .9]; g = C[C.g_mag >= 19.5]
        print(f"  {name}: answers {len(C)}; top {int(t.two.sum())} of {len(t)} found {t.two.mean():.4f} said {t.p_two.mean():.4f}; exactly {t.right.mean():.4f} said {t.p_right.mean():.4f};"
              f" G 19.5+ {int(g.two.sum())} of {len(g)} found {g.two.mean():.4f} said {g.p_two.mean():.4f}")

    print('\n2. THE FRESH TEST (the shape refit\'s odds; frozen odds beside)')
    print(f"  stars {len(F) + len(Fa)}, answers {len(F)}, set apart as DR4's own {int(Fa.dr4same.sum())}, none {int((Fa.route != 'joint').sum())}, excused {int(F.theirs.sum())}")
    j = Fa[Fa.dr4same]   # p_gaia_period_right, shown at the test and never judged (the page's "What not to lean on")
    print("  set apart as DR4's own, P(DR4's period right up to two) said/found: " + '; '.join(f"{s} {v.p_dr4_right.mean():.3f}/{v.agreeing.mean():.3f} ({len(v)})" for s, v in [(s, j[j.set == s]) for s in SKIES] + [('all three', j)]))
    def ll(p, y):
        p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6); y = np.asarray(y, float); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
    for name, C in [(s, Fc[Fc.set == s]) for s in SKIES] + [('all three', Fc)]:
        t = C[C.p_two >= .9]; k, n = int(t.two.sum()), len(t); kr = int(t.right.sum())
        d = ll(C.p_two_frozen, C.two) - ll(C.p_two, C.two)
        print(f"  {name}: answers {len(C)}; top {k} of {n} ({k / n:.4f}) said {t.p_two.mean():.4f}, at least {lower(k, n):.3f}; exactly {kr} ({kr / n:.4f}) said {t.p_right.mean():.4f},"
              f" at least {lower(kr, n):.3f}; log-loss frozen less shape {d.mean():+.4f} +- {d.std(ddof=1) / np.sqrt(len(d)):.4f}")
        at = Q.at_ratio(t); lg = t.period > 8; fa = C.g_mag >= 19.5
        print(f"     top at the ratio {int(t[at].two.sum())} of {int(at.sum())}; off it {int(t[~at].two.sum())} of {int((~at).sum())}; over 8 d {int(t[lg].two.sum())} of {int(lg.sum())}"
              f" (off the ratio {int(t[lg & ~at].two.sum())} of {int((lg & ~at).sum())}); G 19.5+ top {int(t[t.g_mag >= 19.5].two.sum())} of {int((t.g_mag >= 19.5).sum())};"
              f" all G 19.5+ answers {int(C[fa].two.sum())} of {int(fa.sum())} found {C[fa].two.mean():.3f} said {C[fa].p_two.mean():.3f}")
        w = C[~C.agreeing]
        print(f"     DR4 wrong: {len(w)} answers, right up to two {w.two.mean():.3f}; DR4 right: {int(C.agreeing.sum())} answers (the odds expected {float((1 - C.q).sum()):.0f})")
    t = Pc[Pc.p_two >= .9]; lg = t.period > 8
    print(f"  the pools' top over 8 d (frozen odds, as scored): {int(t[lg].two.sum())} of {int(lg.sum())}")
    O = Q.load('step3g/odds-shape.json'); tp, _, _, _ = S.odds(Pc, O); t = Pc.assign(p_two=tp); t = t[t.p_two >= .9]
    lg = t.period > 8; at = Q.at_ratio(t)
    print(f"  the pools' top under the table's odds (in sample): {int(t.two.sum())} of {len(t)}; over 8 d {int(t[lg].two.sum())} of {int(lg.sum())}"
          f" (off the ratio {int(t[lg & ~at].two.sum())} of {int((lg & ~at).sum())}, at it {int(t[lg & at].two.sum())} of {int((lg & at).sum())})")

    print('\n3. THE MIDDLE (shape refit), found against said in fixed bands: n said/found')
    for s in SKIES:
        band_table(Fc[Fc.set == s], s)
    band_table(Fc, 'all three')
    m = Fc[(Fc.p_two >= .15) & (Fc.p_two < .5)]
    print(f"  said 0.15-0.5: all {len(m)} said {m.p_two.mean():.3f} found {m.two.mean():.3f}; " + "; ".join(
        f"{s} {len(v)} said {v.p_two.mean():.3f} found {v.two.mean():.3f} +- {np.sqrt(v.two.mean() * (1 - v.two.mean()) / len(v)):.3f}" for s, v in m.groupby('set')))

    print('\n4. THE SEARCH\'S SUPPORT AT HALF AND DOUBLE (half + double over 1e-3; not in the odds): found by said band, no support | support')
    O = Q.load('step3g/odds-shape.json')
    tp, _, _, _ = S.odds(Pc, O); Ps = Pc.assign(p_two=tp)
    for label, C in (('fresh, all three', Fc), ('pools, in sample', Ps)):
        sp = support(C); print(f"  {label}: support on {sp.mean():.3f} of {len(C)} answers")
        for lo, hi in zip(BANDS[:-1], BANDS[1:]):
            b = C[(C.p_two >= lo) & (C.p_two < hi)]; y, n_ = b[support(b)], b[~support(b)]
            print(f"    {lo:.2f}-{min(hi, 1):.2f}: no support {len(n_):4d} found {n_.two.mean() if len(n_) else np.nan:.3f} (said {n_.p_two.mean() if len(n_) else np.nan:.3f})"
                  f" | support {len(y):4d} found {y.two.mean() if len(y) else np.nan:.3f} (said {y.p_two.mean() if len(y) else np.nan:.3f})")

    print('\n5. The shape terms on development alone (design-step3g.md, "The table\'s odds after the failure"; step3g-after/shape_dev.txt):'
          ' log sigma1 0.058, off-centre 0.028, impossible 0.011, together 0.090 +- 0.007 in ten-fold log-loss')

    cols = ['source_id', 'set', 'ogle_id', 'g_mag', 'ng', 'dr4', 'p_other', 'route', 'dr4same', 'answer', 'period', 'known', 'two', 'right', 'theirs',
            'p_two', 'p_right', 'p_two_frozen', 'p_right_frozen', 'q', 'half', 'double', 'sigma1', 'gap', 'depth1', 'depth2', 'agreeing', 'lead', 'own_n',
            'p_gaia_period_right']
    fresh = pd.concat([F, Fa], ignore_index=True).assign(test='fresh')
    fresh['p_gaia_period_right'] = np.where(fresh.dr4same, fresh.p_dr4_right, np.nan)   # the fresh test's (refitted odds); shown, never judged
    pools = pd.concat([P, Pa], ignore_index=True).assign(test='the test')
    pools['p_gaia_period_right'] = np.nan
    tp, tr, _, tq = S.odds(pools[pools.answer], O)
    pools['p_two_shape'] = np.nan; pools['p_right_shape'] = np.nan; pools['q_shape'] = np.nan
    pools.loc[pools.answer, 'p_two_shape'] = tp; pools.loc[pools.answer, 'p_right_shape'] = tr; pools.loc[pools.answer, 'q_shape'] = tq
    # in THE TEST's rows p_two is the frozen odds' (as scored); p_two_shape the table's odds in sample
    pools['p_two_frozen'] = pools.p_two; pools['p_right_frozen'] = pools.p_right
    pools['p_two'] = pools.p_two_shape; pools['p_right'] = pools.p_right_shape; pools['q'] = pools.q_shape
    X = pd.concat([pools[['test'] + cols], fresh[['test'] + cols]], ignore_index=True)
    X.to_csv('step3g/tests3g.csv', index=False, float_format='%.6g')
    print(f"\nwrote step3g/tests3g.csv: {len(X)} rows ({X.test.value_counts().to_dict()})")


if __name__ == '__main__':
    main()
