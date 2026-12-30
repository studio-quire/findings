"""36 of the Gaia pilot's 3a stars (in no test set) for an ASAS-SN V3 look, in rest.ids order within brightness bins; the 4 already in runs/sky/asassn/pilot left out. Fable 5.2."""
import os, pandas as pd
A = pd.read_csv("sky/review-step3-1228/fable/pilot3a.csv"); have = {f[:-4] for f in os.listdir("runs/sky/asassn/pilot")} | {l.split()[0] for l in open("runs/sky/asassn/pilot/unmatched.txt")}
A = A[~A.source_id.astype(str).isin(have)]; out = []
for lo, hi, n in ((0, 10, 6), (10, 11, 6), (11, 12.5, 8), (12.5, 14, 4), (14, 15, 4), (15, 16, 8)): out.append(A[(A.g_mag >= lo) & (A.g_mag < hi)].head(n))
P = pd.concat(out); print(P.to_string()); open("sky/review-step3-1228/fable/look.ids", "w").write("\n".join(map(str, P.source_id)) + "\n")
