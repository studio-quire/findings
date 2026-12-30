"""3a-flux's freeze (design-step3f.md: the reader, the path, the scorer, the rules development decided, the sets): needs
runs/sky/step3f/rules.json (written by hand from the development reading, once Fable has looked at it), simulates the
false-failure rates of the test's criteria on the sizes development predicts into step3f/sim.json (design: "simulated
at the freeze ... with each truth's own error in the simulation"), and writes sky/step3f-frozen.sha256 over the files
below; `check()` is what the test job runs before scoring. Scripts are hashed with LF line ends.

  runs/venv-sky/Scripts/python.exe -I sky/step3f_freeze.py          simulate, then write the list (refuses to redo a freeze)
  runs/venv-sky/Scripts/python.exe -I sky/step3f_freeze.py sim      the simulation alone (printed; nothing written)
  runs/venv-sky/Scripts/python.exe -I sky/step3f_freeze.py check    compares

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-30."""
import hashlib, json, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "sky", "step3f-frozen.sha256")
TESTS = ("test3f", "north3f", "bulge3f", "agree3f", "css3f")
FILES = (["sky/design-step3f.md", "sky/asassn_flux.py", "sky/step3f_run.py", "sky/step3f_test.py", "sky/step3f_dev.py",
          "sky/step3f_wide.py", "sky/step3f_freeze.py", "sky/step3f_tests.py",
          "sky/step3_run.py", "sky/asassn_read.py", "sky/step2_run.py", "sky/newp.py", "sky/step2_known.py", "sky/step2_draw.py",
          "sky/load.py", "sky/step2_test.py", "sky/ogle_fold.py", "sky/step3_dev.py",
          "runs/sky/step2/odds-test.json", "runs/sky/step3f/rules.json", "runs/sky/step3f/sim.json",
          "runs/sky/table-public.parquet", "runs/sky/labels.parquet"]
         + [f"runs/sky/step3f/{s}.{x}" for s in TESTS for x in ("parquet", "ids")])
E_OGLE = .0078         # under rule (C) the truth error left in test3f is what part (a) can't catch: in 3a's test3 the
                       # `witness` misses excused by part (b) alone, 3 of 383 (OGLE's mistakes by both of 3a's reviews' folds)
E_ZTF = (0., .005, .02)  # north3f's truth: 0.5% in the middle (Fable's second look), 0 and 2% beside it
N_SIM = 20000


def digest(f):
    b = open(os.path.join(ROOT, f), "rb").read()
    if f.endswith(".py") or f.endswith(".md"):
        b = b.replace(b"\r\n", b"\n")
    return hashlib.sha256(b).hexdigest()


def check():
    if not os.path.exists(OUT):
        sys.exit("no sky/step3f-frozen.sha256: freeze first")
    for line in open(OUT):
        h, f = line.split(); f = f.lstrip("*")
        if digest(f) != h:
            sys.exit(f"{f} is not the frozen one: no test")


def thirds_fail(said, found, both_ways, rng):
    """The scorer's rule (step3f_test.thirds) on one simulated draw: any group off -> True."""
    from scipy.stats import binom
    def off(s, f):
        m = len(s)
        if not m:
            return False
        S, F, k = s.mean(), f.mean(), int(f.sum()); d = F - S if both_ways else min(F - S, 0)
        if m < 20:
            p = 2 * min(binom.cdf(k, m, S), 1 - binom.cdf(k - 1, m, S)); return abs(d) > .05 and p < .0455
        return abs(d) > .05 and abs(d) > 2 * np.sqrt(S * (1 - S) / m)
    if off(said, found):
        return True
    o = np.argsort(said, kind="stable"); s, f = said[o], found[o]; n = len(s)
    if n < 3:
        return False
    cuts = sorted(set(s[int(n * k / 3)] for k in (1, 2))); g = np.digitize(s, cuts)
    return any(off(s[g == x], f[g == x]) for x in set(g))


def simulate(R):
    os.chdir(os.path.join(ROOT, "sky")); sys.path.insert(0, os.getcwd())
    import step3f_dev as DV                                      # chdirs to runs/sky
    disk, north = DV.load("disk"), DV.load("north")
    rng = np.random.default_rng(3105)
    def size(D, kind, n_set):
        return int(round((D.kind == kind).sum() / len(D) * n_set))
    n_tw, n_nw = size(disk, "witness", 361), size(north, "witness", 151)
    out = {"sizes": dict(test3f_witness=n_tw, north3f_witness=n_nw)}
    # (1) rule (C): the rate with part (a)'s excuses; answers truly right p (p = 1 is a method that is never wrong), each
    # truth's uncaught errors on top (Fable's look at development: say it that way)
    for p in (1., .99, .98):
        for e in E_ZTF:
            a = rng.binomial(n_tw, p * (1 - E_OGLE), N_SIM) + rng.binomial(n_nw, p * (1 - e), N_SIM)
            out[f"c1 p={p} north_err={e}"] = round(float((a / max(n_tw + n_nw, 1) < .97).mean()), 3)
    out["c1"] = (f"pooled about {n_tw}+{n_nw} answers (sizes from development); with answers truly right 1.00, 0.99 and 0.98 and"
                 f" the truths' uncaught errors on top (test3f {E_OGLE:.2%}, north3f 0.5%), it fails {out['c1 p=1.0 north_err=0.005']:.0%},"
                 f" {out['c1 p=0.99 north_err=0.005']:.0%} and {out['c1 p=0.98 north_err=0.005']:.0%} of the time"
                 f" ({out['c1 p=0.98 north_err=0.0']:.0%}-{out['c1 p=0.98 north_err=0.02']:.0%} at 0.98 as north3f's truth errs 0-2%)")
    # (2) witness P(right) on test3f: stated odds resampled from development's disk `witness` answers; found drawn from them
    # as stated, with half of development's shortfall, and with all of it (Fable's look: put the three in)
    W = disk[disk.kind == "witness"].dropna(subset=["p_right"]); pw = W.p_right.to_numpy()
    if len(pw) and n_tw:
        top = pw.max(); short = {}
        for grp, m in (("cap", pw >= top), ("below", pw < top)):
            u = W[m]; short[grp] = (u.got == "right").mean() - u.p_right.mean() if len(u) else 0.
        res = {}
        for label, k in (("as stated", 0.), ("half the shortfall", .5), ("all of it", 1.)):
            f = []
            for _ in range(2000):
                s_ = rng.choice(pw, n_tw); q = np.clip(s_ + k * np.where(s_ >= top, short["cap"], short["below"]), 0, 1)
                f.append(thirds_fail(s_, (rng.random(n_tw) < q).astype(float), True, rng))
            res[label] = float(np.mean(f))
        out["c2 rates"] = {k: round(v, 3) for k, v in res.items()}; out["c2 shortfall"] = {k: round(float(v), 3) for k, v in short.items()}
        out["c2"] = (f"on about {n_tw} answers it fails {res['as stated']:.0%} of the time if the stated P(right) is true,"
                     f" {res['half the shortfall']:.0%} if half of development's shortfall is real, {res['all of it']:.0%} if all of it")
    if R.get("answers") == "ii":
        j_t, j_n = size(disk, "joint agreeing", 361), size(north, "joint agreeing", 151); n = j_t + j_n
        if n:
            f = np.mean([thirds_fail(np.full(n, R["joint_p_two"]), (rng.random(n) < R["joint_p_two"]).astype(float), False, rng) for _ in range(2000)])
            out["c3a"] = f"with 0.97 exactly true it fails {f:.0%} of the time ({n} answers)"
        pj = disk[disk.kind == "joint agreeing"].p_right.dropna().to_numpy()
        if len(pj) and j_t:
            f = np.mean([thirds_fail(s := rng.choice(pj, j_t), (rng.random(j_t) < s).astype(float), False, rng) for _ in range(2000)])
            out["c3b"] = f"with the stated P(right) exactly true it fails {f:.0%} of the time ({j_t} answers)"
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check(); print("all", sum(1 for _ in open(OUT)), "frozen files as frozen"); return
    rp = os.path.join(ROOT, "runs/sky/step3f/rules.json")
    if not os.path.exists(rp):
        sys.exit("no runs/sky/step3f/rules.json: decide the rules first")
    R = json.load(open(rp)); S = simulate(R); print(json.dumps(S, indent=1))
    if len(sys.argv) > 1 and sys.argv[1] == "sim":
        return
    if os.path.exists(OUT):
        sys.exit("sky/step3f-frozen.sha256 exists: a freeze isn't redone")
    json.dump(S, open(os.path.join(ROOT, "runs/sky/step3f/sim.json"), "w"), indent=1)
    with open(OUT, "w", newline="\n") as f:
        for name in FILES:
            f.write(f"{digest(name)} *{name}\n")
    print(OUT, len(FILES), "files")


if __name__ == "__main__":
    main()
