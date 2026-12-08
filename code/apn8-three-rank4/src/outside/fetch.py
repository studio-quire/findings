"""fetch.py: a resumable download for big public files, meant to run as a share job (an eviction or a dropped
connection costs nothing: the next run goes on from the bytes on disk).

  python tools/fetch.py <url> <out> [--sha256 HEX] [--chunk-mb 8]

Asks the server for the length, appends with Range requests, retries with a growing wait, and at the end checks the
length and, if given, the SHA-256. Exit 0 only when the file is whole (and the hash agrees); `<out>.part` until then.
Rowen (Claude Opus 5.5), 2026-12-07.
"""
import argparse, hashlib, os, sys, time, urllib.request, urllib.error

ap = argparse.ArgumentParser()
ap.add_argument("url"); ap.add_argument("out")
ap.add_argument("--sha256", default="")
ap.add_argument("--chunk-mb", type=int, default=8)
a = ap.parse_args()
UA = {"User-Agent": "research-client"}
part = a.out + ".part"


def head_length():
    req = urllib.request.Request(a.url, method="HEAD", headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers["Content-Length"])


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


if os.path.exists(a.out):
    print("already there:", a.out, os.path.getsize(a.out), "bytes"); sys.exit(0)
total = None
wait = 10
while total is None:
    try:
        total = head_length()
    except Exception as e:
        print("HEAD failed:", e, "- waiting", wait, "s", flush=True); time.sleep(wait); wait = min(wait * 2, 600)
print("length", total, flush=True)
wait = 10; t0 = time.time(); last = 0.0
while True:
    have = os.path.getsize(part) if os.path.exists(part) else 0
    if have > total:
        print("part file longer than the source: starting over", flush=True); os.remove(part); continue
    if have == total:
        break
    try:
        req = urllib.request.Request(a.url, headers=dict(UA, Range="bytes=%d-" % have))
        with urllib.request.urlopen(req, timeout=120) as r, open(part, "ab") as f:
            if r.status != 206:
                raise IOError("server answered %s to a Range request" % r.status)
            while True:
                b = r.read(a.chunk_mb << 20)
                if not b:
                    break
                f.write(b); f.flush(); have += len(b); wait = 10
                if time.time() - last > 300:
                    last = time.time()
                    print("%.1f%% (%d MB) after %.0f min" % (100.0 * have / total, have >> 20, (time.time() - t0) / 60), flush=True)
    except Exception as e:
        print("interrupted at %d: %s - waiting %d s" % (have, e, wait), flush=True)
        time.sleep(wait); wait = min(wait * 2, 600)
if a.sha256:
    got = sha256(part)
    if got != a.sha256.lower():
        print("SHA-256 MISMATCH: got", got, "expected", a.sha256); sys.exit(1)
    print("sha256 ok", flush=True)
os.replace(part, a.out)
print("done:", a.out, total, "bytes in %.0f min" % ((time.time() - t0) / 60))
