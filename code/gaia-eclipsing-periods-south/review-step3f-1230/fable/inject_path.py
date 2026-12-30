"""Made-up binaries through 3a-flux's whole path (design-step3f.md draft 1), on real ASAS-SN and Gaia cadences.
Claude Fable 5.2, 2026-12-30, for the review of step 3f.

Cadences: the pilot's spent development stars (pilot.ids) and the pilot's stars to solve (pilot-target.ids); their real
fluxes are thrown away in both telescopes (only times, errors, levels and, in `perm`, the shuffled residuals are kept).
Each trial: one made-up binary (P log-uniform 0.5-20 d, two bell dips of sigma 0.0303 P^-2/3, depth 0.15-1.2 mag
log-uniform, second 0.1-0.95 of it), put
  - into ASAS-SN at the star's real level per camera, diluted by the real blend (own share 10^(-0.4 excess), excess > 0),
    noise either `gauss` (stated visit error x the group's real robust scatter over its stated error) or `perm` (the
    real visits' residuals over their errors, shuffled within the camera: real tails, and the real star's own eclipses
    scattered as faint outliers, so pessimistic);
  - into Gaia's real epochs undiluted, in magnitudes, noise hypot(stated, 0.005).
Paths, all on the same signal:
  F  flux reader + depths to magnitudes before choose (the design)
  N  flux reader, no conversion
  M  3a's reader (step2_run.star as step3_run sets it)
  G  Gaia alone
  runs/venv-sky/Scripts/python.exe -I sky/review-step3f-1230/fable/inject_path.py NOISE START N   -> inject_path.csv (appended)
"""
import os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ["NUMBA_NUM_THREADS"] = "1"
OUT = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(OUT, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "sky"))
import numpy as np, pandas as pd
import step3_run as S3                      # chdirs to runs/sky, lifts step 2's 20-day limit
import step2_run as S2, newp as N
from step2_known import prior, rel
from asassn_read import visits

MAX_ERR, MIN_GROUP = .4, 20
if os.name == "nt":                                   # idle priority: the box is shared
    import ctypes; _k = ctypes.windll.kernel32; _k.GetCurrentProcess.restype = ctypes.c_void_p; _k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x40)


def read_3a(v):
    v = v[v.f / v.e >= 2.0]; parts, k = [], 0
    for _, g in v.groupby(["camera", "band"], sort=True):
        med = np.median(g.f)
        if med <= 0: continue
        m = -2.5 * np.log10(g.f / med); err = 1.0857 * g.e / g.f
        if int((err < MAX_ERR).sum()) < MIN_GROUP: continue
        parts.append(np.c_[g.t, m, err, np.full(len(g), k), np.zeros(len(g))]); k += 1
    return np.concatenate(parts) if parts else None


def read_flux(v):
    parts, k = [], 0
    for _, g in v.groupby(["camera", "band"], sort=True):
        med = np.median(g.f)
        if med <= 0: continue
        y = -1.0857 * (g.f / med - 1); err = 1.0857 * g.e / med
        if int((err < MAX_ERR).sum()) < MIN_GROUP: continue
        parts.append(np.c_[g.t, y, err, np.full(len(g), k), np.zeros(len(g))]); k += 1
    return np.concatenate(parts) if parts else None


def to_mag(S):
    C = S["cand"].copy(); x = np.minimum(C[:, 6:8] / 1.0857, .95)
    C[:, 6:8] = -2.5 * np.log10(1 - x); C[:, 11:13] = C[:, 11:13] / (1 - x); return dict(S, cand=C)


def star_f(i, z, g, R, convert):
    """step2_run.star with the design's one line after ASAS-SN's solve. -> row, and ASAS-SN's own (S) for reuse."""
    o = dict(route="none")
    c = w = None
    if z is not None and len(z) >= 60:
        a = N.join(None, z)
        if len(a) >= 40:
            S = star_f.cache.get(i)
            if S is None: S = star_f.cache[i] = N.solve(a)
            S = to_mag(S) if convert else S
            c = N.choose(S, R); o.update(ztf_period=1 / c["freq"], ztf_margin=c["margin"], ztf_n=c["n"], ztf_d1=c["d1"], ztf_d2=c["d2"])
    if c is not None and g is not None:
        w = N.witness(c, g, bar=S2.BAR); o.update(word=w["word"], ratio=w["ratio"], see=w["see"], inside=w["inside"])
    if w is not None and w["word"] == "yes": s, _ = N.settle(c, g, z, R); o["route"] = "witness"
    else:
        a = N.join(g, z)
        if g is None or len(a) < 40: return o
        key = (i, "joint")
        if key not in star_f.cache: star_f.cache[key] = N.solve(a)
        s = N.choose(star_f.cache[key], R); o["route"] = "joint"
    o.update(period=1 / s["freq"], share=s["share"], margin=s["margin"], chi=s["chi"], depth1=s["d1"], depth2=s["d2"])
    return o
star_f.cache = {}


def load():
    rows = []
    for name, f in (("dev", "step3f/pilot-summary.csv"), ("target", "step3f/pilot-target-summary.csv")):
        s = pd.read_csv(f); s = s[s.visits.notna() & (s.G < 17)]; rows.append(s.assign(set=name))
    S = pd.concat(rows, ignore_index=True)
    G, _ = S3.gaia_for(list(S.source_id)); S = S[S.source_id.isin(G)].reset_index(drop=True)
    V = {}
    for i in S.source_id:
        v = visits(pd.read_csv(f"asassn/v3/{i}.csv", comment="#")); z = []
        for _, g in v.groupby(["camera", "band"], sort=True):
            med = np.median(g.f); r = (g.f - med) / g.e
            kappa = float(np.clip(1.4826 * np.median(np.abs(r - np.median(r))), 1, 3))
            z.append(g.assign(level=med, kappa=kappa, z=r - np.median(r)))
        V[i] = pd.concat(z, ignore_index=True)
    return S, V, G


def main():
    noise, start, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    S, V, G = load(); R = prior(); out = os.path.join(OUT, "inject_path.csv")
    print(len(S), "cadences with Gaia readings:", S.set.value_counts().to_dict(), flush=True)
    for k in range(start, start + n):
        r = np.random.default_rng(52000 + k); s = S.iloc[k % len(S)]; i = int(s.source_id); v = V[i]; g = G[i]
        P = 10 ** r.uniform(np.log10(.5), np.log10(20)); D1 = 10 ** r.uniform(np.log10(.15), np.log10(1.2)); D2 = D1 * r.uniform(.1, .95)
        sg = .0303 * P ** (-2 / 3); ph0 = r.random(); own = 10 ** (-.4 * max(s.excess, 0)) if np.isfinite(s.excess) else 1.
        def mag(t):
            x = t / P + ph0; b = lambda c: np.exp(-.5 * (((x - c + .5) % 1 - .5) / sg) ** 2); return D1 * b(0) + D2 * b(.5)
        m = mag(v.t.to_numpy() - N.T0); lev = v.level.to_numpy()
        if noise == "gauss": eps = r.normal(0, 1, len(v)) * v.kappa.to_numpy() * v.e.to_numpy()
        else:
            zz = v.z.to_numpy().copy()
            for _, idx in v.groupby(["camera", "band"]).indices.items(): zz[idx] = r.permutation(zz[idx])
            eps = zz * v.e.to_numpy()
        w = v.assign(f=lev * (1 - own * (1 - 10 ** (-.4 * m))) + eps)
        gm = g.copy(); mg = mag(g[:, 0]); gm[:, 1] = mg + r.normal(0, np.hypot(g[:, 2], .005))
        for b in (0, 1, 2): u = gm[:, 3] == b; gm[u, 1] -= np.median(gm[u, 1]) if u.any() else 0
        ing = m > .5 * D1
        o = dict(k=k, noise=noise, source_id=i, set=s.set, G=s.G, sn_g=s.sn_g, excess=s.excess, crowd=s.crowd, own=round(own, 3), P=P, D1=D1, D2=D2,
                 n_vis=len(v), in_ecl=int(ing.sum()), gaia_in=int((mg[g[:, 3] == 0] > .5 * D1).sum()), ng=int((g[:, 3] == 0).sum()))
        t0 = time.time(); star_f.cache = {}
        zf, zm = read_flux(w), read_3a(w); o.update(nf=0 if zf is None else len(zf), nm=0 if zm is None else len(zm))
        for tag, row in (("F", star_f(i, zf, gm, R, True)), ("N", star_f(i, zf, gm, R, False)), ("M", S2.star((i, zm, gm, R))), ("G", S2.star((i, None, gm, R)))):
            if row.get("route") == "error": print("ERROR", tag, row.get("error"), flush=True)
            o.update({f"{tag}_route": row.get("route"), f"{tag}_word": row.get("word"), f"{tag}_rel": rel(1 / row["period"], P) if row.get("period") else None,
                      f"{tag}_arel": rel(1 / row["ztf_period"], P) if row.get("ztf_period") else None, f"{tag}_period": row.get("period"), f"{tag}_aperiod": row.get("ztf_period"),
                      f"{tag}_margin": row.get("margin"), f"{tag}_amargin": row.get("ztf_margin"), f"{tag}_d1": row.get("depth1"), f"{tag}_d2": row.get("depth2"),
                      f"{tag}_ad1": row.get("ztf_d1"), f"{tag}_ad2": row.get("ztf_d2"), f"{tag}_see": row.get("see"), f"{tag}_ratio": row.get("ratio")})
        o["sec"] = round(time.time() - t0, 1)
        pd.DataFrame([o]).to_csv(out, mode="a", header=not os.path.exists(out), index=False)
        print(k, s.set, f"G{s.G:.2f} sn{s.sn_g} own{own:.2f} P{P:.3f} D{D1:.2f}/{D2:.2f}", *(f"{t}:{o[t + '_route']}/{o[t + '_arel']}/{o[t + '_rel']}" for t in "FNMG"), o["sec"], "s", flush=True)


if __name__ == "__main__":
    main()
