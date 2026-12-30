"""Step 3a's path (design-step3.md, draft 4): step 2's frozen `star()` and `odds()` (step2_run.py), with ASAS-SN V3's
visits (asassn_read.py, in ZTF's array form) where ZTF's readings were, and two changes decided on the development stars
(draft 4, 12-28): Gaia's yes makes a `witness` answer at any period (step 2's 20-day limit is lifted), and `answer3`
says which rows are 3a's answers at all. No brightness cut: the 60-visit floor decides.
Gaia's readings from whichever folder under runs/sky/lc holds the star first (ESA's step 2 and rest folders, then V3's
copies, the same reading for reading), never two copies at once.

  runs/venv-sky/Scripts/python.exe -I sky/step3_run.py SET [workers] [--gaia-alone]
      SET: dev_tess, dev_disk, dev_bulge, dev_bright, test3, bulge3, tess3, agree3, css3, solve3a (runs/sky/step3/SET.ids)
      -> runs/sky/step3/run-SET.parquet (or gaia-SET.parquet with --gaia-alone: step 2's path with no second telescope,
         the baseline column). Resumable; stars whose curves or readings aren't in yet are left and counted.
  runs/venv-sky/Scripts/python.exe -I sky/step3_run.py odds SET     the carried odds (step2/odds-test.json) on a run's rows
      (step3/odds.json carries them unchanged: shift 0, cap 0.97 in both skies; a change there would have to come here too)

Run from the repo root as a CPU share job. Rowen (Claude Opus 5.5), 2026-12-28."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import glob, json, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SKY = os.path.join(os.path.dirname(HERE), "runs", "sky")
os.chdir(SKY)                                  # step 2's code reads its tables relative to runs/sky
import step2_run as S2
# Lifted for ASAS-SN (draft 4): step 2's 20-day limit was ZTF's (its own fits at 3/2 of a long period passed Gaia's
# witness 46% of the time); of 20 development stars with Gaia's yes at an ASAS-SN period of 20 d or more, `witness`
# gets 19 right up to two and `joint` 15. Set at the top level: the pool's workers are spawned and import this module
# afresh, so a value set inside main() would never reach star().
S2.LONG = float("inf")
from step2_known import prior
from asassn_read import read as read_asassn
from load import BANDS

CURVES = "asassn/v3"
BLEND = 1.5        # mag of `a_excess`: past it, three quarters of the aperture's light is another star's
LC_ORDER = ["lc/step2", "lc/step2-test", "lc/step2-tess", "lc/step2-outside", "lc/step2-css", "lc/step2-agree",
            "lc/step2-solve", "lc/step2-sure", "lc/ogle", "lc/tess", "lc/rest", "lc/v3"]


def gaia_for(ids):
    """{source_id: (t, mag, err, band)} as load.load makes it, each star from the first folder (LC_ORDER) that holds it."""
    want, got, out = set(ids), set(), {}
    folders = LC_ORDER + sorted(set(glob.glob("lc/*")) - set(LC_ORDER))
    for folder in folders:
        need = want - got
        if not need:
            break
        rows = []
        for f in sorted(glob.glob(os.path.join(folder, "part-*.csv"))):
            try:
                d = pd.read_csv(f)
            except Exception:
                continue
            if d.source_id.dtype != np.int64:
                continue
            rows.append(d[d.source_id.isin(need)])
        if not rows:
            continue
        D = pd.concat(rows, ignore_index=True)
        for sid, d in D.groupby("source_id"):
            P = []
            for k, b in enumerate(BANDS):
                t, fl, e = (d[f"{b}_{c}"].to_numpy(float) for c in ("obs_time", "flux", "flux_error"))
                ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(e) & (fl > 0) & (e > 0)
                if ok.sum() < 5:
                    continue
                m = -2.5 * np.log10(fl[ok]); P.append(np.c_[t[ok], m - np.median(m), 1.0857 * e[ok] / fl[ok], np.full(ok.sum(), k)])
            if P:
                out[int(sid)] = np.concatenate(P)
            got.add(int(sid))
    return out, got


def asked_gaia():
    """Stars Gaia's readings were asked for and none came: V3's missing.txt; ESA's done.txt lists without a part row."""
    s = set()
    for f in glob.glob("lc/*/missing.txt") + glob.glob("lc/*/done.txt"):
        s |= {int(x) for x in open(f).read().split() if x.strip().isdigit()}
    return s


def main():
    name = sys.argv[1]; alone = "--gaia-alone" in sys.argv
    args = [a for a in sys.argv[2:] if not a.startswith("--")]; workers = int(args[0]) if args else 6
    out = f"step3/{'gaia' if alone else 'run'}-{name}.parquet"
    ids = [int(l) for l in open(f"step3/{name}.ids") if l.strip()]
    old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64)))
    have = set(old.source_id)
    G, got = gaia_for([i for i in ids if i not in have]); asked = asked_gaia() | got
    unmatched = {int(l.split()[0]) for l in open(f"{CURVES}/unmatched.txt")} if os.path.exists(f"{CURVES}/unmatched.txt") else set()
    R = prior(); J, left, info = [], 0, {}
    for i in ids:
        if i in have:
            continue
        csv = f"{CURVES}/{i}.csv"
        if i not in asked or (not alone and not (os.path.exists(csv) or i in unmatched)):
            left += 1; continue
        z = None
        if not alone and os.path.exists(csv):
            z, inf = read_asassn(csv); info[i] = inf
        J.append((i, z, G.get(i), R))
    print(time.strftime("%m-%d %H:%M"), name, "gaia alone" if alone else "asas-sn + gaia", len(ids), "stars,", len(have), "done,",
          len(J), "to do now,", left, "not fetched yet", flush=True)
    new, t = [], time.time()

    def keep():
        D = pd.concat([old, pd.DataFrame(new)], ignore_index=True)
        D.to_parquet(out + ".tmp", index=False); os.replace(out + ".tmp", out); return D

    with Pool(workers) as p:
        for k, r in enumerate(p.imap_unordered(S2.star, J)):
            r.update({f"a_{k}": v for k, v in info.get(r["source_id"], {}).items()}); new.append(r)
            if k % 200 == 199:
                keep(); print(k + 1, f"{(time.time() - t) / (k + 1):.2f} s each", flush=True)
    D = keep() if new else old
    print(time.strftime("%m-%d %H:%M"), "done:", D.route.value_counts().to_dict() if len(D) else 0, flush=True)


def answer3(D):
    """Which rows are 3a's answers (design draft 4): every `witness` answer; and a `joint` answer only where ASAS-SN gave
    an answer of its own (`ztf_period`) and the star isn't a heavy blend (`a_excess` over BLEND) that Gaia didn't say yes
    to. The rest rest on Gaia's readings alone (no curve, under 60 visits), for which step 2's `joint` odds are 16-17
    points high on the development stars, or on ASAS-SN light that is mostly another star's (`joint` right 5 of 24 there,
    Gaia alone 12): their answers are part 5's, and the tests list them apart."""
    col = lambda c: D[c] if c in D else pd.Series(np.nan, D.index)
    w = D.route == "witness"
    heavy = (pd.to_numeric(col("a_excess"), errors="coerce") > BLEND) & (col("word") != "yes")
    j = (D.route == "joint") & col("ztf_period").notna() & ~heavy
    return (w | j).to_numpy()


def carried_odds(name):
    D = pd.read_parquet(f"step3/run-{name}.parquet")
    O = json.load(open("step2/odds-test.json"))
    ok = D.route.isin(["witness", "joint"])
    two, right = S2.odds(D[ok], O)
    D.loc[ok, "p_two"] = two; D.loc[ok, "p_right"] = right
    D.to_parquet(f"step3/run-{name}.parquet", index=False)
    print(name, D.route.value_counts().to_dict(), "p_two mean by route:", D.groupby("route").p_two.mean().round(3).to_dict())


if __name__ == "__main__":
    if sys.argv[1] == "odds":
        carried_odds(sys.argv[2])
    else:
        main()
