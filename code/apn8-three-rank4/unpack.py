# Writes this folder's sources, drivers, data and outputs into DIR in the layout of the repository where they were
# made (apn/..., runs/r3/a/..., runs/r3b/..., runs/review-r3/..., runs/bellini8/..., runs/known/...), so that the
# commands in the logs and in README.md run unchanged from DIR: the programs and scripts open their files by paths
# relative to the current folder, or to the folder above the script's own. Build the programs into DIR/runs/bin
# with build.cmd and BIN set.
#   python unpack.py DIR
# Standard library only. A separate Claude Opus 5.5 instance, for Rowen, 2026-12-07.
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# (folder here, folder in DIR, the files: None = every file of the folder, or a test on the name)
RULES = [
    ('src', 'apn', None),                                           # r3a.cpp, r3k.cpp, fivecheck_sieve.cpp, classify8.cpp, r3_*.py
    ('src/run', 'runs/r3/a', lambda f: f != 'survey.cmd'),          # tasks_all.cmd, plant_all.cmd, run_all.cmd
    ('src/run', 'runs/r3', lambda f: f == 'survey.cmd'),
    ('src/r3b', 'apn', lambda f: f != 'r3b_engine_e4de099.h'),      # search B's sources, r3b_run.cmd, r3b_tally.py, r3b_extract.py
    ('src/r3b/sizing', 'runs/r3b', None),                           # the drivers of its sizing runs
    ('src/outside', 'apn', lambda f: f not in ('fetch.py', 'taniguchi8.py')),
    ('src/outside', 'tools', lambda f: f == 'fetch.py'),
    ('review', 'apn', lambda f: f.startswith('rv3_')),
    ('review', 'runs/review-r3', lambda f: f.startswith(('audit_', 'canon_', 'first_'))),
    ('data', 'runs/a', lambda f: f == 'seeds-known-rare.txt'),
    ('data', 'runs/bgp-scan', lambda f: f == 'cls-all.txt'),
    ('data', 'runs/r3', lambda f: f == 'known_s8.txt'),
    ('outputs/search-a', 'runs/r3/a', None),
    ('outputs/search-a/setup', 'runs/r3', None),
    ('outputs/search-b', 'runs/r3b', None),
    ('outputs/search-b/sizing', 'runs/r3b', None),
    ('outputs/compare', 'runs/r3/compare', None),
    ('outputs/outside', 'runs/bellini8', lambda f: f.startswith(('bellini26', 'known235'))),
    ('outputs/outside', 'runs/bellini8/taniguchi', lambda f: f.startswith('taniguchi8')),
    ('outputs/outside', 'runs/known/kuznetsov', lambda f: f.startswith('kuznetsov')),
    ('outputs/outside/langevin', 'runs/known/langevin', None),
]
RENAMED = {('src/outside', 'taniguchi8.py'): ('runs/bellini8/taniguchi', 'gen.py')}     # where it lived, and its name there


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python unpack.py DIR')
    top = sys.argv[1]
    counts = {}
    for src, dst, test in RULES:
        folder = os.path.join(HERE, *src.split('/'))
        for f in sorted(os.listdir(folder)):
            p = os.path.join(folder, f)
            if not os.path.isfile(p) or (test and not test(f)) or (src, f) in RENAMED:
                continue
            out = os.path.join(top, *dst.split('/'))
            os.makedirs(out, exist_ok=True)
            shutil.copy(p, os.path.join(out, f))
            counts[dst] = counts.get(dst, 0) + 1
    for (src, f), (dst, name) in RENAMED.items():
        out = os.path.join(top, *dst.split('/'))
        os.makedirs(out, exist_ok=True)
        shutil.copy(os.path.join(HERE, *src.split('/'), f), os.path.join(out, name))
        counts[dst] = counts.get(dst, 0) + 1
    os.makedirs(os.path.join(top, 'runs', 'bin'), exist_ok=True)
    for k in sorted(counts):
        print('%s: %d files' % (k, counts[k]))
    print('not here (README.md, Data): the published lists the scans read (runs/known/...), search B\'s two converted\n'
          'inputs (runs/r3b/sboxu_extra.txt, bgp_quad.bin), and the two repositories of [9] (runs/bellini8/...)')


if __name__ == '__main__':
    main()
