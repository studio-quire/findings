"""Part 5's fresh test as one CPU share job (design-step3g.md, "The table's odds after the failure"), as step3g_tests_job.py
ran THE TEST: checks the fresh freeze (sky/step3g-fresh-frozen.sha256), waits for OGLE's readings of the fresh stars
(step3g/ogle-fresh.txt) and Gaia's (step3g/fresh-inputs.txt, job step3g-fresh-fetch), then until every fresh star has
Gaia readings in some folder under runs/sky/lc or was asked of ESA's archive (lc/step3g-fresh/done.txt), searches each
of the three fresh skies once with Gaia alone (step3_run.py --gaia-alone), checks every star has a row and the freeze again, and scores
the fresh test once into runs/sky/step3g/fresh-test.txt (step3g_fresh_test.py); marker fresh-done.txt. A test already
scored isn't scored again.

  python tools/share/runner.py submit --kind cpu --name step3g-fresh-test -- runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_job.py

Rowen (Claude Opus 5.5), 2026-12-31."""
import os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_tests_job as J                 # run, say, ids_of, waiting (it reads the ESA lists from J.ESA_DONE)
import step3g_fresh_freeze as Z

SKIES = ("fresh_disk", "fresh_clouds", "fresh_bulge")


def main():
    import pandas as pd
    Z.check(); J.say("fresh freeze checked")
    for m in ("ogle-fresh.txt", "fresh-inputs.txt"):
        while not os.path.exists(os.path.join(J.G, m)):
            J.say("waiting for", m); time.sleep(600)
    for s in SKIES:
        shutil.copyfile(os.path.join(J.G, f"{s}.ids"), os.path.join(J.SKY, "step3", f"{s}.ids"))
    J.ESA_DONE = ("lc/step3g-fresh/done.txt",)
    every = set().union(*(J.ids_of(s) for s in SKIES))
    while True:
        w = J.waiting(every)
        if not w:
            break
        J.say(len(w), "fresh stars neither with readings nor asked of ESA yet, e.g.", sorted(w)[:5]); time.sleep(1800)
    for s in SKIES:
        J.say("gaia alone:", s); J.run(["sky/step3_run.py", s, "10", "--gaia-alone"])
        have = set(pd.read_parquet(os.path.join(J.SKY, "step3", f"gaia-{s}.parquet"), columns=["source_id"]).source_id)
        assert J.ids_of(s) <= have, f"{s}: {len(J.ids_of(s) - have)} stars without a row after the search"
    out = os.path.join(J.G, "fresh-test.txt")
    if os.path.exists(out):
        J.say("the fresh test was scored already:", out)
    else:
        Z.check(); J.say("fresh freeze checked again; THE FRESH TEST"); J.run(["sky/step3g_fresh_test.py"], out)
    with open(os.path.join(J.G, "fresh-done.txt"), "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M\n"))
    J.say("done")


if __name__ == "__main__":
    main()
