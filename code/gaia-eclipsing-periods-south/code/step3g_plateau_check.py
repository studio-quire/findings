"""A check of the probes' reading (step3g_peaks_probe.py): is the scan's flat level, for a star whose answer moves, the
score of one reading boxed alone? For each star: the scan's statistic for a box holding reading i and nothing else,
(w_i yc_i)^2 / (max(w_i, rmin) (1 - w_i / A) + 1e-6) as newp.scan computes it (rmin = 3 median w), its largest value
over the readings, and the scan's median and 99th percentile over all trial frequencies, beside the level the probe saw.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_plateau_check.py ID[,ID...]      (light: one scan a star)
Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3
import step2_run as S2
N = S2.N

ids = [int(x) for x in sys.argv[1].split(",")]
G, _ = R3.gaia_for(ids)
for sid in ids:
    a = N.pack(N.join(G[sid], None)); w = a['w']; yc = a['yc']; A = w.sum(); rmin = 3 * np.median(w)
    one = np.where(yc > 0, (w * yc) ** 2 / (np.maximum(w, rmin) * (1 - w / A) + 1e-6), 0.)
    k = np.argsort(-one)[:3]
    f = N.grid(max(a['span'], 3000.)); v = N.scan(a['t'], w * yc, w, f, N.QS, N.NB, rmin)
    print(f"{sid}: {len(w)} readings; one reading alone, the three largest: {np.round(one[k], 3).tolist()} (its y {np.round(yc[k], 3).tolist()} mag, "
          f"sigma {np.round(1 / np.sqrt(w[k]), 4).tolist()}); the scan over {len(f)} frequencies: median {np.median(v):.3f}, 99th pct "
          f"{np.percentile(v, 99):.3f}, max {v.max():.3f}; within 0.01 of the largest one-reading score: {(np.abs(v - one[k[0]]) < .01).mean():.3f}")


def pairs(sid):
    """The same for two readings boxed together and alone: the largest such scores among the faintest readings, and the
    share of trial frequencies at which the scan sits within 0.01 of the best pair's score."""
    a = N.pack(N.join(G[sid], None)); w = a['w']; yc = a['yc']; A = w.sum(); rmin = 3 * np.median(w)
    top = np.argsort(-yc)[:8]; best = []
    for x in range(len(top)):
        for y_ in range(x + 1, len(top)):
            i, j = top[x], top[y_]; s = max(w[i] * yc[i] + w[j] * yc[j], 0.); r = w[i] + w[j]
            best.append(((s * s) / (max(r, rmin) * (1 - r / A) + 1e-6), i, j))
    best.sort(reverse=True)
    f = N.grid(max(a['span'], 3000.)); v = N.scan(a['t'], w * yc, w, f, N.QS, N.NB, rmin)
    z, i, j = best[0]
    print(f"  {sid}: rmin {rmin:.1f}, the best pair alone {z:.3f} (readings {i}, {j}: y {yc[i]:.3f}, {yc[j]:.3f}); the scan within 0.01 of it at "
          f"{(np.abs(v - z) < .01).mean():.4f} of frequencies, above it {(v > z + .01).mean():.4f}; next pairs {[round(b[0], 1) for b in best[1:4]]}")


print("two readings boxed together:")
for sid in ids:
    pairs(sid)


def clusters(sid):
    """The faintest readings' times: are they one visit (within hours)? And the scan's score for a box holding just the
    readings within a day of the faintest one (as newp.scan computes a box)."""
    a = N.pack(N.join(G[sid], None)); w = a['w']; yc = a['yc']; t = a['t']; A = w.sum(); rmin = 3 * np.median(w)
    k = np.argsort(-yc)[:6]
    print(f"  {sid}: the six faintest readings, days after the first and y: " + ", ".join(f"{t[i]:.3f} ({yc[i]:.2f})" for i in k))
    near = np.abs(t - t[k[0]]) < 1.
    s = max(np.sum(w[near] * yc[near]), 0.); r = np.sum(w[near])
    z = s * s / (max(r, rmin) * (1 - r / A) + 1e-6)
    print(f"    readings within a day of the faintest: {int(near.sum())}, y {np.round(yc[near], 3).tolist()}; boxed alone they score {z:.3f}")


print("the faintest readings' times:")
for sid in ids:
    clusters(sid)


def members(sid, n=40, seed=3):
    """At n trial frequencies drawn from those where the scan sits within 0.01 of its plateau (its 99th percentile), the
    best box as newp.scan finds it, redone in float64: which readings it holds, and their times. Is it one set of readings
    everywhere, taken within hours?"""
    a = N.pack(N.join(G[sid], None)); w = a['w']; yc = a['yc']; t = a['t']; A = w.sum(); rmin = 3 * np.median(w)
    f = N.grid(max(a['span'], 3000.)); v = N.scan(a['t'], w * yc, w, f, N.QS, N.NB, rmin)
    lev = np.percentile(v, 99); on = np.flatnonzero(np.abs(v - lev) < .01)
    rng = np.random.default_rng(seed); pick = rng.choice(on, min(n, len(on)), replace=False); sets = {}
    for k in pick:
        ph = (t * f[k]) % 1; b = (ph * N.NB).astype(int); best = (-1, None)
        for q in N.QS:
            for j in range(N.NB):
                inb = ((b - j) % N.NB) < q
                r = w[inb].sum(); s = max((w[inb] * yc[inb]).sum(), 0.)
                z = s * s / (max(r, rmin) * (1 - r / A) + 1e-6)
                if z > best[0]: best = (z, tuple(np.flatnonzero(inb)))
        sets.setdefault(best[1], []).append((round(1 / f[k], 3), round(best[0], 2)))
    print(f"  {sid}: plateau {lev:.3f} at {len(on)} frequencies; {len(pick)} drawn; the best box's readings, set by set:")
    for s_, fs in sorted(sets.items(), key=lambda x: -len(x[1]))[:4]:
        idx = list(s_)
        print(f"    {len(fs)} frequencies (e.g. {fs[:3]}): readings {idx[:12]}{'...' if len(idx) > 12 else ''}, times {sorted(set(np.round(t[idx], 2)))[:8]}, y {np.round(yc[idx], 2).tolist()[:10]}")


print("the plateau's best box, redone:")
for sid in ids:
    members(sid)
