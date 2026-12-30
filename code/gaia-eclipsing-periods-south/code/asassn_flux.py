"""3a-flux's reader (design-step3f.md): an ASAS-SN Sky Patrol V3 light curve into the array step 2's search takes for ZTF
(time as full BJD, brightness about the group's level with faint positive, error, group, colour), read in linear flux.
3a's reader (asassn_read.py, frozen with 3a) is the pattern; two things differ, both because at G 16-17 a visit is at 3 to
8 sigma and a cut on a visit's own flux removes the visits in eclipse first:
- no visit is dropped for its own signal to noise (3a dropped visits under 2 sigma, then newp.group dropped magnitude
  errors over 0.4, i.e. visits under about 2.7 sigma of their own flux);
- the visits are y = -1.0857 (f / med - 1) about each group's median flux, error 1.0857 sigma / med: to first order the
  magnitude, with negative fluxes kept and an error that doesn't grow as the star dims (deep dips read shallower: 0.3 mag
  as 0.26, 1.0 as 0.65).
Visits with an error of 0.4 or more in these units (noise over 37% of the star's level: bad nights) are dropped here, not
left for newp.group, so that the 60- and 200-visit floors count visits the search sees (Opus 5.6's review). A group
(camera and band) is kept with at least 20 such visits; colour 0 for V and g; times BJD in TDB as V3 gives them.
Per star, as 3a's: rows, quality-0 rows, visits, groups, V3's catalogue g, the median measured g, `excess`.

  from asassn_flux import read        (read(path) -> (array or None, info)); the CLI is asassn_read.py's:
  runs/venv-sky/Scripts/python.exe -I sky/asassn_flux.py IN_DIR OUT_DIR [--ids FILE]

Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asassn_read import visits, header, MIN_GROUP, MAX_ERR


def read(path):
    """One V3 CSV -> (array for newp in ZTF's form, or None; the star's numbers)."""
    d = pd.read_csv(path, comment="#")
    obj = header(path)
    v = visits(d)
    info = dict(rows=len(d), q0=int((d.quality == 0).sum()), visits=len(v), cat_g=obj.get("mag"), star_id=obj.get("star_id"))
    parts, groups = [], 0
    for (cam, band), g in v.groupby(["camera", "band"], sort=True):
        med = np.median(g.f)
        if med <= 0:
            continue
        y = -1.0857 * (g.f.to_numpy() / med - 1); err = 1.0857 * g.e.to_numpy() / med; ok = err < MAX_ERR
        if int(ok.sum()) < MIN_GROUP:
            continue
        parts.append(np.c_[g.t.to_numpy()[ok], y[ok], err[ok], np.full(int(ok.sum()), groups), np.zeros(int(ok.sum()))]); groups += 1
    a = np.concatenate(parts) if parts else None
    gq = d[(d.quality == 0) & (d.band == "g") & (d.flux > 0)]
    med_g = float(np.median(-2.5 * np.log10(gq.flux) + 16.4)) if len(gq) else np.nan   # mJy -> AB mag (3631 Jy zero point)
    info.update(kept=0 if a is None else len(a), groups=groups, med_g=round(med_g, 3),
                excess=round(info["cat_g"] - med_g, 3) if info["cat_g"] is not None and np.isfinite(med_g) else np.nan)
    return a, info


if __name__ == "__main__":
    import asassn_read
    asassn_read.read = read                     # the same CLI, this reader
    asassn_read.main()
