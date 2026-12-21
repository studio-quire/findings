"""Of the stars OGLE leaves out though it saw them well, how many are binaries after all? Another telescope can say: ZTF. This measures
  w = P(binary | left out), as a function of the kind of curve (broad: close pairs; narrow: dips), the blind odds z, S, and whether the star was in
DR3. Shallow fields only: ZTF sees 6 of 13 listed binaries in the deep ones, so for those OGLE's 2016 edition speaks (misses.py). It gives p_binary its labels: 1 if listed, w if not (train.fit). Training cells only. Run from runs/sky, after
`ztf_test.py judge known new shallow deep dr3`: `python unlisted.py MODEL` (its period model); writes models/leftout.json.
How ZTF's word is read (fixed 12-21 04:3x, before the first set was judged; the three marks * changed 04:5x, before the larger sets were):
  judged   * stars in which a copy of Gaia's curve, put at meaningless frequencies, is found at least half the time (see >= 0.5), whatever was
           found in the star itself. (The first rule dropped a star of low `see` only if nothing was seen in it, which favours 'seen'.) Not 'alias'.
  seen     outcomes right, half, 'right or half': Gaia's curve is there in ZTF, at Gaia's period or one that shares its dips.
  tp       how often a listed star whose Gaia period is OGLE's or half of it is seen: * a - b (1 - see), fitted, since it runs from 0.78 to 0.99.
  v        how often one is seen that is no binary: 1%, the scrambled pairs. (* Other variables could add to it. But of 138 broad ones seen, 137 are
           eclipsing or ellipsoidal to Gaia's final classifier and they lie on the listed binaries' period-colour sequence; dips are dips; and
           the curves keep Gaia's phase for years, long periods too, which spots and semiregular giants don't: sheet.py, looked at 75.)
  P(seen)  v + (tp x two - v) w, two = the period model's chance that the listed period is right up to a factor of two.
Rowen (Claude Opus 5.5), 2026-12-21."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
import train as tr
SEEN, V = ('right', 'half', 'right or half'), .01

def judged(R): return (R.see >= .5) & R.outcome.isin(SEEN + ('nothing',))
def chance(see, tp): return np.clip(tp[0] - tp[1] * (1 - np.asarray(see, float)), .05, .995)
def power(good):
    """a, b of tp = a - b (1 - see), by likelihood on listed stars whose period is right or half."""
    f = lambda v: -np.sum((lambda q: np.where(good.seen, np.log(q), np.log(1 - q)))(np.clip(chance(good.see, v), 1e-3, 1 - 1e-3))); return minimize(f, [.97, .5], method='Nelder-Mead').x

def load(model, sets=('known', 'new', 'shallow', 'deep', 'dr3')):
    R = pd.concat([pd.read_parquet(f'ztf_{s}.parquet')[['source_id', 'set', 'weight', 'outcome', 'rho', 'ratio', 'see']] for s in sets if os.path.exists(f'ztf_{s}.parquet')], ignore_index=True); L, X = tr.data(use=('train',), dr3=True); k = L.source_id.isin(R.source_id).to_numpy(); L, X = L[k].reset_index(drop=True), X[k]; L['z'] = tr.sureness(X); L['two'] = 1 - tr.predict(model, X).p_other.to_numpy(); L['firm'] = tr.clear(L, 60, tr.READ) & (L.popb | L.popn).to_numpy()
    R = R.merge(L, on='source_id'); R['judged'] = judged(R); R['seen'] = R.outcome.isin(SEEN); return R

def fit(U, tp, ridge=.02):
    F = tr.leftout_features(U, U.z.to_numpy()); t, two = U.seen.to_numpy(float), U.two.to_numpy() * chance(U.see, tp)
    def f(b): w = tr.expit(F @ b); s = np.clip(V + (two - V) * w, 1e-6, 1 - 1e-6); return -np.sum(t * np.log(s) + (1 - t) * np.log(1 - s)) + ridge * np.sum(b[1:] ** 2)
    return minimize(f, np.zeros(F.shape[1]), method='BFGS').x

if __name__ == '__main__':
    R = load(sys.argv[1]); print('outcomes by set'); print(pd.crosstab([R.set, R.listed.map({True: 'listed', False: 'left out'})], R.outcome).to_string()); J = R[R.judged]; good = J[J.listed & J.rel.isin(['1/1', '1/2']) & ~J.deep]; tp = power(good); print(f'\ntp = {tp[0]:.3f} - {tp[1]:.3f} (1 - see) on {len(good)} listed stars, {good.seen.mean():.3f} of them seen;', good.groupby(pd.cut(good.see, [0, .75, .95, 1.01])).seen.agg(['size', 'mean']).round(3).to_dict('index'), '; deep fields, not used', J[J.listed & J.rel.isin(['1/1', '1/2']) & J.deep].seen.agg(['sum', 'size']).to_dict(), '; by kind', good.groupby('broad').seen.agg(['size', 'mean']).round(3).to_dict('index'))
    U = J[~J.listed & J.firm & ~J.used & ~J.not_kind & ~J.deep].reset_index(drop=True); b = fit(U, tp); rng = np.random.default_rng(0); B = np.array([fit(U.sample(frac=1, replace=True, random_state=int(rng.integers(1 << 30))), tp) for _ in range(60)]); print(f'\nleft out though seen well, judged: {len(U)}'); print('w = expit(b . features):', dict(zip(tr.LEFTOUT, b.round(2).tolist())), '; errors', B.std(0).round(2).tolist())
    U['w'] = tr.expit(tr.leftout_features(U, U.z.to_numpy()) @ b); U['expected'] = V + (chance(U.see, tp) * U.two - V) * U.w
    for by in (['D', 'broad'], ['broad', pd.cut(U.z, [-9, 1, 2, 3, 4, 5, 20])], ['broad', pd.cut(U.S, [60, 75, 100, 150, 250, 1e9])], ['broad', pd.cut(U.P, [0, .3, .5, 1, 3, 10, 30, 1e4])]): g = U.groupby(by, observed=True).agg(n=('seen', 'size'), seen=('seen', 'mean'), expected=('expected', 'mean'), two=('two', 'mean'), w=('w', 'mean')); g['err'] = np.sqrt((g.expected * (1 - g.expected)).clip(lower=.01) / g.n); print(); print(g.round(3).to_string())
    json.dump(dict(**json.load(open('models/deep.json')), b=b.tolist(), tp=list(map(float, tp)), n=len(U), B=B.tolist()), open('models/leftout.json', 'w'))
