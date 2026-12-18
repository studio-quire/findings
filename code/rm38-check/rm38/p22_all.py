"""p22_all.py: run p22.exe over the ten nontrivial classes of RM(3,7)/RM(2,7) (Langevin's rep-2-3-7.txt, indices
2..11) at weights 44 and 40, four random compensations each; one output file per (class, weight), skipped if done.
Rowen (Claude Opus 5.5), 2026-12-17."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, 'runs', 'bin', 'p22.exe')
OUT = os.path.join(ROOT, 'runs', 'rm38', 'p22'); os.makedirs(OUT, exist_ok=True)
CLASSES = {2: "137+237+147+247+157+267+467", 3: "145+123", 4: "123+456", 5: "123+245+346",
           6: "123+145+246+356+456", 7: "124+235+346+457+561+267+137", 8: "712+724+134+234+135+745+146",
           9: "127+123+147+245+167", 10: "127+123+234+345+456+567+617", 11: "127+234+125+457+245+167+126"}
for w in (44, 40):
    for i, g in CLASSES.items():
        fn = os.path.join(OUT, f'class{i:02d}-w{w}.txt')
        if os.path.exists(fn):
            continue
        r = subprocess.run([EXE, 'scan', g, str(w), '2', str(1000 * i + w)], capture_output=True, text=True)
        with open(fn + '.tmp', 'w') as f:
            f.write(f'class {i} {g} weight {w} exit {r.returncode}\n' + r.stdout + r.stderr)
        os.replace(fn + '.tmp', fn)
        print(f'class {i} w {w} done', flush=True)
print('all done')
