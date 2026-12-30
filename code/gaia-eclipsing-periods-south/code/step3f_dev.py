"""3a-flux's development reading (design-step3f.md, draft 2 > Development): what the development run says, set by set, and
what draft 2's three rules decide (the fallback to (iii), the odds, the ratio guard). Reads the run's files and writes
nothing; the decisions are taken after Fable's look at this reading, then frozen.

  runs/venv-sky/Scripts/python.exe -I sky/step3f_dev.py      (from the repo root; step3f_dev_job.py runs it at the end into
                                                             runs/sky/step3f/dev-reading.txt; a partial run reads too)
Sets (never pooled except where a rule says so):
  disk   dev_disk_f: OGLE's northern disk, truth OGLE's period (exact). Decides.
  north  north3f_dev: step 2's stars off the plane, truth ZTF's own period (up to two judged; exact shown). Decides.
  bulge  dev_bulge_f; css dev_css_f (Catalina); out dev_out_f (ASAS-SN's own catalogue): shown, deciding nothing.
Answers (rule (ii)): every `witness` answer, and `joint` answers that agree with ASAS-SN's own period up to two on a star
that isn't a heavy blend (a_excess over 1.5). Wrong answers are raw (no excuses in development).
Rowen (Claude Opus 5.5), 2026-12-30, written before the development run had a row."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import glob, json
import numpy as np, pandas as pd
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step3_dev import score, detail, latitude
from step2_run import features1, expit, CAP1
from asassn_read import visits

SETS = {"disk": ("dev_disk_f", "ogle_period"), "north": ("north3f_dev", "ztf_period"), "bulge": ("dev_bulge_f", "ogle_period"),
        "css": ("dev_css_f", "css_period"), "out": ("dev_out_f", "asassn_period")}
DECIDE = ("disk", "north")
BLEND = 1.5
RATIOS = ("1/3", "3/1", "2/3", "3/2")
TWO = ["right", "half", "double"]
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)
O = json.load(open("step2/odds-test.json"))


def crowding(sid):
    p = f"asassn/v3/{sid}.json"
    if not os.path.exists(p):
        return np.nan
    j = json.load(open(p, encoding="utf-8")); c = j.get("crowding") or {}
    ap = [a for a in c.get("apertures", []) if a.get("radius_pix") == j.get("default_aperture")] or c.get("apertures", [])
    return float(ap[0]["percent"]) if ap and ap[0].get("percent") is not None else np.nan


def own_sn(sid, excess):
    """A g visit's signal to noise at the star's level (median flux over median error), times the star's own share of
    the aperture's light (10^(-0.4 excess) for a positive excess): Fable's measure of what the search has to work with."""
    p = f"asassn/v3/{sid}.csv"
    if not os.path.exists(p):
        return np.nan
    v = visits(pd.read_csv(p, comment="#")); v = v[v.band == "g"]
    if not len(v):
        return np.nan
    sn = np.median([np.median(g.f) / np.median(g.e) for _, g in v.groupby("camera") if np.median(g.f) > 0] or [np.nan])
    return sn * (10 ** (-.4 * excess) if np.isfinite(excess) and excess > 0 else 1.)


def one_dip(D):
    """3a's rule (step3_public.py): one dip a cycle where the second sits within 0.05 of a cycle of the first, or within
    twice their widths; here from the run's own columns (gap, sigma1, sigma2), so that the frozen odds can use it."""
    g = pd.to_numeric(D.gap, errors="coerce") if "gap" in D else pd.Series(np.nan, D.index)
    s1 = pd.to_numeric(D.sigma1, errors="coerce") if "sigma1" in D else pd.Series(np.nan, D.index)
    s2 = pd.to_numeric(D.sigma2, errors="coerce") if "sigma2" in D else pd.Series(np.nan, D.index)
    sep = np.minimum(g, 1 - g)
    return ((sep < .05) | (sep < 2 * (s1 + s2))).fillna(False).to_numpy()


def read(path):
    return pd.read_parquet(path) if os.path.exists(path) else pd.DataFrame(dict(source_id=np.array([], np.int64)))


def load(key):
    name, tcol = SETS[key]
    K = pd.read_parquet(f"step3f/{name}.parquet")
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec", "period"]).rename(columns={"period": "dr4_period"})
    K = K[["source_id", "g_mag", tcol]].rename(columns={tcol: "truth"}).merge(T, on="source_id", how="left")
    K["b"] = np.abs(latitude(K.ra, K.dec))
    D = K.merge(read(f"step3f/run-{name}.parquet"), on="source_id", how="left")
    M = read(f"step3f/run3a-{name}.parquet"); G = read(f"step3f/gaia-{name}.parquet"); W = read(f"step3f/wide-{name}.parquet")
    D = D.merge(M[[c for c in ("source_id", "route", "period", "ztf_period") if c in M]].rename(
        columns={"route": "m_route", "period": "m_period", "ztf_period": "m_ztf_period"}), on="source_id", how="left")
    D = D.merge(G[[c for c in ("source_id", "period") if c in G]].rename(columns={"period": "g_period"}), on="source_id", how="left")
    D = D.merge(W[[c for c in ("source_id", "wide_period") if c in W]], on="source_id", how="left")
    for c in ("route", "m_route", "word"):
        D[c] = D[c] if c in D else np.nan
    for c in ("period", "ztf_period", "m_period", "m_ztf_period", "g_period", "wide_period", "a_excess", "a_med_g", "a_kept", "share",
              "depth1", "depth2", "depth1_error", "depth2_error"):
        D[c] = pd.to_numeric(D[c], errors="coerce") if c in D else np.nan
    ex = True
    D["got"], D["a_got"], D["m_got"], D["ma_got"], D["g_got"], D["w_got"] = (
        score(D[c], D.truth, ex) for c in ("period", "ztf_period", "m_period", "m_ztf_period", "g_period", "wide_period"))
    D["detail"] = [detail(p, t, ex) for p, t in zip(D.period, D.truth)]
    D["agrees"] = [score(np.array([p]), np.array([z]), ex)[0] in TWO if np.isfinite(p) and np.isfinite(z) else False
                   for p, z in zip(D.period, D.ztf_period)]
    heavy = D.a_excess > BLEND
    D["kind"] = np.select([D.route == "witness", (D.route == "joint") & D.agrees & ~heavy, (D.route == "joint") & D.agrees & heavy,
                           D.route == "joint"], ["witness", "joint agreeing", "joint agreeing, heavy blend", "joint differing"], "none")
    D["answer"] = D.kind.isin(["witness", "joint agreeing"])
    m_agrees = pd.Series([score(np.array([p]), np.array([z]), ex)[0] in TWO if np.isfinite(p) and np.isfinite(z) else False
                          for p, z in zip(D.m_period, D.m_ztf_period)], index=D.index)
    D["m_answer"] = (D.m_route == "witness") | ((D.m_route == "joint") & m_agrees & ~heavy)
    D["crowd"] = [crowding(s) for s in D.source_id]
    D["own_sn"] = [own_sn(s, e) for s, e in zip(D.source_id, D.a_excess)]
    D["has_curve"] = D.a_kept.fillna(0) > 0
    ok = D.answer.to_numpy()
    D["p_two"] = np.where(D.kind == "witness", .98, np.where(D.kind == "joint agreeing", .97, np.nan))
    D["p_right"] = np.nan
    if ok.any():
        D.loc[ok, "p_right"] = D.p_two[ok] * np.minimum(expit(features1(D[ok]) @ np.array(O["share"])), CAP1)
    D["one_dip"] = one_dip(D)
    D.loc[ok & D.one_dip.to_numpy(), "p_right"] = np.minimum(D.p_right, D.p_two / 2)[ok & D.one_dip.to_numpy()]
    D["set"] = key
    return D


def line(v, col="got"):
    a = v[v[col] != ""]
    return f"{len(a):4d}  up to two {a[col].isin(TWO).sum():4d} ({a[col].isin(TWO).mean() if len(a) else np.nan:.3f})  exact {(a[col] == 'right').sum():4d}"


def thirds(v, said, found, label):
    """Stated against found in thirds by stated odds, ties kept together; off past 5 points and 2 standard errors
    (an exact binomial under 20 stars) is a rejection."""
    v = v.sort_values(said); n = len(v)
    if n < 3:
        print(f"  {label}: {n} stars, no thirds"); return False
    cuts = sorted(set(v[said].iloc[int(n * k / 3)] for k in (1, 2)))       # as step3f_test.thirds: tied cuts merge, so
    grp = np.digitize(v[said].to_numpy(), cuts)                               # a pile at the cap is a group of its own
    rej = False
    for g in sorted(set(grp)):
        u = v[grp == g]; s, f = u[said].mean(), u[found].mean(); m = len(u); k = int(u[found].sum())
        if m < 20:
            p = min(binom.cdf(k, m, s), 1 - binom.cdf(k - 1, m, s)) * 2; off = abs(f - s) > .05 and p < .0455
        else:
            se = np.sqrt(s * (1 - s) / m); off = abs(f - s) > .05 and abs(f - s) > 2 * se
        rej |= off
        print(f"  {label} group {g}: {m:3d} stars, said {s:.3f}, found {f:.3f}{'  OFF' if off else ''}")
    return rej


def main():
    D = pd.concat([load(k) for k in SETS], ignore_index=True)
    print("3a-flux development reading,", pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"))
    print("\n== Coverage and routes (flux reader)")
    print(D.groupby("set").agg(stars=("source_id", "size"), run=("route", lambda s: s.notna().sum()), curve=("has_curve", "sum"))
          .join(pd.crosstab(D.set, D.kind)).to_string())
    print("\n== Answers, raw, by set (rule (ii); Gaia alone and 3a's reader on the same stars)")
    for k in SETS:
        v = D[D.set == k]
        print(f"[{k}]  witness {line(v[v.kind == 'witness'])}")
        print(f"[{k}]  joint agreeing {line(v[v.kind == 'joint agreeing'])}   heavy-blend agreeing (apart) {line(v[v.kind == 'joint agreeing, heavy blend'])}")
        print(f"[{k}]  joint differing (apart) {line(v[v.kind == 'joint differing'])}")
        print(f"[{k}]  rule (ii) answers {line(v[v.answer])}   | 3a's reader, rule (ii) {line(v[v.m_answer], 'm_got')}")
        print(f"[{k}]  ASAS-SN alone: flux {line(v[v.has_curve], 'a_got')}   3a's {line(v[v.has_curve], 'ma_got')}")
        print(f"[{k}]  Gaia alone on all {line(v, 'g_got')}   on rule (ii)'s answers {line(v[v.answer], 'g_got')}   on the rest {line(v[~v.answer], 'g_got')}")
    E = D[D.set.isin(DECIDE)]
    print("\n== witness by band (disk and north; raw up to two, exact)")
    w = E[E.kind == "witness"].copy()
    for col, bins in (("own_sn", [0, 2.7, 4, 5.5, 7, 99]), ("a_med_g", [0, 16.5, 17, 17.5, 18, 99]), ("g_mag", [16, 16.5, 17.01]),
                      ("crowd", [-1, 20, 50, 101]), ("a_excess", [-9, 0.3, 0.75, 1.5, 9]), ("b", [0, 5, 10, 20, 91])):
        g = w.groupby(pd.cut(w[col], bins), observed=True).agg(n=("got", "size"), two=("got", lambda s: s.isin(TWO).mean()),
                                                               exact=("got", lambda s: (s == "right").mean()))
        print(f"  by {col}:", g.round(3).to_dict("index"))
    print("\n== The reader: rule (ii) answers by own signal to noise, flux against 3a's (disk and north)")
    for lo, hi in ((0, 2.7), (2.7, 4), (4, 5.5), (5.5, 7), (7, 99)):
        u = E[(E.own_sn >= lo) & (E.own_sn < hi)]
        print(f"  {lo}-{hi}: stars {len(u):3d}  flux answers {int(u.answer.sum()):3d} right {int((u.answer & u.got.isin(TWO)).sum()):3d}"
              f"   3a's answers {int(u.m_answer.sum()):3d} right {int((u.m_answer & u.m_got.isin(TWO)).sum()):3d}")
    print("\n== Rule 1, the fallback: agreeing joint answers outside the bulge (disk and north; draft 3)")
    j = E[E.kind == "joint agreeing"]; n, k = len(j), int(j.got.isin(TWO).sum()); miss = n - k
    verdict = ("FALL BACK to (iii): under 10 tried" if n < 10 else "FALL BACK to (iii): more than a tenth wrong" if miss > n / 10
               else "(ii) stands")
    print(f"  {n} agreeing joint answers, {k} right up to two, {miss} wrong (the fallback needs more than {n // 10} wrong) -> {verdict}")
    for key in DECIDE:
        u = j[j.set == key]; print(f"    {key}: {len(u)} agreeing, {int(u.got.isin(TWO).sum())} right up to two")
    print("\n== Rule 2, the odds (outside the bulge)")
    wd = E[(E.kind == "witness") & (E.set == "disk")].assign(exact=lambda x: x.got == "right")
    r1 = thirds(wd, "p_right", "exact", "witness P(right), disk")
    jd = E[E.kind == "joint agreeing"].assign(two=lambda x: x.got.isin(TWO))
    r2 = thirds(jd, "p_two", "two", "agreeing joint P(up to two), disk and north")
    jr = jd[jd.set == "disk"].assign(exact=lambda x: x.got == "right")
    r3 = thirds(jr, "p_right", "exact", "agreeing joint P(right), disk") if len(jr) >= 10 else False
    if len(jr) < 10:
        print(f"  agreeing joint P(right), disk: {len(jr)} stars, under 10: carried unchecked (the page says so)")
    print(f"  -> witness P(right): {'REFIT the level' if r1 else 'carried'}; agreeing joint P(up to two): {'REFIT' if r2 else 'carried'};"
          f" agreeing joint P(right): {'REFIT' if r3 else 'carried'}")
    wn = E[(E.kind == "witness") & (E.set == "north")]
    print(f"  shown: witness P(right) on north (ZTF's exact choice, itself about 0.9): said {wn.p_right.mean():.3f}, found {(wn.got == 'right').mean():.3f} on {len(wn)}")
    print("\n== Rule 3, the ratio guard (witness answers outside the bulge)")
    ww = E[E.kind == "witness"]
    ratio = ww[ww.detail.isin(RATIOS)]; mended = ratio[ratio.w_got.isin(TWO)]
    lost = ww[ww.got.isin(TWO) & (ww.w_got != "") & ~ww.w_got.isin(TWO)]
    adopt = len(mended) >= 2 and len(lost) <= 1
    print(f"  witness answers at 1/3, 3, 2/3 or 3/2 of the truth: {len(ratio)} ({ratio.detail.value_counts().to_dict()}); the wide settle mends {len(mended)};"
          f" right answers it loses: {len(lost)} -> {'ADOPT the wide settle' if adopt else 'not adopted (a printed flag)'}")
    print(f"  wide settle differs from the answer up to two on {int((ww.w_got.isin(TWO) != ww.got.isin(TWO)).sum())} of {len(ww)}")
    seen = ww[ww.detail.isin(["4/3", "3/4"])]
    print(f"  ratios seen outside the wide family (4/3, 3/4): {len(seen)} {seen.detail.value_counts().to_dict()}")
    if len(lost):
        print("  right answers the wide settle would lose (on north each is looked at before it counts: ZTF's own ratio?):")
        print(lost[["set", "source_id", "period", "wide_period", "truth", "detail", "word"]].round(5).to_string(index=False))
    print("\n== Shown: every wrong answer of rule (ii), all sets")
    bad = D[D.answer & ~D.got.isin(TWO)]
    print(bad[["set", "source_id", "g_mag", "kind", "period", "truth", "detail", "ztf_period", "word", "a_excess", "crowd", "own_sn", "b"]].round(4).to_string(index=False) if len(bad) else "  none")
    print("\n== Shown: P(right) by a_excess (disk witness)")
    print(wd.groupby(pd.cut(wd.a_excess, [-9, 0.3, 0.75, 1.5, 9]), observed=True).agg(n=("exact", "size"), said=("p_right", "mean"), found=("exact", "mean")).round(3).to_string())
    print("\n== Shown: depths (rule (ii) answers right exactly, disk and north): deeper dip by Gaia readings inside, by own share")
    a = E[E.answer & (E.got == "right")].copy(); a["own"] = 10 ** (-.4 * a.a_excess.clip(lower=0))
    print(a.groupby(pd.cut(a.own, [0, .5, .8, 1.01]), observed=True).agg(n=("own", "size"), depth=("depth1", "median")).round(3).to_string())


if __name__ == "__main__":
    main()
