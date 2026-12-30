"""Step 2's Catalina slip, checked after publication (12-28; found by Opus 5.6's review of step 3's design): css/sss2017.tsv
was fetched with Cl=1..3, which in Drake et al. 2017's coding are RR Lyrae, not the eclipsing types of the 2014 list's
coding (1 EW, 2 EA, 3 beta Lyrae), so the southern list added no binary to step 2's `css` set. Here, with the 2017 list's
eclipsing classes (5 and 6, fetched by Opus 5.6 on 12-28, now runs/sky/css/sss2017-ecl.tsv): step2_draw2.py's own draw
on them (stars to solve, G 12.5 or fainter, within 2 arcsec, Catalina's period not Gaia's, half or twice it within a
quarter cycle over SPAN, not already in `outside` or `tess`), and then what step 2's published table answered for those.
Not a test (it comes after publication, and nothing was fixed beforehand): a look, said as one.

  runs/venv-sky/Scripts/python.exe -I sky/css2017_check.py        (from the repo root)

Rowen (Claude Opus 5.5), 2026-12-28."""
import os, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from truth26 import SPAN, arcsec, unit

ECL = "css/sss2017-ecl.tsv"   # classes 5 and 6, fetched by Opus 5.6 (its sss.py) on 12-28; under runs/sky, out of git


def read(path):
    A = pd.read_csv(path, sep="\t", comment="#", dtype=str, skip_blank_lines=True)
    A = A[A.CRTS.str.match(r"^J\d", na=False)].copy()
    h = A.RAJ2000.str.split(expand=True).astype(float); d = A.DEJ2000.str.split(expand=True)
    sgn = np.where(A.DEJ2000.str.strip().str.startswith("-"), -1, 1)
    return pd.DataFrame(dict(css_id=A.CRTS.str.strip(), css_ra=15 * (h[0] + h[1] / 60 + h[2] / 3600),
                             css_dec=sgn * (d[0].astype(float).abs() + d[1].astype(float) / 60 + d[2].astype(float) / 3600),
                             css_period=pd.to_numeric(A.Per, errors="coerce"), css_n=pd.to_numeric(A.N, errors="coerce"),
                             css_class=A.Cl.str.strip())).reset_index(drop=True)


def rel(found, other):
    f, f0 = 1 / found, 1 / other
    near = lambda k: np.abs(f - f0 * k) < .25 / SPAN
    return np.select([near(1), near(2), near(.5)], ["right", "half", "double"], "other")


def main():
    A = read(ECL)
    print(len(A), "stars in the 2017 list's classes 5 and 6; period quantiles 5/50/95%:",
          A.css_period.quantile([.05, .5, .95]).round(3).tolist(), "share over 1 d:", round((A.css_period > 1).mean(), 3),
          "classes:", A.css_class.value_counts().to_dict())
    old = read("css/sss2017.tsv")
    print(len(old), "in the file step 2 used (classes", old.css_class.value_counts().to_dict(), "); share over 1 d:",
          round((old.css_period > 1).mean(), 3))
    E = pd.read_parquet("step2/solve.parquet"); E = E[E.g_mag >= 12.5]
    taken = pd.concat([pd.read_parquet(f"step2/{t}.parquet").source_id for t in ("outside", "tess")])
    d, i = cKDTree(unit(A.css_ra, A.css_dec)).query(unit(E.ra, E.dec))
    C = pd.concat([E.reset_index(drop=True), A.iloc[i].reset_index(drop=True)], axis=1); C["sep"] = arcsec(d)
    C = C[C.sep < 2].copy(); C["css_rel"] = rel(C.period.to_numpy(), C.css_period.to_numpy())
    print(len(C), "stars to solve with one within 2 arcsec; Gaia's period beside Catalina's:", C.css_rel.value_counts().to_dict())
    X = C[(C.css_rel == "other") & ~C.source_id.isin(taken)].copy()
    S = pd.read_parquet("step2/css.parquet")
    print(len(X), "would have been drawn into `css`;", int(X.source_id.isin(set(S.source_id)).sum()), "of them already in it")
    ids17 = set(old.css_id) | set(A.css_id)
    print("of the", len(S), "stars `css` holds,", int(S.css_id.isin(ids17).sum()), "came from the 2017 list (by its ids)")
    T = pd.read_parquet("deposit2/gaia-dr4-eclipsing-periods.parquet")
    M = C[["source_id", "g_mag", "css_period", "css_class", "css_n", "sep", "css_rel"]].merge(
        T[["source_id", "period", "p_two", "p_right", "found_in", "gaia_says"]], on="source_id", how="left")
    M["found_rel"] = rel(M.period.to_numpy(), M.css_period.to_numpy())
    M["in_set"] = np.select([M.source_id.isin(pd.read_parquet(f"step2/{t}.parquet").source_id) for t in ("outside", "tess")],
                            ["outside", "tess"], "")
    M["would_draw"] = M.source_id.isin(X.source_id)
    pd.set_option("display.width", 250)
    print("\nThe 9, with what the published table answered (found_rel: its period beside Catalina's):")
    print(M.round(4).to_string(index=False))
    W = M[M.would_draw]
    print(f"\nOf the {len(W)} that would have joined `css`: {int((W.found_rel == 'right').sum())} right, "
          f"{int(W.found_rel.isin(['half', 'double']).sum())} half or double, {int((W.found_rel == 'other').sum())} other")
    return M


if __name__ == "__main__":
    main()
