"""Step 1's models (design-step1.md). Run from runs/sky, as a share job:
  python train.py dose         on training cells: where does the share OGLE lists stop rising with how well OGLE could see?
  python train.py even S N     above that S, in fields with N readings, is it even over S, readings and period, for sure and doubtful stars?
  python train.py periods      which inputs help the period model, and is it fair to stars that were in DR3 and new ones?
  python train.py transfer     which inputs of p_binary travel from the bulge to the disk and back?
  python train.py blind        the model blind to DR3 whose odds z the stars OGLE leaves out are judged by
  python train.py fit NAME     trees for p_binary and for the period's outcome, trained on the training cells, calibrated on
                               the calibration cells; writes models/NAME.*; needs `blind` and unlisted.py first
  python train.py publish NAME after the tests: the published model, learned on all of OGLE's cells, each star predicted out of its cell
  python score.py NAME test    the held-out cells and the Clouds, once (tests 1 to 3); `dry` instead scores the calibration cells
The threshold on S and the trees' size are chosen on training cells alone, by leaving whole cells out.
Rowen (Claude Opus 5.5), 2026-12-20."""
import json, os, sys, time
import lightgbm as lgb, numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
from alias_check import aliases
from split import cell
THREADS = int(os.environ.get('SKY_THREADS', 6)); KINDS = ['right', 'half', 'double', 'other']; DR3 = ['dr3_listed', 'dr3_rank', 'freq_dr3']
P = dict(objective='binary', learning_rate=0.05, num_leaves=63, min_child_samples=100, feature_fraction=0.5, bagging_fraction=0.8, bagging_freq=1, lambda_l2=5.0, num_threads=THREADS, verbosity=-1, seed=1)

_used = {}
def trained(source_id):
    """Stars in the training set of Gaia's final classifier (known variables of the literature)."""
    import glob
    if not _used: A = pd.concat([pd.read_parquet(f, columns=['source_id', 'used_in_training']) for f in sorted(glob.glob('eb_more/A*.parquet'))]); _used['ids'] = np.sort(A.source_id[A.used_in_training.astype(str).str.lower().isin(['true', '1', 't'])].to_numpy())
    v = np.asarray(source_id, dtype=np.int64); i = np.searchsorted(_used['ids'], v).clip(0, len(_used['ids']) - 1); return _used['ids'][i] == v

def data(use=('train', 'calibrate'), dr3=False, regions=('blg', 'gd')):
    """Labels and inputs of the stars in the given parts, aligned. 'test' is only ever asked for by score(). dr3 adds what DR3's list said."""
    L = pd.read_parquet('labels.parquet'); L = L[L.part.isin(use) & L.region.isin(regions)].reset_index(drop=True); X = pd.read_parquet('inputs.parquet').loc[L.source_id.to_numpy()]
    L['D'] = X.dr3_listed.to_numpy() > 0; L['cell'] = cell(L.source_id); X = X[[c for c in X if not (c.startswith('dr3_') or c == 'freq_dr3') or (dr3 and c in DR3)]]
    L['nin'] = L.epochs * np.nan_to_num(X.shape_w1.to_numpy() + np.nan_to_num(X.shape_w2.to_numpy())); L['dips'] = np.isfinite(X.shape_w1.to_numpy())      # OGLE's readings inside the eclipses Gaia claims
    L['broad'] = L.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B']); L['used'] = trained(L.source_id); ok = L.covered & L.inrange & ~L.near & ~L.rot & ~L.used; L['popb'] = ok & L.D; L['popn'] = ok & ~L.D            # popb: somebody looked at it, so OGLE's word counts where it's clear; popn: new in DR4, so silence isn't a person's no. Used: in the training set of Gaia's classifier, so known variables to begin with (nearly all listed, however they look): apart
    L['old'] = L.old.astype(bool) & L.listed; L['alias'] = aliases(L)                 # old: in OGLE's 2016 edition, made before any Gaia list; alias: OGLE's period is a daily alias of Gaia's (alias_check.py: Gaia right in 59 of 60)
    L['kind_p'] = np.select([(L.rel == '1/1') | L.alias, L.rel == '1/2', L.rel == '2/1', L.rel != ''], [0, 1, 2, 3], -1); return L, X

EPOCHS, NIN, READ = 80, 20, 150
def clear(L, smin, reads=EPOCHS):
    """Where OGLE would plainly have seen what Gaia claims (chosen 12-21 on training cells, `dose` and `even`): S over 60 and 20 of its readings inside
    the eclipses, in a field with 80 readings, for a period to be judged; with 150 for its silence to be a no (READ): in fields with 80 to 150 a
    quarter of the doubtful stars that ought to be listed aren't (Fable's review)."""
    return ((L.S > smin) & (L.epochs >= reads) & ((L.nin >= NIN) | ~L.dips)).to_numpy()

def auc(y, s):
    """How often a binary ranks above one that isn't, ties half; labels between 0 and 1 count for both sides in proportion."""
    y = np.asarray(y, float); i = np.unique(np.asarray(s), return_inverse=True)[1]; n1, n0 = np.bincount(i, y), np.bincount(i, 1 - y); return np.sum(n1 * (np.cumsum(n0) - n0 / 2)) / max(n1.sum() * n0.sum(), 1e-9)
def logloss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
def folds(c, k=5, seed=3): u = np.unique(c); g = np.random.default_rng(seed).permutation(len(u)) % k; return pd.Series(g, u)[c].to_numpy()

def cv(X, y, c, params=P, rounds=2000, stop=60):
    """Out-of-cell predictions over five groups of cells, and the number of trees that served them best."""
    f = folds(c); out = np.zeros((len(y), params.get('num_class', 1))); it = []
    for k in range(5):
        a, b = f != k, f == k; m = lgb.train(params, lgb.Dataset(X[a], y[a]), rounds, valid_sets=[lgb.Dataset(X[b], y[b])], callbacks=[lgb.early_stopping(stop, verbose=False)]); out[b] = m.predict(X[b]).reshape(b.sum(), -1); it.append(m.best_iteration)
    return out.squeeze(), int(np.mean(it))

def ratio(y, p, by):
    """Listed against expected, by bins: counts, shares and the ratio with its error. Bins are matched to stars by position: a masked
    Series keeps its old index, and groupby lines up by that (it scrambled the first dose tables, 12-21 02:54)."""
    by = [b.array if isinstance(b, pd.Series) else b for b in (by if isinstance(by, list) else [by])]; D = pd.DataFrame(dict(y=y, p=p)); g = D.groupby(by, observed=True).agg(n=('y', 'size'), listed=('y', 'mean'), expected=('p', 'mean'))
    assert g.n.sum() == (~np.any([pd.isna(b) for b in by], axis=0)).sum(); g['ratio'] = g.listed / g.expected; g['err'] = np.sqrt(g.listed * (1 - g.listed) / g.n) / g.expected; return g.round(3)

def dose():
    L, X = data(use=('train',)); m = L.popb.to_numpy(); L, X = L[m].reset_index(drop=True), X[m]; y = L.listed.to_numpy(float); print(len(L), 'training stars somebody looked at; listed', y.mean().round(3), flush=True)
    for cut in (30, 60):
        hi = (L.S > cut).to_numpy(); p = np.zeros(len(L)); q, n = cv(X[hi].to_numpy(), y[hi], L.cell.to_numpy()[hi]); p[hi] = q; m = lgb.train(P, lgb.Dataset(X[hi].to_numpy(), y[hi]), n); p[~hi] = m.predict(X[~hi].to_numpy())
        print(f'\nexpected from Gaia columns alone, learned where S > {cut} ({hi.sum()} stars, {n} trees), against listed, by S'); b = pd.cut(L.S, [0, 2, 4, 6, 8, 11, 15, 20, 30, 45, 60, 90, 150, 300, 1e9])
        for k in (True, False): w = (L.deep == k).to_numpy(); print('deep fields' if k else 'shallow fields'); print(ratio(y[w], p[w], b[w]).to_string())
        w = hi; print('where S is high: by readings of the field'); print(ratio(y[w], p[w], pd.cut(L.epochs[w], [0, 50, 80, 110, 150, 200, 300, 600, 1500, 5000, 1e5])).to_string()); print('by I'); print(ratio(y[w], p[w], [L.deep[w].map({True: 'deep', False: 'shallow'}), pd.cut(L.I[w], [12, 13.5, 14.5, 15.5, 16.5, 17.5, 18, 18.5, 19, 19.5, 20, 20.5])]).to_string())
        print('by class'); print(ratio(y[w], p[w], L.sample_classification[w]).to_string(), flush=True)

def even(cut=60, reads=EPOCHS):
    """Is the share listed (and, among listed stars, the share with the right period) even above the cut, over S, the field's readings, those
    inside eclipse and the period, for sure stars and for doubtful ones apart? DR3's stars of the training cells, predictions out of cell."""
    L, X = data(use=('train',)); X = X[columns(X, 'plain')]; sb, rb, nb, pb = [60, 75, 90, 120, 150, 200, 300, 1e9], [80, 110, 150, 200, 300, 600, 1500, 1e5], [20, 30, 40, 60, 100, 200, 1e9], [0, .5, 1, 2, 5, 10, 20, 1e4]
    for what, pop, y, cuts in (('listed', L.popb, L.listed.to_numpy(float), [0, .85, .97, .995, 1.001]), ('right period', L.covered & L.listed & (L.kind_p >= 0), (L.kind_p == 0).to_numpy(float), [0, .2, .8, .98, 1.001])):
        a = pop.to_numpy() & clear(L, cut, int(reads)); p, n = cv(X[a].to_numpy(), y[a], L.cell.to_numpy()[a]); d = L[a]; o = pd.cut(p, cuts, right=False); print(f'\n===== {what}: {a.sum()} stars, {n} trees. Found over expected (error), by the expected share')
        for name, v, b in (('S', d.S, sb), ('readings of the field', d.epochs, rb), ('readings inside eclipse', d.nin, nb), ('period', d.P, pb)):
            r = ratio(y[a], p, [o, pd.Series(pd.cut(v, b).array)]); print(name); print((r.ratio.round(2).astype(str) + ' (' + r.err.round(2).astype(str) + ')').where(r.n >= 40, '').unstack().to_string(), flush=True)

def periods(smin=60):
    """What helps the period model, and is it fair to stars old and new? Out-of-cell losses on the training cells for four sets of inputs."""
    L, X = data(use=('train',), dr3=True); a = (L.covered & L.listed & (L.kind_p >= 0)).to_numpy() & clear(L, smin); L, X = L[a].reset_index(drop=True), X[a].reset_index(drop=True); y = L.kind_p.to_numpy(); prm = {**P, 'objective': 'multiclass', 'num_class': 4}; keep = L[['source_id', 'D', 'kind_p', 'P', 'S', 'deep', 'sample_classification']].copy(); print(len(L), 'listed stars, clear;', int(L.alias.sum()), 'of them daily aliases of OGLE\'s, counted right')
    lean = [c for c in X if c.split('_')[0] != 'cls' and c not in ('near_density', 'star_redder')]
    for name, cols in (('all', [c for c in X if c not in DR3]), ('all + dr3', list(X)), ('lean', [c for c in lean if c not in DR3]), ('lean + dr3', lean)):
        q, n = cv(X[cols].to_numpy(), y, L.cell.to_numpy(), prm); ll = -np.log(np.clip(q[np.arange(len(q)), y], 1e-6, 1)); keep[name] = q[:, 0]; print(f'{name}: {len(cols)} inputs, {n} trees, loss {ll.mean():.4f}; stars in DR3 {ll[L.D].mean():.4f}, new {ll[~L.D].mean():.4f}; AUC for right {auc(y == 0, q[:, 0]):.4f}', flush=True)
        for d in (True, False): m = (L.D == d).to_numpy(); print('  in DR3' if d else '  new in DR4'); print(ratio((y[m] == 0).astype(float), q[m, 0], pd.cut(q[m, 0], [0, .05, .2, .4, .6, .8, .9, .95, .98, .99, 1.001], right=False)).to_string(), flush=True)
    keep.to_parquet('periods.parquet', index=False)

LEAN = lambda c: c.split('_')[0] != 'cls' and c not in ('near_density', 'star_redder')      # without Gaia's classifiers (trained on known variables, OGLE's among them) and the two columns that give the place away
def columns(X, inputs):
    """'all'; 'plain', without Gaia's classifiers (the choice, 12-21: `transfer`); 'lean', without those and the two that give the place away; each
    also with '+D' (whether the star was in DR3's list) or '+dr3' (that, DR3's ranking, and its period against DR4's)."""
    base, _, more = inputs.partition('+'); add = {'': [], 'D': ['dr3_listed'], 'dr3': DR3}[more]; ok = {'all': lambda c: True, 'plain': lambda c: c.split('_')[0] != 'cls', 'lean': LEAN}[base]; return [c for c in X if (c not in DR3 and ok(c)) or c in add]

def logit(p): p = np.clip(p, 1e-4, 1 - 1e-4); return np.log(p / (1 - p))
def expit(z): return 1 / (1 + np.exp(-z))

def blind(smin=60):
    """How sure a model that never saw a new star, and isn't told who was in DR3, is of each star: the yardstick z = logit p on which OGLE's misses
    are measured. Out of cell for every star of the training cells; elsewhere from the whole model (models/blind.txt)."""
    os.makedirs('models', exist_ok=True); L, X = data(dr3=True); cols = columns(X, 'plain'); Z = X[cols].to_numpy(); y = L.listed.to_numpy(float); tr_ = (L.part == 'train').to_numpy(); a = L.popb.to_numpy() & clear(L, smin, READ) & tr_; f = np.full(len(L), -1); f[tr_] = folds(L.cell.to_numpy()[tr_]); _, n = cv(Z[a], y[a], L.cell.to_numpy()[a]); m = lgb.train(P, lgb.Dataset(Z[a], y[a]), n); m.save_model('models/blind.txt'); z = m.predict(Z)
    for k in range(5): z[f == k] = lgb.train(P, lgb.Dataset(Z[a & (f != k)], y[a & (f != k)]), n).predict(Z[f == k])
    json.dump(cols, open('models/blind.json', 'w')); pd.DataFrame(dict(source_id=L.source_id, z=logit(z))).to_parquet('models/blind-z.parquet', index=False); print('blind model:', a.sum(), 'stars,', n, 'trees; out-of-cell loss', logloss(y[a], z[a]).round(4), flush=True)
def sureness(X):
    """z for a table of inputs: out of cell where the star was in a training cell."""
    z = pd.Series(logit(lgb.Booster(model_file='models/blind.txt').predict(X[json.load(open('models/blind.json'))].to_numpy(), num_threads=THREADS)), X.index); k = pd.read_parquet('models/blind-z.parquet').set_index('source_id').z.reindex(X.index); return k.fillna(z).to_numpy()

LEFTOUT = ['1', 'broad', 'z', 'broad z', 'ln S/100', 'in DR3', 'broad in DR3']; DEEP = ['1', 'broad', 'z', 'broad z', 'P > 5 d']
def leftout_features(L, z): b, d = L.broad.to_numpy(float), L.D.to_numpy(float); z = np.clip(z, -1, 7) - 3; return np.c_[np.ones(len(L)), b, z, b * z, np.log(L.S / 100).clip(-.5, 2), d, b * d]
def deep_features(L, z): b = L.broad.to_numpy(float); z = np.clip(z, -1, 7) - 3; return np.c_[np.ones(len(L)), b, z, b * z, (L.P > 5).to_numpy(float)]
def leftout(L, z):
    """P(binary) for a star OGLE leaves out though it saw it well. Shallow fields, and DR3's stars in deep ones: measured with ZTF (unlisted.py; in deep
    fields it can judge only 8 such DR3 stars, and sees 6 of 6 broad and 1 of 2 narrow, like the shallow ones: Fable's second review). New stars in
    deep fields: from OGLE's 2016 edition (misses.py), the share p of binaries at such odds and the share m of them that its search misses:
    p m / (1 - p (1 - m))."""
    M = json.load(open('models/leftout.json')); w = expit(leftout_features(L, z) @ np.array(M['b'])); p = expit(deep_features(L, z) @ np.array(M['deep'])); m = np.clip(1 - lgb.Booster(model_file='models/e16.txt').predict(looks(L, z), num_threads=THREADS) / M['r'], 0, .95); return np.where(L.deep & ~L.D, p * m / (1 - p * (1 - m)), w)

def looks(L, z): return np.c_[np.log10(L.S), np.log10(L.nin.clip(lower=1)), np.log10(L.P), L.rms, L.I, z, L.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B'])]
def iso(p, y, w=None): i = IsotonicRegression(out_of_bounds='clip', y_min=0, y_max=1).fit(p, y, sample_weight=w); return i.X_thresholds_.tolist(), i.y_thresholds_.tolist()

def transfer(smin=60):
    """Do the models travel? Learned on one part of the training cells and scored on another: bulge and disk, and, since the sky OGLE never saw is
    emptier and more often read than its fields, the denser cells against the emptiest quarter and the seldom read against the most read.
    p_binary with three sets of inputs (the choice is 'plain': without Gaia's classifiers), the period with that one. No calibration map."""
    L, X = data(use=('train',), dr3=True); y = truth_binary(L, sureness(X)); D = L.D.to_numpy(); bin_ = (L.popb | L.popn).to_numpy() & clear(L, smin, READ); per = (L.covered & L.listed & (L.kind_p >= 0)).to_numpy() & clear(L, smin); yk = L.kind_p.to_numpy(); c = L.cell.to_numpy(); g = L[['cell']].assign(d=X.near_density.to_numpy(), n=X.n_obs.to_numpy())[bin_ | per].groupby('cell').agg(['median', 'size'])
    def edge(col, up): o = g[(col, 'median')].sort_values(ascending=up).index; return L.cell.isin(set(o[np.cumsum(g[(col, 'size')].loc[o].to_numpy()) <= .25 * g[(col, 'size')].sum()])).to_numpy()      # the cells at one end, a quarter of the stars
    R = []
    def learn(Z, t, a, prm): f = folds(c[a], 5) == 0; Za, ta = Z[a], t[a]; n = lgb.train(prm, lgb.Dataset(Za[~f], ta[~f]), 1500, valid_sets=[lgb.Dataset(Za[f], ta[f])], callbacks=[lgb.early_stopping(50, verbose=False)]).best_iteration; return lgb.train(prm, lgb.Dataset(Za, ta), n)
    for name, v in (('bulge -> disk', (L.region == 'gd').to_numpy()), ('disk -> bulge', (L.region == 'blg').to_numpy()), ('dense -> emptiest quarter', edge('d', True)), ('seldom -> most read quarter', edge('n', False))):
        for inp in ('plain', 'all', 'lean'):
            Z = X[columns(X, inp + '+D')].to_numpy(); q = learn(Z, y, bin_ & ~v, {**P, 'objective': 'cross_entropy'}).predict(Z)
            for who, w in (('in DR3', D), ('new', ~D)): k = bin_ & v & w; R.append(dict(travel=name, what='binary, ' + who, inputs=inp, n=int(k.sum()), predicted=q[k].mean(), found=y[k].mean(), loss=logloss(y[k], q[k]), auc=auc(y[k], q[k])))
        Z = X[columns(X, 'plain')].to_numpy(); q = learn(Z, yk, per & ~v, {**P, 'objective': 'multiclass', 'num_class': 4}).predict(Z)
        for what, t, z in (('period right', yk == 0, q[:, 0]), ('right up to two', yk < 3, 1 - q[:, 3])):
            for who, w in (('in DR3', D), ('new', ~D)): k = per & v & w; R.append(dict(travel=name, what=f'{what}, {who}', inputs='plain', n=int(k.sum()), predicted=z[k].mean(), found=t[k].mean(), loss=logloss(t[k].astype(float), z[k]), auc=auc(t[k], z[k])))
        print(pd.DataFrame(R).round(4).to_string(index=False), flush=True); R = []

def truth_binary(L, z, model=None):
    """The label of p_binary where OGLE saw a star well: 1 if it lists it, 0 if it lists it as another kind, and for a star it leaves out the chance
    that it is a binary all the same, measured with ZTF (leftout)."""
    return np.where(L.listed, 1., np.where(L.not_kind, 0., leftout(L, z)))

def fit(name, smin=60, inputs='plain+D', period='plain'):
    """p_binary, for DR3's stars and new ones where OGLE saw clearly (truth_binary), then the period's outcome among listed stars. Trees on the
    training cells, a monotone calibration map each on the calibration cells, for old and new stars apart."""
    L, X = data(dr3=True); cb, cp = columns(X, inputs), columns(X, period); info = dict(name=name, smin=smin, inputs=inputs, period_inputs=period, cols=cb, cols_period=cp, leftout=json.load(open('models/leftout.json'))['b']); tr_, ca = (L.part == 'train').to_numpy(), (L.part == 'calibrate').to_numpy(); D = L.D.to_numpy(); t = time.time(); y = truth_binary(L, sureness(X)); prm = {**P, 'objective': 'cross_entropy'}
    pop = (L.popb | L.popn).to_numpy() & clear(L, smin, READ); a, c = pop & tr_, pop & ca; Z = X[cb].to_numpy(); q, n = cv(Z[a], y[a], L.cell.to_numpy()[a], prm); b = lgb.train(prm, lgb.Dataset(Z[a], y[a]), n); b.save_model(f'models/{name}-binary.txt'); p = b.predict(Z[c]); o, w = D[c], ~D[c]; maps = {'old': iso(p[o], y[c][o]), 'new': iso(p[w], y[c][w])}
    k = (L.used & L.covered & L.inrange & ~L.near & ~L.rot).to_numpy() & clear(L, smin, READ); info['used'] = float(L.listed[k].mean()); print(f'known to Gaia\'s classifier: {k.sum()} stars, listed {L.listed[k].mean():.4f}'); info['binary'] = dict(n_train=int(a.sum()), n_new=int((a & ~D).sum()), n_calibrate=int(c.sum()), trees=n, maps=maps); Da = D[a]; imp = pd.Series(b.feature_importance('gain'), cb).sort_values(ascending=False); l = L.listed.to_numpy()[a]
    print(name, 'binary', {k: v for k, v in info['binary'].items() if k != 'maps'}, f'out of cell: DR3\'s: listed {l[Da].mean():.4f}, binaries {y[a][Da].mean():.4f}, predicted {q[Da].mean():.4f}, loss {logloss(y[a][Da], q[Da]):.4f}; new: listed {l[~Da].mean():.4f}, binaries {y[a][~Da].mean():.4f}, predicted {q[~Da].mean():.4f}, loss {logloss(y[a][~Da], q[~Da]):.4f}; {time.time() - t:.0f} s; leading inputs', (imp / imp.sum()).head(12).round(3).to_dict(), flush=True)
    L[a][['source_id', 'D', 'listed', 'old', 'S', 'P', 'I', 'rms', 'deep', 'broad', 'epochs', 'sample_classification']].assign(y=y[a], raw=q, p=np.where(Da, np.interp(q, *maps['old']), np.interp(q, *maps['new']))).to_parquet(f'models/{name}-oof.parquet', index=False)
    pop = (L.covered & L.listed & (L.kind_p >= 0)).to_numpy() & clear(L, smin); a, c = pop & tr_, pop & ca; Z = X[cp].to_numpy(); yk = L.kind_p.to_numpy(); prm = {**P, 'objective': 'multiclass', 'num_class': 4}; t = time.time(); q, n = cv(Z[a], yk[a], L.cell.to_numpy()[a], prm); b = lgb.train(prm, lgb.Dataset(Z[a], yk[a]), n); b.save_model(f'models/{name}-period.txt'); p = b.predict(Z[c])
    info['period'] = dict(n_train=int(a.sum()), n_calibrate=int(c.sum()), trees=n, maps=[iso(p[:, k], (yk[c] == k).astype(float)) for k in range(4)]); print(name, 'period', {k: v for k, v in info['period'].items() if k != 'maps'}, 'out-of-cell', round(-np.mean(np.log(np.clip(q[np.arange(len(q)), yk[a]], 1e-6, 1))), 4), f'{time.time() - t:.0f} s', flush=True); json.dump(info, open(f'models/{name}.json', 'w'))

def stretch(L):
    """OGLE's regions for leaving one out at a time: the bulge's deep centre, its outer fields, four stretches of the disk by galactic longitude, the Clouds."""
    r, d, a0, d0, l0 = (np.radians(np.asarray(x, float)) for x in (L.ra, L.dec, 192.85948, 27.12825, 122.93192)); l = np.degrees(l0 - np.arctan2(np.cos(d) * np.sin(r - a0), np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(r - a0))) % 360
    return np.select([L.region.isin(['lmc', 'smc']), L.deep, L.region == 'blg', (l >= 0) & (l < 180) & (l < 100), l >= 320, l >= 280], ['the Clouds', 'bulge centre', 'outer bulge', 'disk, l 0 to 100', 'disk, l 320 to 360', 'disk, l 280 to 320'], 'disk, the rest')

def publish(name='public', use=('train', 'calibrate', 'test'), smin=60, k=10):
    """The model behind the published table: learned on all of OGLE's cells, the Clouds among them, once the tests are done (design-step1.md, "After the
    tests"). First, leaving out one region at a time: predicted against found where nothing nearby was learned (the maps made on the other regions). Then
    in ten groups of cells, each predicted by trees that never saw it: the calibration maps are made on those predictions, and labelled stars keep them in
    the table (models/NAME-own.parquet), so no star's number comes from a model that knew its answer. Everything else gets the trees grown on all."""
    L, X = data(use=use, dr3=True, regions=('blg', 'gd', 'lmc', 'smc')); D = L.D.to_numpy(); y = truth_binary(L, sureness(X)); yk = L.kind_p.to_numpy(); info = dict(name=name, smin=smin, leftout=json.load(open('models/leftout.json'))['b']); g = folds(L.cell.to_numpy(), k, 7); own = {}; where = stretch(L); R = []
    for what, cols, pop, t, prm in (('binary', columns(X, 'plain+D'), (L.popb | L.popn).to_numpy() & clear(L, smin, READ), y, {**P, 'objective': 'cross_entropy'}), ('period', columns(X, 'plain'), (L.covered & L.listed & (L.kind_p >= 0)).to_numpy() & clear(L, smin), yk, {**P, 'objective': 'multiclass', 'num_class': 4})):
        Z = X[cols].to_numpy(); n = cv(Z[pop], t[pop], L.cell.to_numpy()[pop], prm)[1]; out = np.zeros((len(L), 4 if what == 'period' else 1)); grow = lambda a: lgb.train(prm, lgb.Dataset(Z[a], t[a]), n)
        for j in range(k): out[g == j] = grow(pop & (g != j)).predict(Z[g == j]).reshape((g == j).sum(), -1)
        for w in sorted(set(where)):
            v = pop & (where == w); a = pop & (where != w)
            if v.sum() < 500: continue
            q = grow(a).predict(Z[v]).reshape(v.sum(), -1)
            for who, h in (('in DR3', D), ('new', ~D)):
                u = h[v]; m = a & h
                if what == 'binary': R.append((w, f'binary, {who}', int(u.sum()), np.interp(q[u, 0], *iso(out[m, 0], t[m])).mean(), t[v][u].mean()))
                else: R += [(w, f'{c}, {who}', int(u.sum()), np.interp(f(q[u]), *iso(f(out[m]), z[m].astype(float))).mean(), z[v][u].mean()) for c, f, z in (('right', lambda q: q[:, 0], yk == 0), ('right up to two', lambda q: 1 - q[:, 3], yk < 3))]
        grow(pop).save_model(f'models/{name}-{what}.txt'); own[what] = out; info['cols' if what == 'binary' else 'cols_period'] = cols
        if what == 'binary': b = out[:, 0]; info['binary'] = dict(trees=n, n_train=int(pop.sum()), maps={'old': iso(b[pop & D], t[pop & D]), 'new': iso(b[pop & ~D], t[pop & ~D])}); print(name, 'binary:', int(pop.sum()), 'stars,', n, 'trees; out of cell: old', round(float(t[pop & D].mean()), 4), round(float(b[pop & D].mean()), 4), 'new', round(float(t[pop & ~D].mean()), 4), round(float(b[pop & ~D].mean()), 4), flush=True)
        else: info['period'] = dict(trees=n, n_train=int(pop.sum()), maps=[iso(out[pop, i], (t[pop] == i).astype(float)) for i in range(4)]); print(name, 'period:', int(pop.sum()), 'stars,', n, 'trees; out of cell loss', round(-np.mean(np.log(np.clip(out[pop, t[pop]], 1e-6, 1))), 4), flush=True)
    u = (L.used & L.covered & L.inrange & ~L.near & ~L.rot).to_numpy() & clear(L, smin, READ); info['used'] = float(L.listed[u].mean()); json.dump(info, open(f'models/{name}.json', 'w')); O = pd.DataFrame(finish(info, own['binary'][:, 0], own['period'], D, L.used.to_numpy()), index=L.source_id); O.reset_index().to_parquet(f'models/{name}-own.parquet', index=False)
    R = pd.DataFrame(R, columns='left_out what n predicted found'.split()); R['diff'] = R.found - R.predicted; print('\nleaving one region out at a time: predicted / found (stars)'); print((R.predicted.round(3).astype(str) + ' / ' + R.found.round(3).astype(str) + ' (' + R.n.astype(str) + ')').set_axis(pd.MultiIndex.from_frame(R[['left_out', 'what']])).unstack().to_string()); R.to_csv(f'models/{name}-regions.csv', index=False)

def finish(info, b, q, D, used):
    """The maps: raw outputs of the two sets of trees to p_binary and the four outcomes of the period, which sum to one."""
    m = info['binary']['maps']; b = np.where(D, np.interp(b, *m['old']), np.interp(b, *m['new'])); b = np.where(used, info['used'], b); q = np.column_stack([np.interp(q[:, k], *info['period']['maps'][k]) for k in range(4)]); return dict(p_binary=b, **{'p_' + k: q[:, i] / q.sum(1) for i, k in enumerate(KINDS)})

def predict(name, X):
    """p_binary and the period's four outcomes (summing to one) for a table of inputs (inputs.py's columns, dr3_listed among them)."""
    info = json.load(open(f'models/{name}.json')); b = lgb.Booster(model_file=f'models/{name}-binary.txt').predict(X[info['cols']].to_numpy(), num_threads=THREADS); q = lgb.Booster(model_file=f'models/{name}-period.txt').predict(X[info['cols_period']].to_numpy(), num_threads=THREADS); return pd.DataFrame(finish(info, b, q, X.dr3_listed.to_numpy() > 0, trained(X.index)), index=X.index)

if __name__ == '__main__':
    if sys.argv[1] == 'dose': dose()
    elif sys.argv[1] == 'even': even(*map(float, sys.argv[2:4]))
    elif sys.argv[1] == 'periods': periods()
    elif sys.argv[1] == 'transfer': transfer()
    elif sys.argv[1] == 'blind': blind()
    elif sys.argv[1] == 'publish': publish(*sys.argv[2:3], **({} if len(sys.argv) < 4 else dict(use=tuple(sys.argv[3].split(',')))))
    elif sys.argv[1] == 'fit': fit(sys.argv[2], **{k: (float(v) if k == 'smin' else v) for k, v in (x.split('=') for x in sys.argv[3:])})
