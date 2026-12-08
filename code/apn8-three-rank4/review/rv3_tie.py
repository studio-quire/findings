"""rv3_tie.py: is a binary that ran the build of the source in the tree? Claude Fable 5.2, 2026-12-06.
usage: python apn/rv3_tie.py <exe that ran> <fresh rebuild of the same source under its original file name>
Compares 'dumpbin /disasm' of the two (without the 'Dump of file' line) and their section sizes."""
import hashlib, os, subprocess, sys

VCVARS = r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'


def dump(path, what):
    cmd = 'call "%s" >nul 2>nul && dumpbin /nologo %s "%s"' % (VCVARS, what, path)
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if not l.startswith('Dump of file')]


a, b = sys.argv[1], sys.argv[2]
da, db = dump(a, '/disasm'), dump(b, '/disasm')
same = da == db
print('%s vs %s' % (a, b))
print('  disassembly: %d and %d lines, sha256 %s / %s: %s' % (
    len(da), len(db), hashlib.sha256('\n'.join(da).encode()).hexdigest()[:16], hashlib.sha256('\n'.join(db).encode()).hexdigest()[:16],
    'IDENTICAL' if same and len(da) > 1000 else 'DIFFERENT'))
if not same:
    n = sum(1 for x, y in zip(da, db) if x != y)
    print('  differing lines %d' % n)
ra, rb = open(a, 'rb').read(), open(b, 'rb').read()
print('  file sizes %d / %d; differing bytes %d' % (len(ra), len(rb), sum(1 for x, y in zip(ra, rb) if x != y) if len(ra) == len(rb) else -1))
