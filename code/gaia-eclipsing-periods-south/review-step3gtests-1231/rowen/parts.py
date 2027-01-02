"""Rowen's reading of THE TEST (part 5), 12-31: which part of P = q f + (1-q) r fell short, and where.
From the scorer's rows only (no rescoring): q against the agreeing share, f against the DR4-wrong answers, r against
the agreeing answers; pooled fifths as the scorer cuts them (ties kept together), each pool's share of the shortfall."""
import numpy as np, pandas as pd
A = pd.read_parquet("runs/sky/step3g/scored-pool_disk-pool_clouds-pool_edge.parquet")
A = A[A.answer & ~A.theirs].copy()           # the judged answers, the one excused star out
print("judged answers", len(A), "| two", int(A.two.sum()), "| said", round(A.p_two.sum(), 1))
wrong = ~A.agreeing
def line(n, D):
    w, g = D[~D.agreeing], D[D.agreeing]
    print(f"{n:12s} n {len(D):5d}  agreeing {len(g):4d} vs sum(1-q) {(1 - D.q).sum():6.1f} | "
          f"DR4-wrong: n {len(w):5d} two {w.two.mean():.3f} f {w.f.mean():.3f} said {w.p_two.mean():.3f} | "
          f"agreeing: two {g.two.mean() if len(g) else np.nan:.3f} said {g.p_two.mean() if len(g) else np.nan:.3f} | "
          f"all: said {D.p_two.mean():.3f} two {D.two.mean():.3f} short {D.p_two.sum() - D.two.sum():6.1f}")
print("\n== q, f and r by pool (f is for a DR4-wrong star; its mean on the DR4-wrong answers should match their found)")
line("pooled", A)
for s, D in A.groupby("set"): line(s, D)
# the scorer's fifths: ties kept together
o = A.sort_values("p_two", kind="mergesort"); v = o.p_two.values; n = len(v); cuts = [0]
for k in range(1, 5):
    i = int(round(k * n / 5))
    while 0 < i < n and v[i] == v[i - 1]: i += 1
    cuts.append(i)
cuts.append(n); o["fifth"] = 0
for k in range(5): o.iloc[cuts[k]:cuts[k + 1], o.columns.get_loc("fifth")] = k + 1
print("\n== pooled fifths: each pool's and kind's part of the shortfall (said less found, in answers)")
for k, D in o.groupby("fifth"):
    print(f"fifth {k}: n {len(D)} said {D.p_two.mean():.3f} found {D.two.mean():.3f} short {D.p_two.sum() - D.two.sum():6.1f}")
    for s, E in D.groupby("set"):
        w, g = E[~E.agreeing], E[E.agreeing]
        print(f"   {s:12s} n {len(E):4d} said {E.p_two.mean():.3f} found {E.two.mean():.3f} short {E.p_two.sum() - E.two.sum():6.1f}"
              f" | agreeing {len(g):3d} (sum 1-q {(1 - E.q).sum():5.1f}) | DR4-wrong f {w.f.mean():.3f} found {w.two.mean():.3f}"
              f" short {w.f.sum() - w.two.sum():6.1f}")
print("\n== f on DR4-wrong answers by f band and pool (is it f or q?)")
W = A[~A.agreeing].copy(); W["fb"] = pd.cut(W.f, [0, .2, .4, .6, .8, .9, .95, 1])
print(W.pivot_table(index="fb", columns="set", values=["f", "two"], aggfunc="mean", observed=True).round(3).to_string())
print(W.pivot_table(index="fb", columns="set", values="two", aggfunc="size", observed=True).to_string())
print("\n== q by p_other band and pool: agreeing share among answers, against mean 1-q")
A["pb"] = pd.cut(A.p_other, [.5, .7, .9, .97, 1])
t = A.groupby(["set", "pb"], observed=True).agg(n=("q", "size"), agreeing=("agreeing", "mean"), one_less_q=("q", lambda x: (1 - x).mean()))
print(t.round(3).to_string())
