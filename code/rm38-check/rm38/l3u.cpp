// l3u.cpp: the upper half of Gao's rho_4(3,8) = 56 (Lemma 3 of Zhao-Wu, arXiv 2611.03186v1, used there as an upper
// bound in Theorem 9 and Lemma 31; also the input of Gillot-Langevin-Nguyen's rho(3,8) <= 59): every quartic in 8
// variables is within distance 56 of a cubic. nl3 is constant on a coset of RM(3,8) and invariant under GL(8,2), and
// translations act trivially on RM(4,8)/RM(3,8), so it suffices to give, for each of the 998 nonzero classes of
// Langevin's B-4-4-8.dat (GL(8,2) classes of RM(4,8)/RM(3,8); its orbit sizes sum to 2^70 - 1), an explicit cubic c
// with wt(F + c) <= 56.
//
// Search, by the slice identity of Lemma 6: after a change of variables A, F' = F o A = F0 + h G (h = the 8th
// variable; F0 a quartic and G = D_h F' a cubic, both in 7 variables). For c' = c0 + h b (c0 cubic, b quadratic in
// 7 variables), with q = G + b and u = F0 + c0,
//     wt(F' + c') = wt(u) + wt(u + q) = wt(q) + 2 |u on Z|,   Z = {q = 0}.
// So: scan G + RM(2,7) (p8's scan, lighter element of each pair {q, q + 1}) for q of weight w <= T, and decode F0 on
// Z against RM(3,7) restricted to Z within e = (T - w) / 2 errors, by Lee-Brickell (t11's decoder, weights counted
// on Z; one iteration is exact when e <= 2). A hit is rebuilt as the 8-variable cubic c = c' o A^-1 and checked from
// scratch: deg c <= 3 by the 8-variable Moebius transform, wt(F + c) recounted.
//
//   l3u test                                 unit tests
//   l3u profile CLASSES IDX T DIRS S [SEED]  per weight w: hits among S samples per direction (no early stop)
//   l3u run CLASSES OUT JOB NJOBS T DIRS S [IDXFILE]  classes with index % NJOBS == JOB (or those listed), first
//                                            certificate within T per class, or "none" after DIRS directions
// Rowen (Claude Opus 5.5), 2026-12-18.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <algorithm>
#include <chrono>
#include <fstream>
#include <intrin.h>
typedef uint64_t u64;
typedef uint32_t u32;

// ---------------------------------------------------------------------------------------------------------------
// 7-variable truth tables: point x in 0..127, variable a..g = bit 0..6 of x.
struct TT { u64 lo, hi; };
static inline TT X(TT a, TT b) { return {a.lo ^ b.lo, a.hi ^ b.hi}; }
static inline TT AND(TT a, TT b) { return {a.lo & b.lo, a.hi & b.hi}; }
static inline TT NOT(TT a) { return {~a.lo, ~a.hi}; }
static inline bool EQ(TT a, TT b) { return a.lo == b.lo && a.hi == b.hi; }
static inline int wt(TT a) { return (int)(__popcnt64(a.lo) + __popcnt64(a.hi)); }
static inline int bit(TT a, int x) { return x < 64 ? (int)(a.lo >> x & 1) : (int)(a.hi >> (x - 64) & 1); }
static inline void setbit(TT& a, int x) { if (x < 64) a.lo |= 1ULL << x; else a.hi |= 1ULL << (x - 64); }
static const TT ONES = {~0ULL, ~0ULL};
static const TT ZERO = {0, 0};

static TT mono(int m) {
    TT t = ZERO;
    for (int x = 0; x < 128; x++) if ((x & m) == m) setbit(t, x);
    return t;
}
static void anf_coeffs(TT f, int* a) {
    for (int x = 0; x < 128; x++) a[x] = bit(f, x);
    for (int i = 0; i < 7; i++) for (int x = 0; x < 128; x++) if (x >> i & 1) a[x] ^= a[x ^ (1 << i)];
}
static int degree(TT f) {
    int a[128], d = -1;
    anf_coeffs(f, a);
    for (int m = 0; m < 128; m++) if (a[m]) { int k = (int)__popcnt((unsigned)m); if (k > d) d = k; }
    return d;
}

static TT B28[28];   // RM(2,7) less the constant: monomials of degree 1 and 2
static TT GEN[64];   // the 64 monomials of degree <= 3
static u64 ROW[128]; // ROW[x] bit k = value at x of monomial k of GEN

static void init_tables() {
    int k = 0;
    for (int m = 1; m < 128; m++) if (__popcnt((unsigned)m) <= 2) B28[k++] = mono(m);
    if (k != 28) { fprintf(stderr, "B28 count %d\n", k); exit(3); }
    int M3[64];
    k = 0;
    for (int m = 0; m < 128; m++) if (__popcnt((unsigned)m) <= 3) { M3[k] = m; GEN[k++] = mono(m); }
    if (k != 64) { fprintf(stderr, "M3 count %d\n", k); exit(3); }
    for (int x = 0; x < 128; x++) {
        u64 r = 0;
        for (int j = 0; j < 64; j++) if ((x & M3[j]) == M3[j]) r |= 1ULL << j;
        ROW[x] = r;
    }
}

// rank of {ROW[x] : x in s} = dim of RM(3,7) restricted to s
static int rank_on(TT s) {
    u64 basis[64];
    memset(basis, 0, sizeof basis);
    int r = 0;
    for (int part = 0; part < 2; part++) {
        u64 m = part ? s.hi : s.lo;
        while (m) {
            unsigned long i;
            _BitScanForward64(&i, m);
            m &= m - 1;
            u64 v = ROW[i + 64 * part];
            while (v) {
                unsigned long b;
                _BitScanReverse64(&b, v);
                if (!basis[b]) { basis[b] = v; r++; break; }
                v ^= basis[b];
            }
            if (r == 64) return 64;
        }
    }
    return r;
}

// ---------------------------------------------------------------------------------------------------------------
// 8-variable truth tables: two halves, h0 = points with h = 0 (x < 128), h1 = points with h = 1.
struct T8 { TT h0, h1; };
static inline T8 X8(const T8& a, const T8& b) { return {X(a.h0, b.h0), X(a.h1, b.h1)}; }
static inline int wt8(const T8& a) { return wt(a.h0) + wt(a.h1); }
static inline int bit8(const T8& a, int x) { return x < 128 ? bit(a.h0, x) : bit(a.h1, x - 128); }
static inline void setbit8(T8& a, int x) { if (x < 128) setbit(a.h0, x); else setbit(a.h1, x - 128); }
static T8 mono8(int m) {
    TT t = mono(m & 127);
    if (m & 128) return {ZERO, t};
    return {t, t};
}
static bool parse_anf8(const std::string& s0, T8& f) {
    std::string s = s0;
    size_t eq = s.find('=');
    if (eq != std::string::npos) s = s.substr(eq + 1);
    f = {ZERO, ZERO};
    size_t i = 0;
    while (i <= s.size()) {
        size_t j = s.find('+', i);
        if (j == std::string::npos) j = s.size();
        std::string term = s.substr(i, j - i);
        i = j + 1;
        while (!term.empty() && (term.back() == '\r' || term.back() == ' ')) term.pop_back();
        if (term.empty() || term == "0") continue;
        int m = 0;
        if (term != "1") for (char ch : term) { if (ch < 'a' || ch > 'h') return false; m |= 1 << (ch - 'a'); }
        f = X8(f, mono8(m));
    }
    return true;
}
static void anf8(const T8& f, int* a) {
    for (int x = 0; x < 256; x++) a[x] = bit8(f, x);
    for (int i = 0; i < 8; i++) for (int x = 0; x < 256; x++) if (x >> i & 1) a[x] ^= a[x ^ (1 << i)];
}
static int degree8(const T8& f) {
    int a[256], d = -1;
    anf8(f, a);
    for (int m = 0; m < 256; m++) if (a[m]) { int k = (int)__popcnt((unsigned)m); if (k > d) d = k; }
    return d;
}
static std::string anf_string8(const T8& f) {
    int a[256];
    anf8(f, a);
    std::string s;
    for (int m = 0; m < 256; m++) if (a[m]) {
        if (!s.empty()) s += '+';
        if (m == 0) s += '1'; else for (int i = 0; i < 8; i++) if (m >> i & 1) s += (char)('a' + i);
    }
    return s.empty() ? "0" : s;
}

// linear maps of GF(2)^8 by the images of the 8 unit vectors
static inline int apply(const int* col, int x) {
    int r = 0;
    for (int i = 0; i < 8; i++) if (x >> i & 1) r ^= col[i];
    return r;
}
static T8 compose(const T8& f, const int* col) {   // x -> f(A x)
    T8 r = {ZERO, ZERO};
    for (int x = 0; x < 256; x++) if (bit8(f, apply(col, x))) setbit8(r, x);
    return r;
}
static bool invert(const int* col, int* inv) {
    // A as a matrix with columns col[i]; solve A inv[j] = e_j by elimination on [A | I] row-wise in bit form
    int a[8], b[8];   // row r of A: bit i = bit r of col[i]; row r of I
    for (int r = 0; r < 8; r++) {
        a[r] = 0;
        for (int i = 0; i < 8; i++) if (col[i] >> r & 1) a[r] |= 1 << i;
        b[r] = 1 << r;
    }
    for (int c = 0; c < 8; c++) {
        int p = -1;
        for (int r = c; r < 8; r++) if (a[r] >> c & 1) { p = r; break; }
        if (p < 0) return false;
        std::swap(a[p], a[c]); std::swap(b[p], b[c]);
        for (int r = 0; r < 8; r++) if (r != c && (a[r] >> c & 1)) { a[r] ^= a[c]; b[r] ^= b[c]; }
    }
    // now A^-1 has rows b[r]; its columns: inv[j] bit r = bit j of b[r]
    for (int j = 0; j < 8; j++) {
        inv[j] = 0;
        for (int r = 0; r < 8; r++) if (b[r] >> j & 1) inv[j] |= 1 << r;
    }
    return true;
}

struct Rng {
    u64 s;
    explicit Rng(u64 seed) : s(seed * 0x9E3779B97F4A7C15ULL + 0x632BE59BD9B4E019ULL) { if (!s) s = 1; }
    u64 next() { s ^= s >> 12; s ^= s << 25; s ^= s >> 27; return s * 0x2545F4914F6CDD1DULL; }
};

// direction k: k < 8 swaps variable k with h (k = 7: identity); otherwise a random invertible map
static void direction(int k, Rng& rng, int* col) {
    if (k < 8) {
        for (int i = 0; i < 8; i++) col[i] = 1 << i;
        std::swap(col[k], col[7]);
        return;
    }
    int inv[8];
    do { for (int i = 0; i < 8; i++) col[i] = (int)(rng.next() & 255); } while (!invert(col, inv));
}

// ---------------------------------------------------------------------------------------------------------------
// The coset scan (p8's scan_fast): the 2^28 pairs {q, q + 1} of G + RM(2,7) as base (Gray code over monomials
// 8..27) ^ TL[L] (all subsets of monomials 0..7); reservoirs of S codes per lighter weight w <= WD.
static TT TL[256];
static void init_TL() {
    for (u32 L = 0; L < 256; L++) {
        TT t = ZERO;
        for (int i = 0; i < 8; i++) if (L >> i & 1) t = X(t, B28[i]);
        TL[L] = t;
    }
}
struct Scan { long long hist[65]; std::vector<u32> res[65]; };
static void scan_fast(TT g, int WD, int S, u64 seed, Scan& sc) {
    memset(sc.hist, 0, sizeof sc.hist);
    for (auto& v : sc.res) v.clear();
    Rng rng(seed);
    TT base = g;
    for (u32 h = 0; h < (1u << 20); h++) {
        if (h) { unsigned long z; _BitScanForward(&z, h); base = X(base, B28[8 + z]); }
        const u32 hg = (h ^ (h >> 1)) << 8;
        for (u32 L = 0; L < 256; L++) {
            TT cur = X(base, TL[L]);
            int w = wt(cur);
            int c = w > 64;
            int wf = c ? 128 - w : w;
            long long n = ++sc.hist[wf];
            if (wf <= WD) {
                u32 code = hg | L | ((u32)c << 28);
                std::vector<u32>& R = sc.res[wf];
                if ((long long)R.size() < S) R.push_back(code);
                else { u64 r = rng.next() % (u64)n; if (r < (u64)S) R[(size_t)r] = code; }
            }
        }
    }
}
static TT decode_code(TT g, u32 code) {
    TT q = g;
    for (int i = 0; i < 28; i++) if (code >> i & 1) q = X(q, B28[i]);
    if (code >> 28 & 1) q = X(q, ONES);
    return q;
}

// ---------------------------------------------------------------------------------------------------------------
// Lee-Brickell on RM(3,7) restricted to Z: a cubic c (as a full 128-point truth table) with wt((y + c) on Z) <= emax,
// within `budget` iterations. Returns the weight found (<= emax) or -1.
static int lb(TT y, TT Z, int emax, long long budget, Rng& r, TT& c_out, long long& iters) {
    int zpos[128], n = 0;
    for (int x = 0; x < 128; x++) if (bit(Z, x)) zpos[n++] = x;
    TT yz = AND(y, Z);
    for (long long it = 0; it < budget; it++) {
        iters++;
        for (int i = n - 1; i > 0; i--) { int j = (int)(r.next() % (u64)(i + 1)); std::swap(zpos[i], zpos[j]); }
        TT rows[64];
        memcpy(rows, GEN, sizeof rows);
        int piv[64], np = 0;
        for (int k = 0; k < n && np < 64; k++) {
            int col = zpos[k], p = -1;
            for (int i = np; i < 64; i++) if (bit(rows[i], col)) { p = i; break; }
            if (p < 0) continue;
            std::swap(rows[p], rows[np]);
            for (int i = 0; i < 64; i++) if (i != np && bit(rows[i], col)) rows[i] = X(rows[i], rows[np]);
            piv[np++] = col;
        }
        TT c0 = ZERO;
        for (int i = 0; i < np; i++) if (bit(y, piv[i])) c0 = X(c0, rows[i]);
        TT e0 = X(yz, AND(c0, Z));
        int w0 = wt(e0);
        if (w0 <= emax) { c_out = c0; return w0; }
        TT rz[64];
        for (int i = 0; i < np; i++) rz[i] = AND(rows[i], Z);
        for (int a = 0; a < np; a++) {
            TT e1 = X(e0, rz[a]);
            if (wt(e1) <= emax) { c_out = X(c0, rows[a]); return wt(e1); }
            for (int b = a + 1; b < np; b++) {
                TT e2 = X(e1, rz[b]);
                if (wt(e2) <= emax) { c_out = X(X(c0, rows[a]), rows[b]); return wt(e2); }
            }
        }
    }
    return -1;
}

static double lnC(int n, int k) { return (k < 0 || k > n) ? -1e300 : lgamma(n + 1.0) - lgamma(k + 1.0) - lgamma(n - k + 1.0); }
// probability that a random information set of size k among n positions holds at most 2 of e error positions
static double p_lb(int n, int k, int e) {
    double p = 0;
    for (int j = 0; j <= 2 && j <= e; j++) {
        double l = lnC(e, j) + lnC(n - e, k - j) - lnC(n, k);
        if (l > -700) p += exp(l);
    }
    return p;
}

// ---------------------------------------------------------------------------------------------------------------
struct Cert { int dist, w, e, rank, dir; long long tried, iters; T8 c; };

// one direction: candidates by weight, heaviest first within each round; stop at the first certificate unless
// `profile` (then count hits per weight). Returns true with cert filled on success.
struct Prof { long long tried[65], hits[65], iters[65]; double secs[65]; };

static bool try_direction(const T8& F, int dirk, int T, int S, double mult, long long maxb, Rng& rng, Cert& cert,
                          Prof* prof, long long& tried, long long& iters) {
    int col[8], inv[8];
    direction(dirk, rng, col);
    if (!invert(col, inv)) { fprintf(stderr, "singular\n"); exit(3); }
    T8 Fp = compose(F, col);
    TT F0 = Fp.h0, G = X(Fp.h0, Fp.h1);
    if (degree(G) > 3) { fprintf(stderr, "derivative of degree %d\n", degree(G)); exit(3); }
    Scan sc;
    scan_fast(G, std::min(T, 64), S, rng.next(), sc);
    int wmax = std::min(T, 64);
    bool found = false;
    for (int round = 0; round < S && (!found || prof); round++) {
        for (int w = wmax; w >= 0 && (!found || prof); w--) {
            if ((int)sc.res[w].size() <= round) continue;
            u32 code = sc.res[w][round];
            TT q = decode_code(G, code);
            if (wt(q) != w) { fprintf(stderr, "decode weight %d != %d\n", wt(q), w); exit(3); }
            TT Z = NOT(q);
            int emax = (T - w) / 2;
            int k = rank_on(Z);
            double p = p_lb(128 - w, k, emax);
            long long budget = emax <= 2 ? 1 : (long long)std::min((double)maxb, ceil(mult / std::max(p, 1e-12)));
            TT c0;
            long long it0 = iters;
            auto t0 = std::chrono::steady_clock::now();
            int e = lb(F0, Z, emax, budget, rng, c0, iters);
            double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            tried++;
            if (prof) { prof->tried[w]++; prof->iters[w] += iters - it0; prof->secs[w] += dt; }
            if (e < 0) continue;
            // rebuild and check from scratch
            TT b = X(q, G);
            if (degree(b) > 2 || degree(c0) > 3) { fprintf(stderr, "bad degrees b %d c0 %d\n", degree(b), degree(c0)); exit(3); }
            T8 cp = {c0, X(c0, b)};
            int dp = wt8(X8(Fp, cp));
            if (dp != w + 2 * e) { fprintf(stderr, "slice identity fails: %d vs %d + 2*%d\n", dp, w, e); exit(3); }
            T8 c = compose(cp, inv);
            int d = wt8(X8(F, c));
            if (d != dp || degree8(c) > 3) { fprintf(stderr, "rebuild fails: d %d dp %d deg %d\n", d, dp, degree8(c)); exit(3); }
            if (prof) prof->hits[w]++;
            if (!found) { found = true; cert = {d, w, e, k, dirk, tried, iters, c}; }
        }
    }
    return found;
}

// ---------------------------------------------------------------------------------------------------------------
static int fails = 0;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

static T8 random_poly8(Rng& r, int dmin, int dmax) {
    T8 f = {ZERO, ZERO};
    for (int m = 0; m < 256; m++) { int k = (int)__popcnt((unsigned)m); if (k >= dmin && k <= dmax && (r.next() & 1)) f = X8(f, mono8(m)); }
    return f;
}
static TT random_poly7(Rng& r, int dmin, int dmax) {
    TT f = ZERO;
    for (int m = 0; m < 128; m++) { int k = (int)__popcnt((unsigned)m); if (k >= dmin && k <= dmax && (r.next() & 1)) f = X(f, mono(m)); }
    return f;
}

static int test() {
    init_tables(); init_TL();
    Rng r(12345);
    // ANF round trip and degrees
    for (int t = 0; t < 50; t++) {
        T8 f = random_poly8(r, 0, 8), g;
        parse_anf8("anf=" + anf_string8(f), g);
        CHECK(EQ(f.h0, g.h0) && EQ(f.h1, g.h1), "anf8 round trip");
        T8 q = random_poly8(r, 4, 4);
        CHECK(degree8(q) == 4 || wt8(q) == 0, "quartic degree %d", degree8(q));
    }
    // linear maps: compose with A then A^-1 is the identity; degree preserved
    for (int t = 0; t < 50; t++) {
        int col[8], inv[8];
        direction(8 + t, r, col);
        CHECK(invert(col, inv), "invert");
        for (int x = 0; x < 256; x++) CHECK(apply(inv, apply(col, x)) == x, "inverse at %d", x);
        T8 f = random_poly8(r, 0, 4);
        T8 g = compose(compose(f, col), inv);
        CHECK(EQ(f.h0, g.h0) && EQ(f.h1, g.h1), "compose round trip");
        CHECK(degree8(compose(f, col)) == degree8(f), "degree under GL");
    }
    // slice identity: wt(F' + c') = wt(q) + 2 |u on Z|
    for (int t = 0; t < 200; t++) {
        T8 F = random_poly8(r, 4, 4);
        int col[8]; direction(t % 20, r, col);
        T8 Fp = compose(F, col);
        TT F0 = Fp.h0, G = X(Fp.h0, Fp.h1);
        CHECK(degree(G) <= 3, "D_h of a quartic has degree %d", degree(G));
        TT c0 = random_poly7(r, 0, 3), b = random_poly7(r, 0, 2);
        TT q = X(G, b), u = X(F0, c0);
        T8 cp = {c0, X(c0, b)};
        CHECK(degree8(cp) <= 3, "c' degree %d", degree8(cp));
        CHECK(wt8(X8(Fp, cp)) == wt(q) + 2 * wt(AND(u, NOT(q))), "slice identity");
    }
    // the decoder on planted errors: y = c0 + e, e of weight emax on Z (anything off Z), q from a random cubic coset
    long long iters = 0;
    for (int t = 0; t < 60; t++) {
        TT G = random_poly7(r, 3, 3);
        TT q = X(G, random_poly7(r, 0, 2));
        if (wt(q) > 64) q = NOT(q);
        TT Z = NOT(q);
        int n = wt(Z), emax = t % 9;
        TT c0 = random_poly7(r, 0, 3), e = ZERO;
        int zpos[128], m = 0;
        for (int x = 0; x < 128; x++) if (bit(Z, x)) zpos[m++] = x;
        for (int i = m - 1; i > 0; i--) { int j = (int)(r.next() % (u64)(i + 1)); std::swap(zpos[i], zpos[j]); }
        for (int i = 0; i < emax && i < m; i++) setbit(e, zpos[i]);
        TT off = AND(random_poly7(r, 0, 7), q);
        TT y = X(X(c0, e), off);
        TT c;
        int got = lb(y, Z, emax, 2000000, r, c, iters);
        CHECK(got >= 0 && got <= emax, "decoder missed a planted solution (n %d, e %d)", n, emax);
        if (got >= 0) {
            CHECK(degree(c) <= 3, "decoded degree %d", degree(c));
            CHECK(wt(AND(X(y, c), Z)) == got, "decoded weight");
        }
    }
    // e <= 2 is decided by one iteration: a planted 2-error solution is always found at budget 1
    for (int t = 0; t < 200; t++) {
        TT G = random_poly7(r, 3, 3);
        TT q = X(G, random_poly7(r, 0, 2));
        if (wt(q) > 64) q = NOT(q);
        TT Z = NOT(q);
        TT c0 = random_poly7(r, 0, 3), e = ZERO;
        int zpos[128], m = 0;
        for (int x = 0; x < 128; x++) if (bit(Z, x)) zpos[m++] = x;
        int k = t % 3;
        for (int i = 0; i < k; i++) setbit(e, zpos[(int)(r.next() % (u64)m)]);
        TT y = X(X(c0, e), AND(random_poly7(r, 0, 7), q));
        TT c;
        int got = lb(y, Z, 2, 1, r, c, iters);
        CHECK(got >= 0 && got <= 2, "one iteration missed an e <= 2 solution");
    }
    // the scan: reservoir samples decode to their weights, histogram totals 2^28
    {
        TT G = random_poly7(r, 3, 3);
        Scan sc;
        scan_fast(G, 64, 8, 7, sc);
        long long tot = 0;
        for (int w = 0; w <= 64; w++) {
            tot += sc.hist[w];
            for (u32 code : sc.res[w]) CHECK(wt(decode_code(G, code)) == w, "scan sample weight");
        }
        CHECK(tot == (1LL << 28), "scan total %lld", tot);
    }
    printf("%s (%d fails)\n", fails ? "TESTS FAILED" : "all tests passed", fails);
    return fails ? 1 : 0;
}

// ---------------------------------------------------------------------------------------------------------------
static std::vector<std::string> read_classes(const char* fn) {
    std::vector<std::string> r;
    std::ifstream in(fn);
    std::string line;
    while (std::getline(in, line)) {
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n' || line.back() == ' ')) line.pop_back();
        if (line.compare(0, 4, "anf=") == 0) r.push_back(line);
    }
    return r;
}

int main(int argc, char** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    printf("# l3u build %s %s\n", __DATE__, __TIME__);
    if (argc < 2) { fprintf(stderr, "usage: see the header\n"); return 2; }
    std::string cmd = argv[1];
    if (cmd == "test") return test();
    init_tables(); init_TL();
    if (cmd == "profile" && argc >= 7) {
        auto cls = read_classes(argv[2]);
        int idx = atoi(argv[3]), T = atoi(argv[4]), DIRS = atoi(argv[5]), S = atoi(argv[6]);
        u64 seed = argc > 7 ? strtoull(argv[7], nullptr, 10) : 1;
        T8 F;
        if (!parse_anf8(cls[idx], F) || degree8(F) != 4) { fprintf(stderr, "class %d not a quartic\n", idx); return 3; }
        Rng rng(seed * 1000003ULL + idx);
        Prof prof; memset(&prof, 0, sizeof prof);
        long long tried = 0, iters = 0;
        Cert cert; bool any = false;
        auto t0 = std::chrono::steady_clock::now();
        for (int d = 0; d < DIRS; d++) {
            Cert c1;
            if (try_direction(F, d, T, S, 3.0, 200000, rng, c1, &prof, tried, iters) && (!any || c1.dist < cert.dist)) { cert = c1; any = true; }
        }
        double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        printf("class %d T %d dirs %d S %d: %lld tried, %lld iterations, %.1f s\n", idx, T, DIRS, S, tried, iters, secs);
        for (int w = 0; w <= 64; w++) if (prof.tried[w])
            printf("  w %2d e %2d  tried %6lld  hits %6lld  iters %9lld  %.2f s\n", w, (T - w) / 2, prof.tried[w], prof.hits[w], prof.iters[w], prof.secs[w]);
        if (any) printf("best %d (w %d e %d dir %d) cubic %s\n", cert.dist, cert.w, cert.e, cert.dir, anf_string8(cert.c).c_str());
        return 0;
    }
    if (cmd == "hist" && argc >= 5) {   // l3u hist CLASSES IDX DIR: the coset G + RM(2,7)'s pairs by lighter weight
        auto cls = read_classes(argv[2]);
        int idx = atoi(argv[3]), dk = atoi(argv[4]);
        T8 F;
        if (!parse_anf8(cls[idx], F) || degree8(F) != 4) { fprintf(stderr, "class %d not a quartic\n", idx); return 3; }
        Rng rng(77);
        int col[8];
        direction(dk, rng, col);
        T8 Fp = compose(F, col);
        TT G = X(Fp.h0, Fp.h1);
        Scan sc;
        scan_fast(G, 0, 0, 1, sc);
        printf("class %d dir %d: deg G %d\n", idx, dk, degree(G));
        for (int w = 0; w <= 64; w++) if (sc.hist[w]) printf("  w %2d  pairs %lld\n", w, sc.hist[w]);
        return 0;
    }
    if (cmd == "run" && argc >= 9) {
        auto cls = read_classes(argv[2]);
        FILE* o = fopen(argv[3], "a");
        int JOB = atoi(argv[4]), NJ = atoi(argv[5]), T = atoi(argv[6]), DIRS = atoi(argv[7]), S = atoi(argv[8]);
        std::vector<int> todo;
        if (argc > 9) { std::ifstream in(argv[9]); int i; while (in >> i) todo.push_back(i); }
        else for (int i = 0; i < (int)cls.size(); i++) todo.push_back(i);
        // resume: skip classes already in OUT
        std::vector<char> done(cls.size(), 0);
        { std::ifstream in(argv[3]); std::string line; while (std::getline(in, line)) { int i; if (sscanf(line.c_str(), "cls %d", &i) == 1 && i >= 0 && i < (int)cls.size()) done[i] = 1; } }
        fprintf(o, "# l3u build %s %s run T %d DIRS %d S %d job %d/%d\n", __DATE__, __TIME__, T, DIRS, S, JOB, NJ);
        fflush(o);
        for (size_t t = 0; t < todo.size(); t++) {
            int idx = todo[t];
            if (t % (size_t)NJ != (size_t)JOB || done[idx]) continue;
            T8 F;
            if (!parse_anf8(cls[idx], F) || degree8(F) != 4) { fprintf(o, "cls %d not-a-quartic\n", idx); fflush(o); continue; }
            Rng rng(0x5eed0000ULL + idx);
            long long tried = 0, iters = 0;
            Cert cert;
            bool ok = false;
            auto t0 = std::chrono::steady_clock::now();
            for (int d = 0; d < DIRS && !ok; d++) ok = try_direction(F, d, T, S, 3.0, 200000, rng, cert, nullptr, tried, iters);
            double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            if (ok) fprintf(o, "cls %d dist %d w %d e %d rank %d dir %d tried %lld iters %lld secs %.1f cubic %s\n", idx, cert.dist, cert.w,
                            cert.e, cert.rank, cert.dir, tried, iters, secs, anf_string8(cert.c).c_str());
            else fprintf(o, "cls %d none dirs %d tried %lld iters %lld secs %.1f\n", idx, DIRS, tried, iters, secs);
            fflush(o);
        }
        fprintf(o, "# done job %d\n", JOB);
        fclose(o);
        return 0;
    }
    fprintf(stderr, "bad command\n");
    return 2;
}
