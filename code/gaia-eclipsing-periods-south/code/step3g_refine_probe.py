"""A probe, not a change to any frozen path: is the Gaia-alone search's instability (step3g_stability.py) refine()'s
Nelder-Mead stopping early (maxfev 220, xatol .02, fatol .05)? For given stars, the frozen star() and a version whose
refine() runs Nelder-Mead to convergence (maxfev, tolerances as given) and restarts it from its end until it stops
gaining, each on the readings as gaia_for gives them and with 1e-7 mag of noise (seeds 1-3), with the time each took.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_refine_probe.py ID[,ID...] [maxfev] [tol] [restarts]
Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3          # chdirs to runs/sky; S2.LONG lifted (no effect with Gaia alone)
import step2_run as S2
from step2_known import prior
N = S2.N
FROZEN = N.refine


def converged(maxfev=3000, tol=1e-4, restarts=3):
    def refine(a, F, slow=True):
        from scipy.optimize import minimize
        t, y, w = a['t'], a['y'], a['w']; nb = 200; B = N.boxes(t, w * a['yc'], w, F, nb, np.array([2, 3, 5, 8, 13, 20]))
        amp = np.zeros(4); c1 = (B[0, 2] + B[0, 1] / 2) / nb; s1 = B[0, 1] / nb / 3; best = None
        for c2 in ([(B[1, 2] + B[1, 1] / 2) / nb] if B[1, 0] > 0 else []) + [(c1 + .5) % 1]:
            scale = np.array([s1 / a['span'], s1, .3, s1, .3])
            def q(x): l1 = np.clip(np.log(s1) + x[2] * scale[2], -6.5, -1.7); return np.array([F + x[0] * scale[0], c1 + x[1] * scale[1], np.exp(l1), c2 + x[3] * scale[3], np.exp(l1 + np.clip(x[4] * scale[4], -1.1, 1.1))])
            f = lambda x: N.misfit(q(x), t, y, w, a['g'], a['ng'], slow, amp)
            x, v, simplex = np.zeros(5), np.inf, np.r_[np.zeros((1, 5)), np.diag([1.5, .7, 1., .7, 1.])]
            for turn in range(1 + restarts):
                r = minimize(f, x, method='Nelder-Mead', options=dict(maxfev=maxfev, xatol=tol, fatol=tol, initial_simplex=simplex))
                gain = v - r.fun; x, v = r.x, min(v, r.fun)
                if gain < 1e-3: break
                simplex = x + np.r_[np.zeros((1, 5)), np.diag([.5, .3, .4, .3, .4])]
            if best is None or v < best[0]: best = (v, q(x))
        c = N.misfit(best[1], t, y, w, a['g'], a['ng'], slow, amp); return c, best[1], amp.copy(), N.errors(best[1], t, w)
    return refine


def main():
    ids = [int(x) for x in sys.argv[1].split(",")]
    maxfev = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    tol = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-4
    restarts = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    G, _ = R3.gaia_for(ids); R = prior(); new = converged(maxfev, tol, restarts)
    for sid in ids:
        g0 = G.get(sid)
        print(f"{sid}: {0 if g0 is None else len(g0)} readings", flush=True)
        for name, fn in (("frozen", FROZEN), ("converged", new)):
            N.refine = fn
            for k in (0, 1, 2, 3):
                g = g0
                if k:
                    g = g0.copy(); g[:, 1] += np.random.default_rng(k).normal(0, 1e-7, len(g))
                t = time.time(); o = S2.star((sid, None, g, R))
                print(f"  {name:9s} run {k}: period {o.get('period', np.nan):10.5f}  margin {o.get('margin', np.nan):9.3f}  "
                      f"chi {o.get('chi', np.nan):.5f}  share {o.get('share', np.nan):.3f}  {time.time() - t:5.1f} s", flush=True)
    N.refine = FROZEN


if __name__ == "__main__":
    main()
