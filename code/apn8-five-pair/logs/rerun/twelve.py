# Which known classes the census's 4-dimensional pairs belong to (the page's "twelve ... four in [3], two of them
# Beierle and Leander's functions 7 and 9 of apn_8bit.txt, and eight among Bellini's new classes"). Written for this
# folder; prints no lookup table. Run from a folder that holds the outside data in the repository's layout:
#   runs/bellini8/quadratic-apn-classes-n8-n10/n8/classes/part_*.tsv   Bellini's class list (key, M, status, sources)
#   runs/r3b/bgp_quad.bin        the database of [3] as apn/r3b_extract.py writes it: <u32 id><u32 ccz_id><28 bytes>,
#                                bit 28k+m = the coefficient of x_i x_j (the m-th pair i < j) in output coordinate k
#   runs/known/langevin/apn-11888039-may-2025-8.txt.gz, runs/known/apn_8bit.txt
#   python logs/rerun/twelve.py      (this folder's outputs/census/ gives the keys, ids and lines to look at)
# Standard library only. A separate Claude Opus 5.5 instance, for Rowen, 2026-12-09.
import glob, gzip, os, re, struct

CENSUS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'outputs', 'census')
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]


def hits(name):
    """census lines with a 4-dimensional pair: key -> 'U=..;W=..'"""
    out = {}
    for line in open(os.path.join(CENSUS, name), encoding='utf-8'):
        t = line.split()
        if t and 'P4' in t and t[t.index('P4') + 1] != '0':
            out[t[0]] = ' '.join(x for x in t if x.startswith('U='))
    return out


def word_of_lut(F):
    """the 224-bit word of bgp_quad.bin for a quadratic lookup table"""
    w = 0
    for m, (i, j) in enumerate(PAIRS):
        d = F[(1 << i) ^ (1 << j)] ^ F[1 << i] ^ F[1 << j] ^ F[0]
        for k in range(8):
            if d >> k & 1:
                w |= 1 << (28 * k + m)
    return w


def main():
    bg, be, la, bl = hits('bgp.txt'), hits('bellini.txt'), hits('langevin.txt'), hits('bl21.txt')
    print(f'census lines with a 4-dimensional pair: [3] {len(bg)}, Bellini\'s tables {len(be)}, Langevin\'s file {len(la)}; '
          f'Beierle and Leander\'s apn_8bit.txt (bl21.txt) {len(bl)}')
    # 1. Bellini's eight keys in his class list
    src = {}
    for path in sorted(glob.glob('runs/bellini8/quadratic-apn-classes-n8-n10/n8/classes/part_*.tsv')):
        for line in open(path, encoding='utf-8'):
            t = line.rstrip('\n').split('\t')
            if t[0] in be:
                src[t[0]] = (t[1], t[3])
    only = [k for k in be if src.get(k, ('', ''))[1] == 'bellini26']
    print(f'Bellini\'s {len(be)} keys in his class list: {len(src)} found; M {sorted({m for m, _ in src.values()})}; '
          f'sources "bellini26" only: {len(only)} of {len(be)}')
    # 2. the database of [3]: ids and classes
    ids = {}
    for k in bg:
        a, b = k.split(':')[1].split('/')
        ids[int(a)] = int(b)
    print(f'[3]: records {sorted(ids)}, their ccz_id {sorted(set(ids.values()))}: {len(set(ids.values()))} classes')
    want = set(ids)
    word = {}
    with open('runs/r3b/bgp_quad.bin', 'rb') as f:
        while True:
            buf = f.read(36 * 65536)
            if not buf:
                break
            for off in range(0, len(buf), 36):
                i, _ = struct.unpack_from('<II', buf, off)
                if i in want:
                    word[i] = int.from_bytes(buf[off + 8:off + 36], 'little')
    # 3. Langevin's two lines and Beierle and Leander's two, against those records: the same U and W, and the same
    # quadratic part (then the same function up to affine terms, so the same class)
    uw_of = {int(k.split(':')[1].split('/')[0]): uw for k, uw in bg.items()}

    def report(name, F, uw):
        same_uw = sorted(r for r in uw_of if uw_of[r] == uw)
        same_q = sorted(r for r in word if len(F) == 256 and word_of_lut(F) == word[r])
        print(f'{name}: the U and W of [3]\'s record(s) {same_uw}; the quadratic part of record(s) {same_q}')

    lines = {int(k.split(':')[1]): uw for k, uw in la.items()}
    luts = {}
    with gzip.open('runs/known/langevin/apn-11888039-may-2025-8.txt.gz', 'rt', encoding='ascii') as f:
        for n, line in enumerate(f, 1):
            if n in lines:
                luts[n] = [int(x) for x in re.findall(r'\d+', line)]
                if len(luts) == len(lines):
                    break
    for n in sorted(lines):
        report(f'Langevin\'s line {n}', luts[n], lines[n])
    bl_lines = {int(k.split(':')[1]): uw for k, uw in bl.items()}
    with open('runs/known/apn_8bit.txt', encoding='ascii') as f:
        for n, line in enumerate(f, 1):
            if n in bl_lines:
                report(f'apn_8bit.txt line {n}', [int(x) for x in re.findall(r'\d+', line)], bl_lines[n])


if __name__ == '__main__':
    main()
