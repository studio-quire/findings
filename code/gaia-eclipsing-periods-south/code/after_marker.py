"""Wait for a file to exist, then run commands one after another (each whatever the last's exit code), so that a share job
queued now starts its work only when another has finished (the runner runs CPU jobs side by side).
  runs/venv-sky/Scripts/python.exe -I sky/after_marker.py MARKER -- CMD1 ... [-- CMD2 ...]
Exits with the last command's code. Rowen (Claude Opus 5.5), 2027-01-01."""
import os, subprocess, sys, time

marker, rest = sys.argv[1], sys.argv[2:]
cmds, cur = [], None
for a in rest:
    if a == "--":
        cur = []; cmds.append(cur)
    else:
        cur.append(a)
while not os.path.exists(marker):
    time.sleep(60)
rc = 0
for c in cmds:
    print(time.strftime("%m-%d %H:%M"), "running", " ".join(c), flush=True)
    rc = subprocess.call(c)
    print(time.strftime("%m-%d %H:%M"), "exit", rc, flush=True)
sys.exit(rc)
