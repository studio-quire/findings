"""Does ZTF's photometry bear out the period and curve Gaia lists? (step 1, test 5; the rules are in design-step1.md)

Gaia publishes a fitted curve for every star (two Gaussian dips and a cosine, in phase of the listed period from a reference
time), so it says when the star should have been faint. ZTF, from 2018 on, knew nothing of it. The statistic is the weighted
correlation between ZTF's magnitudes and Gaia's curve at ZTF's times, best within 0.05 of a cycle (clocks, small period
changes), a free constant for each ZTF object. Everything else is a control:
  null      the same at 200 nearby frequencies that mean nothing: what this star's noise and window give by luck
  see       Gaia's curve put into the star's own curve at meaningless frequencies: how often a real one would be seen
  alias     the same at the listed frequency plus whole cycles a day and a year, any phase: a ground survey's confusions
  depths    each of Gaia's two dips on its own, and its odd and even cycles apart: is the second dip there, are alternate ones alike
Rowen (Claude Opus 5.5), 2026-12-20."""
import numpy as np
FLOOR, SHIFT = 0.012, np.linspace(-0.05, 0.05, 11); T0 = 2455197.5
G = 'geom_model_gaussian{}_{}'.format; COS = 'geom_model_cosine_half_period_'

def prepare(a):
    """Curve from ztf.fetch -> t (days on Gaia's clock), y, w, object, filter: bright spikes cut, dips kept."""
    if len(a) < 30: return None
    t, y, e, o, b = a.T; w = 1 / (e ** 2 + FLOOR ** 2); s = np.zeros(len(y))
    for k in np.unique(o): m = o == k; s[m] = 1.4826 * np.median(np.abs(y[m] - np.median(y[m])))
    ok = (y > -5 * np.maximum(s, e)) & (y < np.maximum(8 * s, 1.5)); return t[ok] - T0, y[ok], w[ok], np.unique(o[ok], return_inverse=True)[1], b[ok].astype(int)

def dips(r, ph):
    """Gaia's two dips and cosine at these phases (magnitudes, faint positive); None for one it doesn't have."""
    out = []
    for k in (1, 2):
        d, c, s = (getattr(r, G(k, q)) for q in ('depth', 'phase', 'sigma')); u = (ph - c + .5) % 1 - .5; out.append(d * np.exp(-u * u / (2 * s * s)) if np.isfinite(d) else None)
    A = getattr(r, COS + 'amplitude'); out.append(A * np.cos(4 * np.pi * (ph - getattr(r, COS + 'phase'))) if np.isfinite(A) else None); return out

def template(r, n=2000):
    """Gaia's curve on a fine grid of phase, to be looked up."""
    return sum(x for x in dips(r, (np.arange(n) + .5) / n) if x is not None)

class Star:
    def __init__(s, a, r):
        s.r, s.P = r, prepare(a); s.ok = s.P is not None and len(s.P[0]) >= 30
        if s.ok: s.t, s.y, s.w, s.o, s.b = s.P; s.sw = np.bincount(s.o, s.w); s.Y = s.cen(s.y); s.syy = np.sum(s.w * s.Y ** 2); s.m = template(r); s.x = s.t - r.reference_time
    def cen(s, v): return v - (np.bincount(s.o, s.w * v) / s.sw)[s.o]
    def corr(s, f, shifts=SHIFT, Y=None, syy=None):
        """Correlation with Gaia's curve folded at f, the best over the shifts."""
        Y, syy = (s.Y, s.syy) if Y is None else (Y, syy); best = -1.0
        for d in shifts:
            x = s.cen(s.m[(((s.x * f + d) % 1) * len(s.m)).astype(int)]); best = max(best, np.sum(s.w * x * Y) / np.sqrt(np.sum(s.w * x * x) * syy + 1e-30))
        return best
    def offs(s, n, start=4): k = np.arange(start, start + n // 2); return np.concatenate([-k, k]) * 1.7 / np.ptp(s.t)
    def null(s, n=200): return np.array([s.corr(s.r.frequency + d) for d in s.offs(n)])
    def see(s, bar, n=20, scale=1.0):
        """Share of n injections of Gaia's own curve (times scale) that pass the bar: what it finds divided by the null's largest."""
        f, rng = s.r.frequency, np.random.default_rng(0); hit = 0; base = s.Y - s.fit(); d = s.offs(n + 40, 110)[::2][:n]
        for k in range(n):
            g = f + d[k]; p = rng.random(); Y = s.cen(base + scale * s.m[(((s.x * g + p) % 1) * len(s.m)).astype(int)]); syy = np.sum(s.w * Y ** 2)
            top = max(s.corr(g + e, SHIFT + p, Y, syy) for e in s.offs(20)); hit += s.corr(g, SHIFT + p, Y, syy) > bar * max(top, 1e-9) * s.up
        return hit / n
    def fit(s):
        """What Gaia's curve explains of the star's, at the listed frequency and its best shift (nothing if it fits upside down)."""
        c = [s.corr(s.r.frequency, [d]) for d in SHIFT]; x = s.cen(s.m[(((s.x * s.r.frequency + SHIFT[int(np.argmax(c))]) % 1) * len(s.m)).astype(int)]); return max(0, np.sum(s.w * x * s.Y) / (np.sum(s.w * x * x) + 1e-30)) * x
    def alias(s):
        f = s.r.frequency; g = np.abs([f + n * 1.0027379 + m / 365.25 for n in range(-6, 7) for m in range(-2, 3) if n]); return max(s.corr(x, np.arange(0, 1, .04)) for x in g)
    def depths(s, d):
        """Each dip's depth in ZTF as a share of Gaia's, its odd and even cycles apart, with errors that let a night's readings share theirs."""
        x = s.x * s.r.frequency + d; g = dips(s.r, x % 1); cols, names = [], []
        for k in (0, 1):
            if g[k] is not None: odd = (np.floor(x - getattr(s.r, G(k + 1, 'phase')) + .5) % 2).astype(bool); cols += [g[k] * odd, g[k] * ~odd]; names += [f'{k + 1}o', f'{k + 1}e']
        if g[2] is not None: cols.append(g[2]); names.append('cos')
        X = np.column_stack([s.cen(c) for c in cols]); W = X * s.w[:, None]; B = np.linalg.pinv(X.T @ W); co = B @ (W.T @ s.Y); u = s.Y - X @ co; q = np.zeros((int(np.ptp(np.floor(s.t))) + 1, len(co))); np.add.at(q, (np.floor(s.t) - np.floor(s.t).min()).astype(int), W * u[:, None])
        V = B @ (q.T @ q) @ B; out = {}
        for k in ('1', '2'):
            if k + 'o' in names:
                i, j = names.index(k + 'o'), names.index(k + 'e'); D = co[i] - co[j]; s1 = np.sqrt(max(V[i, i] + V[j, j] - 2 * V[i, j], 1e-30)); a = (co[i] + co[j]) / 2; s2 = np.sqrt(max(V[i, i] + V[j, j] + 2 * V[i, j], 1e-30)) / 2
                out.update({f'a{k}': a, f'z{k}': a / s2, f'odd{k}': co[i], f'even{k}': co[j], f'zd{k}': D / s1})
        if 'cos' in names: i = names.index('cos'); out.update(ac=co[i], zc=co[i] / np.sqrt(max(V[i, i], 1e-30)))
        return out

def judge(a, r, full=True, scale_null=200):
    """Everything about one star: r is its row of Gaia's table (namedtuple or Series)."""
    s = Star(a, r)
    if not s.ok: return dict(n=len(a))
    c = [s.corr(r.frequency, [d]) for d in SHIFT]; null = s.null(scale_null); s.up = null.max() / np.median([max(x) for x in null.reshape(-1, 20)]); out = dict(n=len(s.t), span=np.ptp(s.t), rho=max(c), shift=SHIFT[int(np.argmax(c))], null=null.max(), ratio=max(c) / null.max(), up=s.up)
    if full: out['alias'] = s.alias(); out.update(s.depths(out['shift']))
    out['star'] = s; return out
