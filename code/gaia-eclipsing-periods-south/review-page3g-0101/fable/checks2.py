"""Fable, second pass: the 714 set apart before (their earlier rows against part 5's answer), the readings rule, bright answers, development's sky.
  runs/venv-sky/Scripts/python.exe -I sky/review-page3g-0101/fable/checks2.py > sky/review-page3g-0101/fable/checks2.txt"""
import os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = os.path.join(ROOT, 'runs', 'sky')
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
T = pd.read_parquet(os.path.join(R, 'step3', 'public-v3.parquet')); V2 = pd.read_parquet(os.path.join(R, 'step3', 'public-v2.parquet'))
print('v2 rows', len(V2), V2.part.value_counts().to_dict(), V2.answer.value_counts().to_dict())
a2 = V2[V2.answer != 'set apart']; a3 = T[T.part != 'gaia alone']
m = a2.merge(a3, on='source_id', suffixes=('_2', '_3'))
print('answered rows of v2 in v3:', len(m), 'of', len(a2), '; period equal', np.allclose(m.period_2, m.period_3), '; p_two equal', np.allclose(m.p_two_2, m.p_two_3), '; p_right equal', np.allclose(m.p_right_2, m.p_right_3))

def two(p, q, tol=.25, span=1900.):
    p = np.asarray(p, float); q = np.asarray(q, float)
    return np.any([np.abs(1 / p - k / q) * span < tol for k in (1., 2., .5)], axis=0)

G = T[(T.part == 'gaia alone') & T.set_apart_before.notna()]
s = G.merge(V2[['source_id', 'apart', 'asassn_period', 'n_asassn', 'gaia_says', 'crowding', 'blend_excess', 'period']].rename(columns={'period': 'period_v2', 'apart': 'apart_v2'}), on='source_id', suffixes=('', '_v2'))
print('\nthe 714 in v2: columns filled', s[['asassn_period', 'period_v2', 'n_asassn_v2', 'gaia_says']].notna().sum().to_dict())
s['ans'] = s.answer == 'gaia alone'; s['top'] = s.p_two >= .9
print(s.groupby('set_apart_before').agg(n=('ans', 'size'), answered=('ans', 'sum'), top=('top', 'sum'), mean_p_two=('p_two', 'mean'), n_asassn=('n_asassn_v2', 'median'), g=('g_mag', 'median')).round(3).to_string())
print('\ntop answers among the 714:')
print(s[s.top][['source_id', 'set_apart_before', 'g_mag', 'period', 'gaia_period', 'p_two', 'at_ratio', 'n_gaia', 'n_asassn_v2', 'crowding', 'blend_excess', 'share_half', 'share_double']].sort_values('set_apart_before').round(4).to_string())

# the internal tables keep what ASAS-SN's own search chose for the set-apart rows, if anywhere
for f in ('step3/table.parquet', 'step3f/table.parquet'):
    p = os.path.join(R, f)
    if os.path.exists(p):
        t = pd.read_parquet(p); print('\n', f, len(t), [c for c in t.columns if 'period' in c or c in ('route', 'answer', 'apart', 'joint_period', 'own', 'p_asassn')][:20])
        k = [c for c in ('asassn_period', 'period') if c in t.columns]
        x = G.merge(t[['source_id'] + k].rename(columns={c: c + '_old' for c in k}), on='source_id')
        x = x[x.answer == 'gaia alone']
        for c in k:
            ok = x[c + '_old'].notna()
            y = x[ok]; ag = two(y.period, y[c + '_old'])
            print(f"   part 5's answer against the earlier {c}: {ok.sum()} with one; agree up to two {ag.sum()} ({ag.mean():.3f}); among top: {ag[(y.p_two >= .9).to_numpy()].sum()} of {(y.p_two >= .9).sum()};"
                  f" by band of p_two:", pd.Series(ag, index=y.index).groupby(pd.cut(y.p_two, [0, .15, .5, .9, 1.01], right=False), observed=True).agg(['size', 'mean']).round(3).to_dict('index'))
            for r, yy in y.groupby('set_apart_before'):
                a = two(yy.period, yy[c + '_old']); tp = (yy.p_two >= .9).to_numpy()
                print(f"      {r}: {len(yy)} with one, agree {a.sum()}; top {tp.sum()}, agree {a[tp].sum()}; expected right by the odds (sum p_two) {yy.p_two.sum():.1f}")

print('\n-- the readings rule')
t = pd.read_parquet(os.path.join(R, 'step3g', 'table.parquet'))
print(t.route.value_counts().to_dict(), '| columns', [c for c in t.columns if c.startswith('n')])
none = t[t.route != 'joint']; ans = t[t.route == 'joint']
print('no period: ng', none.ng.min(), none.ng.max(), ' nz', none.nz.min(), none.nz.max(), ' n', none.n.min() if 'n' in none else None, none.n.max())
print('searched: ng min', ans.ng.min(), ' n min', ans.n.min(), '; searched with ng under 40:', (ans.ng < 40).sum(), '; none with ng 40+:', (none.ng >= 40).sum())
print(none[['ng', 'nz', 'n']].describe().loc[['min', '50%', 'max']].to_string())
pub = T[T.part == 'gaia alone'].merge(t[['source_id', 'ng', 'n']], on='source_id')
print('public n_gaia equals ng:', (pub.n_gaia == pub.ng).mean().round(4), '; equals n:', (pub.n_gaia == pub.n).mean().round(4))

print('\n-- bright answers: the table under G 17 against the tests')
A = T[(T.part == 'gaia alone') & (T.answer == 'gaia alone')]
print('table answers under G 17:', (A.g_mag < 17).sum(), 'top', ((A.g_mag < 17) & (A.p_two >= .9)).sum(), '; of them set apart before:', A[(A.g_mag < 17)].set_apart_before.notna().sum(),
      '; under G 12.5:', (A.g_mag < 12.5).sum(), 'top', ((A.g_mag < 12.5) & (A.p_two >= .9)).sum())
C = pd.read_csv(os.path.join(R, 'step3g', 'tests3g.csv'))
for c in ('two', 'theirs', 'answer'): C[c] = C[c].astype(str).str.lower().isin(['true', '1', '1.0'])
C = C[C.answer & ~C.theirs]
for tname, D in C.groupby('test'):
    b = D[D.g_mag < 17]; tt = b[b.p_two >= .9]
    print(f"  {tname}: answers under G 17: {len(b)} ({b.set.value_counts().to_dict()}), said {b.p_two.mean():.3f} found {b.two.mean():.3f}; top {int(tt.two.sum())} of {len(tt)}; brightest G {D.g_mag.min():.2f}; under 16: {(D.g_mag < 16).sum()}")

print('\n-- development rows')
D = pd.read_parquet(os.path.join(R, 'step3g', 'dev-rows-shape.parquet'))
print(list(D.columns)[:60])
print('south of -28:', D[D.dec < -28][['dec', 'ra', 'sky', 'g_mag']].round(2).to_dict('records'))
ra, dec = np.radians(D.ra), np.radians(D.dec); a0, d0 = np.radians(192.85948), np.radians(27.12825)
b = np.degrees(np.arcsin(np.sin(dec) * np.sin(d0) + np.cos(dec) * np.cos(d0) * np.cos(ra - a0)))
l = (np.degrees(np.arctan2(np.cos(dec) * np.sin(ra - a0), np.sin(dec) * np.cos(d0) - np.cos(dec) * np.sin(d0) * np.cos(ra - a0))))
l = (122.93192 - l) % 360; l = np.where(l > 180, l - 360, l)
bul = (np.abs(l) < 12) & (np.abs(b) < 10)
print('development fitting rows within |l|<12, |b|<10 (the bulge):', bul.sum(), 'of', len(D), '; dec range of those', D.dec[bul].min().round(1), D.dec[bul].max().round(1))
