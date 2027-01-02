"""Part 5's fresh test of the shape refit (design-step3g.md, "The table's odds after the failure"): fresh_disk, fresh_clouds
and fresh_bulge (step3g_fresh_draw.py), searched with Gaia alone, scored as THE TEST's stars were (step3g_test.scored and
its excuse rule (C)), with the shape refit's odds (step3g_shape.odds, runs/sky/step3g/odds-shape.json).

JUDGED, each fresh sky apart; the fresh test fails if any of the nine does: (1') P(up to two) on the answers said 0.9 or
more and (3') P(right) on the same (OGLE's truth), each failing on a shortfall past 5 points and 2 standard errors
(step3g_test.short), or on an empty top group; (5') the shape refit's mean log-loss over every answer in the count is
below the frozen odds', failing if not. The consequences the design fixed before the result are printed from the
verdicts. Shown: each sky's four criteria in full, G 19.5 and fainter, `ng` 60-100, the top group by ratio and over 8 d,
the answers new to the top and dropped from it against the frozen odds, the kinds, each sky's logit offset in the middle
(said 0.15-0.9) beside its pool's under the same odds, and the frozen odds and the recipe's refit (odds-refit.json) on
the same answers; the excused stars with their ratios (fold any at a simple ratio after scoring: sky/step3g_fold.py),
and the verdict again with those counted as misses.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_test.py > runs/sky/step3g/fresh-test.txt     (the job runs it)

Writes runs/sky/step3g/scored-fresh.parquet (answers) and scored-fresh-apart.parquet. Rowen (Claude Opus 5.5), 2026-12-31;
(5'), the third sky, the consequences and the checks after both reviews of draft 1."""
import os, sys
import numpy as np, pandas as pd
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_test as T                      # chdirs to runs/sky
import step3g_odds as Q
import step3g_shape as S
import step3g_refit as RF
from step2_run import expit

SKIES = ("fresh_disk", "fresh_clouds", "fresh_bulge")
POOL_OF = {"fresh_disk": "pool_disk", "fresh_clouds": "pool_clouds", "fresh_bulge": None}
pd.set_option("display.width", 220)


def ll(p, y): p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6); y = np.asarray(y, float); return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def judged(C, Raw, name):
    """(1'), (3') and (5') on one sky -> {criterion: failed}."""
    out = {}; top = C[C.p_two >= .9]; rtop = Raw[Raw.p_two >= .9]
    if not len(top):
        print(f"  {name}: no answer said 0.9 or more: (1') and (3') FAIL (an empty top group bears nothing out)")
        out["(1')"] = out["(3')"] = True
    else:
        k = int(top.two.sum()); out["(1')"] = f1 = T.short(top.p_two, top.two, k, len(top))
        print(f"  {name} (1') P(up to two), said 0.9 or more: n {len(top)}, said {top.p_two.mean():.4f}, found {top.two.mean():.4f} +- {T.se_of(top.p_two):.4f}"
              f"   raw {rtop.two.mean():.4f} of {len(rtop)}   {'FAILS' if f1 else 'holds'}")
        t = top[top.kind == "ogle"]; rt = rtop[rtop.kind == "ogle"]
        k = int(t.right.sum()); out["(3')"] = f3 = (not len(t)) or T.short(t.p_right, t.right, k, len(t))
        print(f"  {name} (3') P(right), same answers: n {len(t)}, said {t.p_right.mean():.4f}, found {t.right.mean():.4f} +- {T.se_of(t.p_right):.4f}"
              f"   raw {rt.right.mean():.4f} of {len(rt)}   {'FAILS' if f3 else 'holds'}")
    d = ll(C.p_two_frozen, C.two) - ll(C.p_two, C.two)
    out["(5')"] = f5 = not d.mean() > 0
    print(f"  {name} (5') mean log-loss over {len(C)} answers: shape {ll(C.p_two, C.two).mean():.4f}, frozen {ll(C.p_two_frozen, C.two).mean():.4f};"
          f" frozen less shape {d.mean():+.4f} +- {d.std(ddof=1) / np.sqrt(len(d)):.4f}   {'FAILS' if f5 else 'holds'}")
    return out


def judged_frozen(C, Raw, name):
    """The frozen odds' (1') and (3') on one sky, read only if (5') fails somewhere (the table then keeps them)."""
    g = C.assign(p_two=C.p_two_frozen, p_right=C.p_right_frozen); r = Raw.assign(p_two=Raw.p_two_frozen, p_right=Raw.p_right_frozen)
    out = {}; top = g[g.p_two >= .9]; rtop = r[r.p_two >= .9]
    if not len(top):
        print(f"  {name}, frozen odds: no answer said 0.9 or more: (1') and (3') FAIL"); return {"(1')": True, "(3')": True}
    k = int(top.two.sum()); out["(1')"] = f1 = T.short(top.p_two, top.two, k, len(top))
    t = top[top.kind == "ogle"]; k3 = int(t.right.sum()); out["(3')"] = f3 = (not len(t)) or T.short(t.p_right, t.right, k3, len(t))
    print(f"  {name}, frozen odds: (1') n {len(top)} said {top.p_two.mean():.4f} found {top.two.mean():.4f} +- {T.se_of(top.p_two):.4f} {'FAILS' if f1 else 'holds'};"
          f" (3') said {t.p_right.mean():.4f} found {t.right.mean():.4f} {'FAILS' if f3 else 'holds'}   (raw {rtop.two.mean():.4f} of {len(rtop)})")
    return out


def offset(D):
    m = D[(D.p_two >= .15) & (D.p_two < .9)]
    if len(m) < 20:
        return len(m), np.nan, np.nan
    lf = Q.lf(m.p_two.to_numpy()); y = m.two.to_numpy(float)
    try:
        o = brentq(lambda c: (expit(lf + c) - y).sum(), -10, 10)
    except ValueError:
        return len(m), np.nan, np.nan
    p = expit(lf + o); return len(m), o, 1 / np.sqrt((p * (1 - p)).sum())


def consequences(V, Vf):
    """The design's consequences, fixed before the result, read off the verdicts: the shape refit's, or the frozen odds'
    own (1') and (3') if (5') failed in any sky (the table then keeps the frozen odds)."""
    say = []; kept_frozen = any(V[s]["(5')"] for s in SKIES)
    if kept_frozen:
        say.append("(5') failed in " + ", ".join(s for s in SKIES if V[s]["(5')"]) + ": the table keeps the frozen odds, published with their failure;"
                   " periods to use follow the frozen odds' own (1') and (3'), by the same rules")
        V = Vf
    if V["fresh_bulge"]["(1')"]:
        say.append("(1') failed in fresh_bulge, the sky the odds weren't levelled on: no answer anywhere is offered as a period to use")
    if V["fresh_clouds"]["(1')"]:
        say.append("(1') failed in fresh_clouds: no answer off the plane (|b| 10 or more), in the faint north or without a position is offered as a period to use")
    if V["fresh_disk"]["(1')"]:
        say.append("(1') failed in fresh_disk: no answer in the southern plane (|b| under 10) is offered as a period to use")
    if any(V[s]["(1')"] for s in SKIES):
        say.append("(1') failed in a sky: the northern stars brighter than the faint north (49) aren't offered as periods to use either")
    for s in SKIES:
        if V[s]["(3')"] and not V[s]["(1')"]:
            say.append(f"(3') alone failed in {s}: the frozen share model's P(right) isn't borne out there, and is worded so for the target's sky it stands for")
    if not any(V[s]["(1')"] for s in SKIES):
        say.append(f"no (1') failed: the table carries the {'frozen odds' if kept_frozen else 'shape refit'}, and its answers said 0.9 or more"
                   " are offered as periods to use")
    return say


def main():
    frozen = Q.load("step3g/odds.json"); O = Q.load("step3g/odds-shape.json"); OR = Q.load("step3g/odds-refit.json")
    D = pd.concat([T.scored(n, frozen) for n in SKIES], ignore_index=True)       # frozen odds first, kept as *_frozen
    D = T.excuses(D)
    a = D.answer.to_numpy()
    for c in ("p_two", "p_right", "f", "q"):
        D[c + "_frozen"] = D[c]
    two, right, f, q = S.odds(D[a], O)
    D.loc[a, "p_two"] = two; D.loc[a, "p_right"] = right; D.loc[a, "f"] = f; D.loc[a, "q"] = q
    two_r, right_r, _, _ = Q.odds(D[a], OR, f=RF.f_r(D[a], OR))
    D.loc[a, "p_two_recipe"] = two_r; D.loc[a, "p_right_recipe"] = right_r
    D["p_dr4_right"] = np.where(D.dr4same, Q.dr4_right(D.p_other.to_numpy(float), O), np.nan)
    bad = ~np.isfinite(D.loc[a, ["p_two", "p_right", "p_two_frozen", "p_right_frozen"]].to_numpy(float)).all(axis=1)
    assert not bad.any(), f"{int(bad.sum())} answers without finite odds: {D.loc[a][bad].source_id.tolist()[:10]}"
    tag = "fresh" if set(SKIES) == set(POOL_OF) else "check-" + "-".join(SKIES)
    D[D.answer].to_parquet(f"step3g/scored-{tag}.parquet", index=False)
    D[~D.answer].to_parquet(f"step3g/scored-{tag}-apart.parquet", index=False)
    A = D[D.answer]; C = A[~A.theirs]
    print(f"\nTHE FRESH TEST: {', '.join(SKIES)}: {len(D)} stars with a truth; answers {len(A)} ({int(A.agreeing.sum())} on stars DR4 had right); "
          f"set apart as DR4's own period {int(D.dr4same.sum())}; none {int((D.route != 'joint').sum())}; misses {int((~A.two).sum())}, "
          f"excused by OGLE's own readings {int(A.theirs.sum())}")
    x = A[A.theirs]
    print("\nexcused (OGLE's own readings, 40 or more, prefer the found period by over 50):")
    print(x[["source_id", "set", "ogle_id", "g_mag", "period", "known", "ratio", "simple", "lead", "own_n", "p_two"]].round(4).to_string(index=False) if len(x) else "  none")
    print("\n== JUDGED, each sky apart (the shape refit's odds; (5') against the frozen odds)")
    V = {s: judged(C[C.set == s], A[A.set == s], s) for s in SKIES}
    failed = any(any(v.values()) for v in V.values())
    print("-- the frozen odds' own (1') and (3'), read only if (5') fails somewhere:")
    Vf = {s: judged_frozen(C[C.set == s], A[A.set == s], s) for s in SKIES}
    if (A.theirs & (A.simple != "")).any():
        print("\n== the same with the excused stars at a simple ratio counted as misses (shown):")
        for s in SKIES:
            judged(A[(A.set == s) & (~A.theirs | (A.simple != ""))], A[A.set == s], s + ", simple-ratio excuses as misses")
    print(f"\nTHE FRESH TEST: {'FAILS' if failed else 'HOLDS'}")
    print("consequences (fixed in the design before the result):")
    for line in (consequences(V, Vf) if set(SKIES) == set(POOL_OF) else ["not read: these aren't the three fresh skies (a check run)"]):
        print("  -> " + line)

    print("\n== shown: each sky's four criteria under the shape refit")
    for s in SKIES:
        print(f"-- {s}"); T.criteria(C[C.set == s], A[A.set == s], s, judged=False)
    print("-- all three together"); T.criteria(C, A, "all three", judged=False)
    P = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P = P[~P.theirs].copy()
    tp, rp, _, _ = S.odds(P, O); P = P.assign(p_two=tp, p_right=rp)
    print("\n== shown: lines by sky (shape refit)")
    for s in SKIES:
        g = C[C.set == s].assign(at_r=lambda d: Q.at_ratio(d))
        print(RF.line(f"{s} G 19.5 and fainter", g[g.g_mag >= 19.5])); print(RF.line(f"{s} ng 60-100", g[(g.ng >= 60) & (g.ng <= 100)]))
        t = g[g.p_two >= .9]
        for (at, lg), v in t.groupby([t["at_r"], t.period > 8]):
            print(RF.line(f"{s} top, {'at' if at else 'not at'} the ratio, {'over' if lg else 'under'} 8 d", v))
        new = g[(g.p_two >= .9) & (g.p_two_frozen < .9)]; gone = g[(g.p_two < .9) & (g.p_two_frozen >= .9)]
        print(RF.line(f"{s} new to the top (frozen under 0.9)", new)); print(RF.line(f"{s} dropped from the top (shape refit)", gone))
        n, o, e = offset(g); pool = POOL_OF.get(s)
        ref = offset(P[P.set == pool]) if pool else (0, np.nan, np.nan)
        print(f"  {s} middle (said 0.15-0.9): n {n}, logit offset {o:+.2f} +- {e:.2f}; "
              + (f"{pool} under the same odds (in sample): {ref[1]:+.2f} +- {ref[2]:.2f}" if pool else "no pool in this sky: the first reading where the odds weren't levelled"))
        for kind, v in g.groupby("agreeing"):
            print(RF.line(f"{s} {'agreeing (DR4 right)' if kind else 'DR4 wrong'}", v))
    print("\n== shown: the frozen odds and the recipe's refit on the same answers")
    for col, nm in (("_frozen", "frozen"), ("_recipe", "recipe's refit")):
        for s in SKIES:
            g = C[C.set == s].copy(); g["p_two"] = g["p_two" + col]; g["p_right"] = g["p_right" + col]
            print(f"-- {s}, {nm}"); T.criteria(g, g, f"{s} {nm}", judged=False)
    j = D[D.dr4same]
    print(f"\nshown: set apart as DR4's own period, {len(j)}: P(DR4's period right) said {j.p_dr4_right.mean():.3f}, found {j.agreeing.mean():.3f}")


if __name__ == "__main__":
    if sys.argv[1:]:
        SKIES = tuple(sys.argv[1:])          # a check on other sets: outputs go to scored-check-*, no consequences read
    main()
