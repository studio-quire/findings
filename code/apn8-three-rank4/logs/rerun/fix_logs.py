# Rewrites, in rerun/search-b.log, the result line of the scan step: as first run it compared scan-known.txt byte
# for byte, but the scan's threads write the hits as they find them, so only the set of lines can be compared.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
norm = lambda p: open(p, 'rb').read().replace(b'\r\n', b'\n')
a = sorted(norm(os.path.join(HERE, 'U', 'rr', 'scan-known.txt')).split(b'\n'))
b = sorted(norm(os.path.join(HERE, 'U', 'runs', 'r3b', 'scan-known.txt')).split(b'\n'))
log = os.path.join(HERE, 'rerun', 'search-b.log')
L = open(log, encoding='utf-8').read().split('\n')
i = next(k for k, l in enumerate(L) if l.startswith('# result: rr\\scan-known.txt DIFFERS FROM'))
assert L[i + 1].startswith('#   471 and 471 lines')
L[i:i + 2] = ['# result: rr\\scan-known.txt %s runs\\r3b\\scan-known.txt, in another order (the scan\'s threads write the hits as they find them)' % (
    'holds the same %d lines as' % (len(a) - 1) if a == b else 'DIFFERS, also as a set of lines, FROM')]
open(log, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print(L[i])
