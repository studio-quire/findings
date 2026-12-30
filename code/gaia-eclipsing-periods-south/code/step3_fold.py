"""For my own eyes: step 3's development stars, ASAS-SN's visits and Gaia's readings folded at the found period and at
the truth (OGLE's or TESS's), one cycle each: points, and medians in 50 bins. As step2_fold.py, with ASAS-SN for ZTF.

  runs/venv-sky/Scripts/python.exe -I sky/step3_fold.py SKY OUT.png wrong|ID,ID,...     (from the repo root)
      SKY: disk, tess, bulge or bright (step3_dev.py's skies); `wrong`: the answers wrong even up to two that had
      p_two over 0.8 or came by witness (step3_dev.py's section 7)

ASAS-SN's colours are its groups (camera and band). Rowen (Claude Opus 5.5), 2026-12-28."""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[2])                   # before step3_dev moves to runs/sky
import step3_dev as SD                               # chdir runs/sky
from asassn_read import read as read_asassn
from step3_run import gaia_for


def show(a, t, y, c, P, t0, title):
    ph = ((t - t0) / P) % 1; a.scatter(ph, y, s=3, c=c, alpha=.5, lw=0); b = np.floor(ph * 50).astype(int)
    md = np.array([np.median(y[b == i]) if (b == i).sum() > 2 else np.nan for i in range(50)])
    a.plot((np.arange(50) + .5) / 50, md, "k-", lw=1)
    lim = np.nanpercentile(y, [1, 99.5]) if len(y) else (0, 1)
    a.set_ylim(lim[1] + .05, lim[0] - .05); a.set_xlim(0, 1); a.set_title(title, fontsize=8); a.tick_params(labelsize=6)


def main():
    sky, which = sys.argv[1], sys.argv[3]
    D = SD.load(sky)
    if which == "wrong":
        S = D[D.route.isin(["witness", "joint"]) & ~D.two & ((D.p_two > .8) | (D.route == "witness"))]
    else:
        S = D[D.source_id.isin([int(x) for x in which.split(",")])]
    S = S[S.period.notna()]
    if not len(S):
        sys.exit("no such stars with an answer")
    G, _ = gaia_for(list(S.source_id))
    f, ax = plt.subplots(len(S), 4, figsize=(17, 2.3 * len(S)), squeeze=False)
    pal = np.array(plt.get_cmap("tab10").colors)
    for row, r in zip(ax, S.itertuples()):
        csv = f"asassn/v3/{r.source_id}.csv"
        z = read_asassn(csv)[0] if os.path.exists(csv) else None
        tz, yz, cz = (z[:, 0] - 2455197.5, z[:, 1], pal[z[:, 3].astype(int) % 10]) if z is not None else (np.zeros(0),) * 3
        g = G.get(int(r.source_id))
        tg, yg, cg = (g[:, 0], g[:, 1], np.array(["tab:gray", "tab:blue", "tab:red"])[g[:, 3].astype(int)]) if g is not None else (np.zeros(0),) * 3
        for k, (P, lab) in enumerate(((r.period, "found"), (r.truth, "truth"))):
            t0 = r.t0 if lab == "found" else 0.
            head = f"{sky} {r.source_id} G {r.g_mag:.1f} {r.route}" + (f" ({r.kind})" if r.kind else "")
            show(row[k], tz, yz, cz, P, t0, f"{head}: ASAS-SN at {lab} {P:.5f} d" + (f" (x{r.period / r.truth:.4f}, {r.detail}, p_two {r.p_two:.2f})" if lab == "found" else ""))
            show(row[k + 2], tg, yg, cg, P, t0, f"Gaia at {lab} {P:.5f} d; Gaia's word {r.word}")
    plt.tight_layout(); plt.savefig(OUT, dpi=70); print(OUT, len(S), "stars")


if __name__ == "__main__":
    main()
