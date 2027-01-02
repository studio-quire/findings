"""Checks of flags, the freeze list's import closure, the pools' columns, the edge pool's inputs, set offsets."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ast, json, glob, numpy as np, pandas as pd, common as C
pd.set_option("display.width", 220)
SKYSRC = os.path.join(C.ROOT, "sky")
# 1. import closure of what the test job runs
def imports(path):
    t = ast.parse(open(path, encoding="utf-8").read()); out = set()
    for n in ast.walk(t):
        if isinstance(n, ast.Import): out |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module: out.add(n.module.split(".")[0])
    return {m for m in out if os.path.exists(os.path.join(SKYSRC, m + ".py"))}
seen, todo = {}, ["step3g_tests_job", "step3g_test", "step3_run", "step3g_odds", "step3g_ogle", "step3g_freeze"]
while todo:
    m = todo.pop()
    if m in seen: continue
    seen[m] = imports(os.path.join(SKYSRC, m + ".py")); todo += list(seen[m])
src = open(os.path.join(SKYSRC, "step3g_freeze.py")).read()
listed = {os.path.basename(f)[:-3] for f in __import__("re").findall(r"sky/(\w+\.py)", src)}
listed = {f.replace(".py", "") for f in __import__("re").findall(r"sky/(\w+)\.py", src)}
print("modules reachable from the test job, the scorer and the search:", sorted(seen))
print("reachable but not in the freeze list:", sorted(set(seen) - listed))
for m in sorted(set(seen) - listed): print("   ", m, "imported by", sorted(k for k, v in seen.items() if m in v))
print("in the list but not reachable:", sorted(listed - set(seen)))

# 2. flags on the pools (catalogue columns only)
P = pd.concat([pd.read_parquet(C.SKY + f"/step3g/pool_{n}.parquet").assign(pool=n) for n in ("disk", "clouds", "edge")], ignore_index=True)
P["agree_rel"] = P.ogle_relation.isin(["1/1", "1/2", "2/1"]); P["agree_02"] = C.up2(P.period, P.ogle_period)
print("\npools:", P.pool.value_counts().to_dict(), "dup ids", int(P.source_id.duplicated().sum()), "; ogle_relation:", P.ogle_relation.value_counts(dropna=False).to_dict())
print("agreeing by OGLE's relation against DR4 within 0.2% of OGLE's period up to two:"); print(pd.crosstab(P.agree_rel, P.agree_02).to_string())
x = P[P.agree_rel != P.agree_02]; print(x[["pool", "g_mag", "period", "ogle_period", "ogle_relation"]].assign(ratio=x.period / x.ogle_period).round(5).head(20).to_string())
print("missing: g_mag", int(P.g_mag.isna().sum()), "ra", int(P.ra.isna().sum()), "ogle_period", int((~(P.ogle_period > 0)).sum()), "ogle_id", int(P.ogle_id.isna().sum()), "dup ogle_id", int(P.ogle_id.duplicated().sum()))
P["b"] = np.abs(C.glat(P.ra, P.dec))
print("step 1's p_other against the agreeing share:")
for n, d in list(P.groupby("pool")) + [("all", P)]:
    e = (1 - d.p_other).sum(); v = (d.p_other * (1 - d.p_other)).sum(); print(f"  {n}: n {len(d)} agreeing {d.agree_rel.sum()} ({d.agree_rel.mean():.3f}); expected {e:.1f} ({e / len(d):.3f}) +- {np.sqrt(v):.1f}; z {(d.agree_rel.sum() - e) / np.sqrt(v):+.2f}")
print(P.groupby(pd.cut(P.p_other, [.5, .6, .7, .8, .9, .97, 1.001])).apply(lambda d: pd.Series(dict(n=len(d), agree=d.agree_rel.mean(), said=(1 - d.p_other).mean()))).round(3).to_string())
print(P.groupby(pd.cut(P.g_mag, [0, 17, 18, 19, 19.5, 21])).apply(lambda d: pd.Series(dict(n=len(d), agree=d.agree_rel.mean(), said=(1 - d.p_other).mean(), plane=(d.b < 10).mean()))).round(3).to_string())
print("pools G>=19.5:", int((P.g_mag >= 19.5).sum()), P[P.g_mag >= 19.5].pool.value_counts().to_dict())
# development's DR4-wrong flag against OGLE's relation
D = pd.read_parquet(C.OUT + "/D.parquet"); o = D[D.ogle]
print("\ndevelopment (OGLE's sky): DR4 wrong by the 0.2% rule against OGLE's relation in the table:"); print(pd.crosstab(o.dr4wrong, o.ogle_relation.isin(["1/1", "1/2", "2/1"])).to_string())
# 3. the scorer's development check against my words
S = pd.read_parquet(C.SKY + "/step3g/scored-g5_s2test-g5_s2known-g5_s2agree.parquet").merge(D[["source_id", "two", "right", "dr4same", "theirs"]], on="source_id", suffixes=("", "_mine"))
print("\nscorer's development answers", len(S), "; two differs from mine", int((S.two != S.two_mine).sum()), "; right differs", int((S.right != S.right_mine).sum()), "; excused", int(S.theirs.sum()), "; step 2 called them the list's", int(S.theirs_mine.sum()))
q = pd.qcut(S.p_two.rank(method="min"), 5, labels=False, duplicates="drop"); print("fifths (ties kept):", S.groupby(q).p_two.agg(["size", "min", "max"]).round(3).to_dict("index")); print("at the cap 0.97:", int((S.p_two >= .97 - 1e-9).sum()), "; said 0.9+:", int((S.p_two >= .9).sum()))
# 4. the edge pool's Gaia readings: asked for anywhere under lc/?
asked = set()
for f in glob.glob(C.SKY + "/lc/*/missing.txt") + glob.glob(C.SKY + "/lc/*/done.txt"):
    asked |= {int(t) for t in open(f).read().split() if t.strip().isdigit()}
rg = pd.read_parquet(C.SKY + "/step3/gaia-restg.parquet", columns=["source_id", "ng"])
for n, d in P.groupby("pool"):
    print(f"pool {n}: {len(d)}; in a done/missing list under lc/: {int(d.source_id.isin(asked).sum())}; in the rest's column: {int(d.source_id.isin(rg.source_id).sum())}")
e = rg[rg.source_id.isin(P.source_id[P.pool == "edge"])]; print("edge pool's ng in the column (the one column read):", np.quantile(e.ng.dropna(), [.1, .5, .9, 1]).tolist(), "; ng 0:", int((e.ng == 0).sum()))
print("the column's ng, all:", np.quantile(rg.ng.dropna(), [.1, .5, .9, .99, 1]).tolist(), "; over 150:", int((rg.ng > 150).sum()), "of", len(rg))
print("markers:", {m: os.path.exists(C.SKY + "/step3g/" + m) for m in ("pools-inputs.txt", "ogle-pools.txt")})
# 5. per-set offsets of held-out f
F = pd.read_parquet(C.OUT + "/F.parquet"); print("\nheld-out f against found, by set: offset in logit that would make it right (one-parameter fit), +- se")
for s, v in F.groupby("setname"):
    if len(v) < 30: continue
    z = C.logit(v.f.to_numpy()); y = v.two.to_numpy(float); d = 0.
    for _ in range(50):
        p = C.expit(z + d); d += (y - p).sum() / (p * (1 - p)).sum()
    print(f"  {s:10s} n {len(v):5d} said {v.f.mean():.3f} found {y.mean():.3f}  offset {d:+.2f} +- {1 / np.sqrt((p * (1 - p)).sum()):.2f}")
