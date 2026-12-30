"""What the 20 development stars with Gaia's yes and an ASAS-SN period of 20 d or more would get as `witness`
(step2_run.LONG lifted in this process only). Development stars only. Run from the repo root."""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import pandas as pd, numpy as np
ROOT = os.getcwd(); A = pd.read_parquet("sky/review-step3dev-1228/all.parquet")
dev = set()
for s in ("dev_disk", "dev_tess", "dev_bulge", "dev_bright"):
    dev |= {int(l) for l in open(f"runs/sky/step3/{s}.ids") if l.strip()}
L = A[A.kind == "j:yes but long"]; assert set(L.source_id) <= dev
sys.path.insert(0, os.path.join(ROOT, "sky"))
import step3_run as R                      # chdir runs/sky
S2 = R.S2; S2.LONG = 1e9
G, _ = R.gaia_for(list(L.source_id)); P = R.prior(); rows = []
for r in L.itertuples():
    z, _ = R.read_asassn(f"asassn/v3/{r.source_id}.csv")
    o = S2.star((r.source_id, z, G.get(int(r.source_id)), P))
    rows.append(dict(source_id=r.source_id, set=r.set, known=r.known, asas=r.ztf_period, joint=r.period, joint_w=r.w, joint_p=r.p_two, route=o["route"], wit=o.get("period"), share=o.get("share")))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_parquet(os.path.join(ROOT, "sky/review-step3dev-1228/long.parquet"), index=False)
