"""Fable 5.2's recomputation of the page's numbers (review of gaia-eclipsing-periods, 2026-12-27). Run from runs/sky.
Own code throughout except: step2_run.odds (to put the table's odds on test-1 and agree stars) and ztf_test.latitude is NOT used (own galactic latitude)."""
import json, sys, os, glob
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 50)
T = pd.read_parquet('step2/table.parquet')
A = T[T.answer.isin(['witness', 'joint'])].copy()
print('== counts'); print(len(T), T.answer.value_counts().to_dict())
print("can't say:", T[~T.answer.isin(['witness','joint'])][['g_mag','n_ztf','n_gaia']].to_dict('records'))
hi = A.p_two > .9
print('p_two>0.9:', hi.sum(), round(hi.mean(), 4), A[hi].answer.value_counts().to_dict(), '| >=0.9:', (A.p_two >= .9).sum())
print('sum p_binary*p_two', (A.p_binary * A.p_two).sum(), 'sum p_two', A.p_two.sum(), '| witness p_two unique', A[A.answer == 'witness'].p_two.unique())
print('ranges: dec min', T.dec.min(), 'G', T.g_mag.min(), T.g_mag.max(), 'p_binary min', T.p_binary.min(), 'p_other min', T.p_other.min())
# own galactic latitude
ra, dec = np.radians(T.ra), np.radians(T.dec); ag, dg = np.radians(192.85948), np.radians(27.12825)
T['b'] = np.degrees(np.arcsin(np.sin(dec) * np.sin(dg) + np.cos(dec) * np.cos(dg) * np.cos(ra - ag))); A['b'] = T.b[A.index]
A['Gb'] = pd.cut(A.g_mag, [0, 16, 17.5, 18.5, 19.6], right=False); A['Lb'] = pd.cut(A.b.abs(), [0, 10, 30, 91], right=False)
print(A.groupby(['Gb', 'Lb'], observed=False).p_two.agg(['size', 'mean']).round(3).T.to_string())
print('fainter than G16:', (A.g_mag >= 16).mean(), '(> 16:', (A.g_mag > 16).mean(), ') faint & |b|>=10:', ((A.g_mag >= 16) & (A.b.abs() >= 10)).mean(), ((A.g_mag >= 16) & (A.b.abs() >= 10)).sum())
print('of all 27906: faint', (T.g_mag >= 16).mean(), 'faint&off', ((T.g_mag >= 16) & (T.b.abs() >= 10)).mean())
print('listed period < 0.5 d:', (T.gaia_period < .5).mean(), '| found period < 0.5:', (A.period < .5).mean(), '| joint with found<0.5:', ((A.answer == 'joint') & (A.period < .5)).sum(), 'joint listed<0.5', ((A.answer == 'joint') & (A.gaia_period < .5)).sum(), 'of joint', (A.answer=='joint').sum())
print('not binaries: sum(1-p_binary)', (1 - T.p_binary).sum(), 'mean', (1 - T.p_binary).mean())
S0 = pd.read_parquet('step2/solve.parquet'); print('solve.parquet', len(S0), 'brighter than 12.5:', (S0.g_mag < 12.5).sum())
print('n_ztf>=60 share of the 27906:', (T.n_ztf >= 60).mean(), 'of answers', (A.n_ztf >= 60).mean(), '| ztf_period empty among answers:', A.ztf_period.isna().sum(), '| n_ztf<60 answers', (A.n_ztf < 60).sum())
print('found_in', A.found_in.value_counts().to_dict(), '| second-test stars over .9:', (hi & (A.found_in != 'solve')).sum(), 'solve over .9', (hi & (A.found_in == 'solve')).sum())
print('ephemeris', A.ephemeris.value_counts(dropna=False).to_dict(), 'with period_error', A.period_error.notna().sum(), 'epoch corr median |r|', A.epoch_period_corr.abs().median())
print('gaia_says x answer'); print(pd.crosstab(A.gaia_says.fillna('empty'), A.answer).to_string())
yj = A[(A.gaia_says == 'yes') & (A.answer == 'joint')]; print('yes-but-joint: found period<=20:', (yj.period <= 20).sum(), 'ztf_period<=20:', (yj.ztf_period <= 20).sum(), '| witness period>20:', ((A.answer == 'witness') & (A.period > 20)).sum(), 'witness ztf_period>20', ((A.answer == 'witness') & (A.ztf_period > 20)).sum())
print('yes but joint: period>20?', A[(A.gaia_says == 'yes') & (A.answer == 'joint')].period.describe()[['count', 'min']].to_dict(), '| witness max period', A[A.answer == 'witness'].period.max())
print('joint at cap .97:', ((A.answer == 'joint') & (A.p_two >= .97 - 1e-9)).sum(), '| joint p_two quantiles', A[A.answer == 'joint'].p_two.quantile([.1, .25, .5, .75]).round(3).to_dict())
print('p_right>0.9:', (A.p_right > .9).sum(), 'mean p_right', A.p_right.mean(), '| period range', A.period.min(), A.period.max())

print('\n== relation to Gaia listed period (own code)')
r = (A.period / A.gaia_period).to_numpy(); tol = .002
def near(v): return np.abs(r / v - 1) < tol
own, twice, half, t23, t32 = near(1), near(2), near(.5), near(2 / 3), near(1.5)
simple = np.zeros(len(r), bool)
for n in range(1, 7):
    for m in range(1, 7): simple |= near(n / m)
df = np.abs(1 / A.period - 1 / A.gaia_period).to_numpy(); SID = 1.0027379
def dayhit(off):
    h = np.zeros(len(r), bool)
    for k in (1, 2, 3, 4): h |= (np.abs(df - (k - off) * SID) < .1 / 365.25) | (np.abs(2 * df - (k - off) * SID) < .1 / 365.25)
    return h
d0, dh = dayhit(0), dayhit(.5)
other = simple & ~(own | twice | half | t23 | t32)
print('own', own.sum(), (own & hi).sum(), '| twice', twice.sum(), (twice & hi).sum(), '| half', half.sum(), (half & hi).sum(), '| 2/3', t23.sum(), (t23 & hi).sum(), '| 3/2', t32.sum(), (t32 & hi).sum(), '| other n/m', other.sum(), (other & hi).sum())
print('day off: all hits', d0.sum(), 'not simple', (d0 & ~simple).sum(), (d0 & ~simple & hi).sum(), '| half-day control: all', dh.sum(), 'not simple', (dh & ~simple).sum())
for off in (.25, .75, .3, .7): print('   control offset', off, dayhit(off).sum(), (dayhit(off) & ~simple).sum())
none = ~(simple | d0); print('none', none.sum(), (none & hi).sum())
up2 = own | twice | half; print('up to two', up2.mean(), up2[hi].mean(), '| mean 1-p_other', (1 - A.p_other).mean(), (1 - A.p_other[hi]).mean(), '| with p_binary weighting n/a')
print('by route: up2 witness', up2[A.answer == 'witness'].mean(), 'joint', up2[A.answer == 'joint'].mean(), '| joint under cap', up2[(A.answer == 'joint') & ~hi].mean())
# 1:1 integer ratios e.g. 3,4,5; the biggest named others
for v, nm in ((3, '3'), (1/3, '1/3'), (4, '4'), (.25, '1/4'), (4/3, '4/3'), (.75, '3/4')): print('  ', nm, near(v).sum(), end=';')
print()

print('\n== tests with the table odds')
from step2_run import odds
OT = json.load(open('step2/odds-test.json'))
def load(name):
    S = pd.read_parquet(f'step2/scored-{name}.parquet'); S['d_two'], S['d_right'] = S.p_two, S.p_right; S['p_two'], S['p_right'] = odds(S, OT); return S
t1, t2, t3 = load('test'), load('outside-tess-css'), load('agree')
# check table odds for t2 against the table itself
m = t2.merge(T[['source_id', 'p_two', 'p_right', 'found_in']], on='source_id', suffixes=('', '_tab')); print('t2 odds vs table: max diff', (m.p_two - m.p_two_tab).abs().max(), (m.p_right - m.p_right_tab).abs().max(), 'n', len(m), 'in table', m.p_two_tab.notna().sum())
def se(p, n): return np.sqrt(p * (1 - p) / n)
for nm, S in (('t1', t1), ('t2', t2), ('t3', t3)):
    w = S[S.route == 'witness']; j = S[S.route == 'joint']
    print(nm, 'n', len(S), 'routes', S.route.value_counts().to_dict(), '| witness raw', w.two.mean(), len(w), 'excused', w[~w.theirs].two.mean(), (~w.theirs).sum(), '| theirs', S.theirs.sum(), S[S.theirs].route.value_counts().to_dict())
    c = S[~S.theirs]; print('   overall design said', c.d_two.mean(), 'found', c.two.mean(), '| table said', c.p_two.mean())
    for lab, col in (('design', 'd_two'), ('table', 'p_two')):
        jj = j[~j.theirs].sort_values(col, kind='stable'); parts = [jj.iloc[i] for i in np.array_split(np.arange(len(jj)), 3)]
        print('   joint thirds', lab, [(len(p), round(p[col].mean(), 3), round(p.two.mean(), 3)) for p in parts])
j2 = t2[t2.route == 'joint']; cap = j2.p_two >= .97 - 1e-9
print('t2 joint', len(j2), 'at cap', cap.sum(), 'right', j2[cap].two.sum(), 'excused among cap', j2[cap].theirs.sum(), '| not excused at cap', (cap & ~j2.theirs).sum(), 'right', j2[cap & ~j2.theirs].two.sum())
b = j2[~cap]; print('   below cap', len(b), 'said', b.p_two.mean(), 'found', b.two.mean(), 'right', b.two.sum(), 'se', se(b.p_two.mean(), len(b)), '| sum-of-Bernoulli se', np.sqrt((b.p_two * (1 - b.p_two)).sum()) / len(b), '| theirs', b.theirs.sum())
print('   below cap: said distribution', b.p_two.describe().round(3).to_dict())
for lo, hi_ in ((0, .3), (.3, .7), (.7, .97)):
    v = b[(b.p_two >= lo) & (b.p_two < hi_)]; print(f'     said {lo}-{hi_}: n {len(v)} said {v.p_two.mean():.3f} found {v.two.mean():.3f} ({int(v.two.sum())})')
print('   below cap by nz<60:', b.groupby(b.nz < 60).agg(n=('two', 'size'), said=('p_two', 'mean'), found=('two', 'mean')).round(3).to_dict('index'))
print('   below cap by set:', b.groupby('set').agg(n=('two', 'size'), said=('p_two', 'mean'), found=('two', 'mean')).round(3).to_dict('index'))
print('   below cap, Wilson-ish: found', b.two.sum(), '/', len(b), ' ratio', b.two.mean() / b.p_two.mean())
# exact-ish interval for ratio via bootstrap
rng = np.random.default_rng(1); bs = []
for _ in range(4000):
    k = rng.integers(0, len(b), len(b)); bs.append(b.two.to_numpy()[k].mean() / b.p_two.to_numpy()[k].mean())
print('   bootstrap ratio found/said 2.5,50,97.5%:', np.percentile(bs, [2.5, 50, 97.5]).round(2))
z = j2[j2.nz >= 60]; print('t2 joint with a ZTF search (nz>=60):', len(z), 'said', z.p_two.mean(), 'found', z.two.mean(), 'SEs short', (z.p_two.mean() - z.two.mean()) / se(z.two.mean(), len(z)), '| with ztf_period notna', j2.ztf_period.notna().sum(), '| excluding theirs', len(z[~z.theirs]), z[~z.theirs].p_two.mean(), z[~z.theirs].two.mean())
zc = z[~z.theirs]; print('    excl. excused: SEs short', (zc.p_two.mean() - zc.two.mean()) / se(zc.two.mean(), len(zc)), '; below cap & nz>=60:', len(z[z.p_two < .97 - 1e-9]), z[z.p_two < .97 - 1e-9].p_two.mean(), z[z.p_two < .97 - 1e-9].two.mean())
for s in ('tess', 'outside', 'css'):
    v = j2[j2.set == s]; print('   ', s, 'joint n', len(v), 'said', round(v.p_two.mean(), 3), 'found', round(v.two.mean(), 3), '| excl excused', len(v[~v.theirs]), round(v[~v.theirs].two.mean(), 3))
print('t2 G: >=16', (t2.g_mag >= 16).sum(), ' max by set', t2.groupby('set').g_mag.agg(['min', 'max', 'size']).to_dict('index'))
j1 = t1[t1.route == 'joint']; f = j1.nz < 60
print('t1 joint', len(j1), 'nz<60', f.sum())
for lab, v in (('nz<60', j1[f]), ('nz>=60', j1[~f])):
    for col in ('d_two', 'p_two'):
        vv = v[~v.theirs].sort_values(col, kind='stable'); print('   ', lab, col, [(len(p), round(p[col].mean(), 3), round(p.two.mean(), 3)) for p in [vv.iloc[i] for i in np.array_split(np.arange(len(vv)), 3)]])
s5 = j1[j1.period <= .5]; print('t1 joint period<=0.5:', len(s5), 'nz<60:', (s5.nz < 60).sum(), 'right among those', s5[s5.nz < 60].two.sum(), '| with ZTF:', (s5.nz >= 60).sum(), 'right', s5[s5.nz >= 60].two.sum(), 'said (table)', s5[s5.nz >= 60].p_two.mean(), 'said (design)', s5[s5.nz >= 60].d_two.mean())
s5 = j2[j2.period <= .5]; print('t2 joint period<=0.5:', len(s5), 'said range', s5.p_two.min(), s5.p_two.max(), 'right', s5.two.sum(), '| design', s5.d_two.min(), s5.d_two.max())
w1 = t1[(t1.route == 'witness') & ~t1.theirs]; v = w1[(w1.share >= .8) & (w1.share < .999)]; print('t1 witness share .8-.999:', len(v), 'said right', v.p_right.mean(), 'found', v.right.mean(), '| design', v.d_right.mean(), '| incl. excused n', len(t1[(t1.route == 'witness') & (t1.share >= .8) & (t1.share < .999)]))
print('   table witnesses in that share range: n/a (share not in table); witness p_right in table: quantiles', A[A.answer == 'witness'].p_right.quantile([.05, .25, .5, .75]).round(3).to_dict())
print('t2 witness p_right table said', t2[(t2.route == 'witness') & ~t2.theirs].p_right.mean(), 'found', t2[(t2.route == 'witness') & ~t2.theirs].right.mean(), '| t1', w1.p_right.mean(), w1.right.mean())

print('\n== gaps')
print('gap_ztf>0.1:', (A.gap_ztf > .1).sum(), '| of them n_ztf<60:', ((A.gap_ztf > .1) & (A.n_ztf < 60)).sum(), 'answers of those', A[(A.gap_ztf > .1) & (A.n_ztf < 60)].answer.value_counts().to_dict())
well = A.n_ztf >= 60; print('n_ztf>=60:', well.sum(), 'gap>0.1:', (well & (A.gap_ztf > .1)).sum(), 'and gap_both>=0.1:', (well & (A.gap_ztf > .1) & (A.gap_both >= .1)).sum(), ' (>0.1:', (well & (A.gap_ztf > .1) & (A.gap_both > .1)).sum(), ') routes', A[well & (A.gap_ztf > .1)].answer.value_counts().to_dict())
print('n_ztf<60 answers', (~well).sum(), 'with gap<=0.1', (~well & (A.gap_ztf <= .1)).sum(), '| gap_ztf==1:', (A.gap_ztf == 1).sum(), '| gap missing', A.gap_ztf.isna().sum())
g = A[well & (A.gap_ztf > .1)]; print('  the 241: p_two>0.9', (g.p_two > .9).sum(), 'period near k/day? |frac(1/P sidereal)|<0.02:', (np.abs(((1 / g.period / SID) + .5) % 1 - .5) < .02).sum(), '| median period', g.period.median(), '| period>20', (g.period > 20).sum())
nd = np.abs(((1 / A.period / SID) + .5) % 1 - .5) < .01; print('answers with frequency within 0.01 c/d of a whole number of cycles per sidereal day:', nd.sum(), 'witness', (nd & (A.answer == 'witness')).sum(), 'p_two>.9', (nd & hi).sum(), '| their gap_ztf>0.1:', (nd & (A.gap_ztf > .1)).sum(), '| gap_ztf median', A[nd].gap_ztf.median(), 'vs all', A.gap_ztf.median())
nd2 = np.abs(((2 / A.period / SID) + .5) % 1 - .5) < .01; print('  same at 2f (half-integer f too):', nd2.sum())
print('witness answers with gap_ztf>0.1:', ((A.answer == 'witness') & (A.gap_ztf > .1)).sum(), 'gap>.05', ((A.answer == 'witness') & (A.gap_ztf > .05)).sum())
for nm, S, sets in (('t1', t1, ['test']), ('t2', t2, ['outside', 'tess', 'css']), ('t3', t3, ['agree'])):
    G = pd.concat([pd.read_parquet(f'step2/gaps-{s}.parquet') for s in sets]); M = S.merge(G, on='source_id', how='left'); j = M[M.route == 'joint']; big = j.gap_ztf > .1
    for lab, v in (('gaia fills', j[big & (j.gap_both < .1)]), ('gaia leaves', j[big & ~(j.gap_both < .1)]), ('covered', j[~big])):
        print(f'  {nm} joint {lab}: n {len(v)} right {int(v.two.sum())} {v.two.mean():.3f} said design {v.d_two.mean():.3f} table {v.p_two.mean():.3f}; nz<60 {(v.nz<60).sum()}')
    v = j[big & (j.nz >= 60)]; print(f'     gap>0.1 with nz>=60: n {len(v)} right {int(v.two.sum())}')
    w = M[(M.route == 'witness') & (M.gap_ztf > .1)]; print(f'     witness gap>0.1: n {len(w)} right {int(w.two.sum())}')

print('\n== errors test (ogle-check-test)')
O = pd.read_parquet('step2/ogle-check-test.parquet'); print(len(O), O.status.value_counts().to_dict(), 'n_ogle median', O.n_ogle.median(), 'span', O.span_ogle.median(), O.route.value_counts().to_dict())
def zs(v): v = np.abs(v[np.isfinite(v)]); return f'n {len(v)} med {np.median(v):.3f} >2 {np.mean(v > 2):.3f} >3 {np.mean(v > 3):.3f} ({int((v>3).sum())})'
print('periods', zs(O.z_P.to_numpy()), '| times', zs(O.z_T.to_numpy()))
for rt in ('witness', 'joint'): print('  ', rt, 'P', zs(O[O.route == rt].z_P.to_numpy()), 'T', zs(O[O.route == rt].z_T.to_numpy()))
zP = (O.P - O.P_ogle_data * 1) ; 
mm = O.m.to_numpy(); zmine = (O.P - O.P_ogle_data) / np.hypot(O.P_err, O.P_ogle_data_err); print('  own z_P from columns (if P_ogle_data on my scale):', zs(zmine.to_numpy()), '| corr with z_P', np.corrcoef(zmine, O.z_P)[0, 1])
zl = (O.P_listed * mm - O.P_ogle_data) / O.P_ogle_data_err; print('  listed vs OGLE-data fit, in the fit errors:', zs(zl.to_numpy()), '| rel diff median', np.median(np.abs(O.P_listed * mm / O.P_ogle_data - 1)))
zl2 = (O.P_listed - O.P_ogle_data / mm) / (O.P_ogle_data_err / mm); print('  (other m convention):', zs(zl2.to_numpy()), np.median(np.abs(O.P_listed / (O.P_ogle_data / mm) - 1)))
print('  z_listed col', zs(O.z_listed.to_numpy()), '| rounding 5e-8/P_listed median', np.median(.5e-7 / O.P_listed), ' (1e-7/P:', np.median(1e-7 / O.P_listed), ')')
print('  1 in N beyond 3: periods', 1 / np.mean(np.abs(O.z_P) > 3), 'times', 1 / np.mean(np.abs(O.z_T) > 3))

print('\n== carried forward on the stars to solve (ephem-solve + others, own formulae)')
E = pd.concat([pd.read_parquet(f'step2/ephem-{n}.parquet') for n in ('solve', 'outside', 'tess', 'css')], ignore_index=True).drop_duplicates('source_id')
E = E[E.e_flag.isin(['ok', 'one dip unseen', 'poor'])]; print('with an ephemeris', len(E), '| solve only', len(pd.read_parquet('step2/ephem-solve.parquet').query("e_flag in ['ok','one dip unseen','poor']")))
ME = json.load(open('step2/ephem-errors.json')); k, a = ME['k'], ME['a']
def carry(E, p, q_):
    F1, s1, T1, sT1, sp1 = E[p + '_F'], E[p + '_sF'], E[p + '_T'], E[p + '_sT'], E[p + '_span']; T2, sT2 = E[q_ + '_T'], E[q_ + '_sT']
    P = 1 / F1; sP = np.sqrt((k * s1) ** 2 + (a / sp1) ** 2) / F1 ** 2          # period error under the model, floor a cycles over that part's span
    n = np.round((T2 - T1) / P); miss = T2 - (T1 + n * P)
    sig = np.sqrt(np.hypot(k * sT1, 20 / 86400) ** 2 + np.hypot(k * sT2, 20 / 86400) ** 2 + (n * sP) ** 2); z = (miss / sig).to_numpy(); ok = np.isfinite(z)
    return f'n {ok.sum()} med|z| {np.nanmedian(np.abs(z)):.3f} >3 {np.mean(np.abs(z[ok]) > 3):.4f} median miss {np.nanmedian(np.abs(miss)) * 1440:.1f} min, spans on {np.nanmedian((T2 - T1) / sp1):.2f}'
for nm, EE in (('solve only', pd.read_parquet('step2/ephem-solve.parquet').query("e_flag in ['ok','one dip unseen','poor']")), ('all four sets', E)):
    print(' ', nm, 'h1->h2', carry(EE, 'h1', 'h2')); print(' ', nm, 't1->t3', carry(EE, 't1', 't3'))
EK = pd.read_parquet('step2/ephem-known.parquet'); EK = EK[EK.e_flag.isin(['ok', 'one dip unseen', 'poor'])]; print('  known h1->h2', carry(EK, 'h1', 'h2')); print('  known t1->t3', carry(EK, 't1', 't3'))
mid = A.epoch_bjd_tdb.dropna(); EA = E.merge(A[['source_id']], on='source_id'); print('span median', EA.e_span.median(), '| (2027.5 - median epoch)/span:', ((2461590 - mid.median()) / EA.e_span.median()), ' 2027.0:', ((2461407 - mid.median()) / EA.e_span.median()))
print('period error rel median', (A.period_error / A.period).median(), '| epoch_error median min', A.epoch_error.median() * 1440, '| error at 2027.5 median min', (np.hypot(A.epoch_error, (2461590 - A.epoch_bjd_tdb) / A.period * A.period_error) * 1440).median(), '90%', (np.hypot(A.epoch_error, (2461590 - A.epoch_bjd_tdb) / A.period * A.period_error) * 1440).quantile(.9))
print('depths_alike', A.depths_alike.sum(), '| other_phase out of [0,1):', ((A.other_phase < 0) | (A.other_phase >= 1)).sum(), '| epoch_other - epoch in [0,P):', (((A.epoch_other_bjd_tdb - A.epoch_bjd_tdb) >= 0) & ((A.epoch_other_bjd_tdb - A.epoch_bjd_tdb) < A.period)).sum(), 'of', A.epoch_other_bjd_tdb.notna().sum())
print('depth < depth_other (deeper not deeper):', (A.depth < A.depth_other).sum(), '| negative depths', (A.depth < 0).sum(), (A.depth_other < 0).sum(), '| depth max', A.depth.max(), '| period_error > 1% of period', (A.period_error / A.period > .01).sum())
print('nulls in table by column among answers:'); print(A.isna().sum()[A.isna().sum() > 0].to_dict())
print('dtypes', T.dtypes.astype(str).to_dict())
