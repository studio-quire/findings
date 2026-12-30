"""Step 3a's sets (design-step3.md, draft 3), from catalogue columns only: nothing here reads a light curve, so drawing them
can't tune anything. Writes step3/SET.parquet and step3/SET.ids under runs/sky. Seeds fixed here, before any is searched.

Development, northern stars step 2 has spent (their truth seen there, never searched with ASAS-SN):
  dev_disk, dev_bulge  OGLE's stars north of -28, G < 16, whose Gaia period OGLE says is wrong (p_binary > 0.9,
                       p_other > 0.5; relation not 1/1, 1/2, 2/1 or alias), in the disk's fields and the bulge's
  dev_tess             step 2's `tess` set at G < 16 (TESS's period isn't Gaia's up to two; off OGLE's fields)
  dev_bright           100 at random (seed 2303) of the table stars brighter than G 12.5 with a TESS period, that are
                       neither stars to solve (step 2's or step 3's) nor in any of step 2's sets: the search at the
                       bright end, not the odds
Tests, in the south (searched only after the freeze):
  test3    OGLE's southern disk (dec -28 and south), G < 16, Gaia's period wrong by OGLE: judged
  bulge3   the same in the bulge's fields: shown, never judged (a measure of blending)
  tess3    step 3's stars to solve (south, or the bright north) under G 16 whose TESS period isn't Gaia's up to two
  agree3   like the ones to solve, but OGLE (southern disk, G < 16) or TESS (step 3's stars, G < 16) bears Gaia's
           period out, or half or twice it
  css3     step 3's stars with a Catalina 2017 eclipsing period (classes 5, 6) within 2" that isn't Gaia's up to two
           (all brightnesses; 3a judges those under G 16)
And the stars 3a runs on:
  solve3a  step 3's stars in the south under G 16, and the bright north
The Gaia pilot's 600 (rest.ids' first) are in no test set.

  runs/venv-sky/Scripts/python.exe -I sky/step3_draw.py          (from the repo root)

Rowen (Claude Opus 5.5), 2026-12-28."""
import os, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from truth26 import SPAN, arcsec, unit
from css2017_check import read as read_css, rel

WRONG_NOT = ["1/1", "1/2", "2/1", "alias"]; AGREE = ["1/1", "1/2", "2/1"]


def save(name, d, expect=None):
    os.makedirs("step3", exist_ok=True)
    d = d.reset_index(drop=True)
    d.to_parquet(f"step3/{name}.parquet", index=False)
    open(f"step3/{name}.ids", "w").write("".join(f"{i}\n" for i in d.source_id))
    G = d.g_mag if "g_mag" in d else pd.Series(dtype=float)
    print(f"{name:10s} {len(d):5d}" + (f"  (expected {expect})" if expect is not None else "")
          + (f"  G {G.min():.1f}-{G.max():.1f}" if len(G) else ""))


def main():
    T = pd.read_parquet("table-public.parquet")
    R = pd.read_parquet("rest/rest.parquet")
    pilot = set(int(l) for l in list(open("rest/rest.ids"))[:600])
    W = T[(T.p_binary > .9) & (T.p_other > .5)]
    O = W[(W.sky == "ogle") & W.ogle_id.notna()]
    disk, bulge = O.ogle_id.str.contains("-GD-"), O.ogle_id.str.contains("-BLG-")
    wrong = ~O.ogle_relation.isin(WRONG_NOT); agree = O.ogle_relation.isin(AGREE)
    north, south, bright16 = O.dec > -28, O.dec <= -28, O.g_mag < 16

    save("dev_disk", O[wrong & north & bright16 & disk], 277)
    save("dev_bulge", O[wrong & north & bright16 & bulge], 279)
    s2 = {t: pd.read_parquet(f"step2/{t}.parquet") for t in ("known", "test", "outside", "tess", "css", "agree")}
    save("dev_tess", s2["tess"][s2["tess"].g_mag < 16], 199)

    M = pd.read_parquet("tess/matched.parquet").drop_duplicates("source_id")
    in_s2 = set().union(*(set(d.source_id) for d in s2.values())) | set(pd.read_parquet("step2/solve.parquet").source_id)
    B = M[(M.g_mag < 12.5) & ~M.source_id.isin(set(R.source_id)) & ~M.source_id.isin(in_s2)]
    print(f"bright TESS stars to draw from: {len(B)} (expected 1,721); under G 10: {int((B.g_mag < 10).sum())}; "
          f"Gaia's period other than TESS's: {int((B.tess_rel == 'other').sum())}")
    save("dev_bright", B.sample(100, random_state=2303), 100)

    save("test3", O[wrong & south & bright16 & disk], 433)
    save("bulge3", O[wrong & south & bright16 & bulge], 299)

    three_a = R[((R.part == "south") & (R.g_mag < 16)) | (R.part == "bright north")]
    X = three_a.merge(M[["source_id", "tess_period", "tess_rel", "TIC"]], on="source_id")
    X = X[~X.source_id.isin(pilot)]
    save("tess3", X[X.tess_rel == "other"], 142)
    ag_o = O[agree & south & bright16 & disk].assign(truth="ogle")
    ag_t = X[X.tess_rel.isin(["right", "half", "double"])].assign(truth="tess")
    save("agree3", pd.concat([ag_o, ag_t], ignore_index=True), "116 + 30")

    A = read_css("css/sss2017-ecl.tsv")
    Rp = R.merge(T[["source_id", "ra", "dec", "period"]].rename(columns={"dec": "dec_t"}), on="source_id")
    Rp = Rp[Rp.ra.notna()].reset_index(drop=True)
    d, i = cKDTree(unit(A.css_ra, A.css_dec)).query(unit(Rp.ra, Rp.dec_t))
    C = pd.concat([Rp, A.iloc[i].reset_index(drop=True)], axis=1); C["sep"] = arcsec(d)
    C = C[C.sep < 2].copy(); C["css_rel"] = rel(C.period.to_numpy(), C.css_period.to_numpy())
    C = C[(C.css_rel == "other") & ~C.source_id.isin(pilot)]
    save("css3", C.drop(columns=["dec_t"]), "36 less 3 in the pilot")

    save("solve3a", three_a.sample(frac=1, random_state=2304), "2,081 + 735")


if __name__ == "__main__":
    main()
