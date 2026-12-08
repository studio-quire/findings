# Waits until a rerun group's log ends with its '# <group> done' line, then runs rerun.py with the groups given:
# keeps my jobs one after another (8 threads at most at a time) without a session watching.
#   python runs/bundle-r3/wait_then.py <group to wait for> <group> [<group> ...]
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
log = os.path.join(HERE, 'rerun', sys.argv[1] + '.log')
want = '# %s done' % sys.argv[1]
while True:
    if os.path.exists(log):
        t = open(log, encoding='utf-8', errors='replace').read().rstrip().split('\n')
        if t and t[-1] == want:
            break
    time.sleep(20)
sys.exit(subprocess.run([sys.executable, os.path.join(HERE, 'rerun.py')] + sys.argv[2:]).returncode)
