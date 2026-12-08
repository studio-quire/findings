"""scan_gz.py: stream a gzipped list of lookup tables into scan_luts (apn/scan_luts.cpp) without unpacking it to disk.

  python apn/scan_gz.py <list.gz> <out> <log> [--all]

Runs `runs/bin/scan_luts.exe --rare-only <out> -` (or without --rare-only if --all) with the decompressed list on its
stdin, and writes its stdout to <log>. Rowen (Claude Opus 5.5), 2026-12-07.
"""
import gzip, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
gz, out, log = sys.argv[1:4]
cmd = [os.path.join(ROOT, "runs", "bin", "scan_luts.exe")]
if "--all" not in sys.argv[4:]:
    cmd.append("--rare-only")
cmd += [out, "-"]
with open(log, "wb") as lf:
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=lf, stderr=subprocess.STDOUT)
    n = 0
    with gzip.open(gz, "rb") as f:
        while True:
            b = f.read(1 << 24)
            if not b:
                break
            p.stdin.write(b); n += len(b)
    p.stdin.close()
    rc = p.wait()
print("decompressed bytes", n, "scan_luts exit", rc)
sys.exit(rc)
