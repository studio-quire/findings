"""OGLE's own I-band readings for part 5 (design-step3g.md, "OGLE's own mistakes"), one stage per call, from the repo root:

  dev     fetch the readings of development's misses in OGLE's sky that ogle_lc/ lacks (Gaia-alone answers on spent stars,
          `fit` rows and the agreeing set's, not DR4's own period); marker runs/sky/step3g/ogle-dev.txt          (net job)
  pools   fetch the readings of every pool star (judged and agreeing); marker step3g/ogle-pools.txt          (net job)
  excuse  step 2's excuse rule, part (a) only (rule (C) of 3a-flux), on those development misses: OGLE's own readings (40
          or more) fitted at the found orbit and at OGLE's period, its half and its double, each refitted; the lead of
          the found one over the best of the three (step2_test.lead), with its ratio to OGLE's period
          -> step3g/dev-excuse.parquet                                                                      (cpu job)

  python tools/share/runner.py submit --kind net --name step3g-ogle -- runs/venv-sky/Scripts/python.exe -I sky/step3g_ogle.py dev pools
  (12-30: dev ran 23:39-23:50; pools stopped at a 404 and ran again as job step3g-ogle-pools with curve3g)
  python tools/share/runner.py submit --kind cpu --name step3g-excuse -- runs/venv-sky/Scripts/python.exe -I sky/step3g_ogle.py excuse

Nothing here reads a pool star's answer: the pools' readings are the truth's own data, fetched so the scorer needn't wait on
OGLE's server after the freeze. `curve3g` is the readings part 5 uses (the scorer too): OGLE-IV's, as ogle_fold.curve gives
them (ogle_lc/); where OGLE-IV has none (404), OGLE-III's (ogle_lc3/): the bulge and disk collections keep OGLE-III's
photometry, 2001-2009, in phot_ogle3/ beside OGLE-IV's, and some stars have only those (OGLE-GD-ECL-000425); the Clouds'
OGLE-III photometry is in OGLE-III's own archive, OIII-CVS (OGLE-LMC-ECL-08363: in OGLE-IV's list, no OGLE-IV readings);
with neither, none (an empty file there, so such a star can't be excused). ogle_fold.py itself is left as it is: earlier
freezes fingerprint it. Rowen (Claude Opus 5.5), 2026-12-30; the Clouds' fallback 12-31 00:4x (part 5 refrozen for it)."""
import os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd

SETS = "step3g"


def curve3g(i):
    """OGLE's I-band readings of OGLE id i (hjd, mag about the median, error, 0, 2), OGLE-IV's or else OGLE-III's."""
    import io, urllib.error
    from ogle_fold import curve
    from flag_data import OGLE, call, patient
    if os.path.exists(f"ogle_lc/{i}.npy"):
        return curve(i)
    p3 = f"ogle_lc3/{i}.npy"
    if not os.path.exists(p3):
        r = i.split("-")[1].lower()
        disk = r in ("blg", "gd")
        four = f"{OGLE}{r}/ecl/{'phot_ogle4' if disk else 'phot'}/I/{i}.dat"
        three = f"{OGLE}{r}/ecl/phot_ogle3/I/{i}.dat" if disk else f"{OGLE.replace('ogle4/OCVS/', 'ogle3/OIII-CVS/')}{r}/ecl/phot/I/{i}.dat"
        def get(url):
            try:
                return call(url, timeout=60).read()
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                raise
        b = patient(lambda: get(four), i, tries=4)
        if b is not None:
            a = np.loadtxt(io.BytesIO(b), ndmin=2) if b.strip() else np.zeros((0, 3))
            os.makedirs("ogle_lc", exist_ok=True); np.save(f"ogle_lc/{i}.npy", a.astype(float)); time.sleep(.3)
            return curve(i)
        b = patient(lambda: get(three), i, tries=4); time.sleep(.3)
        a = np.loadtxt(io.BytesIO(b), ndmin=2) if b and b.strip() else np.zeros((0, 3))
        os.makedirs("ogle_lc3", exist_ok=True); np.save(p3, a.astype(float))
    a = np.load(p3)
    if not len(a):
        return np.zeros((0, 5))
    a = a[:, :3].copy(); a[:, 0] += 2450000 if a[0, 0] < 100000 else 0
    return np.c_[a[:, 0], a[:, 1] - np.median(a[:, 1]), a[:, 2], np.zeros(len(a)), np.full(len(a), 2)]


def phase_of(i):
    if not isinstance(i, str):
        return "none"
    if os.path.exists(f"ogle_lc/{i}.npy"):
        return "ogle4"
    p3 = f"ogle_lc3/{i}.npy"
    return ("ogle3" if len(np.load(p3)) else "none") if os.path.exists(p3) else "unfetched"


def ogle_ids():
    """source_id -> OGLE id for development's OGLE-sky sets."""
    parts = [pd.read_parquet(f"step2/scored-{n}.parquet", columns=["source_id", "ogle_id"]) for n in ("test", "known", "agree")]
    parts += [pd.read_parquet(f"step3/dev_{s}.parquet", columns=["source_id", "ogle_id"]) for s in ("disk", "bulge")]
    return pd.concat(parts).dropna().drop_duplicates("source_id").set_index("source_id").ogle_id


def dev_misses():
    import step3g_dev as G3                                       # chdirs to runs/sky
    D = G3.rows()
    m = (D.route == "joint") & ~D.dr4same & D.exact_truth & ~D.two & (D.fit | (D.setname == "agree"))
    M = D[m].copy(); M["ogle_id"] = M.source_id.map(ogle_ids())
    return M[["source_id", "setname", "ogle_id", "period", "truth", "dr4", "rel", "margin", "fit"]].reset_index(drop=True)


def fetch(ids, marker):
    ids = [i for i in ids if isinstance(i, str)]
    todo = [i for i in ids if not os.path.exists(f"ogle_lc/{i}.npy") and not os.path.exists(f"ogle_lc3/{i}.npy")]
    print(time.strftime("%m-%d %H:%M"), f"{len(ids)} stars, {len(todo)} to fetch", flush=True)
    for k, i in enumerate(todo, 1):
        curve3g(i)
        if k % 100 == 0:
            print(time.strftime("%m-%d %H:%M"), k, "fetched", flush=True)
    ph = pd.Series([phase_of(i) for i in ids]).value_counts().to_dict()
    print(time.strftime("%m-%d %H:%M"), "readings by phase:", ph, flush=True)
    with open(f"{SETS}/{marker}", "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M\n"))
    print(time.strftime("%m-%d %H:%M"), "done:", marker, flush=True)


def one(j):
    import newp as N
    from step2_test import lead
    sid, oid, found, known = j
    own = curve3g(oid)
    o = dict(source_id=sid, own_n=len(own), lead=np.nan)
    if len(own) >= 40:
        o["lead"] = float(lead(N.pack(N.join(None, own)), found, known)[0])
    return o


def excuse():
    from multiprocessing import Pool
    M = dev_misses()
    out = f"{SETS}/dev-excuse.parquet"
    done = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(columns=["source_id", "own_n", "lead"])
    todo = M[~M.source_id.isin(done.source_id) & M.ogle_id.notna()]
    print(time.strftime("%m-%d %H:%M"), f"{len(M)} misses, {len(todo)} to fit", flush=True)
    rows = [done]
    with Pool(6) as p:
        J = [(r.source_id, r.ogle_id, r.period, r.truth) for r in todo.itertuples()]
        got = []
        for k, o in enumerate(p.imap_unordered(one, J, chunksize=4), 1):
            got.append(o)
            if k % 100 == 0 or k == len(J):
                pd.concat(rows + [pd.DataFrame(got)], ignore_index=True).to_parquet(out, index=False)
                print(time.strftime("%m-%d %H:%M"), k, "fitted", flush=True)
    E = pd.read_parquet(out).merge(M, on="source_id", how="right")
    E["ratio"] = E.period / E.truth
    E.to_parquet(out, index=False)
    print(time.strftime("%m-%d %H:%M"), "done: excused (lead over 50, 40+ readings)", int((E.lead > 50).sum()), "of", len(E), flush=True)


def main():
    os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
    for what in sys.argv[1:]:                                     # stages in the order given: `dev pools` is one net job
        if what == "dev":
            fetch(dev_misses().ogle_id.tolist(), "ogle-dev.txt")
        elif what == "pools":
            ids = pd.concat([pd.read_parquet(f"{SETS}/pool_{p}.parquet", columns=["ogle_id"]) for p in ("disk", "clouds", "edge")]).ogle_id.tolist()
            fetch(ids, "ogle-pools.txt")
        elif what == "excuse":
            excuse()


if __name__ == "__main__":
    main()
