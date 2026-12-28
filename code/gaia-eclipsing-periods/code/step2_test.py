"""Step 2's test (design-step2.md, "The test"): the stated odds against known periods, once, for stars nobody searched while the method was made.
  python step2_test.py test       1,500 stars OGLE has a period for and Gaia has wrong (step2/run-test.parquet)
  python step2_test.py outside tess css    stars outside OGLE's fields that ASAS-SN, TESS or Catalina has a period for and Gaia has wrong (step2_draw.py, step2_tess.py, step2_draw2.py), as one test
  python step2_test.py agree      stars like the ones to solve whose Gaia period was right after all, up to two, by OGLE
  python step2_test.py known      the development stars, to see that this script runs (no verdict counts)
A star's answer is wrong if it isn't the known period, its half or its double to a quarter of a cycle over 1,900 days (and the rounding of the known period; TESS's are good to 0.5% only, so there it's 0.5%). It leaves the count as the other
survey's mistake only by a rule fixed before any test star was searched (changed 12-21 10:43 on the development stars, before the freeze: OGLE's own readings now have the first word):
  for OGLE's stars, OGLE's own I-band readings, which chose OGLE's period and had no part in the found one, are fitted at the found orbit and at the listed period, its half and its double, each refitted;
    (i) they fit the found one better than the best of the three by more than 50 on the scale where the best fit is one a reading; or
    (ii) they prefer none of the three by more than 10, and (a) ZTF alone prefers the found one to the three by more than 50 and (b) Gaia bears out the found orbit and none of the three.
  a star with fewer than 40 of OGLE's readings can't be excused; for the stars outside, whose surveys' readings aren't at hand: (a) and (b). TESS's periods are refitted within 0.5%.
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21, written before any test star was searched."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
import newp as N
from ogle_fold import curve
from step2_run import BAR, BRIGHT, odds
from step2_tess import relation

def word(period, known, step): f, f0 = 1 / period, 1 / known; ok = lambda k: abs(f - f0 * k) < .25 / 1900 + f0 ** 2 * step / 2 * k; return 'right' if ok(1) else 'half' if ok(2) else 'double' if ok(.5) else 'other'

def windowed(a, period, loose=0.):
    """The best two-dip fit within a quarter of a cycle over 1,900 days of a period (or a share `loose` of it, if that's wider): started at the period itself and at the best single dip of a fine scan of that window."""
    F = 1 / period; step = .3 * .004 / a['span']; h = max(.25 / 1900, loose * F); f = np.arange(-h, h + step, step) + F; w = a['w']; v = N.scan(a['t'], w * a['yc'], w, f, N.QS, N.NB, 3 * np.median(w)); return min((N.refine(a, x) for x in (F, f[np.argmax(v)])), key=lambda r: r[0])

def flattened(z, period):
    """One telescope's readings, packed, each colour's depth evened out by the curve at this period."""
    a = N.pack(N.join(None, z)); k = N.colours(a, N.refine(a, 1 / period)[1]); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; w = a['w']; a['yc'] = a['y'] - (np.bincount(a['g'], w * a['y']) / np.bincount(a['g'], w))[a['g']]; return a

def lead(a, found, known, loose=0.):
    """By how much one telescope's readings prefer the found period to the best of the known one, its half and its double; and the four fits."""
    fit = [windowed(a, found)] + [windowed(a, p, loose) for p in (known, known / 2, known * 2)]; scale = max(min(r[0] for r in fit) / max(len(a['w']) - 10, 10), 1.); return (min(r[0] for r in fit[1:]) - fit[0][0]) / scale, fit

def mistake(j):
    i, found, known, z, g, own, loose = j; o = dict(source_id=i, theirs=False, why='', own=np.nan, own_n=0 if own is None else len(own), ztf=np.nan, said='')
    if own is not None and len(own) >= 40:
        o['own'] = lead(N.pack(N.join(None, own)), found, known)[0]
        if o['own'] > 50: o.update(theirs=True, why='own readings')
    if len(N.join(None, z)) >= 40:
        a = flattened(z, found); o['ztf'], fit = lead(a, found, known, loose); orbit = lambda r: dict(freq=r[1][0], c1=r[1][1], s1=r[1][2], c2=r[1][3], s2=r[1][4], d1=r[2][0], d2=r[2][1], w1=r[2][2], w2=r[2][3], start=a['start'])
        yes = [N.witness(orbit(r), g, bar=BAR)['word'] == 'yes' for r in fit]; o['said'] = ''.join('y' if x else 'n' for x in yes)
        if not o['theirs'] and o['ztf'] > 50 and yes[0] and not any(yes[1:]) and not o['own'] < -10 and (own is None or np.isfinite(o['own'])): o.update(theirs=True, why='both telescopes')
    return o

def scored(name):
    """A set's answers beside the known periods. Every star must have been through step2_run.py: a test isn't scored on part of a set."""
    D = pd.read_parquet(f'step2/run-{name}.parquet'); K = pd.read_parquet(f'step2/{name}.parquet'); K = K[K.g_mag >= BRIGHT].copy(); K['known'] = K[dict(outside='asassn_period', tess='tess_period', css='css_period').get(name, 'ogle_period')]
    K['step'] = 10. ** (np.floor(np.log10(K.known)) - 4) if name == 'outside' else 1e-6 if name == 'css' else 1e-7; gone = ~K.source_id.isin(D.source_id)
    if gone.any(): sys.exit(f'{gone.sum()} of the {len(K)} stars of {name} have no row in run-{name}.parquet: fetch and run them first')
    D = D[D.source_id.isin(K.source_id)].merge(K[['source_id', 'known', 'step', 'ogle_id', 'g_mag']], on='source_id'); D['set'] = name; out = D[~D.route.isin(['witness', 'joint'])]
    print(f'{name}: {len(D)} stars, {D.route.value_counts().to_dict()}' + (f"; without an answer: {int((out.ng.fillna(0) == 0).sum())} the archive gave no readings of, {int((out.route == 'error').sum())} errors {out.error.dropna().unique().tolist() if 'error' in out else ''}, the rest too few readings" if len(out) else ''))
    D = D[D.route.isin(['witness', 'joint'])].reset_index(drop=True); D['p_two'], D['p_right'] = odds(D); D['word_'] = relation(D.period, D.known) if name == 'tess' else [word(*x) for x in zip(D.period, D.known, D.step)]; D['two'] = D.word_ != 'other'; D['right'] = D.word_ == 'right'; return D

def verdict(C, D, pool, both_ways, exact):
    """The two rules, on the stars that stay in the count (C); D has all of them."""
    w, raw = C[C.route == 'witness'], D[D.route == 'witness']; print(f"\n1. Gaia's yes: {len(w)} stars, right up to two {w.two.mean():.4f} (raw {raw.two.mean():.4f} of {len(raw)}); the mark is 0.97:", 'HOLDS' if w.two.mean() >= .97 else 'FAILS', '(shown, not judged)' if pool == 'agree' else '')
    j = C[C.route == 'joint']; b = pd.Series('witness', C.index); b[j.index] = 'joint, third ' + (pd.qcut(j.p_two.rank(method='first'), 3, labels=False) + 1).astype(str); worst = False; print('\n2. stated and found; fails only beyond 5 points and beyond 2 standard errors' + ('' if both_ways else ' below'))
    for q, y in (('p_two', 'two'), ('p_right', 'right')):
        for k, v in [('all', C)] + list(C.groupby(b)):
            s, f = v[q].mean(), v[y].mean(); e = np.sqrt(np.sum(v[q] * (1 - v[q]))) / len(v); d = f - s if both_ways else min(f - s, 0); bad = abs(d) > .05 and abs(d) > 2 * e; judged = q == 'p_two' or exact; worst |= bad and judged; r = D.loc[D.index.isin(v.index) | D.theirs & (b.reindex(D.index).fillna(D.route).eq(k) | (k == 'all'))]
            print(f'   {q:8s} {k:15s} n {len(v):5d}  said {s:.3f}  found {f:.3f}  +/- {e:.3f}   raw {r[y].mean():.3f}', ('FAILS' if judged else 'low, not judged') if bad else '')
    print('   ->', 'FAILS' if worst else 'HOLDS', '' if exact else "(P(right) shown only: these lists have half or twice the period of one star in six to ten)")

if __name__ == '__main__':
    names = sys.argv[1:]; D = pd.concat([scored(n) for n in names], ignore_index=True); ogle = set(names) <= {'known', 'test', 'agree'}; from load import load
    G = {n: load('lc/step2' if n == 'known' else f'lc/step2-{n}') for n in names}; J = [(r.source_id, r.period, r.known, np.load(f'ztf/{r.source_id}.npz')['a'], G[r.set][r.source_id], curve(r.ogle_id) if ogle else None, .005 if r.set == 'tess' else 0.) for r in D[~D.two].itertuples()]
    with Pool(6) as p: M = pd.DataFrame(p.map(mistake, J, chunksize=2))
    D = D.merge(M, on='source_id', how='left'); D['theirs'] = D.theirs.fillna(False).astype(bool); D.to_parquet(f"step2/scored-{'-'.join(names)}.parquet", index=False); print("differ from the known period by more than a factor of two:", int((~D.two).sum()), '; the other survey\'s mistakes by the rule:', D[D.theirs].groupby(['route', 'why']).size().to_dict())
    L = D[~D.two & (D.theirs | (D.p_two > .8))].sort_values(['theirs', 'p_two'], ascending=False); print(L[['source_id', 'set', 'ogle_id', 'g_mag', 'route', 'period', 'known', 'p_two', 'own', 'own_n', 'ztf', 'said', 'theirs', 'why']].round(3).to_string(index=False))
    C = D[~D.theirs]; verdict(C, D, names[0], names[0] in ('known', 'test'), ogle); f = dict(n=('two', 'size'), said=('p_two', 'mean'), two=('two', 'mean'), said_right=('p_right', 'mean'), right=('right', 'mean'))
    for t, k in (('period found', [pd.cut(C.period, [0, .5, 1, 2, 5, 10, 20, 60, 100]), 'route']), ('G', pd.cut(C.g_mag, [12.5, 14, 15, 16, 17, 18, 19, 19.6], right=False)), ('set', ['set', 'route'])): print(f'\nshown: by {t}\n' + C.groupby(k, observed=True).agg(**f).round(3).to_string())
