"""Amounts and noise of the ASAS-SN V3 pilot curves (no period, no fold): what `quality 0 and detected 1` keeps,
how groups (field x band, camera x band) fall, how close the star sits to each frame's limit.
Run from the repo root: runs/venv-sky/Scripts/python.exe -I sky/review-step3-1228/fable/asassn_pilot.py [DIR]
Fable 5.2, 2026-12-28."""
import glob, os, sys
import numpy as np, pandas as pd
D = sys.argv[1] if len(sys.argv) > 1 else "runs/sky/asassn/pilot"
M = pd.read_parquet("runs/sky/rest/rest.parquet", columns=["source_id", "g_mag", "dec", "part"]).set_index("source_id")
mad = lambda x: 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan
rows = []
for f in sorted(glob.glob(D + "/*.csv")):
    sid = int(os.path.basename(f)[:-4]); d = pd.read_csv(f, comment="#")
    q = d[d.quality == 0]; det = q[q.detected == 1]; g = q[q.band == "g"]; gd = det[det.band == "g"]
    snr = g.flux / g.flux_err
    # epochs: runs of exposures within 10 minutes in one camera and band
    e = det.sort_values(["camera", "band", "bjd"]); new = (e.camera != e.camera.shift()) | (e.band != e.band.shift()) | (e.bjd.diff() > .007)
    grp = det.groupby(["camera", "band"]).size(); fgrp = det.groupby(["field", "band"]).size()
    rows.append(dict(id=sid, G=round(M.g_mag.get(sid, np.nan), 2), dec=round(M.dec.get(sid, np.nan), 1), n=len(d), q0=len(q), det=len(det),
        undet_share=round(1 - len(det) / max(len(q), 1), 3), epochs=int(new.sum()), cam_groups=len(grp), cam_groups20=int((grp >= 20).sum()), field_groups=len(fgrp),
        g_med=round(gd.mag.median(), 2), g_err=round(gd.mag_err.median(), 3), g_scatter=round(mad(gd.mag.to_numpy()), 3),
        lim_med=round(g.limit.median(), 2), lim10=round(g.limit.quantile(.1), 2),
        snr_med=round(snr.median(), 1),
        # share of good g frames on which the star, 0.3 / 0.75 mag fainter than its median, would be under the frame's 5 sigma limit
        lost_03=round(float((g.limit < gd.mag.median() + .3).mean()), 3), lost_075=round(float((g.limit < gd.mag.median() + .75).mean()), 3),
        bright_cut=round(float(((gd.mag - gd.mag.median()) < -5 * np.maximum(mad(gd.mag.to_numpy()), gd.mag_err)).mean()), 4),
        span_y=round((det.bjd.max() - det.bjd.min()) / 365.25, 1)))
R = pd.DataFrame(rows).sort_values("G"); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); print(R.to_string(index=False))
R.to_csv(os.path.join(os.path.dirname(__file__), "asassn_" + os.path.basename(D.rstrip("/")) + ".csv"), index=False)
