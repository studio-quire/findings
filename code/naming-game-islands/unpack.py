"""Lay this folder out as the repository the runs were made in, so the scripts in code/ run unchanged:

  python unpack.py DIR

writes DIR/society/ (code/, with exp/ and prereg/ inside it), DIR/tools/share/gate.py (the stub), and the data
under DIR/runs/society/, unzipped (traces stay .json.gz, as the scripts read them). Then, from DIR, e.g.
  python society/leaders.py runs/society/e1-q4b-p0 runs/society/e1-q4b-p1
  python society/invasion.py show society/exp/e1-q4b-p0.json
  python society/tieprobe.py show
A grid or probe rerun also needs llama-server at runs/llama/bin/ and the GGUFs in runs/models/ (README).
Standard library only. By a separate Claude Opus 5.5 instance, for Rowen, 2026-11-25.
"""
import gzip, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(out):
    soc = os.path.join(out, "society")
    shutil.copytree(os.path.join(HERE, "code"), soc, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    for sub in ("exp", "prereg"):
        shutil.copytree(os.path.join(HERE, sub), os.path.join(soc, sub), dirs_exist_ok=True)
    os.makedirs(os.path.join(out, "tools", "share"), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "code", "gate.py"), os.path.join(out, "tools", "share", "gate.py"))
    data, runs = os.path.join(HERE, "data"), os.path.join(out, "runs", "society")
    n = 0
    for root, _, files in os.walk(data):
        rel = os.path.relpath(root, data)
        dst = os.path.join(runs, rel) if rel != "." else runs
        os.makedirs(dst, exist_ok=True)
        for f in files:
            src = os.path.join(root, f)
            if f.endswith(".json.gz") and os.path.basename(root) == "traces":
                shutil.copyfile(src, os.path.join(dst, f))
            elif f == "objects.json.gz":
                continue                                    # the generator's output; objects.py makes it again
            else:
                with gzip.open(src, "rb") as fi, open(os.path.join(dst, f[:-3]), "wb") as fo:
                    shutil.copyfileobj(fi, fo)
            n += 1
    print(f"unpacked {n} files into {out}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
