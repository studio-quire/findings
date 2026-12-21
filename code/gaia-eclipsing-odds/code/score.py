"""Step 1's tests 1 to 3, scored once for a fixed model (design-step1.md): the held-out cells of the bulge and the disk, and the
Magellanic Clouds, which no model saw. Predicted against found, with intervals from resampling whole cells of the sky, beside three
baselines that know less: the class's own rate, class by period, and classification_score alone. Run from runs/sky:
  python score.py NAME dry      the same code on the calibration cells (their own maps, so it flatters): for debugging, no test outcome
  python score.py NAME test     the real thing, once
A star counts as a binary if OGLE lists it, and if OGLE leaves it out though it saw it well, by the chance measured with ZTF that such a
star is one all the same (train.truth_binary). Rowen (Claude Opus 5.5), 2026-12-20, 12-21."""
import json, sys
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
import train as tr
BINS = [0, .02, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .98, 1.0001]
PER = [0, .25, .3, .35, .4, .5, .7, 1, 1.5, 2, 3, 5, 10, 20, 50, 1e4]

def boot(y, p, c, n=400, seed=0):
    """Standard error of (found - predicted) when whole cells are drawn again."""
    g = pd.DataFrame(dict(c=c, d=y - p)).groupby('c').d.agg(['sum', 'size']).to_numpy(); r = np.random.default_rng(seed)
    if len(g) < 3: return np.nan
    i = r.integers(0, len(g), (n, len(g))); s = g[i].sum(1); return np.std(s[:, 0] / s[:, 1])

def table(y, p, c, by, least=30):
    """Counts, predicted and found shares per bin, their difference and its error; 'off' marks 5 points and 2 errors, or above 0.9 more than twice
    the stated share of errors: places to name on the page, not the verdict (that is verdict())."""
    D = pd.DataFrame(dict(y=np.asarray(y, float), p=np.asarray(p, float), c=np.asarray(c), b=np.asarray(by, dtype=object) if not isinstance(by, pd.Series) else by.to_numpy())); R = []
    for b, d in D.groupby('b', observed=True, sort=True):
        if len(d) < least: continue
        e = boot(d.y.to_numpy(), d.p.to_numpy(), d.c.to_numpy()); f, q = d.y.mean(), d.p.mean(); R.append((b, len(d), d.c.nunique(), q, f, f - q, e, (abs(f - q) > .05 and abs(f - q) > 2 * e) or (q > .9 and (1 - f) > 2 * (1 - q) and f < q - 2 * e)))
    return pd.DataFrame(R, columns='bin n cells predicted found diff err off'.split()).set_index('bin').round(3)

def brier(y, p): return np.mean((np.asarray(y, float) - p) ** 2)
def line(name, y, p): return dict(model=name, n=len(y), found=np.mean(y), predicted=np.mean(p), auc=tr.auc(np.asarray(y), p), logloss=tr.logloss(np.asarray(y, float), p), brier=brier(y, p))

VERDICTS = []
def verdict(title, y, p, c, counts=True, overall=.02):
    """The design's rule for tests 1 to 3, printed as such: it fails if predicted and found differ overall by more than 2 points, or in a bin of stated
    probability with 200 stars or more by more than 5 points and 3 errors (errors from whole cells drawn again)."""
    y, p, c = np.asarray(y, float), np.asarray(p, float), np.asarray(c); d = y.mean() - p.mean(); t = table(y, p, c, pd.Series(pd.cut(p, BINS, right=False)), least=200); bad = t[(t['diff'].abs() > .05) & (t['diff'].abs() > 3 * t.err)]; v = 'FAILS' if abs(d) > overall or len(bad) else 'holds'
    s = f'{title}: {v if counts else "shown only (" + v + ")"}; {len(y)} stars, predicted {p.mean():.4f}, found {y.mean():.4f}, difference {100 * d:+.2f} +/- {100 * boot(y, p, c):.2f} points' + (f'; bins off: {[str(i) for i in bad.index]}' if len(bad) else ''); print('VERDICT', s); VERDICTS.append(s)

def baselines(L, y, pop, fitpart):
    """Three predictions learned on the other cells: the class's rate, class by period, the score alone."""
    a = pop & fitpart; k = L.sample_classification.astype(str); b = k + pd.cut(L.P, PER).astype(str); D = pd.DataFrame(dict(k=k, b=b, y=y, s=L.classification_score)); r1 = D[a].groupby('k').y.mean(); g = D[a].groupby('b').y.agg(['sum', 'size']); m = D[a].y.mean()
    p1 = D.k.map(r1).fillna(m); p2 = ((D.b.map(g['sum']).fillna(0) + 5 * p1) / (D.b.map(g['size']).fillna(0) + 5)); i = IsotonicRegression(out_of_bounds='clip').fit(D[a].s, D[a].y); return dict(class_rate=p1.to_numpy(float), class_period=p2.to_numpy(float), score_alone=i.predict(D.s))

def show(title, y, p, L, c):
    cut = pd.cut(p, BINS, right=False); print(f'\n{title}: predicted against found'); print(table(y, p, c, pd.Series(cut)).to_string())
    for n, b in (('class', L.sample_classification), ('period', pd.cut(L.P, [0, .3, .5, 1, 2, 5, 10, 20, 50, 1e4])), ('G', pd.cut(L.g_median, [0, 13, 14, 15, 16, 17, 18, 19, 19.5, 21]))): print(f'  by {n}'); print(table(y, p, c, pd.Series(b.to_numpy() if hasattr(b, "to_numpy") else b)).to_string())

def held_out(name, mode='dry', which=('ogle', 'clouds')):
    test_part = 'test' if mode == 'test' else 'calibrate'; use = ('train', 'calibrate', 'test') if mode == 'test' else ('train', 'calibrate'); info = json.load(open(f'models/{name}.json')); smin = info['smin']; print(f'model {name}, {"THE HELD-OUT CELLS" if mode == "test" else "a dry run on the calibration cells"}')
    for regions, title in ((('blg', 'gd'), ''), (('lmc', 'smc'), 'TEST 3, the Magellanic Clouds')):
        clouds = 'lmc' in regions
        if (clouds and mode != 'test') or ('clouds' if clouds else 'ogle') not in which: continue
        L, X = tr.data(use=('train', 'calibrate', 'test') if clouds else use, dr3=True, regions=regions); Q = tr.predict(name, X).reset_index(drop=True); no, per = tr.clear(L, smin, tr.READ), tr.clear(L, smin); y = L.listed.to_numpy(); right = (L.kind_p == 0).to_numpy(); per = per & (L.covered & L.listed & (L.kind_p >= 0)).to_numpy(); old = L.popb.to_numpy() & no; new = L.popn.to_numpy() & no
        T = tr.truth_binary(L, tr.sureness(X)); Pg = (Q.p_binary * Q.p_right).to_numpy(); plain = like_unlabelled(L)
        # found, for p_binary: 1 if listed; for a star left out, the chance that it's a binary measured with ZTF in training cells (in the Clouds, borrowed from there: look at the share listed too, a floor)
        pops = [('p_binary, stars that were in DR3', old, T, Q.p_binary.to_numpy()), ('p_binary, stars new in DR4', new, T, Q.p_binary.to_numpy()), ('p_right among listed binaries', per, right, Q.p_right.to_numpy()), ('right up to a factor of two among listed binaries', per, (L.kind_p < 3).to_numpy(), (1 - Q.p_other).to_numpy()),
                ('p_binary, DR3 stars like the unlabelled ones (under S = 60 in a shallow field with 150 readings)', old & plain, T, Q.p_binary.to_numpy()), ('p_binary, new stars like the unlabelled ones', new & plain, T, Q.p_binary.to_numpy())]
        # without w: is a star listed as often as stars of the same stated p, old or new, deep or shallow, are in the reference cells?
        listed = np.full(len(L), np.nan); ref = (L.part == ('calibrate' if mode == 'test' else 'train')).to_numpy() & (old | new) if not clouds else None; stated = Q.p_binary.to_numpy().copy()
        if mode != 'test' and not clouds: o = pd.read_parquet(f'models/{name}-oof.parquet').set_index('source_id').p.reindex(L.source_id).to_numpy(); stated = np.where(np.isfinite(o), o, stated)      # in the dry run the reference is the training cells: with their out-of-cell odds, or it would be flattered
        if not clouds:
            for d in (True, False):
                for k in (True, False): g = (L.D == d).to_numpy() & (L.deep == k).to_numpy() & (old | new); listed[g] = np.interp(stated[g], *tr.iso(stated[g & ref], y[g & ref].astype(float)))
        for reg, head in ((('blg',), 'TEST 1, the bulge'), (('gd',), 'TEST 2, the disk')) if not clouds else ((regions, title),):
            here = np.ones(len(L), bool) if clouds else ((L.part == test_part) & L.region.isin(reg)).to_numpy()
            for what, pop, t, p in pops:
                z = pop & here; R = [line(name, t[z], p[z])]
                if z.sum() < 100: print(f'\n===== {head}: {what}: {z.sum()} stars, too few'); continue
                if not clouds: R += [line(k, t[z], v[z]) for k, v in baselines(L, t.astype(float), pop, (L.part != test_part).to_numpy()).items()]
                counts = not (clouds and 'new' in what); print(f'\n===== {head}: {what}' + (f' (listed: {y[z].mean():.4f})' if 'binary,' in what else '')); verdict(f'{head}, {what}', t[z], p[z], L.cell.to_numpy()[z], counts); print(pd.DataFrame(R).round(4).to_string(index=False)); show(what, t[z], p[z], L[z], L.cell.to_numpy()[z])
            if not clouds:
                for who, g in (('stars that were in DR3', old), ('stars new in DR4', new)): z = g & here; verdict(f'{head}, share listed, {who} (no w in it)', y[z], listed[z], L.cell.to_numpy()[z], overall=.03)
            z = per & here; K = pd.DataFrame({k: [Q[f'p_{k}'][z].mean(), (L.kind_p[z] == i).mean()] for i, k in enumerate(tr.KINDS)}, index=['predicted', 'found']); print(f'\n{head}: outcomes among listed binaries'); print(K.round(4).to_string()); print('OGLE periods that are daily aliases of Gaia\'s, counted as right:', int(L.alias[z].sum()), 'of', int(z.sum()), flush=True)

def like_unlabelled(L):
    """Would OGLE's word not count for this star in a common shallow field (150 readings, 25 s)? The curve of errors is labels.py's."""
    import footprint as fp, labels as lb
    E = pd.read_csv('ogle_fields/epochs.csv'); E = E[E.n > 0]; N = lb.noise(E, fp.deep_fields(pd.read_parquet('ogle_fields/listed.parquet'))); return (np.sqrt(150) * L.rms / np.interp(L.I, *N['shallow']) < 60).to_numpy()

if __name__ == '__main__': held_out(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'dry'); print('\n\nALL VERDICTS'); print('\n'.join(VERDICTS))
