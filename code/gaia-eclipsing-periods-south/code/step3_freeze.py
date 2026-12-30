"""Step 3a's freeze (design-step3.md: "Frozen before test3 is searched: the reader, the settings, the odds, the sets"):
writes sky/step3-frozen.sha256 over the files below, and `check()` is what step3_tests.py runs before every test.
Scripts are hashed with LF line ends (git may turn them), as step2_tests.frozen did.

  runs/venv-sky/Scripts/python.exe -I sky/step3_freeze.py          writes the list (refuses without step3/odds.json)
  runs/venv-sky/Scripts/python.exe -I sky/step3_freeze.py check    compares

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-28."""
import hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "sky", "step3-frozen.sha256")
TESTS = ("test3", "bulge3", "tess3", "agree3", "css3")
FILES = (["sky/step3_run.py", "sky/asassn_read.py", "sky/step2_run.py", "sky/newp.py", "sky/step2_known.py",
          "sky/step2_draw.py", "sky/load.py", "sky/step3_test.py", "sky/step2_test.py", "sky/step2_tess.py",
          "sky/ogle_fold.py", "sky/step3_tests.py",
          "runs/sky/step2/odds-test.json", "runs/sky/step3/odds.json",
          "runs/sky/table-public.parquet", "runs/sky/labels.parquet"]
         + [f"runs/sky/step3/{s}.{x}" for s in TESTS for x in ("parquet", "ids")])


def digest(f):
    b = open(os.path.join(ROOT, f), "rb").read()
    if f.endswith(".py"):
        b = b.replace(b"\r\n", b"\n")
    return hashlib.sha256(b).hexdigest()


def check():
    """Exits unless every frozen file is as frozen."""
    if not os.path.exists(OUT):
        sys.exit("no sky/step3-frozen.sha256: freeze first")
    for line in open(OUT):
        h, f = line.split(); f = f.lstrip("*")
        if digest(f) != h:
            sys.exit(f"{f} is not the frozen one: no test")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check(); print("all", sum(1 for _ in open(OUT)), "frozen files as frozen"); return
    if not os.path.exists(os.path.join(ROOT, "runs/sky/step3/odds.json")):
        sys.exit("no runs/sky/step3/odds.json: decide the odds first")
    if os.path.exists(OUT):
        sys.exit("sky/step3-frozen.sha256 exists: a freeze isn't redone")
    with open(OUT, "w", newline="\n") as f:
        for name in FILES:
            f.write(f"{digest(name)} *{name}\n")
    print(OUT, len(FILES), "files")


if __name__ == "__main__":
    main()
