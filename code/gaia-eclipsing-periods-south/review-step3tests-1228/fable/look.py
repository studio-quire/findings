"""Fable: closer looks at single test stars. From the repo root: python -I look.py ID window P [phases...] | scan ID [Pmin Pmax]"""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
sys.argv, av = sys.argv[:1] + ["x", "0"], sys.argv
ROOT = os.getcwd(); sys.path.insert(0, os.path.join(ROOT, "sky/review-step3tests-1228/fable"))
import matplotlib; matplotlib.use("Agg")
import folds as F
def get(sid):
    c = os.path.join(F.HERE, "cache"); os.makedirs(c, exist_ok=True); p = os.path.join(c, f"{sid}.npz")
    if os.path.exists(p):
        d = np.load(p, allow_pickle=True); return tuple(None if d[k].ndim == 0 else d[k] for k in ("z", "g", "o"))
    z, g, o = F.data(sid); np.savez(p, z=np.array(None) if z is None else z, g=np.array(None) if g is None else g, o=np.array(None) if o is None else o); return z, g, o
def win(t, y, e, P, ph, h=.02):
    d = np.abs(((t / P - ph + .5) % 1) - .5) < h; w = 1 / (e[d] ** 2 + 1e-6)
    return (np.sum(w * y[d]) / np.sum(w), 1 / np.sqrt(np.sum(w)), int(d.sum())) if d.sum() else (np.nan, np.nan, 0)
def scan(t, y, e, lo, hi, nb=40, over=4):
    span = np.ptp(t); f = np.arange(1 / hi, 1 / lo, 1 / span / nb * 2 / over * 4)
    v = np.array([min(F.pdm(t, y, e, 1 / x, nb), F.pdm(t + .5 / x / nb, y, e, 1 / x, nb)) for x in f]); return 1 / f, v
if __name__ == "__main__":
    sid = int(av[2]); z, g, o = get(sid)
    sets = [("asas", None if z is None else (z[:, 0], F.degroup(z), z[:, 2])), ("gaiaG", None if g is None else tuple(g[g[:, 3] == 0][:, k] for k in range(3))), ("ogle", None if o is None else (o[:, 0], o[:, 1], o[:, 2]))]
    if av[1] == "window":
        P = float(av[3]); h = float(os.environ.get("H", ".02"))
        for name, d in sets:
            if d is None: continue
            print(name, f"at P {P}:", "  ".join(f"ph {float(p):.2f}: {win(*d, P, float(p), h)[0]:+.3f}+-{win(*d, P, float(p), h)[1]:.3f} (n {win(*d, P, float(p), h)[2]})" for p in av[4:]))
    elif av[1] == "faint":
        for name, d in sets:
            if d is None: continue
            t, y, e = d; s = 1.4826 * np.median(np.abs(y - np.median(y))); k = y > max(float(av[3]) * s, 0.0)
            print(name, "sigma", round(s, 4), "faint n", int(k.sum()), "of", len(y))
            for P in av[4:]:
                P = float(P); print(f"   P {P}: phases", np.round(np.sort((t[k] / P) % 1), 3).tolist())
    else:
        lo, hi = (float(av[3]), float(av[4])) if len(av) > 4 else (.3, 100.)
        for name, d in sets:
            if d is None: continue
            P, v = scan(*d, lo, hi, nb=int(os.environ.get("NB", "40"))); k = np.argsort(v)[:400]; top = []
            for i in k:
                if all(abs(P[i] / q - 1) > .002 for q in top): top.append(P[i])
                if len(top) == 12: break
            print(name, "n", len(d[0]), "best periods:", "  ".join(f"{q:.4f} ({v[np.argmin(np.abs(P - q))]:.3f})" for q in top))
            for q in av[5:]: q = float(q); print(f"   at {q}: {F.best(*d, q, int(os.environ.get('NB', '40')))[0]:.3f}")
