"""Part 5's tests as one CPU share job (design-step3g.md, draft 3 > The tests): checks the freeze, waits for the pools'
Gaia readings (step3g/pools-inputs.txt, step3g_fetch.py) and OGLE's (step3g/ogle-pools.txt, step3g_ogle.py), then waits
until every pool star has Gaia readings in some folder under runs/sky/lc or was asked of ESA's archive (lc/rest/done.txt,
rest-gaia's, which the edge pool rides on; lc/step3g/done.txt, step3g-fetch's), searches each pool once with Gaia alone
(step3_run.py --gaia-alone), checks every pool star has a row and the freeze again, scores THE TEST once into
runs/sky/step3g/test-pools.txt, then the shown sets (test3, test3f, agree3, tess3, css3, seen in part) into
step3g/shown-SET.txt; marker tests-done.txt. A test already scored isn't scored again: its file stays as it is.
Why the wait is its own (12-31, Opus 5.6's second look): step3_run.asked_gaia counts V3's missing.txt as asked, and V3
holds few stars past G 17.5, so a pool star still waiting on ESA would get a `none` row for good; step3_run.py is in
earlier freezes, so the job checks instead.

  python tools/share/runner.py submit --kind cpu --name step3g-tests -- runs/venv-sky/Scripts/python.exe -I sky/step3g_tests_job.py

Rowen (Claude Opus 5.5), 2026-12-30; the wait 12-31."""
import glob, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
SKY = os.path.join(ROOT, "runs", "sky"); G = os.path.join(SKY, "step3g")
PY = sys.executable
POOLS = ("pool_disk", "pool_clouds", "pool_edge")
SHOWN = ("test3", "test3f", "agree3", "tess3", "css3")
ESA_DONE = ("lc/rest/done.txt", "lc/step3g/done.txt")


def say(*a): print(time.strftime("%m-%d %H:%M"), *a, flush=True)


def run(args, out=None):
    if out is None:
        subprocess.check_call([PY, "-I", *args], cwd=ROOT)
    else:
        with open(out + ".tmp", "w", encoding="utf-8") as f:
            subprocess.check_call([PY, "-I", *args], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        os.replace(out + ".tmp", out)


def ids_of(name): return {int(l) for l in open(os.path.join(SKY, "step3", f"{name}.ids")) if l.strip()}


def waiting(ids):
    """The stars among ids with no Gaia readings in any lc folder that ESA's archive hasn't been asked for yet."""
    import pandas as pd
    have = set()
    for f in glob.glob(os.path.join(SKY, "lc", "*", "part-*.csv")):
        try:
            have |= set(pd.read_csv(f, usecols=["source_id"]).source_id)
        except Exception:
            pass
    asked = set()
    for f in ESA_DONE:
        p = os.path.join(SKY, f)
        if os.path.exists(p):
            asked |= {int(x) for x in open(p).read().split() if x.strip().isdigit()}
    return set(ids) - have - asked


def main():
    import pandas as pd
    import step3g_freeze
    step3g_freeze.check()
    say("freeze checked")
    for m in ("pools-inputs.txt", "ogle-pools.txt"):
        while not os.path.exists(os.path.join(G, m)):
            say("waiting for", m); time.sleep(600)
    for p in POOLS:
        shutil.copyfile(os.path.join(G, f"{p}.ids"), os.path.join(SKY, "step3", f"{p}.ids"))
    if not os.path.exists(os.path.join(SKY, "step3", "test3f.ids")):
        shutil.copyfile(os.path.join(SKY, "step3f", "test3f.ids"), os.path.join(SKY, "step3", "test3f.ids"))
    every = set().union(*(ids_of(p) for p in POOLS))
    while True:
        w = waiting(every)
        if not w:
            break
        say(len(w), "pool stars neither with readings nor asked of ESA yet, e.g.", sorted(w)[:5]); time.sleep(1800)
    for s in POOLS:
        say("gaia alone:", s); run(["sky/step3_run.py", s, "10", "--gaia-alone"])
        have = set(pd.read_parquet(os.path.join(SKY, "step3", f"gaia-{s}.parquet"), columns=["source_id"]).source_id)
        assert ids_of(s) <= have, f"{s}: {len(ids_of(s) - have)} stars without a row after the search"
    out = os.path.join(G, "test-pools.txt")
    if os.path.exists(out):
        say("THE TEST was scored already:", out)
    else:
        step3g_freeze.check(); say("freeze checked again; THE TEST"); run(["sky/step3g_test.py", *POOLS], out)
    for s in SHOWN:                                              # shown only: one that can't be scored doesn't stop the job
        try:
            say("gaia alone:", s); run(["sky/step3_run.py", s, "10", "--gaia-alone"])
            o = os.path.join(G, f"shown-{s}.txt")
            if not os.path.exists(o):
                run(["sky/step3g_test.py", s], o)
        except subprocess.CalledProcessError as e:
            say("shown set", s, "not scored:", e)
    with open(os.path.join(G, "tests-done.txt"), "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M\n"))
    say("done")


if __name__ == "__main__":
    main()
