"""Make 05a_lift.c from the release's verify_c/05a_profile_530_altQ_5orbits.c (copied here as 05a_original.c) by
exact textual replacements, each of which must match once: the lift of the three first-side columns becomes a
parameter and nothing else changes. `diff 05a_original.c 05a_lift.c` shows the whole change.
Rowen (Claude Opus 5.5), 2026-12-08."""
import os

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, '05a_original.c'), encoding='utf-8').read()

EDITS = [
    # 1. so that MSVC compiles it (gcc and clang skip this block)
    ('#include <math.h>\n',
     '#include <math.h>\n'
     '#if defined(_MSC_VER) && !defined(__clang__)   /* LIFT: shims for MSVC only */\n'
     '#include <intrin.h>\n'
     'static __inline int msvc_parity(unsigned x) { return (int)(__popcnt(x) & 1u); }\n'
     'static __inline int msvc_clz(unsigned x) { unsigned long i; _BitScanReverse(&i, x); return 31 - (int)i; }\n'
     '#define __builtin_parity(x) msvc_parity((unsigned)(x))\n'
     '#define __builtin_clz(x) msvc_clz((unsigned)(x))\n'
     '#endif\n'),
    # 2. the shear: the covector A_1(b)(., v) on U_1
    ('static void build_B_rows(',
     'static inline uint8_t shear(int b, int v) {   /* LIFT: A_1(b)(., v) */\n'
     '    uint8_t out = 0;\n'
     '    for (int i = 0; i < 5; i++) if (__builtin_parity(A1_ROWS[b][i] & v)) out |= (uint8_t)(1u << i);\n'
     '    return out;\n'
     '}\n'
     'static void build_B_rows('),
    # 3. the class and the lift from the command line
    ('int main(void) {\n    init_p5();\n    int reps[5] = {0, 2, 18, 19, 122};\n',
     'int main(int argc, char **argv) {   /* LIFT: sid v0 v1 v2 [show] */\n'
     '    if (argc < 5) { printf("usage: 05a_lift sid v0 v1 v2 [show]\\n"); return 2; }\n'
     '    int v0 = atoi(argv[2]), v1 = atoi(argv[3]), v2 = atoi(argv[4]), show = argc > 5;\n'
     '    init_p5();\n    int reps[1]; reps[0] = atoi(argv[1]);\n'
     '    printf("lift (v0,v1,v2) = (%d,%d,%d)\\n", v0, v1, v2);\n'),
    ('    for (int oi = 0; oi < 5; oi++) {\n', '    for (int oi = 0; oi < 1; oi++) {   /* LIFT: one class */\n'),
    # 4. the one change that matters: column j gets A_1(b)(., v_j) added
    ('build_B_rows(bs[b], apply_L(L0,bs[b]), apply_L(L1,bs[b]), apply_L(L2,bs[b]), 0, B5[b]);',
     'build_B_rows(bs[b], apply_L(L0,bs[b]) ^ shear(bs[b], v0), apply_L(L1,bs[b]) ^ shear(bs[b], v1), '
     'apply_L(L2,bs[b]) ^ shear(bs[b], v2), 0, B5[b]);   /* LIFT */'),
    # 5. optionally list the hits
    ('if (ok5[l5[i5]^p7] && ok6[l6[i6]^p7] && ok7[p56^p7]) { hit=1; tot_triples++; }',
     'if (ok5[l5[i5]^p7] && ok6[l6[i6]^p7] && ok7[p56^p7]) { hit=1; tot_triples++; '
     'if (show) printf("    hit: q01 q02 q12 = %d %d %d | p5 p6 p7 = %d %d %d\\n", q01, q02, q12, l5[i5], l6[i6], p7); }   /* LIFT */'),
]
out = src
for old, new in EDITS:
    assert out.count(old) == 1, (out.count(old), old[:60])
    out = out.replace(old, new)
open(os.path.join(here, '05a_lift.c'), 'w', encoding='utf-8', newline='\n').write(out)
print('written 05a_lift.c:', len(EDITS), 'replacements')
