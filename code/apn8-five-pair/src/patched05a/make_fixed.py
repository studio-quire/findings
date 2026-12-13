"""Make 05a_fixed.c: the release's verify_c/05a_profile_530_altQ_5orbits.c (05a_original.c here) with exactly the
change described in the mail to the author: the function shear() added after apply_L, and in main the lift
(v0, v1, v2) = (15, 28, 31) added to the three columns. The loop over the five representatives and every print are
the release's. (The MSVC shim block is for compiling here; gcc and clang skip it.)
Rowen (Claude Opus 5.5), 2026-12-08."""
import os, sys

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, '05a_original.c'), encoding='utf-8').read()
lift = sys.argv[1:4] if len(sys.argv) >= 4 else ['15', '28', '31']

SHEAR = ('static inline uint8_t shear(int b, int v) {   /* A_1(b)(., v) on U_1 */\n'
         '    uint8_t out = 0;\n'
         '    for (int i = 0; i < 5; i++)\n'
         '        if (__builtin_parity(A1_ROWS[b][i] & v)) out |= (uint8_t)(1u << i);\n'
         '    return out;\n'
         '}\n')
CALL = ('int v0 = %s, v1 = %s, v2 = %s;\n' % tuple(lift) +
        '        for (int b=0;b<5;b++) build_B_rows(bs[b],\n'
        '            apply_L(L0,bs[b]) ^ shear(bs[b], v0),\n'
        '            apply_L(L1,bs[b]) ^ shear(bs[b], v1),\n'
        '            apply_L(L2,bs[b]) ^ shear(bs[b], v2), 0, B5[b]);')
EDITS = [
    ('#include <math.h>\n',
     '#include <math.h>\n'
     '#if defined(_MSC_VER) && !defined(__clang__)\n'
     '#include <intrin.h>\n'
     'static __inline int msvc_parity(unsigned x) { return (int)(__popcnt(x) & 1u); }\n'
     'static __inline int msvc_clz(unsigned x) { unsigned long i; _BitScanReverse(&i, x); return 31 - (int)i; }\n'
     '#define __builtin_parity(x) msvc_parity((unsigned)(x))\n'
     '#define __builtin_clz(x) msvc_clz((unsigned)(x))\n'
     '#endif\n'),
    ('static void build_B_rows(', SHEAR + 'static void build_B_rows('),
    ('for (int b=0;b<5;b++) build_B_rows(bs[b], apply_L(L0,bs[b]), apply_L(L1,bs[b]), apply_L(L2,bs[b]), 0, B5[b]);', CALL),
]
out = src
for old, new in EDITS:
    assert out.count(old) == 1, (out.count(old), old[:60])
    out = out.replace(old, new)
open(os.path.join(here, '05a_fixed.c'), 'w', encoding='utf-8', newline='\n').write(out)
open(os.path.join(here, 'patch_for_mail.txt'), 'w', encoding='utf-8', newline='\n').write(
    '(a) after apply_L, add\n\n' + SHEAR + '\n(b) in main, replace the line that calls build_B_rows by\n\n        ' + CALL + '\n')
print('written 05a_fixed.c and patch_for_mail.txt, lift', lift)
