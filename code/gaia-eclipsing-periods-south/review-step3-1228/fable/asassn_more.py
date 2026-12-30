"""Three more amounts from the ASAS-SN curves (no fold): (1) the quality values of bright stars; (2) what `detected 1` does to the level of a faint star:
the median flux of the kept readings beside that of all quality-0 ones, and the epoch signal to noise if three exposures are averaged as fluxes;
(3) how far the levels of a star's field x camera groups sit apart within one band, beside camera-only groups.  Fable 5.2, 2026-12-28."""
import glob, os
import numpy as np, pandas as pd
M = pd.read_parquet("runs/sky/rest/rest.parquet", columns=["source_id", "g_mag"]).set_index("source_id").g_mag
F = sorted(glob.glob("runs/sky/asassn/review-fable-1228/*.csv") + glob.glob("runs/sky/asassn/pilot/*.csv"), key=lambda f: M[int(os.path.basename(f)[:-4])])
print("(1) quality values, stars brighter than G 10.5"); 
for f in F:
    sid = int(os.path.basename(f)[:-4])
    if M[sid] < 10.5: d = pd.read_csv(f, comment="#"); print(f"  G {M[sid]:.2f}", d.quality.value_counts().head(6).to_dict(), " good g mag 5-95%:", d[d.quality == 0].mag.quantile([.05, .95]).round(2).tolist())
print("\n(2) G, share undetected, median flux kept / median flux of all good (g band), their difference in mag, median exposure S/N, epoch S/N from 3 averaged fluxes, share of epochs with a negative or <2 sigma mean")
for f in F:
    sid = int(os.path.basename(f)[:-4])
    if M[sid] < 14.9: continue
    d = pd.read_csv(f, comment="#"); q = d[(d.quality == 0) & (d.band == "g")].sort_values(["camera", "bjd"]); k = q[q.detected == 1]
    ep = ((q.camera != q.camera.shift()) | (q.bjd.diff() > .007)).cumsum(); w = 1 / q.flux_err ** 2; m = (q.flux * w).groupby(ep).sum() / w.groupby(ep).sum(); e = 1 / np.sqrt(w.groupby(ep).sum())
    print(f"  G {M[sid]:.2f}  undetected {1 - len(k) / len(q):.3f}  ratio {k.flux.median() / q.flux.median():.3f}  ({-2.5 * np.log10(k.flux.median() / q.flux.median()):+.3f} mag)  S/N {np.median(q.flux / q.flux_err):.1f}  epoch S/N {np.median(m / e):.1f}  weak epochs {np.mean(m < 2 * e):.3f}  flux nan in undetected {q[q.detected == 0].flux.isna().mean() if (q.detected == 0).any() else 0:.2f}")
print("\n(3) G 10.3-14.7: spread (max - min) of group medians in g, by camera and by field x camera; the median error of a group median")
for f in F:
    sid = int(os.path.basename(f)[:-4])
    if not 10.2 < M[sid] < 14.7: continue
    d = pd.read_csv(f, comment="#"); q = d[(d.quality == 0) & (d.detected == 1) & (d.band == "g")]
    a = q.groupby("camera").mag.agg(["median", "size"]); a = a[a["size"] >= 60]; b = q.groupby(["field", "camera"]).mag.agg(["median", "size", "std"]); b = b[b["size"] >= 60]
    inside = max((np.ptp(v["median"]) for _, v in b.groupby("camera") if len(v) > 1), default=np.nan)
    print(f"  G {M[sid]:.2f}  cameras {len(a)}: {np.ptp(a['median']):.3f}   field x camera {len(b)}: {np.ptp(b['median']):.3f}   largest within one camera {inside:.3f}   error {np.median(b['std'] / np.sqrt(b['size'])):.4f}")
