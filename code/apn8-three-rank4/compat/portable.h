// portable.h: lets the sources (written for MSVC) build with gcc or clang on x86-64. Force-included by the gcc/clang
// build line (-include compat/portable.h); MSVC builds don't use it. It changes no logic: each shim reproduces the
// MSVC intrinsic's result exactly, including at 0.
//   __popcnt(x), __popcnt64(x)               MSVC population counts
//   _BitScanForward(&i, m)                   index of the lowest set bit of a 32-bit m; returns 0 (i untouched) if m = 0
//   _BitScanReverse(&i, m)                   index of the highest set bit; returns 0 (i untouched) if m = 0
//   _BitScanForward64(&i, m)                 index of the lowest set bit of a 64-bit m; returns 0 (i untouched) if m = 0
// _pext_u32, _pdep_u32 and the AVX2 intrinsics come from the compiler's own headers (build with -mavx2 -mbmi2).
// Not built or run by its author: no gcc or clang was on the machine that ran the searches (README.md, Builds).
#pragma once
#if !defined(_MSC_VER)

// The compiler's own intrinsic headers first, so their declarations come before the macros below.
#include <x86intrin.h>

static inline unsigned quire_popcnt(unsigned x) { return (unsigned)__builtin_popcount(x); }
static inline unsigned long long quire_popcnt64(unsigned long long x) { return (unsigned long long)__builtin_popcountll(x); }
static inline unsigned char quire_bsf(unsigned long* i, unsigned m) {
    if (!m) return 0;
    *i = (unsigned long)__builtin_ctz(m);
    return 1;
}
static inline unsigned char quire_bsr(unsigned long* i, unsigned m) {
    if (!m) return 0;
    *i = (unsigned long)(31 - __builtin_clz(m));
    return 1;
}
static inline unsigned char quire_bsf64(unsigned long* i, unsigned long long m) {
    if (!m) return 0;
    *i = (unsigned long)__builtin_ctzll(m);
    return 1;
}
#undef __popcnt
#undef __popcnt64
#undef _BitScanForward
#undef _BitScanReverse
#undef _BitScanForward64
#define __popcnt(x) quire_popcnt((unsigned)(x))
#define __popcnt64(x) quire_popcnt64((unsigned long long)(x))
#define _BitScanForward(i, m) quire_bsf((i), (unsigned)(m))
#define _BitScanReverse(i, m) quire_bsr((i), (unsigned)(m))
#define _BitScanForward64(i, m) quire_bsf64((i), (unsigned long long)(m))

#endif // !_MSC_VER
