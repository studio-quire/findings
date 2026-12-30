"""Step 3a's reader: an ASAS-SN Sky Patrol V3 light curve (CSV, reduced-image photometry, as asassn_v3.py fetches it) into
the array step 2's search takes for ZTF (ztf/ID.npz's 'a': time as full BJD, magnitude about the group's level, error,
group, colour), so newp.join's ZTF branch reads ASAS-SN unchanged (design-step3.md, 3a > The reader).

- Every row with quality 0, whatever `detected` says: from G 15 on the readings under a frame's 5 sigma limit are the ones
  in eclipse, and their fluxes are real (both reviews of draft 1). Quality 0 also leaves out saturated pixels (bit 0x2).
- Each visit (one camera and band, exposures within ten minutes of the visit's first) averaged in flux by inverse
  variance; a visit under 2 sigma dropped. Only then magnitudes, about the group's median flux: m = -2.5 log10(f / med),
  error 1.0857 sigma / f. (newp.group drops errors of 0.4 mag and more, so the search sees visits over about 2.7 sigma.)
- A group (camera and band) is kept with at least MIN_GROUP visits under 0.4 mag error, so newp.group can never empty one;
  colour 0 (blue) for V and g alike. Times BJD in TDB, as V3 gives them.
- Per star: rows, quality-0 rows, visits kept, groups, V3's catalogue g (header `object`), the median measured g, and
  `excess` = catalogue g less measured g (other stars' light in the aperture shows as a positive excess).

  runs/venv-sky/Scripts/python.exe -I sky/asassn_read.py IN_DIR OUT_DIR [--ids FILE]    -> OUT_DIR/ID.npz, OUT_DIR/summary.csv

Rowen (Claude Opus 5.5), 2026-12-28."""
import argparse, glob, json, os, sys
import numpy as np, pandas as pd

STEP = 10 / 1440          # ten minutes, as newp.nights
MIN_SN = 2.0
MIN_GROUP = 20
MAX_ERR = 0.4


def header(path):
    for line in open(path, encoding="utf-8"):
        if not line.startswith("#"):
            break
        if line.startswith("# object:"):
            return json.loads(line.split("object:", 1)[1])
    return {}


def visits(d):
    """Quality-0 rows of one star -> per-visit (t, f, e, camera, band), by inverse variance, in flux."""
    q = d[(d.quality == 0) & np.isfinite(d.flux) & np.isfinite(d.flux_err) & (d.flux_err > 0)]
    out = []
    for (cam, band), g in q.groupby(["camera", "band"], sort=True):
        g = g.sort_values("bjd")
        t, f, e = g.bjd.to_numpy(), g.flux.to_numpy(), g.flux_err.to_numpy()
        k = np.zeros(len(t), int); first = t[0] if len(t) else 0
        for i in range(1, len(t)):
            new = t[i] - first > STEP
            k[i] = k[i - 1] + new
            first = t[i] if new else first
        w = 1 / e ** 2
        W = np.bincount(k, w); F = np.bincount(k, w * f) / W; T = np.bincount(k, w * t) / W; E = 1 / np.sqrt(W)
        out.append(pd.DataFrame(dict(t=T, f=F, e=E, camera=cam, band=band)))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["t", "f", "e", "camera", "band"])


def read(path):
    """One V3 CSV -> (array for newp in ZTF's form, or None; the star's numbers)."""
    d = pd.read_csv(path, comment="#")
    obj = header(path)
    v = visits(d)
    info = dict(rows=len(d), q0=int((d.quality == 0).sum()), visits=len(v), cat_g=obj.get("mag"), star_id=obj.get("star_id"))
    v = v[v.f / v.e >= MIN_SN]
    parts, groups = [], 0
    for (cam, band), g in v.groupby(["camera", "band"], sort=True):
        med = np.median(g.f)
        if med <= 0:
            continue
        m = -2.5 * np.log10(g.f / med); err = 1.0857 * g.e / g.f
        if int((err < MAX_ERR).sum()) < MIN_GROUP:
            continue
        parts.append(np.c_[g.t, m, err, np.full(len(g), groups), np.zeros(len(g))]); groups += 1
    a = np.concatenate(parts) if parts else None
    gq = d[(d.quality == 0) & (d.band == "g") & (d.flux > 0)]
    med_g = float(np.median(-2.5 * np.log10(gq.flux) + 16.4)) if len(gq) else np.nan   # mJy -> AB mag (3631 Jy zero point)
    info.update(kept=0 if a is None else len(a), groups=groups, med_g=round(med_g, 3),
                excess=round(info["cat_g"] - med_g, 3) if info["cat_g"] is not None and np.isfinite(med_g) else np.nan)
    return a, info


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--ids"); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(a.inp, "*.csv")))
    if a.ids:
        want = {l.strip() for l in open(a.ids) if l.strip()}
        files = [f for f in files if os.path.basename(f)[:-4] in want]
    rows = []
    for f in files:
        sid = int(os.path.basename(f)[:-4])
        arr, info = read(f)
        if arr is not None:
            np.savez_compressed(os.path.join(a.out, f"{sid}.npz"), a=arr)
        rows.append(dict(source_id=sid, **info))
    s = pd.DataFrame(rows); s.to_csv(os.path.join(a.out, "summary.csv"), index=False)
    print(len(s), "stars;", int((s.kept > 0).sum()), "with a curve; visits kept median", s.kept.median())


if __name__ == "__main__":
    main()
