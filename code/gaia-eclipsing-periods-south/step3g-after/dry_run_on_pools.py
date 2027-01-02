# Dry run of step3g_fresh_test.main on the three seen pools standing in for the three fresh skies (code check only: the
# saved excuses stand in for OGLE's fits, and the outputs are removed after). Rowen (Claude Opus 5.5), 2026-12-31.
import sys, os
import pandas as pd
import step3g_fresh_test as F, step3g_test as T
saved = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet")[["source_id", "theirs", "lead", "own_n", "ratio", "simple"]]
def fake_excuses(D):
    D = D.drop(columns=["lead", "own_n", "theirs"], errors="ignore").merge(saved, on="source_id", how="left")
    D["theirs"] = D.theirs.fillna(False).astype(bool); D["own_n"] = D.own_n.fillna(0).astype(int)
    D["ratio"] = D.period / D.known; D["simple"] = D.simple.fillna(""); return D
T.excuses = fake_excuses
ren = {"pool_disk": "fresh_disk", "pool_clouds": "fresh_clouds", "pool_edge": "fresh_bulge"}
orig = F.consequences
def cons(V, Vf):
    saved_skies = F.SKIES; F.SKIES = tuple(ren.values())
    try: return orig({ren[k]: v for k, v in V.items()}, {ren[k]: v for k, v in Vf.items()})
    finally: F.SKIES = saved_skies
F.consequences = cons
F.SKIES = tuple(ren); F.POOL_OF = {"pool_disk": "pool_disk", "pool_clouds": "pool_clouds", "pool_edge": None}
F.main()
for f in os.listdir("step3g"):
    if f.startswith("scored-check-pool_disk-pool_clouds-pool_edge") or f in ("scored-fresh.parquet", "scored-fresh-apart.parquet"):
        os.remove(os.path.join("step3g", f))
print("DRY RUN OK; outputs removed")
