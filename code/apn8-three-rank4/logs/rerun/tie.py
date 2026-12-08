# Ties each binary that ran to a build of the bundle's sources: dumpbin /disasm of both (the 'Dump of file' line
# dropped), sha256 of each file, and where the files differ byte by byte. Prints one block per pair.
#   python tie.py <pairs file>     lines: <exe that ran> <exe built from the bundle> <what it ran>
import hashlib, os, struct, subprocess, sys

VCVARS = r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'


def disasm(path):
    cmd = 'call "%s" >nul 2>nul && dumpbin /nologo /disasm "%s"' % (VCVARS, path)
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if not l.startswith('Dump of file')]


def pe_fields(b):
    """byte ranges of the fields every build changes: COFF TimeDateStamp, optional-header CheckSum, debug directory
    TimeDateStamps, and the RSDS record's GUID and age"""
    pe = struct.unpack_from('<I', b, 0x3c)[0]
    out = {'COFF TimeDateStamp': range(pe + 8, pe + 12)}
    opt = pe + 24
    magic = struct.unpack_from('<H', b, opt)[0]
    out['CheckSum'] = range(opt + 64, opt + 68)
    nsec = struct.unpack_from('<H', b, pe + 6)[0]
    optsize = struct.unpack_from('<H', b, pe + 20)[0]
    dd = opt + (112 if magic == 0x20b else 96)
    dbg_rva, dbg_size = struct.unpack_from('<II', b, dd + 6 * 8)
    secs = []
    for i in range(nsec):
        s = opt + optsize + 40 * i
        vsize, va, rsize, raw = struct.unpack_from('<IIII', b, s + 8)
        secs.append((va, max(vsize, rsize), raw))
    def off(rva):
        for va, size, raw in secs:
            if va <= rva < va + size: return raw + rva - va
    if dbg_rva:
        o = off(dbg_rva)
        for i in range(dbg_size // 28):
            e = o + 28 * i
            out['debug directory %d TimeDateStamp' % i] = range(e + 4, e + 8)
            typ, size, _, ptr = struct.unpack_from('<IIII', b, e + 12)
            if typ == 2 and b[ptr:ptr + 4] == b'RSDS':
                out['debug record (RSDS) GUID and age'] = range(ptr + 4, ptr + 24)
            if typ == 16:
                out['debug directory %d (repro hash)' % i] = range(ptr, ptr + size)
    return out


for line in open(sys.argv[1]):
    if not line.strip() or line.startswith('#'): continue
    ran, built, what, *how = line.rstrip('\n').split('\t')
    a, b = open(ran, 'rb').read(), open(built, 'rb').read()
    da, db = disasm(ran), disasm(built)
    print('%s  sha256 %s  (%s)' % (os.path.basename(ran), hashlib.sha256(a).hexdigest(), what))
    same = da == db and len(da) > 1000
    print('  against %s built from %s: disassembly %d and %d lines, %s' % (
        os.path.basename(built), how[0] if how else 'this folder', len(da), len(db), 'IDENTICAL' if same else 'DIFFERENT (%d lines differ)' % (
            sum(1 for x, y in zip(da, db) if x != y) + abs(len(da) - len(db)))))
    if len(a) != len(b):
        print('  file sizes differ: %d and %d' % (len(a), len(b)))
    else:
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        fields = pe_fields(a)
        where = {}
        for i in diff:
            name = next((n for n, r in fields.items() if i in r), 'elsewhere')
            where[name] = where.get(name, 0) + 1
        other = [i for i in diff if not any(i in r for r in fields.values())]
        runs_ = []
        for i in other:
            if runs_ and i - runs_[-1][1] <= 16: runs_[-1][1] = i
            else: runs_.append([i, i])
        # MSVC names each lambda's type with 32 hex digits, a hash of the source file's path: the same digits at each place
        import re
        hexes = [bytes(a[s - 40:e + 40]) for s, e in runs_]
        lam = all(re.search(rb'[0-9a-f]{32}', h) for h in hexes) and len({re.search(rb'[0-9a-f]{32}', h).group(0) for h in hexes}) == 1 if hexes else False
        nts = sum(v for k, v in where.items() if k != 'elsewhere')
        print('  files: %d bytes each, %d differ: %d in the two timestamps every build changes (the COFF header\'s and the debug directory\'s)%s' % (
            len(a), len(diff), nts,
            '' if not other else '; %d in %d places, the 32 hex digits in the names of lambda types (a hash of the source file\'s path)' % (len(other), len(runs_)) if lam
            else '; %d ELSEWHERE in %d places' % (len(other), len(runs_))))
