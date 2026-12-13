# Apply the patch exactly as the mail words it (patch_for_mail.txt), to the release's 05a, the way a reader would:
# (a) paste the shear function after apply_L; (b) replace the line in main that calls build_B_rows.
# Writes 05a_mail.c (lift as in the mail) and 05a_mail_v0.c (v = 0).  Reviewer: claude-fable-5-2.
import sys, re
orig, patch, outdir = sys.argv[1:4]
src = open(orig, encoding='utf-8').read().split('\n')
p = open(patch, encoding='utf-8').read()
a = p.split('(a) after apply_L, add\n\n')[1].split('\n(b) in main')[0]
b = p.split('replace the line that calls build_B_rows by\n\n')[1].rstrip('\n')
SHIM = '''#if defined(_MSC_VER) && !defined(__clang__)
#include <intrin.h>
static __inline int msvc_parity(unsigned x) { return (int)(__popcnt(x) & 1u); }
static __inline int msvc_clz(unsigned x) { unsigned long i; _BitScanReverse(&i, x); return 31 - (int)i; }
#define __builtin_parity(x) msvc_parity((unsigned)(x))
#define __builtin_clz(x) msvc_clz((unsigned)(x))
#endif'''
# end of apply_L: first line that is exactly "}" after its definition
i0 = next(i for i, l in enumerate(src) if l.startswith('static inline uint8_t apply_L'))
i1 = next(i for i in range(i0, len(src)) if src[i] == '}')
main0 = next(i for i, l in enumerate(src) if l.startswith('int main'))
calls = [i for i in range(main0, len(src)) if 'build_B_rows(' in src[i]]
assert len(calls) == 1, calls
inc = next(i for i, l in enumerate(src) if l.startswith('#include "case_b_830.h"'))
def make(bl):
    s = list(src)
    s[calls[0]] = bl
    s[i1] = '}\n' + a.rstrip('\n')
    s[inc] = SHIM + '\n' + s[inc]
    return '\n'.join(s)
open(outdir + '/05a_mail.c', 'w', encoding='utf-8', newline='\n').write(make(b))
b0 = re.sub(r'int v0 = \d+, v1 = \d+, v2 = \d+;', 'int v0 = 0, v1 = 0, v2 = 0;', b)
assert b0 != b
open(outdir + '/05a_mail_v0.c', 'w', encoding='utf-8', newline='\n').write(make(b0))
print('ok')
