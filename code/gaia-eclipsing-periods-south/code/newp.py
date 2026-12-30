"""Step 2: the orbital period of a binary whose listed one is wrong, from Gaia's readings and ZTF's together.

Gaia has 40 to 150 readings over 5.5 years, too few to pin a narrow eclipse, but no daily blind spot; ZTF has hundreds over 6.5 later years, all at night
from one place. So: every reading of both goes into one search, and afterwards each says for itself whether it bears the answer out.
  1. join    both sets on Gaia's clock, each ZTF object and each band about its own level; weights from the stated error and the star's own quiet scatter
  2. scan    at about a million frequencies: fold, and find the best single dip (box of 7 widths, any phase): s^2 / (r (1 - r)), the drop in chi2
  3. refine  the highest peaks and their simple multiples: two dips of free place, width and depth, plus a slow wave, by least squares
  4. choose  the lowest misfit after paying for what was free; its margin over the best rival that isn't its half or double is what confidence is read from
Times: Gaia's are barycentric, ZTF's heliocentric and in UTC: up to 1.5 minutes apart, which no eclipse here feels.
Rowen (Claude Opus 5.5), 2026-12-21."""
import os
import numpy as np
from numba import njit
T0 = 2455197.5; FLOOR = .008; QS = np.array([2, 3, 5, 8, 13, 20, 32]); NB = 256; FMIN, FMAX = 1 / 60, 5.

def group(t, y, e, g, k):
    """One band of one instrument, k its colour (0 blue, 1 red, 2 G): about its median, the bright spikes cut, errors widened to its own quiet scatter."""
    m = np.median(y); y = y - m; s = 1.4826 * np.median(np.abs(y[y < np.percentile(y, 80)] - np.median(y[y < np.percentile(y, 80)]))); ok = (y > -5 * np.maximum(s, e)) & (e < .4)
    v = np.maximum(s ** 2 - np.median(e) ** 2, 0) + FLOOR ** 2; return np.c_[t, y, np.sqrt(e ** 2 + v), np.full(len(t), g), np.full(len(t), k)][ok]

@njit(cache=True)
def runs(t, g, step):
    """A number for each run of readings: a new one starts ten minutes after the first of the last, or with another group. t sorted within g."""
    k = np.zeros(len(t), np.int64); first = 0
    for i in range(1, len(t)): new = g[i] != g[first] or t[i] - t[first] > step; k[i] = k[i - 1] + new; first = i if new else first
    return k

def nights(a, step=.007):
    """Readings within ten minutes of each other in one group count as one: a run of exposures shares its errors."""
    a = a[np.lexsort((a[:, 0], a[:, 3]))]; k = runs(a[:, 0], a[:, 3], step); w = 1 / a[:, 2] ** 2; W = np.bincount(k, w); n = np.bincount(k)
    return np.c_[np.bincount(k, w * a[:, 0]) / W, np.bincount(k, w * a[:, 1]) / W, np.sqrt(np.maximum(1 / W, (np.bincount(k, a[:, 2]) / n) ** 2 / np.minimum(n, 3))), a[np.r_[0, np.flatnonzero(np.diff(k)) + 1]][:, 3:]]

def join(gaia, ztf):
    """gaia: load.py's (t, mag, err, band); ztf: ztf_tiles' (hjd, mag, err, object, filter). -> t, y, err, group; groups 0 to 2 are Gaia's bands, 10 and on ZTF's objects."""
    out = []
    if gaia is not None:
        for b in (0, 1, 2):
            a = gaia[gaia[:, 3] == b]
            if len(a) >= 15: out.append(group(a[:, 0], a[:, 1], a[:, 2], b, (2, 0, 1)[b]))
    if ztf is not None and len(ztf):
        for o in np.unique(ztf[:, 3]):
            a = ztf[ztf[:, 3] == o]
            if len(a) >= 20: out.append(nights(group(a[:, 0] - T0, a[:, 1], a[:, 2], 10 + o, min(int(a[0, 4]), 1))))
    return np.concatenate(out) if out else np.zeros((0, 5))

def grid(span):
    """Trial frequencies, a third of the narrowest likely eclipse apart in phase over the whole span; eclipses narrow as P^(-2/3)."""
    x = np.linspace(FMIN ** (1 / 3), FMAX ** (1 / 3), int(3 * (FMAX ** (1 / 3) - FMIN ** (1 / 3)) * span / (.3 * .045))); return x ** 3

@njit(fastmath=True, cache=True)
def scan(t, wy, w, f, qs, nb, rmin):
    """The best dip at each frequency: its drop in chi2 (weights are 1/err^2, wy about the weighted mean). Single precision; loops kept plain, so that they run eight at a time."""
    n = len(t); top = qs[-1]; best = np.zeros(len(f), np.float32); A = np.float32(w.sum()); one = np.float32(1.); eps = np.float32(1e-6); low = np.float32(rmin); wf = w.astype(np.float32); sf = wy.astype(np.float32)
    W = np.empty(nb + top, np.float32); S = np.empty(nb + top, np.float32); C = np.empty(nb + top + 1, np.float32); D = np.empty(nb + top + 1, np.float32); B = np.empty(n, np.int32); Z = np.empty(nb, np.float32)
    for k in range(len(f)):
        g = f[k]; W[:] = 0; S[:] = 0
        for i in range(n): x = t[i] * g; B[i] = np.int32((x - np.floor(x)) * nb)
        for i in range(n): b = B[i]; W[b] += wf[i]; S[b] += sf[i]
        for b in range(top): W[nb + b] = W[b]; S[nb + b] = S[b]
        c = np.float32(0.); d = np.float32(0.); C[0] = c; D[0] = d
        for b in range(nb + top): c += W[b]; d += S[b]; C[b + 1] = c; D[b + 1] = d
        v = np.float32(0.)
        for q in qs:
            for j in range(nb): r = C[j + q] - C[j]; s = max(D[j + q] - D[j], np.float32(0.)); Z[j] = s * s / (max(r, low) * (one - r / A) + eps)
            m = np.float32(0.)
            for j in range(nb): m = max(m, Z[j])
            v = max(v, m)
        best[k] = v
    return best

def peaks(f, v, span, n=60):
    """The n highest peaks, none within 3 / span of a higher one."""
    o = np.argsort(-v)[:200000]; got = []
    for i in o:
        if all(abs(f[i] - f[j]) > 3 / span for j in got): got.append(i)
        if len(got) == n: break
    return np.array(got)

@njit(fastmath=True, cache=True)
def misfit(q, t, y, w, g, ng, slow, amp):
    """chi2 of two bell dips (centres q[1], q[3], sigmas q[2], q[4] in phase, at frequency q[0]) and, if slow, a wave of half the period, each group about its own level; the
    amplitudes (faint positive; dips can't be negative) go to amp."""
    n = len(t); m = 4 if slow else 2; X = np.empty((m, n))
    for i in range(n):
        x = t[i] * q[0]; x -= np.floor(x)
        for k in (0, 1): u = x - q[1 + 2 * k]; u -= np.floor(u + .5); X[k, i] = np.exp(-.5 * (u / q[2 + 2 * k]) ** 2)
        if slow: a = 12.566370614359172 * (x - q[1]); X[2, i] = np.cos(a); X[3, i] = np.sin(a)
    W = np.zeros(ng); Y = np.zeros(ng); M = np.zeros((m, ng))
    for i in range(n):
        W[g[i]] += w[i]; Y[g[i]] += w[i] * y[i]
        for k in range(m): M[k, g[i]] += w[i] * X[k, i]
    A = np.zeros((m, m)); b = np.zeros(m); c = 0.
    for i in range(n):
        h = g[i]; v = y[i] - Y[h] / W[h]; c += w[i] * v * v
        for k in range(m):
            z = X[k, i] - M[k, h] / W[h]; X[k, i] = z; b[k] += w[i] * z * v
            for l in range(k + 1): A[k, l] += w[i] * z * X[l, i]
    for k in range(m):
        A[k, k] = A[k, k] * (1 + 1e-9) + 1e-9
        for l in range(k): A[l, k] = A[k, l]
    on = np.ones(m, np.bool_); z = np.zeros(m)
    for turn in range(3):                                   # a dip that wants to be a bump is left out
        idx = np.flatnonzero(on); z[:] = 0.; B = np.empty((len(idx), len(idx))); r = np.empty(len(idx))
        for a_, k in enumerate(idx):
            r[a_] = b[k]
            for b_, l in enumerate(idx): B[a_, b_] = A[k, l]
        if len(idx) == 0: break
        sol = np.linalg.solve(B, r); neg = False
        for a_, k in enumerate(idx):
            z[k] = sol[a_]
            if k < 2 and sol[a_] < 0: on[k] = False; neg = True
        if not neg: break
    for k in range(m): amp[k] = z[k]
    return c - np.sum(z * b)

@njit(fastmath=True, cache=True)
def boxes(t, wy, w, f, nb, qs):
    """At one frequency: the best dip (width, first bin) and the best second one that doesn't touch it, in the folded and binned readings."""
    n = len(t); W = np.zeros(2 * nb); S = np.zeros(2 * nb); A = w.sum()
    for i in range(n): x = t[i] * f; b = int((x - np.floor(x)) * nb); W[b] += w[i]; S[b] += wy[i]
    out = np.zeros((2, 3))
    for turn in range(2):
        W[nb:] = W[:nb]; S[nb:] = S[:nb]
        for q in qs:
            r = W[:q].sum(); s = S[:q].sum()
            for j in range(nb):
                if s > 0 and r > 0:
                    z = s * s / (r * (1 - r / A) + 1e-9)
                    if z > out[turn, 0]: out[turn] = np.array([z, float(q), float(j)])
                r += W[j + q] - W[j]; s += S[j + q] - S[j]
        q, j = int(out[turn, 1]), int(out[turn, 2])
        for b in range(j - 1, j + q + 1): W[b % nb] = 0.; S[b % nb] = 0.
    return out

def errors(q, t, w):
    """How well each dip's depth is known, from the weights of the readings in it."""
    x = (t * q[0]) % 1; return [1 / np.sqrt(max(np.sum(w * np.exp(-(((x - q[k] + .5) % 1 - .5) / q[k + 1]) ** 2)), 1e-6)) for k in (1, 3)]

MULT = np.array([1, 1 / 2, 1 / 3, 1 / 4, 2, 3, 2 / 3, 3 / 2])          # orbital frequency as a multiple of a peak's

def refine(a, F, slow=True):
    """Two dips fitted at and near the orbital frequency F: (chi2, q, amplitudes, errors of the depths). The second dip is tried from two starts, the best box well clear of the first and
    half a cycle away, and is held to a third to three times the first one's width: two stars cross each other at about the same speed twice an orbit."""
    from scipy.optimize import minimize
    t, y, w = a['t'], a['y'], a['w']; nb = 200; B = boxes(t, w * a['yc'], w, F, nb, np.array([2, 3, 5, 8, 13, 20])); amp = np.zeros(4); c1 = (B[0, 2] + B[0, 1] / 2) / nb; s1 = B[0, 1] / nb / 3; best = None
    for c2 in ([(B[1, 2] + B[1, 1] / 2) / nb] if B[1, 0] > 0 else []) + [(c1 + .5) % 1]:
        x2 = np.log(s1); scale = np.array([s1 / a['span'], s1, .3, s1, .3])
        def q(x): l1 = np.clip(np.log(s1) + x[2] * scale[2], -6.5, -1.7); return np.array([F + x[0] * scale[0], c1 + x[1] * scale[1], np.exp(l1), c2 + x[3] * scale[3], np.exp(l1 + np.clip(x[4] * scale[4], -1.1, 1.1))])
        r = minimize(lambda x: misfit(q(x), t, y, w, a['g'], a['ng'], slow, amp), np.zeros(5), method='Nelder-Mead', options=dict(maxfev=220, xatol=.02, fatol=.05, initial_simplex=np.r_[np.zeros((1, 5)), np.diag([1.5, .7, 1., .7, 1.])]))
        if best is None or r.fun < best[0]: best = (r.fun, q(r.x))
    c = misfit(best[1], t, y, w, a['g'], a['ng'], slow, amp); return c, best[1], amp.copy(), errors(best[1], t, w)

def colours(a, q):
    """How deep the whole curve is in each colour (g and BP; r, i and RP; G) beside the average, from the curve at the best orbit: every candidate's readings are then divided by it, so
    that uneven colours in alternate eclipses don't pass for uneven eclipses."""
    amp = np.zeros(4); misfit(q, a['t'], a['y'], a['w'], a['g'], a['ng'], True, amp); d = lambda c, s: np.exp(-.5 * (((a['t'] * q[0] - c + .5) % 1 - .5) / s) ** 2); x = a['t'] * q[0] - q[1]
    m = amp[0] * d(q[1], q[2]) + amp[1] * d(q[3], q[4]) + amp[2] * np.cos(4 * np.pi * x) + amp[3] * np.sin(4 * np.pi * x); k = np.ones(len(m))
    for b in range(3):
        u = a['colour'] == b
        if u.sum() < 15: continue
        g = a['g'][u]; w = a['w'][u]; W = np.bincount(g, w, a['ng']) + 1e-12; f = lambda v: v - (np.bincount(g, w * v, a['ng']) / W)[g]; M, Y = f(m[u]), f(a['y'][u]); k[u] = np.clip((np.sum(w * M * Y) + 1) / (np.sum(w * M * M) + 1), .5, 2.)
    return k

def pack(a):
    g = np.unique(a[:, 3], return_inverse=True)[1]; t, y, w = a[:, 0] - a[:, 0].min(), a[:, 1], 1 / a[:, 2] ** 2; lev = np.bincount(g, w * y) / np.bincount(g, w); return dict(t=t, y=y, w=w, g=g, ng=g.max() + 1, yc=y - lev[g], span=max(np.ptp(t), 1.), start=a[:, 0].min(), src=a[:, 3], colour=a[:, 4].astype(int))

def solve(a, npeak=25):
    """Every candidate orbit, best first: rows of chi2, frequency, centre and sigma of each dip, four amplitudes, the scan's height at its peak, the errors of the two depths."""
    a = pack(a); f = grid(max(a['span'], 3000.)); w = a['w']; v = scan(a['t'], w * a['yc'], w, f, QS, NB, 3 * np.median(w)); p = peaks(f, v, a['span'], npeak); C = []; seen = []
    for i in p:
        for m in MULT:
            F = f[i] * m
            if not (1 / 100 < F < 6) or any(abs(F - z) < .5 / a['span'] for z in seen): continue
            seen.append(F); c, q, z, e = refine(a, F); C.append((c, *q, *z, v[i], *e))
    k = colours(a, np.array(min(C)[1:6])); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; w = a['w']; a['yc'] = a['y'] - (np.bincount(a['g'], w * a['y']) / np.bincount(a['g'], w))[a['g']]; f0 = min(C)[1]; D = []
    for c in sorted(C)[:12]: c_, q, z, e = refine(a, c[1]); D.append((c_, *q, *z, c[10], *e))
    for m in TRIED:
        if 1 / 100 < f0 * m < 6 and not any(abs(d[1] - f0 * m) < 1. / a['span'] for d in D): c_, q, z, e = refine(a, f0 * m); D.append((c_, *q, *z, 0., *e))
    flat = float(np.sum(w * a['yc'] ** 2)); return dict(flat=flat, n=len(w), span=a['span'], start=a['start'], cand=np.array(sorted(D)), colours=[float(k[a['colour'] == b][0]) if (a['colour'] == b).any() else np.nan for b in range(3)])

FAMILY, TRIED = np.array([1, 1 / 2, 2]), np.array([1, 1 / 2, 2, 1 / 4, 4])
QB, DB, PB, LP = np.array([0, .02, .15, .5, .85, .95, 1.001]), np.array([0, .2, .4, .75, 9.]), np.array([0, 2, 5, 10, 1e3]), np.linspace(-.8, 2, 15)
def make_prior(per, d1, d2):
    """What orbits of this kind look like, from OGLE's own list (stars that are neither to be solved nor to be tested on): how deep the second eclipse is beside the first, by period and by
    the first one's depth (two equal stars can't hide more than half the light, 0.75 mag, so deep twins don't exist); and how periods are spread. A little is added to every cell."""
    q = np.clip(d2 / d1, 0, 1); H = np.zeros((len(PB) - 1, len(DB) - 1, len(QB) - 1)); np.add.at(H, (np.digitize(per, PB) - 1, np.digitize(d1, DB) - 1, np.digitize(q, QB) - 1), 1); H = (H + H.sum((0, 1)) / H.sum() * 5) / (H.sum(2, keepdims=True) + 5) / np.diff(QB)
    h = np.histogram(np.log10(per), LP)[0] + 1.; return dict(q=H, P=h / h.sum() / np.diff(LP))

def lnprior(C, R, scale=1.):
    """Log prior of each candidate: second depth beside the first (smeared by its error), the spread of periods, eclipses as wide as Kepler's law allows (0.0303 P^(-2/3) in sigma, 0.2 dex, some
    wilder), and, where both dips are there, half a cycle between them unless the orbit is long enough to be stretched.
    Each is an integral over what the readings leave open, not a density: dips half a cycle apart are what any orbit shows at twice its period, and must not count for the double;
    and a second dip may be noise, and then gives back what it won by fitting it."""
    P = 1 / C[:, 1]; d = np.maximum(C[:, 6:8], 1e-4); e = C[:, 11:13] * np.sqrt(scale); big = np.argmax(d, 1); r = np.arange(len(C)); D, E = d[r, big], e[r, big]; q = d[r, 1 - big] / D; sq = np.clip(np.hypot(e[r, 1 - big], q * E) / D, .01, 1.); ip, idd = np.clip(np.digitize(P, PB) - 1, 0, len(PB) - 2), np.digitize(D, DB) - 1; idd = np.clip(idd, 0, len(DB) - 2)
    g = np.linspace(0, 1, 201); dens = R['q'][ip, idd][:, np.clip(np.digitize(g, QB) - 1, 0, len(QB) - 2)]; k = np.exp(-.5 * ((g[None] - q[:, None]) / sq[:, None]) ** 2); out = np.log((dens * k).sum(1) / 200 + 1e-6)
    out += np.log(R['P'][np.clip(np.digitize(np.log10(P), LP) - 1, 0, len(LP) - 2)] / 2.303); bell = lambda x, s: np.exp(-.5 * (x / s) ** 2) / (s * 2.5066)
    s1 = C[r, np.where(big == 0, 3, 5)]; x = np.log10(s1 / .0303) + 2 / 3 * np.log10(P); out += np.log(.85 * bell(x, .2) + .15 * bell(x, .6)); z2 = (d.min(1) / e[r, 1 - big]) ** 2; gap = np.abs((C[:, 4] - C[:, 2]) % 1 - .5); round_ = np.interp(np.log10(P), [.3, .7, 1., 1.5], [.93, .8, .6, .35]); at = np.clip(C[r, np.where(big == 0, 5, 3)] * e[r, 1 - big] / d.min(1), 3e-4, .05)      # how well the second dip's place is known
    real = np.minimum((round_ * bell(gap, np.hypot(.006, at)) + (1 - round_) * .8) * 2 * at * 2.5066, 1.); out += np.log(real + np.exp(-.5 * np.minimum(z2, 400.))); return out - 2.5 * (D > 2.5)

def choose(S, R, soft=1.):
    """One orbit and what speaks for it. Misfits are rescaled so that the best fit's is one a reading; every candidate gets exp(-misfit / 2) x prior; the answer is the best of them. `share` is
    its part of the whole, `kin` that of its period, half and double together, `margin` the kin's lead over the best rival (all too sure of themselves: noise isn't white; odds() sets them right)."""
    C = S['cand']; dof = max(S['n'] - 10, 10); scale = max(C[:, 0].min() / dof, 1.) * soft; L = -.5 * C[:, 0] / scale + lnprior(C, R, scale); p = np.exp(L - L.max()); p /= p.sum(); b = int(np.argmax(L)); F = C[:, 1]; kin = np.zeros(len(C), bool)
    for m in FAMILY: kin |= np.abs(F - F[b] * m) < 1. / S['span']
    c = C[b]; near = lambda m: p[np.abs(F - F[b] * m) < 1. / S['span']].sum(); rival = L[~kin].max() if (~kin).any() else L.min()
    return dict(freq=c[1], share=near(1), half=near(2), double=near(.5), kin=p[kin].sum(), margin=2 * (L[kin].max() - rival), drop=(S['flat'] - C[:, 0].min()) / scale, chi=C[:, 0].min() / dof, n=S['n'], span=S['span'], c1=c[2], s1=c[3], c2=c[4], s2=c[5], d1=c[6], d2=c[7], w1=c[8], w2=c[9], e1=c[11], e2=c[12], start=S['start'])

def curve_at(c, ph):
    """The chosen orbit's curve (magnitudes, faint positive) at these phases, 2,000 steps to a cycle."""
    d = lambda m, s: np.exp(-.5 * (((ph - m + .5) % 1 - .5) / s) ** 2); a = 4 * np.pi * (ph - c['c1']); return max(c['d1'], 0) * d(c['c1'], c['s1']) + max(c['d2'], 0) * d(c['c2'], c['s2']) + c['w1'] * np.cos(a) + c['w2'] * np.sin(a)

def witness(c, gaia, inject=20, bar=1.1):
    """Does Gaia bear out an orbit found without it? The statistic is the weighted correlation of Gaia's readings (each band about its own level) with the orbit's curve carried back to
    Gaia's years, best within 1.5 eclipse sigmas of phase. Against it: the same at 200 frequencies nearby that mean nothing, any phase allowed alike; and what a true curve would give, by putting the
    curve into the star's own readings at such frequencies (`see`, the share found again). -> word, ratio to the best of the null, see, correlation, readings inside the dips."""
    a = join(gaia, None)
    if len(a) < 25: return dict(word="can't say", ratio=np.nan, see=0., corr=np.nan, inside=0)
    t, y, w = a[:, 0] - c['start'], a[:, 1], 1 / a[:, 2] ** 2; g = np.unique(a[:, 3], return_inverse=True)[1]; W = np.bincount(g, w); cen = lambda v: v - (np.bincount(g, w * v) / W)[g]
    T = curve_at(c, (np.arange(2000) + .5) / 2000); f0 = c['freq']; span = np.ptp(t); sh = np.linspace(-1.5, 1.5, 7) * max(min(c['s1'], c['s2']), .004)
    def corr(f, Y, extra=0.):
        X = T[(((t[None] * f + extra + sh[:, None]) % 1) * 2000).astype(int) % 2000]; X = X - np.stack([(np.bincount(g, w * x) / W)[g] for x in X]); return np.max((X * (w * Y)).sum(1) / np.sqrt((X * X * w).sum(1) * np.sum(w * Y * Y) + 1e-30))
    Y = cen(y); off = np.r_[-np.arange(4, 104), np.arange(4, 104)] * 1.7 / span; null = np.array([corr(f0 + d, Y) for d in off]); own = corr(f0, Y); top = null.max()
    x = cen(T[((t * f0 % 1) * 2000).astype(int) % 2000]); k = max(0., np.sum(w * x * Y) / (np.sum(w * x * x) + 1e-30)); rest = Y - k * x if own > bar * top else Y; rng = np.random.default_rng(0); hit = 0
    for i in range(inject):
        f = f0 + rng.choice([-1, 1]) * (120 + 3.1 * i) * 1.7 / span; p = rng.random(); Z = cen(rest + T[(((t * f + p) % 1) * 2000).astype(int) % 2000]); near = max(corr(f + d, Z, p) for d in off[::10]); hit += corr(f, Z, p) > bar * max(near, 1e-9) * (top / max(np.median([null[j::10].max() for j in range(10)]), 1e-9))
    ph = (t * f0) % 1; inside = int(sum((np.abs((ph - c[m] + .5) % 1 - .5) < 1.5 * c[s_]).sum() for m, s_ in (('c1', 's1'), ('c2', 's2')))); see = hit / inject; yes = own > bar * top and own > .15
    return dict(word='yes' if yes else 'no' if see >= .5 else "can't say", ratio=own / top, see=see, corr=own, inside=inside)

def liked(S, c, gaia, n=8):
    """The best of Gaia's correlations with ZTF's rival orbits (no kin of the chosen one), over its correlation with the chosen one: above 1 Gaia would rather have a rival."""
    a = join(gaia, None)
    if len(a) < 25: return np.nan
    t, y, w = a[:, 0] - c['start'], a[:, 1], 1 / a[:, 2] ** 2; g = np.unique(a[:, 3], return_inverse=True)[1]; W = np.bincount(g, w); cen = lambda v: v - (np.bincount(g, w * v) / W)[g]; Y = cen(y); sh = np.linspace(-1.5, 1.5, 7)
    def corr(d): u = max(min(d['s1'], d['s2']), .004); return max(np.sum(w * x * Y) / np.sqrt(np.sum(w * x * x) * np.sum(w * Y * Y) + 1e-30) for x in (cen(curve_at(d, (t * d['freq'] + k * u) % 1)) for k in sh))
    F = S['cand'][:, 1]; far = [r for r in S['cand'] if all(abs(r[1] - c['freq'] * m) > 1. / S['span'] for m in FAMILY)][:n]; own = corr(c); return max([corr(dict(freq=r[1], c1=r[2], s1=r[3], c2=r[4], s2=r[5], d1=r[6], d2=r[7], w1=r[8], w2=r[9])) for r in far], default=-1.) / max(own, 1e-3)

def settle(c, gaia, ztf, R):
    """Which of an orbit and its kin (half, double) it is, from both telescopes' readings together: each fitted to all of them, each colour with its own depth, and chosen as in choose()."""
    a = pack(join(gaia, ztf)); f = c['freq']; best = refine(a, f); k = colours(a, best[1]); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; w = a['w']; a['yc'] = a['y'] - (np.bincount(a['g'], w * a['y']) / np.bincount(a['g'], w))[a['g']]; C = []
    for m in FAMILY:
        if 1 / 100 < f * m < 6: v, q, z, e = refine(a, f * m); C.append((v, *q, *z, 0., *e))
    S = dict(flat=float(np.sum(w * a['yc'] ** 2)), n=len(w), span=a['span'], start=a['start'], cand=np.array(sorted(C))); return choose(S, R), S
