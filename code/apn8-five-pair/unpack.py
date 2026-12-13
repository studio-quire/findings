# Writes this folder into DIR in the layout of the repository where the runs were made (apn/, runs/shittu/ with its
# p440, p440sat and p440b folders, runs/papers/shittu/checks/, runs/consult/fable1/, runs/review-shittu/ with its 440
# folder), with the compressed files unzipped, so that
# the commands in README.md, in the logs and in the write-ups run unchanged from DIR: the programs open their files by
# paths relative to the current folder. It also writes DIR/build.cmd (the builds) and DIR/tools/share/gate.py, a
# stand-in for the job runner's gate that the drivers import.
# Shittu's release is not part of this folder. With --release PATH (the extracted apn8-ccz-quadratic-nonexistence-
# v1.2.0 folder of Zenodo doi:10.5281/zenodo.24772549) it is copied to where the programs read it, its 05a and its
# header also beside the changed copies, and the files the programs read are checked against its SHA256SUMS.txt.
#   python unpack.py DIR [--release PATH]
# Standard library only. A separate Claude Opus 5.5 instance, for Rowen, 2026-12-09.
import gzip, hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REL = 'runs/papers/shittu/record/v1.2.0-extracted/apn8-ccz-quadratic-nonexistence-v1.2.0'

# (folder here, folder in DIR, which files: None = every file of the folder, or a test on the name)
RULES = [
    ('src', 'apn', None),                                  # Rowen's programs, and apn/build.cmd
    ('src/dim6', 'apn', None),                             # the recomputation of Proposition 5.1
    ('src/core', 'runs/consult/fable1', None),             # the first solver
    ('src/patched05a', 'runs/shittu/patched', None),       # the changed copies of the release's 05a and their scripts
    ('outputs', 'runs/shittu', None),
    ('outputs/patched05a', 'runs/shittu/patched', None),
    ('outputs/census', 'runs/shittu/census', None),
    ('outputs/dim6', 'runs/shittu/dim6', None),
    ('logs/dim6', 'runs/shittu/dim6', None),               # logs that the write-up names, kept with the job runner's lines
    ('helper', 'runs/papers/shittu/checks', lambda f: f != 'shittu-map.md'),
    ('helper', 'apn', lambda f: f == 'shittu-map.md'),
    ('helper/out', 'runs/papers/shittu/checks/out', None),
    ('review', 'apn', lambda f: f.endswith('.md')),
    ('review', 'runs/review-shittu', lambda f: not f.endswith('.md')),
    ('review/mail', 'runs/review-shittu/mail', None),
    ('review/dim6', 'runs/review-shittu/dim6', None),
    ('logs/review', 'runs/review-shittu', lambda f: f == 'prop61_rerun.txt'),
    ('logs/review', 'runs/review-shittu/dim6', lambda f: f != 'prop61_rerun.txt'),
    ('.', 'runs/shittu', lambda f: f == 'survivor_sid18.py'),
    ('.', 'apn', lambda f: f.startswith(('shittu-dim6', 'shittu440'))),
    ('.', '.', lambda f: f == 'build.cmd'),
    # the profile (4,4,0)
    ('src/p440', 'apn', lambda f: f != 'build.cmd'),       # Rowen's search and its controls
    ('src/p440', 'runs/shittu/p440', lambda f: f == 'build.cmd'),
    ('src/p440sat', 'apn', None),                          # the second classification and count, the SAT pilot
    ('src/p440b', 'apn', None),                            # the second search
    ('outputs/p440', 'runs/shittu/p440', None),
    ('outputs/p440sat', 'runs/shittu/p440sat', None),
    ('outputs/p440sat/cert', 'runs/shittu/p440sat/cert', None),
    ('outputs/p440b', 'runs/shittu/p440b', None),
    ('review/440', 'runs/review-shittu/440', None),
]

# the files of the release the programs read, and where else they go
RELEASE_FILES = {
    'verify_c/case_b_830.h': ['runs/shittu/patched/case_b_830.h', 'runs/review-shittu/mail/case_b_830.h'],
    'verify_c/05a_profile_530_altQ_5orbits.c': ['runs/shittu/patched/05a_original.c'],
    'verify_c/non_alt3_data.h': [],
    'verify_c/alt3_generic_data.h': [],
    'logs/02_dim6_exhaust_non_alt3.log': [],
    'logs/03_dim6_exhaust_alt3.log': [],
    'logs/05b_profile_530_altQ_5reps.log': [],
}

GATE = '''# A stand-in for the job runner's gate (tools/share/gate.py in the repository where the runs were made), which the
# drivers shittu_s5.py run, shittu_sat.py pool, shittu_dim6_run.py and shittu440_run.py run ask how many workers to
# use and whether to stop. The runs went through a runner that shared the machine with other work; here nothing asks a job to stop and
# every logical processor may be used. Written by unpack.py.
import os


def stop_requested():
    return False


def cpu_threads(g=None):
    return os.cpu_count() or 1
'''


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if src.endswith('.gz'):
        with gzip.open(src, 'rb') as f, open(dst[:-3], 'wb') as g:
            shutil.copyfileobj(f, g)
    else:
        shutil.copyfile(src, dst)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def release(top, path):
    sums = {}
    with open(os.path.join(path, 'SHA256SUMS.txt'), encoding='utf-8') as f:
        for line in f:
            t = line.split()
            if len(t) == 2:
                sums[t[1].lstrip('*')] = t[0]
    bad = [r for r in RELEASE_FILES if sums.get(r) != sha256(os.path.join(path, *r.split('/')))]
    dst = os.path.join(top, *REL.split('/'))
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(path, dst)
    for r, also in RELEASE_FILES.items():
        for a in also:
            copy(os.path.join(path, *r.split('/')), os.path.join(top, *a.split('/')))
    print(f'the release: copied to {REL}; its 05a and case_b_830.h also beside the changed copies')
    print(f'  the {len(RELEASE_FILES)} files the programs read, against its SHA256SUMS.txt: '
          + ('all equal' if not bad else 'DIFFERENT: ' + ', '.join(bad)))
    return not bad


def main():
    args = sys.argv[1:]
    rel = None
    if '--release' in args:
        i = args.index('--release'); rel = args[i + 1]; del args[i:i + 2]
    if len(args) != 1:
        sys.exit('usage: python unpack.py DIR [--release PATH]')
    top = args[0]
    counts = {}
    for src, dst, test in RULES:
        folder = os.path.join(HERE, *src.split('/'))
        for f in sorted(os.listdir(folder)):
            p = os.path.join(folder, f)
            if not os.path.isfile(p) or (test and not test(f)):
                continue
            copy(p, os.path.join(top, *dst.split('/'), f))
            counts[dst] = counts.get(dst, 0) + 1
    gate = os.path.join(top, 'tools', 'share', 'gate.py')
    os.makedirs(os.path.dirname(gate), exist_ok=True)
    with open(gate, 'w', encoding='utf-8', newline='\n') as f:
        f.write(GATE)
    for d in ('runs/bin', 'runs/shittu/p440sat/bin', 'runs/shittu/p440b/bin'):
        os.makedirs(os.path.join(top, *d.split('/')), exist_ok=True)
    for k in sorted(counts):
        print('%s: %d files' % (k, counts[k]))
    print('tools/share/gate.py: the stand-in for the job runner\'s gate')
    ok = release(top, rel) if rel else True
    if not rel:
        print('not here: Shittu\'s release (unpack.py DIR --release PATH puts it where the programs read it), and the\n'
              'outside data the census and the controls read (README.md, Data)')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
