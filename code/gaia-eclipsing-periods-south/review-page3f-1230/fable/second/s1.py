"""Second look: the floor recipe on the 528, from Rowen's times-look.parquet (rows) -- coverage in the reader's units,
by period, by crowding, by set, by carry; and the table's periods against the 528's."""
import numpy as np, pandas as pd
A = pd.read_parquet('runs/sky/step3f/times-look.parquet')
print(len(A), A.columns.tolist())
dt = A.dt_min.abs().to_numpy(); te, tc, to, P = (A[c].to_numpy() for c in ('epoch_error_min', 'carried_min', 'ogle_min', 'P'))
def say(lab, z):
    if len(z) == 0: return
    print(f'  {lab:34s} n {len(z):3d} med {np.median(z):.2f} >3 {np.mean(z>3):5.1%} <2 {np.mean(z<2):.0%} <3 {np.mean(z<3):.0%} q90 {np.quantile(z,.9):.1f}')
def block(title, zf):
    print(title)
    for f in (0.0011,):
        fl = f * P * 1440
        z = zf(fl); say('all', z)
        c = A.crowding.to_numpy()
        for lab, m in (('crowd<=20', c <= 20), ('crowd<=23', c <= 23), ('crowd<=50', c <= 50), ('crowd>50', c > 50), ('crowd>80', c > 80)): say(lab, z[m])
        for lab, m in (('P<1', P < 1), ('1-2', (P >= 1) & (P < 2)), ('2-4', (P >= 2) & (P < 4)), ('4-8', (P >= 4) & (P < 8)), ('8-20', (P >= 8) & (P < 20)), ('P>=20', P >= 20)): say(lab, z[m])
        for s in A.set.unique(): say(s, z[(A.set == s).to_numpy()])
        yrs = np.abs(A.cycles.to_numpy() * P) / 365.25
        for lab, m in (('carry<1y', yrs < 1), ('1-3y', (yrs >= 1) & (yrs < 3)), ('3-5y', (yrs >= 3) & (yrs < 5)), ('>5y', yrs >= 5)): say(lab, z[m])
        sh = tc**2 / (te**2 + fl**2 + tc**2)
        for lab, m in (('carried share<0.3', sh < .3), ('0.3-0.7', (sh >= .3) & (sh < .7)), ('>0.7', sh >= .7)): say(lab, z[m])
block('floor, all three errors (as the page quotes)', lambda fl: dt / np.sqrt(te**2 + fl**2 + tc**2 + to**2))
block('floor, mine alone (what a reader has)', lambda fl: dt / np.sqrt(te**2 + fl**2 + tc**2))
print('no floor, by period, all three'); z = dt / np.sqrt(te**2 + tc**2 + to**2)
for lab, m in (('P<1', P < 1), ('1-2', (P >= 1) & (P < 2)), ('2-4', (P >= 2) & (P < 4)), ('4-8', (P >= 4) & (P < 8)), ('8-20', (P >= 8) & (P < 20)), ('P>=20', P >= 20)): say(lab, z[m])
print('528 P quantiles', np.quantile(P, [.1, .25, .5, .75, .9]).round(2), 'ogle share of var with floor, median', np.median(to**2 / (te**2 + (0.0011*P*1440)**2 + tc**2 + to**2)).round(2))
# floor as minutes vs fraction: best single-parameter each by median->0.674 and loglik (student t3)
from math import lgamma
def ll(s):
    z = dt / s; nu = 3
    return np.sum(-np.log(s) - (nu + 1) / 2 * np.log1p(z**2 / nu))
for f in (0.0005, 0.0008, 0.0011, 0.0015, 0.002):
    s = np.sqrt(te**2 + (f*P*1440)**2 + tc**2 + to**2); print(f' frac {f}: med {np.median(dt/s):.2f} ll {ll(s):.1f}')
for m_ in (3, 5, 7, 10, 15):
    s = np.sqrt(te**2 + m_**2 + tc**2 + to**2); print(f' mins {m_}: med {np.median(dt/s):.2f} ll {ll(s):.1f}')
s = np.sqrt(te**2 + tc**2 + to**2); print(' none ll', round(ll(s), 1))
T = pd.read_parquet('runs/sky/step3/public-v2.parquet'); F = T[(T.part == '3a-flux') & T.answer.isin(['witness', 'joint'])]
print('table fainter answers P quantiles', np.quantile(F.period, [.1, .25, .5, .75, .9]).round(2), 'P>=8:', (F.period >= 8).sum(), 'P>=20:', (F.period >= 20).sum(), 'of', len(F))
print('528: P>=8', (P >= 8).sum(), 'P>=20', (P >= 20).sum())
print('sum(1-p_binary) fainter answers', (1 - F.p_binary).sum().round(1), 'first', (1 - T[(T.part == '3a') & T.answer.isin(['witness', 'joint'])].p_binary).sum().round(1))
fl = 0.0011 * F.period * 1440; print('floor > 30 min for', (fl > 30).sum(), '; > 60 for', (fl > 60).sum(), 'max', fl.max().round(0))
