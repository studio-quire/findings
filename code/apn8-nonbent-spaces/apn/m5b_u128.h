// m5b_u128.h: unsigned 128-bit counts for orbit masses (MSVC has no __int128). Claude Opus 5.5, 2026-12-13.
#pragma once
#include <cstdint>
#include <string>
#include <intrin.h>

struct U128 {
    uint64_t lo = 0, hi = 0;
    static U128 mul(uint64_t a, uint64_t b) { U128 r; r.lo = _umul128(a, b, &r.hi); return r; }
    U128 &operator+=(const U128 &o) { unsigned char c = _addcarry_u64(0, lo, o.lo, &lo); _addcarry_u64(c, hi, o.hi, &hi); return *this; }
    bool operator==(const U128 &o) const { return lo == o.lo && hi == o.hi; }
    bool operator!=(const U128 &o) const { return !(*this == o); }
    bool operator<(const U128 &o) const { return hi < o.hi || (hi == o.hi && lo < o.lo); }
    // divide by a small d; returns the remainder
    uint64_t divmod(uint64_t d) {
        uint64_t r1, r2; uint64_t qh = hi / d; r1 = hi % d;
        uint64_t ql = _udiv128(r1, lo, d, &r2); hi = qh; lo = ql; return r2;
    }
    std::string str() const {
        U128 t = *this; std::string s;
        if (!t.lo && !t.hi) return "0";
        while (t.lo || t.hi) { uint64_t r = t.divmod(10); s.insert(s.begin(), (char)('0' + r)); }
        return s;
    }
};
