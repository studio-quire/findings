# Writes this folder's data and outputs into DIR in the layout of the repository where they were made (runs/check5/...,
# runs/review-r4/..., runs/k3b/...), unpacking the packed output files, and the drivers and scripts into DIR/apn/,
# where they lived, so that the commands in the logs run unchanged from DIR (paths are relative to the current folder;
# build the programs into DIR/runs/bin with build.cmd and BIN set).
#   python unpack.py DIR
# Packed files hold several files each, every one preceded by a line '==> name <=='. Standard library only.
# A separate Claude Opus 5.5 instance, for Rowen, 2026-11-25.
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def unpack(packed, outdir):
    os.makedirs(outdir, exist_ok=True)
    name, buf, n = None, [], 0
    for line in open(packed, encoding='utf-8'):
        if line.startswith('==> ') and line.rstrip('\n').endswith(' <=='):
            if name is not None:
                open(os.path.join(outdir, name), 'w', encoding='utf-8', newline='\n').write(''.join(buf)); n += 1
            name, buf = line[4:].rstrip('\n')[:-4], []
        else:
            buf.append(line)
    if name is not None:
        open(os.path.join(outdir, name), 'w', encoding='utf-8', newline='\n').write(''.join(buf)); n += 1
    return n


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python unpack.py DIR')
    top = sys.argv[1]
    P = lambda *a: os.path.join(HERE, *a)
    T = lambda *a: os.path.join(top, 'runs', *a)
    for d in ('check5/r4class', 'check5/k3/v1', 'check5/k3/val', 'review-r4', 'k3b', 'a', 'bgp-scan'):
        os.makedirs(T(*d.split('/')), exist_ok=True)
    for f in ('configs.txt', 'reps_r4_c00.txt', 'reps_r4_c01.txt', 'reps_r4_c02.txt', 'known4.txt'):
        shutil.copy(P('data', f), T('check5', f))
    shutil.copy(P('data', 'seeds-known-rare.txt'), T('a', 'seeds-known-rare.txt'))
    shutil.copy(P('data', 'bgp-src7.txt'), T('bgp-scan', 'src7.txt'))
    counts = {}
    for c in (0, 1, 2):
        counts[f'check5/c4c0{c}'] = unpack(P('outputs', 'fivecheck', f'c4c0{c}.txt'), T('check5', f'c4c0{c}'))
    for f in ('found_c01_full.txt', 'found_c02_full.txt', 'found_c01_where.txt', 'found_c02_where.txt', 'flat_c00.txt',
              'slevel_r4.txt'):
        shutil.copy(P('outputs', 'fivecheck', f), T('check5', 'r4class', f))
    for f in ('known_where.txt', 'known_where1.txt'):
        shutil.copy(P('outputs', 'fivecheck', f), T('check5', f))
    shutil.copy(P('outputs', 'search-a', 'orbit325.txt'), T('check5', 'k3', 'orbit325.txt'))
    counts['check5/k3/v1'] = unpack(P('outputs', 'search-a', 'k4-compare.txt'), T('check5', 'k3', 'v1'))
    counts['check5/k3/val'] = unpack(P('outputs', 'search-a', 'validate', 'k4-compare.txt'), T('check5', 'k3', 'val'))
    for f in os.listdir(P('outputs', 'search-a', 'validate')):
        if f.startswith('plant_'):
            shutil.copy(P('outputs', 'search-a', 'validate', f), T('check5', 'k3', 'val', f))
    for f in os.listdir(P('outputs', 'search-b')):
        shutil.copy(P('outputs', 'search-b', f), T('k3b', f))
    for f in os.listdir(P('review')):
        if f.endswith('.txt'):
            shutil.copy(P('review', f), T('review-r4', f))
    counts['review-r4/k4'] = unpack(P('outputs', 'second-search', 'sample.txt'), T('review-r4', 'k4'))
    for c in (0, 1, 2):
        p = P('outputs', 'second-search', f'k4all_c{c}.txt')
        if os.path.exists(p):
            counts[f'review-r4/k4all (class {c})'] = unpack(p, T('review-r4', 'k4all'))
    shutil.copy(P('outputs', 'outside-check', 'cls-all.txt'), T('bgp-scan', 'cls-all.txt'))
    # the drivers and scripts, where they lived (apn/), so the commands in the logs run unchanged from DIR
    os.makedirs(os.path.join(top, 'apn'), exist_ok=True)
    nd = 0
    for d in (('src', 'run'), ('src', 'k3b'), ('src',), ('review',)):
        for f in os.listdir(P(*d)):
            if f.endswith(('.cmd', '.py')):
                shutil.copy(P(*d, f), os.path.join(top, 'apn', f)); nd += 1
    counts['apn (drivers and scripts)'] = nd
    for k, v in counts.items():
        print(f'{k if k.startswith("apn") else "runs/" + k}: {v} files')


if __name__ == '__main__':
    main()
