"""Part 5's freeze (design-step3g.md): the design, every local module part 5's entry points reach (imports walked from the
source, those inside functions too), the data the search, the odds and the scorer read, the odds' fitted numbers
(step3g/odds.json) and the false-failure rates (step3g/sim.json), both written by the development reading, and the pools;
writes sky/step3g-frozen.sha256 over them. `check()` is what the test job runs before searching and again before scoring.
Scripts hashed with LF line ends.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_freeze.py          write the list (refuses to redo a freeze)
  runs/venv-sky/Scripts/python.exe -I sky/step3g_freeze.py check    compare
  runs/venv-sky/Scripts/python.exe -I sky/step3g_freeze.py list     print what would be frozen

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-30; the import walk 12-31, after both reviews found the hand list
short (step2_draw, labels.parquet, the step2_found and ogle_fold chains)."""
import ast, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKYPY = os.path.join(ROOT, "sky")
OUT = os.path.join(SKYPY, "step3g-frozen.sha256")
ENTRY = ["step3g_tests_job", "step3g_test", "step3_run", "step3g_odds", "step3g_ogle", "step3g_fold", "step3g_dev",
         "step3g_freeze", "step3g_draw", "step3g_fetch"]
DATA = (["runs/sky/table-public.parquet", "runs/sky/labels.parquet", "runs/sky/step2/known.parquet", "runs/sky/step2/test.parquet",
         "runs/sky/eb_core.parquet", "runs/sky/step3g/odds.json", "runs/sky/step3g/sim.json", "runs/sky/step3g/dev-excuse.parquet"]
        + [f"runs/sky/step3g/pool_{p}.{x}" for p in ("disk", "clouds", "edge") for x in ("parquet", "ids")]
        + [f"runs/sky/step3/gaia-g5_s2{s}.parquet" for s in ("test", "known", "agree", "otc")]
        + [f"runs/sky/step2/scored-{n}.parquet" for n in ("test", "known", "agree", "outside-tess-css")]
        + [f"runs/sky/step3/{k}dev_{s}.parquet" for k in ("", "gaia-") for s in ("disk", "bulge", "tess", "bright")])


def modules():
    """Local modules (sky/*.py) reachable from ENTRY through any import statement."""
    seen, todo = set(), list(ENTRY)
    while todo:
        m = todo.pop()
        if m in seen or not os.path.exists(os.path.join(SKYPY, m + ".py")):
            continue
        seen.add(m)
        for n in ast.walk(ast.parse(open(os.path.join(SKYPY, m + ".py"), encoding="utf-8").read())):
            if isinstance(n, ast.Import):
                todo += [a.name.split(".")[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                todo.append(n.module.split(".")[0])
    return sorted(seen)


def files():
    return ["sky/design-step3g.md"] + [f"sky/{m}.py" for m in modules()] + DATA


def digest(f):
    b = open(os.path.join(ROOT, f), "rb").read()
    if f.endswith(".py") or f.endswith(".md"):
        b = b.replace(b"\r\n", b"\n")
    return hashlib.sha256(b).hexdigest()


def check():
    if not os.path.exists(OUT):
        sys.exit("no sky/step3g-frozen.sha256: freeze first")
    for line in open(OUT):
        h, f = line.split(); f = f.lstrip("*")
        if digest(f) != h:
            sys.exit(f"{f} is not the frozen one: no test")


def freeze():
    if os.path.exists(OUT):
        sys.exit("already frozen: sky/step3g-frozen.sha256 exists")
    F = files()
    missing = [f for f in F if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        sys.exit(f"missing: {missing}")
    with open(OUT, "w", newline="\n") as o:
        for f in F:
            o.write(f"{digest(f)} *{f}\n")
    print(f"frozen: {len(F)} files -> {OUT}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["check"]:
        check(); print("the frozen files are as frozen")
    elif a == ["list"]:
        F = files(); print(len(F), "files:"); print("\n".join(F))
    else:
        freeze()
