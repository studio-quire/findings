// m5b_core.h: alternating forms on V = F_2^8 for search B of M <= 4 (Claude Opus 5.5, 2026-12-13).
// Written apart from search A (m5a*) and from Fable's decider (m5f_dec.cpp).
//
// A form is a 28-bit vector f: bit k = entry (PI[k], PJ[k]), pairs (i<j) in row-major order (0,1)..(0,7),(1,2)..
// (6,7). Rows (u64, byte i = row i, bit j = entry (i,j)) are the hex format of runs/m5/est300.txt. Points of V are
// bytes, e_i = 1 << i. f(x, y) = parity(f & WEDGE[x][y]).
// g in GL(8,2) is given by columns cols[i] = g(e_i); the pullback g*f (x,y) = f(gx, gy). "g*W = W'" below always
// means the pullback.
#pragma once
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <algorithm>
#include <intrin.h>
#include <immintrin.h>

typedef uint64_t u64; typedef uint32_t u32; typedef uint16_t u16; typedef uint8_t u8; typedef int64_t i64;

namespace m5b {

static int PI[28], PJ[28], KIDX[8][8];
static u32 WEDGE[256][256];
static u8 *PF6T = nullptr;          // 2^21: bit (j-1) = Pf of the 6x6 minor on {1..7}\{j}
static u64 UTMASK = 0;              // bits 8i+j, i<j
static const u64 GL8 = 5348063769211699200ull;   // |GL(8,2)|

static inline int par32(u32 v) { return __popcnt(v) & 1; }
static inline int par64(u64 v) { return (int)(__popcnt64(v) & 1); }

static inline u64 transpose8(u64 x) {
    u64 t;
    t = (x ^ (x >> 7)) & 0x00AA00AA00AA00AAull; x = x ^ t ^ (t << 7);
    t = (x ^ (x >> 14)) & 0x0000CCCC0000CCCCull; x = x ^ t ^ (t << 14);
    t = (x ^ (x >> 28)) & 0x00000000F0F0F0F0ull; x = x ^ t ^ (t << 28);
    return x;
}
static inline u64 to_rows(u32 f) { u64 u = _pdep_u64(f, UTMASK); return u | transpose8(u); }
static inline u32 to_packed(u64 r) { return (u32)_pext_u64(r, UTMASK); }
static inline u8 row(u64 r, int i) { return (u8)(r >> (8 * i)); }

static inline int pf4(u32 f, int a, int b, int c, int d) {
    auto e = [&](int i, int j) { return (int)(f >> KIDX[i][j] & 1); };
    return (e(a, b) & e(c, d)) ^ (e(a, c) & e(b, d)) ^ (e(a, d) & e(b, c));
}
static int pf6(u32 f, const int *S) {
    int r = 0;
    for (int k = 1; k < 6; k++) {
        if (!(f >> KIDX[S[0]][S[k]] & 1)) continue;
        int T[4], n = 0; for (int q = 1; q < 6; q++) if (q != k) T[n++] = S[q];
        r ^= pf4(f, T[0], T[1], T[2], T[3]);
    }
    return r;
}
static inline int pf8(u32 f) { return par32((f & 0x7F) & PF6T[f >> 7]); }

static void init() {
    int k = 0;
    for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { PI[k] = i; PJ[k] = j; KIDX[i][j] = KIDX[j][i] = k; k++; }
    for (int i = 0; i < 8; i++) KIDX[i][i] = -1;
    UTMASK = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) UTMASK |= 1ull << (8 * i + j);
    for (int x = 0; x < 256; x++) for (int y = 0; y < 256; y++) {
        u32 w = 0;
        for (int q = 0; q < 28; q++) if ((((x >> PI[q]) & (y >> PJ[q])) ^ ((x >> PJ[q]) & (y >> PI[q]))) & 1) w |= 1u << q;
        WEDGE[x][y] = w;
    }
    if (!PF6T) {
        PF6T = (u8 *)malloc(1u << 21);
        for (u32 M = 0; M < (1u << 21); M++) {
            u32 f = M << 7; u8 v = 0;
            for (int j = 1; j <= 7; j++) {
                int S[6], n = 0; for (int i = 1; i <= 7; i++) if (i != j) S[n++] = i;
                v |= (u8)(pf6(f, S) << (j - 1));
            }
            PF6T[M] = v;
        }
    }
}

static inline int fval(u32 f, int x, int y) { return par32(f & WEDGE[x][y]); }

// T[x] = the functional f(x, .) as a byte: f(x,y) = parity(T[x] & y)
static inline void ftab(u32 f, u8 *T) {
    u64 r = to_rows(f); T[0] = 0;
    for (int x = 1; x < 256; x++) { unsigned long b; _BitScanForward(&b, x); T[x] = T[x & (x - 1)] ^ row(r, (int)b); }
}

// kernel (radical) of a form: returns its dimension, basis vectors in bas
static inline int kernel(u32 f, u8 *bas) {
    u64 r = to_rows(f); u16 v[8];
    for (int i = 0; i < 8; i++) v[i] = (u16)(row(r, i) | (1u << (8 + i)));
    int rk = 0;
    for (int b = 0; b < 8; b++) {
        int p = -1; for (int i = rk; i < 8; i++) if (v[i] >> b & 1) { p = i; break; }
        if (p < 0) continue;
        std::swap(v[p], v[rk]);
        for (int i = 0; i < 8; i++) if (i != rk && (v[i] >> b & 1)) v[i] ^= v[rk];
        rk++;
    }
    for (int i = rk; i < 8; i++) bas[i - rk] = (u8)(v[i] >> 8);
    return 8 - rk;
}
static inline int rankf(u32 f) { if (pf8(f)) return 8; u8 b[8]; return 8 - kernel(f, b); }

// dimension of the span of byte vectors
static inline int dimspan(const u8 *v, int n) {
    u8 piv[8] = {0}; int d = 0;
    for (int i = 0; i < n; i++) {
        u8 x = v[i];
        for (int b = 7; b >= 0 && x; b--) if (x >> b & 1) { if (piv[b]) x ^= piv[b]; else { piv[b] = x; d++; x = 0; } }
    }
    return d;
}
struct Set256 { u64 w[4]; };
static inline bool in256(const Set256 &s, int x) { return s.w[x >> 6] >> (x & 63) & 1; }
static inline void add256(Set256 &s, int x) { s.w[x >> 6] |= 1ull << (x & 63); }
static inline Set256 extend256(const Set256 &s, int y) {   // span(s) + <y>, s a subspace
    Set256 r = s; for (int z = 0; z < 256; z++) if (in256(s, z)) add256(r, z ^ y); return r;
}

// all forms of the space spanned by b[0..k-1]: F[c] = sum of b[s] over bits s of c
static inline void combos(const u32 *b, int k, u32 *F) { F[0] = 0; for (int c = 1; c < (1 << k); c++) { unsigned long s; _BitScanForward(&s, c); F[c] = F[c & (c - 1)] ^ b[s]; } }

// slow, direct tests: DR = k-dim with pairwise disjoint radicals (every x != 0 has rank of (b_s(x,.))_s >= k-1);
// DDR = DR and every nonzero form degenerate
static bool is_dr(const u32 *b, int k) {
    static thread_local u8 T[8][256]; for (int s = 0; s < k; s++) ftab(b[s], T[s]);
    u32 F[256]; combos(b, k, F); for (int c = 1; c < (1 << k); c++) if (!F[c]) return false;
    for (int x = 1; x < 256; x++) { u8 v[8]; for (int s = 0; s < k; s++) v[s] = T[s][x]; if (dimspan(v, k) < k - 1) return false; }
    return true;
}
static bool is_ddr(const u32 *b, int k) {
    if (!is_dr(b, k)) return false;
    u32 F[256]; combos(b, k, F);
    for (int c = 1; c < (1 << k); c++) if (pf8(F[c])) return false;
    return true;
}

// pullback g*f, g given by columns
static inline u32 pullback(u32 f, const u8 *cols) {
    u8 T[256]; ftab(f, T); u32 r = 0;
    for (int q = 0; q < 28; q++) r |= (u32)par32(T[cols[PI[q]]] & cols[PJ[q]]) << q;
    return r;
}

// ---------------------------------------------------------------------------------------------------------------
// Isometry search. A space with an ordered basis b[0..k-1] (k <= 5); sig[x] = bitmask over c in 1..2^k-1 of the
// forms c.b whose radical holds x. If g*B.b[s] = A.b[s] for all s then B.sig[g x] = A.sig[x].
struct Sp {
    int k; u32 b[5]; u8 T[5][256]; u32 sig[256];
    void set(const u32 *bb, int kk) {
        k = kk; for (int s = 0; s < k; s++) { b[s] = bb[s]; ftab(b[s], T[s]); }
        for (int x = 0; x < 256; x++) {
            u8 v[32]; v[0] = 0; u32 m = 0;
            for (int c = 1; c < (1 << k); c++) { unsigned long s; _BitScanForward(&s, c); v[c] = v[c & (c - 1)] ^ T[s][x]; if (!v[c]) m |= 1u << c; }
            sig[x] = m;
        }
    }
};

// Count g in GL(8,2) with g*B.b[s] = A.b[s] for all s (stops at limit); the first solution's columns go to cols_out.
// Exhaustive DFS over images u_i = g f_i of a basis f of V chosen from A's smallest sig classes; a candidate must
// have the same sig and meet B.b[s](u_i, u_l) = A.b[s](f_i, f_l) for all l < i. At depth 8 those equalities on a
// basis are exactly g*B.b[s] = A.b[s].
static i64 count_isom(const Sp &A, const Sp &B, i64 limit, u8 *cols_out = nullptr) {
    const int k = A.k;
    u32 sa[255], sb[255];
    for (int x = 1; x < 256; x++) { sa[x - 1] = A.sig[x]; sb[x - 1] = B.sig[x]; }
    std::sort(sa, sa + 255); std::sort(sb, sb + 255);
    if (memcmp(sa, sb, sizeof sa)) return 0;
    int csize[256];
    for (int x = 1; x < 256; x++) { auto r = std::equal_range(sa, sa + 255, A.sig[x]); csize[x] = (int)(r.second - r.first); }
    int f[8], nf = 0; Set256 span = {{1, 0, 0, 0}};
    {
        int order[255]; for (int i = 0; i < 255; i++) order[i] = i + 1;
        std::stable_sort(order, order + 255, [&](int a, int b) { return csize[a] < csize[b]; });
        for (int i = 0; i < 255 && nf < 8; i++) {
            int x = order[i]; if (in256(span, x)) continue;
            f[nf++] = x; span = extend256(span, x);
        }
    }
    int cand[8][256], nc[8];
    for (int i = 0; i < 8; i++) { nc[i] = 0; for (int y = 1; y < 256; y++) if (B.sig[y] == A.sig[f[i]]) cand[i][nc[i]++] = y; }
    u32 need[8][8];
    for (int i = 0; i < 8; i++) for (int l = 0; l < i; l++) { u32 v = 0; for (int s = 0; s < k; s++) v |= (u32)par32(A.T[s][f[i]] & f[l]) << s; need[i][l] = v; }
    int u[8]; Set256 sp[9]; sp[0] = {{1, 0, 0, 0}};
    int idx[8]; int lev = 0; idx[0] = -1; i64 cnt = 0;
    while (lev >= 0) {
        idx[lev]++;
        if (idx[lev] >= nc[lev]) { lev--; continue; }
        int y = cand[lev][idx[lev]];
        if (in256(sp[lev], y)) continue;
        bool ok = true;
        for (int l = 0; l < lev && ok; l++) {
            u32 v = 0; for (int s = 0; s < k; s++) v |= (u32)par32(B.T[s][y] & u[l]) << s;
            ok = (v == need[lev][l]);
        }
        if (!ok) continue;
        u[lev] = y;
        if (lev == 7) {
            if (cnt == 0 && cols_out) {
                u16 v[8]; for (int i = 0; i < 8; i++) v[i] = (u16)(f[i] | (u[i] << 8));
                for (int b = 0; b < 8; b++) {
                    int p = -1; for (int i = b; i < 8; i++) if (v[i] >> b & 1) { p = i; break; }
                    std::swap(v[p], v[b]);
                    for (int i = 0; i < 8; i++) if (i != b && (v[i] >> b & 1)) v[i] ^= v[b];
                }
                for (int b = 0; b < 8; b++) cols_out[b] = (u8)(v[b] >> 8);
            }
            if (++cnt >= limit) return cnt;
            continue;
        }
        sp[lev + 1] = extend256(sp[lev], y); lev++; idx[lev] = -1;
    }
    return cnt;
}

// ordered bases of F_2^k as tuples of indices c in 1..2^k-1
static std::vector<std::array<int, 5>> ordered_bases(int k) {
    std::vector<std::array<int, 5>> out;
    std::array<int, 5> t{}; int choice[6]; u32 span[6]; span[0] = 1u; int lev = 0; choice[0] = 0;
    while (lev >= 0) {
        choice[lev]++;
        if (choice[lev] >= (1 << k)) { lev--; continue; }
        int c = choice[lev];
        if (span[lev] >> c & 1) continue;
        t[lev] = c;
        if (lev == k - 1) { out.push_back(t); continue; }
        u32 ns = span[lev]; for (int z = 0; z < (1 << k); z++) if (span[lev] >> z & 1) ns |= 1u << (z ^ c);
        span[lev + 1] = ns; lev++; choice[lev] = 0;
    }
    return out;
}

// |{g : g*W = W}| for W with basis b (k <= 5): sum of count_isom over the ordered bases of W
static i64 stabilizer_order(const u32 *b, int k, const std::vector<std::array<int, 5>> &obases) {
    Sp A; A.set(b, k);
    u32 F[32]; combos(b, k, F);
    i64 tot = 0;
    for (auto &t : obases) {
        u32 bb[5]; for (int s = 0; s < k; s++) bb[s] = F[t[s]];
        Sp B; B.set(bb, k);
        tot += count_isom(A, B, (i64)1 << 62);
    }
    return tot;
}
// is there g with g*W2 = W1? (columns of one such g in cols_out)
static bool isomorphic(const u32 *b1, const u32 *b2, int k, const std::vector<std::array<int, 5>> &obases, u8 *cols_out = nullptr) {
    Sp A; A.set(b1, k);
    u32 F[32]; combos(b2, k, F);
    for (auto &t : obases) {
        u32 bb[5]; for (int s = 0; s < k; s++) bb[s] = F[t[s]];
        Sp B; B.set(bb, k);
        if (count_isom(A, B, 1, cols_out)) return true;
    }
    return false;
}

}  // namespace m5b
