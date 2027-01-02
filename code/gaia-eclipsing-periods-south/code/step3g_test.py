"""Part 5's tests (design-step3g.md, draft 2 > The tests), scored once after the freeze (sky/step3g-frozen.sha256) on stars
nobody searched while part 5 was made. Written 2026-12-30 before any pool star was searched.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_test.py pool_disk pool_clouds pool_edge     THE TEST: criteria (1)-(3)
  runs/venv-sky/Scripts/python.exe -I sky/step3g_test.py test3 test3f agree3 | tess3 | css3      shown (seen in part)
  runs/venv-sky/Scripts/python.exe -I sky/step3g_test.py g5_s2test dev_disk ...                  development: a check that it runs
  (from the repo root) -> runs/sky/step3g/scored-NAMES.parquet (answers) and scored-NAMES-apart.parquet (DR4's own period, none)

Rows: step 2's frozen search with Gaia's readings alone (`step3_run.py SET --gaia-alone` -> step3/gaia-SET.parquet). An
answer is every `joint` row whose period isn't DR4's own up to two; those that are DR4's are set apart (`dr4same`), with
P(DR4's period right) beside them (shown). The odds are step3g_odds.py's with the frozen runs/sky/step3g/odds.json.
Truth: OGLE's period from the table (word() to a quarter cycle over 1,900 days); TESS's (tess3, within 0.5%: up to two
only) and Catalina's (css3, up to two only). Wrong means not the known period, its half or its double. A star is DR4-right
(`agreeing`) where OGLE's relation to Gaia's period is 1/1, 1/2 or 2/1 (the draw's own column); the other surveys' sets
by the same rule on their periods.
The excuse rule (rule (C), part (a) of step 2's): a miss on an OGLE star leaves the count where OGLE's own I-band readings
(40 or more; OGLE-IV's, or OGLE-III's where OGLE-IV has none: step3g_ogle.curve3g) fit the found orbit better than OGLE's period, its half and its double, each refitted, by more than 50
(step2_test.lead); every excused star is printed with its ratio to OGLE's period, and those at 3/2, 2/3, 3, 1/3, 4, 1/4,
4/3 or 3/4 are folded after scoring (step3g_fold.py) and shown. No excuse for TESS's or Catalina's stars.
Criteria, on the judged pools together, every answer (DR4 wrong and right alike), excused misses out of the count; each
pool, and each kind (DR4 wrong, agreeing), printed alone with the same numbers; raw rates beside:
  (1) P(up to two) on the answers said 0.9 or more: found no more than 5 points under the said mean, or within 2 standard
      errors of it (the root of the sum of p(1 - p), over n; an exact binomial at the mean under 20 answers).
  (2) P(up to two) over all answers by fifths of said odds, ties kept together: no fifth short by more than 5 points and
      2 standard errors. An overshoot is printed, not a failure.
  (3) P(right) on the answers said 0.9 or more for P(up to two): as (1).
  (4) P(up to two) over every answer at G 19.5 and fainter (a third of the target, past every development star): no
      shortfall past 5 points and 2 standard errors (added 12-31 after both reviews of draft 2).
The verdict is THE TEST failing on any of the four; it is printed again without the excused stars at a simple ratio.
Shown beside: each pool, each kind, answers at 2/3, 1/3 or 4/3 of DR4's period or not, bands of the found period, of G,
of readings, of p_other, OGLE's relation to DR4's period, the plane.
Everything (excuses included) is computed before any rate is printed. A test isn't scored on part of a set and isn't
rerun, whatever it says. Rowen (Claude Opus 5.5)."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_test import word
from step2_known import rel
from step2_tess import relation
import step3g_odds as Q
from step3g_odds import same_up_to_two

AGREE = ["1/1", "1/2", "2/1"]
TWO = ["right", "half", "double"]
POOLS = {"pool_disk": "step3g/pool_disk.parquet", "pool_clouds": "step3g/pool_clouds.parquet", "pool_edge": "step3g/pool_edge.parquet"}
OTHER = {"tess3": ("step3/tess3.parquet", "tess_period", "tess"), "css3": ("step3/css3.parquet", "css_period", "css")}
RATIOS = {"3/2": 1.5, "2/3": 2 / 3, "3": 3., "1/3": 1 / 3, "4": 4., "1/4": .25, "4/3": 4 / 3, "3/4": .75}


def simple_ratio(x):
    for k, v in RATIOS.items():
        if np.isfinite(x) and abs(x / v - 1) < .01:
            return k
    return ""


def truths(name):
    """source_id, known, kind (ogle / tess / css), ogle_id, agreeing (DR4's period within two of the truth's)."""
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec", "g_mag", "p_other", "period", "ogle_id", "ogle_period", "ogle_relation"])
    T = T.rename(columns={"period": "dr4"})
    if name in OTHER:
        f, col, kind = OTHER[name]
        K = pd.read_parquet(f, columns=["source_id", col]).rename(columns={col: "known"})
        K = K.merge(T.drop(columns=["ogle_id", "ogle_period", "ogle_relation"]), on="source_id", how="left")
        K["ogle_id"] = None; K["kind"] = kind
        K["agreeing"] = same_up_to_two(K.dr4.to_numpy(float), K.known.to_numpy(float))
    else:
        ids = [int(l) for l in open(f"step3/{name}.ids") if l.strip()]
        K = T[T.source_id.isin(ids)].rename(columns={"ogle_period": "known"}).copy(); K["kind"] = "ogle"
        K["agreeing"] = K.ogle_relation.isin(AGREE)
        assert len(K) == len(set(ids)), f"{name}: {len(set(ids)) - len(K)} stars without a row in the table"
    K["b"] = np.abs(Q.lat(K.ra, K.dec))
    return K


def scored(name, O):
    D = pd.read_parquet(f"step3/gaia-{name}.parquet").drop(columns=["g_mag"], errors="ignore")
    K = truths(name)
    gone = ~K.source_id.isin(D.source_id)
    if gone.any():
        sys.exit(f"{gone.sum()} of the {len(K)} stars of {name} have no row in step3/gaia-{name}.parquet: fetch and run them first")
    D = D.merge(K, on="source_id"); D["set"] = name
    print(f"{name}: {len(D)} stars, {D.route.value_counts().to_dict()}; DR4 right by the truth: {int(D.agreeing.sum())}")
    D = D[D.known.notna() & (D.known > 0)].reset_index(drop=True)
    ans = (D.route == "joint").to_numpy()
    D["dr4same"] = ans & same_up_to_two(D.period.to_numpy(float), D.dr4.to_numpy(float))
    D["answer"] = ans & ~D.dr4same
    D["p_two"] = np.nan; D["p_right"] = np.nan; D["f"] = np.nan; D["q"] = np.nan
    a = D.answer.to_numpy()
    if a.any():
        two, right, f, q = Q.odds(D[a], O)
        D.loc[a, "p_two"] = two; D.loc[a, "p_right"] = right; D.loc[a, "f"] = f; D.loc[a, "q"] = q
    D["p_dr4_right"] = np.where(D.dr4same, Q.dr4_right(D.p_other.to_numpy(float), O), np.nan)
    def judge(p, k, kind):
        if not np.isfinite(p):
            return "none"
        if kind == "tess":
            return str(relation([p], [k], .005)[0])                    # TESS's periods are good to 0.5% (step 2's scorer)
        return word(p, k, 1e-6 if kind == "css" else 1e-7)
    D["word_"] = [judge(p, k, kd) if r == "joint" else "none" for p, k, kd, r in zip(D.period, D.known, D.kind, D.route)]
    D["detail"] = [rel(1 / p, k) if r == "joint" else "" for p, k, r in zip(D.period, D.known, D.route)]
    D["two"] = D.word_.isin(TWO); D["right"] = D.word_ == "right"
    return D


def own_lead(j):
    import newp as N
    from step2_test import lead
    from step3g_ogle import curve3g, phase_of
    sid, oid, found, known = j
    own = curve3g(oid)
    o = dict(source_id=sid, own_n=len(own), own_phase=phase_of(oid), lead=np.nan)
    if len(own) >= 40:
        o["lead"] = float(lead(N.pack(N.join(None, own)), found, known)[0])
    return o


def excuses(D):
    D["lead"] = np.nan; D["own_n"] = 0; D["theirs"] = False
    W = D[D.answer & ~D.two & (D.kind == "ogle") & D.ogle_id.notna()]
    if len(W):
        with Pool(6) as p:
            M = pd.DataFrame(p.map(own_lead, [(r.source_id, r.ogle_id, r.period, r.known) for r in W.itertuples()], chunksize=4))
        D = D.drop(columns=["lead", "own_n"]).merge(M, on="source_id", how="left")
        print("misses' OGLE readings by phase:", M.own_phase.value_counts().to_dict())
        D["own_n"] = D.own_n.fillna(0).astype(int)
        D["theirs"] = (D.own_n >= 40) & (D.lead > 50)
    D["ratio"] = D.period / D.known
    D["simple"] = [simple_ratio(x) if t else "" for x, t in zip(D.ratio, D.theirs)]
    return D


def se_of(p): p = np.asarray(p, float); return np.sqrt(np.sum(p * (1 - p))) / max(len(p), 1)


def short(said, found, n_found, n):
    """Off on a shortfall past 5 points and 2 standard errors (an exact binomial at the mean under 20)."""
    S = float(np.mean(said)); F = n_found / n; d = S - F
    if n < 20:
        return d > .05 and binom.cdf(n_found, n, S) < .0228
    return d > .05 and d > 2 * se_of(said)


def criteria(C, Raw, label, judged=True):
    """C: answers in the count (excused out); Raw: all answers. -> did any criterion fail. Not judged (a pool or a kind
    alone): the same numbers, a shortfall marked `short` and decided nothing."""
    bad = False; FAIL = "FAILS" if judged else "short"
    top = C[C.p_two >= .9]; rtop = Raw[Raw.p_two >= .9]
    if len(top):
        k = int(top.two.sum()); off = short(top.p_two, top.two, k, len(top)); bad |= off
        print(f"  (1) P(up to two), said 0.9 or more: n {len(top)}, said {top.p_two.mean():.4f}, found {top.two.mean():.4f} +- {se_of(top.p_two):.4f}"
              f"   raw {rtop.two.mean():.4f} of {len(rtop)}   {FAIL if off else 'holds'}")
        k = int(top.right[top.kind == 'ogle'].sum()); t = top[top.kind == "ogle"]
        if len(t):
            off = short(t.p_right, t.right, k, len(t)); bad |= off
            rt = rtop[rtop.kind == "ogle"]
            print(f"  (3) P(right), same answers (OGLE's): n {len(t)}, said {t.p_right.mean():.4f}, found {t.right.mean():.4f} +- {se_of(t.p_right):.4f}"
                  f"   raw {rt.right.mean():.4f} of {len(rt)}   {FAIL if off else 'holds'}")
    else:
        print("  (1), (3): no answer said 0.9 or more")
    q = pd.qcut(C.p_two.rank(method="min"), 5, labels=False, duplicates="drop")
    print("  (2) P(up to two) by fifths of said odds, ties kept together:")
    for k, v in C.groupby(q):
        off = short(v.p_two, v.two, int(v.two.sum()), len(v)); bad |= off
        print(f"      fifth {int(k) + 1}: n {len(v):5d}  said {v.p_two.mean():.3f} ({v.p_two.min():.3f}-{v.p_two.max():.3f})  found {v.two.mean():.3f} +- {se_of(v.p_two):.3f}"
              f"   {FAIL if off else 'over' if v.two.mean() - v.p_two.mean() > .05 and v.two.mean() - v.p_two.mean() > 2 * se_of(v.p_two) else ''}")
    fa = C[C.g_mag >= 19.5]; ra = Raw[Raw.g_mag >= 19.5]
    if len(fa):
        off = short(fa.p_two, fa.two, int(fa.two.sum()), len(fa)); bad |= off
        print(f"  (4) P(up to two), every answer at G 19.5 and fainter: n {len(fa)}, said {fa.p_two.mean():.4f}, found {fa.two.mean():.4f} +- {se_of(fa.p_two):.4f}"
              f"   raw {ra.two.mean():.4f} of {len(ra)}   {FAIL if off else 'holds'}")
    else:
        print("  (4): no answer at G 19.5 and fainter")
    print(f"  -> {label}: {('FAILS' if bad else 'HOLDS') if judged else ('short somewhere (shown, not judged)' if bad else 'no shortfall (shown, not judged)')}")
    return bad


def shown(C, by, name):
    g = C.groupby(by, observed=True)
    print(f"\nshown, by {name}:\n" + g.agg(n=("two", "size"), said=("p_two", "mean"), two=("two", "mean"), said_right=("p_right", "mean"),
                                       right=("right", "mean")).round(3).to_string())


def main():
    names = sys.argv[1:]
    O = Q.load("step3g/odds.json")
    D = pd.concat([scored(n, O) for n in names], ignore_index=True)
    D = excuses(D)
    tag = "-".join(names)
    D[D.answer].to_parquet(f"step3g/scored-{tag}.parquet", index=False)
    D[~D.answer].to_parquet(f"step3g/scored-{tag}-apart.parquet", index=False)
    the_test = set(names) == set(POOLS)
    A = D[D.answer]; C = A[~A.theirs]
    print(f"\n{'THE TEST' if the_test else 'shown'}: {', '.join(names)}: {len(D)} stars with a truth; answers {len(A)}"
          f" ({int(A.agreeing.sum())} on stars DR4 had right); set apart as DR4's own period {int(D.dr4same.sum())}; none {int((D.route != 'joint').sum())};"
          f" misses {int((~A.two).sum())}, excused by OGLE's own readings {int(A.theirs.sum())}")
    print("\nexcused (OGLE's own readings, 40 or more, prefer the found period by over 50):")
    x = A[A.theirs]
    print(x[["source_id", "set", "ogle_id", "g_mag", "period", "known", "ratio", "simple", "lead", "own_n", "p_two"]].round(4).to_string(index=False) if len(x) else "  none")
    print(f"\n== criteria, {'pooled' if len(names) > 1 else names[0]}:")
    verdict = criteria(C, A, "all together")
    if (A.theirs & (A.simple != "")).any():
        print("\n== the same without the excused stars at a simple ratio (they stay out of the count; shown):")
        criteria(A[~A.theirs | (A.simple != "")], A, "excused at a simple ratio counted as misses", judged=False)
    for n in names:
        if len(names) > 1:
            print(f"\n== {n} alone (shown):"); criteria(C[C.set == n], A[A.set == n], n, judged=False)
    print("\n== for the page (design: written before the test): said and found where the target lives")
    ar = Q.at_ratio(C)
    for label, m in (("G 19.5 and fainter", C.g_mag >= 19.5), ("Gaia readings 60-100", (C.ng >= 60) & (C.ng <= 100)),
                     ("said 0.9 or more, not at the ratio", (C.p_two >= .9) & ~ar), ("said 0.9 or more, at the ratio", (C.p_two >= .9) & ar)):
        v = C[m]
        if len(v):
            off = short(v.p_two, v.two, int(v.two.sum()), len(v))
            print(f"  {label}: n {len(v)}, said {v.p_two.mean():.4f}, found {v.two.mean():.4f} +- {se_of(v.p_two):.4f}"
                  f"   {('SHORT: the page says the answers over 0.9 are borne out only at the ratio' if label.endswith('not at the ratio') else 'SHORT: the page says the odds there are not borne out') if off else 'not short'}")
    print("\n== by kind (shown; the odds can't see a star's kind, only p_other, so the DR4-right answers alone are said far"
          " more than they're found and the DR4-wrong ones a little less: what is judged is the mix the target holds)")
    for kind, ag in (("DR4 wrong", False), ("DR4 right (agreeing)", True)):
        v = C[C.agreeing == ag]
        if len(v):
            print(f"  {kind}: n {len(v)}, said {v.p_two.mean():.3f}, found {v.two.mean():.3f}; said 0.9 or more {int((v.p_two >= .9).sum())},"
                  f" found {v[v.p_two >= .9].two.mean() if (v.p_two >= .9).any() else float('nan'):.3f}; P(right) said {v.p_right.mean():.3f}, found {v.right.mean():.3f}")
    C = C.assign(gband=pd.cut(C.g_mag, [0, 16, 17, 18, 19, 19.5, 21]), ngband=pd.cut(C.ng, [0, 40, 60, 80, 100, 150, 2000]),
                 pband=pd.cut(C.p_other, [.5, .7, .9, .97, 1.0001]), plane=C.b < 10, at_ratio=Q.at_ratio(C),
                 period_band=pd.cut(C.period, [0, .5, 1, 2, 4, 8, 16, 1e4]),
                 relation=np.where(C.agreeing, "DR4's (agreeing)", C.ogle_relation.where(C.ogle_relation.isin(["3/2", "other"]), "the rest"))
                 if "ogle_relation" in C else "")
    for by in ("at_ratio", "period_band", "relation", "gband", "ngband", "pband", "plane", "set"):
        shown(C, by, by)
    S = D[D.dr4same]
    if len(S):
        print(f"\nshown: set apart as DR4's own period, {len(S)}: P(DR4's period right) said {S.p_dr4_right.mean():.3f}, found {S.agreeing.mean():.3f}")
        q = pd.qcut(S.p_dr4_right.rank(method="min"), min(5, len(S)), labels=False, duplicates="drop")
        print(S.groupby(q).agg(n=("agreeing", "size"), said=("p_dr4_right", "mean"), found=("agreeing", "mean")).round(3).to_string())
    for n in names:
        d = D[D.set == n]; ag = d[d.agreeing & (d.route == "joint")]; wr = d[~d.agreeing & (d.route == "joint")]
        print(f"shown, {n}: a (DR4's own period back when DR4 is right) {ag.dr4same.mean():.3f} of {len(ag)}; w {wr.dr4same.mean():.3f} of {len(wr)};"
              f" r (agreeing answers up to two) {d[d.answer & d.agreeing].two.mean():.3f} of {int((d.answer & d.agreeing).sum())}")
    if the_test:
        print("\nTHE TEST:", "FAILS" if verdict else "HOLDS")


if __name__ == "__main__":
    main()
