"""Part 5's fresh test, before the freeze: how often its judged criteria fail with the shape refit's odds right, and what a
pass can show. Stand-ins for each fresh sky's stars: the seen pools' stars under the shape refit, drawn to the fresh sky's
own mix of OGLE's relation to DR4's period (agreeing, 3/2, other, the rest; Fable's review of draft 1: the fresh skies hold
a third to a quarter as many 3/2 stars as the pools, and those make most of the top group): pool_disk's for fresh_disk,
pool_clouds' for fresh_clouds, and pool_disk's for fresh_bulge (no pool lies in that sky; both are OGLE's southern plane
at G 17 and fainter). Each drawn star is an answer, set apart or none as its stand-in was; outcomes drawn at the shape
refit's P(up to two) (and P(right) as a subset), with 0, 1 and 2% of right answers lost to errors in OGLE's periods the
excuse rule misses. Judged in each sky: (1') and (3') on the answers said 0.9 or more, and (5') the shape refit's mean
log-loss over all answers below the frozen odds'. 4,000 fresh tests a row. Then (1')'s power: the top group's true rate
lowered by d.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_sim.py      (from the repo root; light) -> runs/sky/step3g/fresh-sim.json

Rowen (Claude Opus 5.5), 2026-12-31; matched by relation and three skies after both reviews of draft 1."""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_test as T                      # chdirs to runs/sky
import step3g_odds as Q
import step3g_shape as S

N = 4000
SKIES = {"fresh_disk": "pool_disk", "fresh_clouds": "pool_clouds", "fresh_bulge": "pool_disk"}
AGREE = ["1/1", "1/2", "2/1"]


def cls(rel): return np.where(rel.isin(AGREE), "agreeing", np.where(rel == "3/2", "3/2", np.where(rel == "other", "other", "rest")))


def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def main():
    O = Q.load("step3g/odds-shape.json")
    tag = "pool_disk-pool_clouds-pool_edge"
    A = pd.read_parquet(f"step3g/scored-{tag}.parquet"); B = pd.read_parquet(f"step3g/scored-{tag}-apart.parquet")
    two, right, _, _ = S.odds(A, O)
    A = A.assign(ps=two, pr=right, pf=A.p_two)                      # pf: the frozen odds as scored
    B = B.assign(ps=np.nan, pr=np.nan, pf=np.nan)
    P = pd.concat([A, B], ignore_index=True); P["cls"] = cls(P.ogle_relation)
    rng = np.random.default_rng(3311); out = {}
    stand = {}
    for fresh, pool in SKIES.items():
        Fd = pd.read_parquet(f"step3g/{fresh}.parquet"); need = pd.Series(cls(Fd.ogle_relation)).value_counts().to_dict()
        g = {c: P[(P.set == pool) & (P.cls == c)] for c in need}
        stand[fresh] = (need, {c: (v.ps.to_numpy(), v.pr.to_numpy(), v.pf.to_numpy()) for c, v in g.items()})
        top = sum(n * np.nanmean(np.nan_to_num(g[c].ps.to_numpy()) >= .9) for c, n in need.items())
        atr = sum(n * np.mean((np.nan_to_num(g[c].ps.to_numpy()) >= .9) & Q.at_ratio(g[c])) if len(g[c]) else 0 for c, n in need.items())
        out[fresh] = dict(stars=len(Fd), relations=need, stand_ins=pool, expected_top=round(float(top), 1), expected_top_at_ratio=round(float(atr), 1))
        print(f"{fresh}: {len(Fd)} stars {need}; stand-ins {pool}; expected said 0.9 or more about {top:.0f} ({atr:.0f} at the ratio)")

    def draw(fresh):
        need, g = stand[fresh]; ps, pr, pf = [], [], []
        for c, n in need.items():
            a, b, f = g[c]; i = rng.integers(0, len(a), n); ps.append(a[i]); pr.append(b[i]); pf.append(f[i])
        ps, pr, pf = (np.concatenate(x) for x in (ps, pr, pf)); m = np.isfinite(ps)
        return ps[m], pr[m], pf[m]

    names = [f"{s} {c}" for s in SKIES for c in ("(1')", "(3')", "(5')")]
    for err in (0., .01, .02):
        fails = np.zeros((N, len(names)), bool)
        for t in range(N):
            for k, fresh in enumerate(SKIES):
                ps, pr, pf = draw(fresh)
                u = rng.random(len(ps)); lost = rng.random(len(ps)) < err
                y2 = (u < ps) & ~lost; yr = (u < pr) & ~lost
                top = ps >= .9
                fails[t, 3 * k] = (not top.any()) or T.short(ps[top], y2[top], int(y2[top].sum()), int(top.sum()))
                fails[t, 3 * k + 1] = (not top.any()) or T.short(pr[top], yr[top], int(yr[top].sum()), int(top.sum()))
                fails[t, 3 * k + 2] = ll(ps, y2) >= ll(pf, y2)
        out[f"err {err:.2f}"] = dict(any=float(fails.any(axis=1).mean()), each=dict(zip(names, fails.mean(axis=0).round(4).tolist())))
        print(f"truth error {err:.0%}: any {out[f'err {err:.2f}']['any']:.4f}; " + ", ".join(f"{n} {v:.3f}" for n, v in out[f'err {err:.2f}']['each'].items()))
    print("\n(1')'s power: how often it fails when every top answer's true rate is its said odds less d (no truth error)")
    out["power"] = {}
    for fresh in SKIES:
        row = []
        for d in (0., .02, .04, .06, .08):
            f = 0; said = []
            for t in range(1000):
                ps, _, _ = draw(fresh); top = ps >= .9; p = ps[top]; y = rng.random(len(p)) < np.clip(p - d, 0, 1)
                f += T.short(p, y, int(y.sum()), len(p)); said.append(p.mean())
            row.append((d, f / 1000)); out["power"][f"{fresh} d {d:.2f}"] = f / 1000
        print(f"  {fresh} (said about {np.mean(said):.3f}): " + ", ".join(f"d {d:.2f} fails {r:.2f}" for d, r in row))
    json.dump(out, open("step3g/fresh-sim.json", "w"), indent=1)


if __name__ == "__main__":
    main()
