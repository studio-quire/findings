#!/usr/bin/env python3
"""Lay this folder out as the repository the runs were made in, so the scripts in code/ and their readers run from it:

  python unpack.py DIR [PARQUET]

DIR/routing/lm/        the scripts (code/, with self_reports_pool.txt, the pool's self-report prompts)
DIR/routing/review-1209/  Claude Fable 5.2's review scripts (code/review-1209/), run from DIR as they were
DIR/tools/share/gate.py  the stub of the job runner's module
DIR/runs/lm/           the result files, unzipped under their own names (relearn-*.json, locate-*.json, akl-*.json,
                       held200-*.json, ...), the stripped prep files (prep-*.json, pairs/prep-*.json: requests by
                       WildChat id, no answers), the broad dose's pool the same way (pool-prompts.json), and the
                       in-place and distillation runs' curves and settings (meta/*.json; the scripts themselves read
                       those from the weight files, which are not here)
With PARQUET, the WildChat set the requests came from (maius/wildchat-english-2500chars, commit
7aebef1980b80b67d02e9858374e5453e3ae5086, data/train-00000-of-00001.parquet; needs pandas or pyarrow), the request
texts are put back into the prep files' and the pool's rows (see rebuild_requests.py). Standard library otherwise."""
import gzip, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    lm = os.path.join(out, 'routing', 'lm')
    os.makedirs(lm, exist_ok=True)
    os.makedirs(os.path.join(out, 'tools', 'share'), exist_ok=True)
    for f in os.listdir(os.path.join(HERE, 'code')):
        if f == 'gate.py':
            shutil.copy(os.path.join(HERE, 'code', f), os.path.join(out, 'tools', 'share', 'gate.py'))
        elif f.endswith(('.py', '.sh', '.txt')):
            shutil.copy(os.path.join(HERE, 'code', f), os.path.join(lm, f))
    review = os.path.join(out, 'routing', 'review-1209')      # Claude Fable 5.2's review scripts, where they ran
    os.makedirs(review, exist_ok=True)
    for f in os.listdir(os.path.join(HERE, 'code', 'review-1209')):
        shutil.copy(os.path.join(HERE, 'code', 'review-1209', f), os.path.join(review, f))
    runs = os.path.join(out, 'runs', 'lm')
    n = 0
    for kind in sorted(os.listdir(os.path.join(HERE, 'data'))):
        for f in sorted(os.listdir(os.path.join(HERE, 'data', kind))):
            name = f[:-3]
            if kind == 'inplace':
                dest = os.path.join(runs, 'meta', name)
            elif kind == 'prep' and name not in ('prep-loving-nonchalance.json', 'prep-poeticism-mathematical.json',
                                                 'prep-humor-sarcasm.json'):
                dest = os.path.join(runs, 'pairs', name)
            else:
                dest = os.path.join(runs, name)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with gzip.open(os.path.join(HERE, 'data', kind, f), 'rb') as a, open(dest, 'wb') as b:
                shutil.copyfileobj(a, b)
            n += 1
    shutil.copy(os.path.join(HERE, 'logs', 'inplace_shape-1209.txt'), os.path.join(runs, 'inplace_shape-1209.txt'))
    print(f'{n} files to {runs}; the scripts to {lm} and {review}; the stub to {os.path.join(out, "tools", "share")}')
    if len(sys.argv) > 2:
        subprocess.run([sys.executable, os.path.join(HERE, 'rebuild_requests.py'), sys.argv[2], runs], check=True)


if __name__ == '__main__':
    main()
