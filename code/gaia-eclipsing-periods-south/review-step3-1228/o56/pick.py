"""30 stars of the Gaia pilot's 600 (in no test set) brighter than G 16, for a look at ASAS-SN's amounts and levels only. Run from the repo root."""
import pandas as pd
R = pd.read_parquet('runs/sky/rest/rest.parquet').set_index('source_id'); ids = [int(x) for x in open('runs/sky/rest/rest.ids').read().split()[:600]]; done = {int(x) for x in open('runs/sky/atlas/pilot.ids').read().split()}
M = pd.read_parquet('runs/sky/tess/matched.parquet'); D = R.loc[[i for i in ids if i not in done and i not in set(M.source_id)]]; out = []
for lo, hi, n in ((0, 11, 9), (11, 12.5, 9), (12.5, 14, 6), (14, 16, 6)): out += D[(D.g_mag >= lo) & (D.g_mag < hi)].index[:n].tolist()
open('sky/review-step3-1228/o56/asassn.ids', 'w').write('\n'.join(map(str, out)) + '\n'); print(R.loc[out])
