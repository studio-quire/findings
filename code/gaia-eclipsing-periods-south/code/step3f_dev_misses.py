"""Development look (12-30): step 2's excuse rule (step2_test.mistake, OGLE's own readings first, then ASAS-SN through the
flux reader with Gaia's witness) on the four wrong `witness` answers of the development run. Raw stays the count; this
only says whose mistake each looks like. Rowen (Claude Opus 5.5)."""
import os, sys
import numpy as np, pandas as pd
from step2_test import mistake
from ogle_fold import curve
from asassn_flux import read as read_flux
from step3_run import gaia_for
M = {2930591292857755520: "dev_disk_f", 2948292635489640832: "dev_disk_f", 4254289626381304576: "dev_disk_f", 4052576556049764480: "dev_bulge_f"}
G, _ = gaia_for(list(M))
for sid, s in M.items():
    K = pd.read_parquet(f"step3f/{s}.parquet").set_index("source_id").loc[sid]
    R = pd.read_parquet(f"step3f/run-{s}.parquet").set_index("source_id").loc[sid]
    z = read_flux(f"asassn/v3/{sid}.csv")[0]
    o = mistake((sid, R.period, K.ogle_period, z, G.get(sid), curve(K.ogle_id), 0.))
    print(sid, s, K.ogle_id, f"found {R.period:.5f} OGLE {K.ogle_period:.5f} ratio {R.period / K.ogle_period:.4f}", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in o.items() if k != "source_id"})
