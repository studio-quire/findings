// p8.cpp: an independent check of Zhao-Wu (arXiv 2611.03186v1) Proposition 8.
//
// The claim: every exact-quartic class g of RM(4,7)/RM(2,7) (Gillot-Langevin's B-3-4-7.dat: 68,443 lines, 68,431 of
// degree 4) has a certificate of one of three kinds, which with Lemmas 6 and 7 give Theorem 9 (nl3 <= 55 after any
// point flip, for every first slice f of F = f + t g):
//   ordinary  a quadratic b, q = g + b, w = wt(q), Z = {q = 0}, with rho(C_Z) <= r and w + 2r <= 54;
//   lemma7    a nonzero q = g + b of weight <= 18 (Lemma 7 with Theorem 11 gives rho(C_Z) <= 18), used only when
//             the plan finds no ordinary certificate;
//   marked    for every point p a quadratic b_p with w + 1 + 2 rho(C_{Z-p}) <= 55 (p in Z) or
//             w - 1 + 2 rho(C_{Z+p}) <= 55 (p not in Z).
// C_S = RM(3,7) restricted to S. RM(3,7) is self-dual, so the dual of C_S is the cubics supported in S, restricted
// to S: dimension d, a column h_z in GF(2)^d for each z in S, and rho(C_S) <= r iff every syndrome in GF(2)^d is a
// sum of at most r columns, checked here by breadth-first search over all 2^d syndromes in a bitset.
// Nothing comes from the paper's supplement (not public): the compensations are found by this program's own search.
//
// Coset scan: g + RM(2,7) has 2^29 elements, in pairs {q, q + 1}; a Gray code over the 28 non-constant monomials of
// degree <= 2 visits one element of each pair, and min(w, 128 - w) is the lighter one's weight.
//
//   p8 test                              unit tests (cover vs brute force, scalar vs AVX2, scan vs Walsh, Lemma 6)
//   p8 pilot CLASSES OUT N SEED WD S DMAX   N random degree-4 classes: per (w, d) bucket with w <= WD, d <= DMAX,
//                                        S samples, each with its exact rho(C_Z)
//   p8 one CLASSES IDX WD S DMAX         the pilot's output for one class (IDX = 0-based line of the class file)
//   p8 class CLASSES IDX PLAN            the main run on one class, to stdout
//   p8 scan CLASSES OUTDIR JOB NJOBS PLAN [CHUNK]   the main run: chunks of CHUNK lines (64), task % NJOBS == JOB
//   p8 list CLASSES IDXFILE OUTDIR JOB NJOBS PLAN   the same over the class indices listed in IDXFILE, one file each
// Rowen (Claude Opus 5.5), 2026-12-17.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <chrono>
#include <fstream>
#include <intrin.h>
#include <immintrin.h>
#include <malloc.h>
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
static inline void flipbit(TT& a, int x) { if (x < 64) a.lo ^= 1ULL << x; else a.hi ^= 1ULL << (x - 64); }
static const TT ONES = {~0ULL, ~0ULL};
static const TT ZERO = {0, 0};

static TT mono(int m) {
    TT t = ZERO;
    for (int x = 0; x < 128; x++) if ((x & m) == m) setbit(t, x);
    return t;
}

static TT B28[28];   // RM(2,7) less the constant: monomials of degree 1 and 2, by increasing monomial index
static int B28m[28];
static int M3[64];   // the 64 monomials of degree <= 3, by increasing index
static u64 ROW[128]; // ROW[x] bit k = value at x of monomial M3[k]

static void init_tables() {
    int k = 0;
    for (int m = 1; m < 128; m++) if (__popcnt((unsigned)m) <= 2) { B28m[k] = m; B28[k++] = mono(m); }
    if (k != 28) { fprintf(stderr, "B28 count %d\n", k); exit(3); }
    k = 0;
    for (int m = 0; m < 128; m++) if (__popcnt((unsigned)m) <= 3) M3[k++] = m;
    if (k != 64) { fprintf(stderr, "M3 count %d\n", k); exit(3); }
    for (int x = 0; x < 128; x++) {
        u64 r = 0;
        for (int j = 0; j < 64; j++) if ((x & M3[j]) == M3[j]) r |= 1ULL << j;
        ROW[x] = r;
    }
}

static bool parse_anf(const std::string& s0, TT& f) {
    std::string s = s0;
    size_t eq = s.find('=');
    if (eq != std::string::npos) s = s.substr(eq + 1);
    while (!s.empty() && (s.back() == '\r' || s.back() == '\n' || s.back() == ' ')) s.pop_back();
    f = ZERO;
    size_t i = 0;
    while (i <= s.size()) {
        size_t j = s.find('+', i);
        if (j == std::string::npos) j = s.size();
        std::string term = s.substr(i, j - i);
        i = j + 1;
        if (term.empty() || term == "0") continue;
        int m = 0;
        if (term != "1") for (char ch : term) {
            if (ch < 'a' || ch > 'g') return false;
            int b = 1 << (ch - 'a');
            if (m & b) return false;
            m |= b;
        }
        f = X(f, mono(m));
    }
    return true;
}

static void anf_coeffs(TT f, int* a) {
    for (int x = 0; x < 128; x++) a[x] = bit(f, x);
    for (int i = 0; i < 7; i++) for (int x = 0; x < 128; x++) if (x >> i & 1) a[x] ^= a[x ^ (1 << i)];
}
static std::string anf_string(TT f) {
    int a[128];
    anf_coeffs(f, a);
    std::string s;
    for (int m = 0; m < 128; m++) if (a[m]) {
        if (!s.empty()) s += '+';
        if (m == 0) s += '1';
        else for (int i = 0; i < 7; i++) if (m >> i & 1) s += (char)('a' + i);
    }
    return s.empty() ? "0" : s;
}
static int degree(TT f) {
    int a[128], d = -1;
    anf_coeffs(f, a);
    for (int m = 0; m < 128; m++) if (a[m]) d = std::max(d, (int)__popcnt((unsigned)m));
    return d;
}

// ---------------------------------------------------------------------------------------------------------------
// Ranks and the dual of C_S.

// rank of {ROW[x] : x in s} = dim C_s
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

static inline int par64(u64 v) { return (int)(__popcnt64(v) & 1); }

struct Dual {
    int d = 0;                 // dimension of the cubics supported in S
    std::vector<int> pts;      // the points of S, increasing
    std::vector<u32> cols;     // column h_z for each point of S (bit i = value of dual basis cubic i at z)
    bool ok = true;            // the internal checks passed
};

// cubics vanishing at every point outside S (= supported in S): RREF of the rows outside S, then the kernel.
// Checks: each kernel cubic vanishes outside S, d = |S| - dim C_S (duality), and the columns have rank d.
static Dual dual_of(TT S, int dcap) {
    Dual D;
    u64 rows[128];
    int nr = 0;
    for (int x = 0; x < 128; x++) if (!bit(S, x)) rows[nr++] = ROW[x];
    int piv[64], rank = 0;
    for (int c = 0; c < 64 && rank < nr; c++) {
        int p = -1;
        for (int i = rank; i < nr; i++) if (rows[i] >> c & 1) { p = i; break; }
        if (p < 0) continue;
        std::swap(rows[rank], rows[p]);
        for (int i = 0; i < nr; i++) if (i != rank && (rows[i] >> c & 1)) rows[i] ^= rows[rank];
        piv[rank++] = c;
    }
    bool isp[64] = {false};
    for (int i = 0; i < rank; i++) isp[piv[i]] = true;
    u64 ker[64];
    int d = 0;
    for (int f = 0; f < 64; f++) if (!isp[f]) {
        u64 v = 1ULL << f;
        for (int i = 0; i < rank; i++) if (rows[i] >> f & 1) v |= 1ULL << piv[i];
        ker[d++] = v;
    }
    D.d = d;
    for (int x = 0; x < 128; x++) if (bit(S, x)) D.pts.push_back(x);
    // checks
    for (int x = 0; x < 128; x++) if (!bit(S, x)) for (int i = 0; i < d; i++) if (par64(ker[i] & ROW[x])) D.ok = false;
    if (d != (int)D.pts.size() - rank_on(S)) D.ok = false;
    if (d > dcap || d > 32) return D;  // too big to search; no columns
    for (int z : D.pts) {
        u32 h = 0;
        for (int i = 0; i < d; i++) h |= (u32)par64(ker[i] & ROW[z]) << i;
        D.cols.push_back(h);
    }
    // every cubic is orthogonal to every row: for each monomial of degree <= 3, the columns at its support on S sum to 0
    for (int j = 0; j < 64; j++) {
        u32 acc = 0;
        for (size_t i = 0; i < D.pts.size(); i++) if (ROW[D.pts[i]] >> j & 1) acc ^= D.cols[i];
        if (acc) D.ok = false;
    }
    {   // the columns span GF(2)^d
        u32 basis[32] = {0};
        int r = 0;
        for (u32 h : D.cols) {
            u32 v = h;
            while (v) {
                unsigned long b;
                _BitScanReverse(&b, v);
                if (!basis[b]) { basis[b] = v; r++; break; }
                v ^= basis[b];
            }
        }
        if (r != d) D.ok = false;
    }
    return D;
}

// ---------------------------------------------------------------------------------------------------------------
// Covering: the least j <= rmax such that every syndrome is a sum of at most j columns, or -1.
// Bitset over the 2^d syndromes: word S holds syndromes 64 S .. 64 S + 63. Adding column h maps syndrome s to s ^ h:
// word S ^ (h >> 6), bit i ^ (h & 63) inside the word.

static inline u64 xperm64(u64 v, unsigned hl) {
    if (hl & 1) v = ((v >> 1) & 0x5555555555555555ULL) | ((v & 0x5555555555555555ULL) << 1);
    if (hl & 2) v = ((v >> 2) & 0x3333333333333333ULL) | ((v & 0x3333333333333333ULL) << 2);
    if (hl & 4) v = ((v >> 4) & 0x0F0F0F0F0F0F0F0FULL) | ((v & 0x0F0F0F0F0F0F0F0FULL) << 4);
    if (hl & 8) v = ((v >> 8) & 0x00FF00FF00FF00FFULL) | ((v & 0x00FF00FF00FF00FFULL) << 8);
    if (hl & 16) v = ((v >> 16) & 0x0000FFFF0000FFFFULL) | ((v & 0x0000FFFF0000FFFFULL) << 16);
    if (hl & 32) v = (v >> 32) | (v << 32);
    return v;
}

static inline __m256i xperm256(__m256i v, unsigned hl) {
    if (hl & 1) { const __m256i m = _mm256_set1_epi64x(0x5555555555555555LL); v = _mm256_or_si256(_mm256_and_si256(_mm256_srli_epi64(v, 1), m), _mm256_slli_epi64(_mm256_and_si256(v, m), 1)); }
    if (hl & 2) { const __m256i m = _mm256_set1_epi64x(0x3333333333333333LL); v = _mm256_or_si256(_mm256_and_si256(_mm256_srli_epi64(v, 2), m), _mm256_slli_epi64(_mm256_and_si256(v, m), 2)); }
    if (hl & 4) { const __m256i m = _mm256_set1_epi64x(0x0F0F0F0F0F0F0F0FLL); v = _mm256_or_si256(_mm256_and_si256(_mm256_srli_epi64(v, 4), m), _mm256_slli_epi64(_mm256_and_si256(v, m), 4)); }
    if (hl & 8) { const __m256i m = _mm256_set1_epi64x(0x00FF00FF00FF00FFLL); v = _mm256_or_si256(_mm256_and_si256(_mm256_srli_epi64(v, 8), m), _mm256_slli_epi64(_mm256_and_si256(v, m), 8)); }
    if (hl & 16) { const __m256i m = _mm256_set1_epi64x(0x0000FFFF0000FFFFLL); v = _mm256_or_si256(_mm256_and_si256(_mm256_srli_epi64(v, 16), m), _mm256_slli_epi64(_mm256_and_si256(v, m), 16)); }
    if (hl & 32) v = _mm256_shuffle_epi32(v, 0xB1);
    return v;
}

// dst[S] |= xperm(src[S ^ H], hl) for every word S; W a multiple of 4, 32-byte aligned buffers
template <int L>
static void shift_or_avx_t(u64* dst, const u64* src, size_t W, size_t H, unsigned hl) {
    const size_t Hh = H & ~(size_t)3;
    for (size_t S0 = 0; S0 < W; S0 += 4) {
        __m256i v = _mm256_load_si256((const __m256i*)(src + (S0 ^ Hh)));
        if (L == 1) v = _mm256_permute4x64_epi64(v, 0xB1);
        else if (L == 2) v = _mm256_permute4x64_epi64(v, 0x4E);
        else if (L == 3) v = _mm256_permute4x64_epi64(v, 0x1B);
        v = xperm256(v, hl);
        __m256i o = _mm256_load_si256((const __m256i*)(dst + S0));
        _mm256_store_si256((__m256i*)(dst + S0), _mm256_or_si256(o, v));
    }
}
static void shift_or_avx(u64* dst, const u64* src, size_t W, size_t H, unsigned hl) {
    switch (H & 3) {
        case 0: shift_or_avx_t<0>(dst, src, W, H, hl); break;
        case 1: shift_or_avx_t<1>(dst, src, W, H, hl); break;
        case 2: shift_or_avx_t<2>(dst, src, W, H, hl); break;
        default: shift_or_avx_t<3>(dst, src, W, H, hl); break;
    }
}
static void shift_or_scalar(u64* dst, const u64* src, size_t W, size_t H, unsigned hl) {
    for (size_t S = 0; S < W; S++) dst[S] |= xperm64(src[S ^ H], hl);
}

struct Buf {
    u64* p = nullptr;
    size_t n = 0;
    void ensure(size_t words) {
        if (words <= n) return;
        if (p) _aligned_free(p);
        p = (u64*)_aligned_malloc(words * 8, 64);
        if (!p) { fprintf(stderr, "out of memory (%zu words)\n", words); exit(4); }
        n = words;
    }
    ~Buf() { if (p) _aligned_free(p); }
};
static Buf g_cur, g_nxt;

struct CoverStats { long long uncovered_at[24]; int levels = 0; };

// least j in 0..rmax with every syndrome of GF(2)^d a sum of at most j of cols, or -1. avx: use the AVX2 shift.
static int cover(const std::vector<u32>& cols0, int d, int rmax, bool avx, CoverStats* st = nullptr) {
    if (d == 0) return 0;
    std::vector<u32> cols;
    for (u32 h : cols0) if (h) cols.push_back(h);
    std::sort(cols.begin(), cols.end());
    cols.erase(std::unique(cols.begin(), cols.end()), cols.end());
    const size_t N = (size_t)1 << d;
    const size_t W = d >= 6 ? N >> 6 : 1;
    const u64 full = d >= 6 ? ~0ULL : ((1ULL << N) - 1);
    const bool use_avx = avx && W >= 4;
    g_cur.ensure(W);
    g_nxt.ensure(W);
    u64* cur = g_cur.p;
    u64* nxt = g_nxt.p;
    memset(cur, 0, W * 8);
    cur[0] = 1;  // syndrome 0, at level 0
    for (int j = 1; j <= rmax; j++) {
        memcpy(nxt, cur, W * 8);
        for (u32 h : cols) {
            size_t H = d >= 6 ? (size_t)(h >> 6) : 0;
            unsigned hl = d >= 6 ? (h & 63) : h;
            if (use_avx) shift_or_avx(nxt, cur, W, H, hl);
            else shift_or_scalar(nxt, cur, W, H, hl);
        }
        std::swap(cur, nxt);
        long long unc = 0;
        bool all = true;
        for (size_t S = 0; S < W; S++) if (cur[S] != full) { all = false; unc += __popcnt64(full & ~cur[S]); }
        if (st && j < 24) { st->uncovered_at[j] = unc; st->levels = j; }
        if (all) return j;
    }
    return -1;
}

// the same by brute force, for tests: every set of at most rmax points (an error pattern) by depth-first search,
// recording for each syndrome the fewest points that reach it; the answer is the largest such count
static void brute_dfs(const std::vector<u32>& cols, int start, int depth, int rmax, u32 s, std::vector<signed char>& lvl) {
    if (lvl[s] > depth) lvl[s] = (signed char)depth;
    if (depth == rmax) return;
    for (int i = start; i < (int)cols.size(); i++) brute_dfs(cols, i + 1, depth + 1, rmax, s ^ cols[i], lvl);
}
static int cover_brute(const std::vector<u32>& cols, int d, int rmax) {
    const size_t N = (size_t)1 << d;
    std::vector<signed char> lvl(N, 127);
    brute_dfs(cols, 0, 0, rmax, 0, lvl);
    int worst = 0;
    for (size_t s = 0; s < N; s++) worst = std::max(worst, (int)lvl[s]);
    return worst <= rmax ? worst : -1;
}

// ---------------------------------------------------------------------------------------------------------------
// The coset scan.

struct Rng {
    u64 s;
    explicit Rng(u64 seed) : s(seed * 0x9E3779B97F4A7C15ULL + 0x632BE59BD9B4E019ULL) { if (!s) s = 1; }
    u64 next() { s ^= s >> 12; s ^= s << 25; s ^= s >> 27; return s * 0x2545F4914F6CDD1DULL; }
};

// a candidate: Gray state of the 28 monomials (bits 0..27) and the complement flag (bit 28)
static TT decode(TT g, u32 code) {
    TT q = g;
    for (int i = 0; i < 28; i++) if (code >> i & 1) q = X(q, B28[i]);
    if (code >> 28 & 1) q = X(q, ONES);
    return q;
}

struct Scan {
    long long hist[65];             // pairs {q, q+1} by the lighter weight
    long long cnt[65][65];          // elements with lighter weight w <= WD, by d (cubics supported in Z)
    std::vector<u32> res[65][65];   // reservoir samples per (w, d)
};

static void scan_coset(TT g, int WD, int S, u64 seed, Scan& sc) {
    memset(sc.hist, 0, sizeof sc.hist);
    memset(sc.cnt, 0, sizeof sc.cnt);
    for (auto& a : sc.res) for (auto& v : a) v.clear();
    Rng rng(seed);
    TT cur = g;
    for (u32 k = 0; k < (1u << 28); k++) {
        if (k) { unsigned long z; _BitScanForward(&z, k); cur = X(cur, B28[z]); }
        int w = wt(cur);
        int c = w > 64;
        int wf = c ? 128 - w : w;
        sc.hist[wf]++;
        if (wf <= WD) {
            TT q = c ? NOT(cur) : cur;
            int d = 64 - rank_on(q);
            long long n = ++sc.cnt[wf][d];
            u32 code = (k ^ (k >> 1)) | ((u32)c << 28);
            std::vector<u32>& R = sc.res[wf][d];
            if ((long long)R.size() < S) R.push_back(code);
            else { u64 r = rng.next() % (u64)n; if (r < (u64)S) R[(size_t)r] = code; }
        }
    }
}

// The scan for the main run: the 2^28 elements as base (Gray code over monomials 8..27) ^ T[L] (all subsets of
// monomials 0..7), reservoirs per lighter weight w <= WD (no d computed here; k = 0 dominates, d is taken per sample).
struct Scan2 {
    long long hist[65];
    std::vector<u32> res[65];
};
static TT T8[256];
static void init_T8() {
    for (u32 L = 0; L < 256; L++) {
        TT t = ZERO;
        for (int i = 0; i < 8; i++) if (L >> i & 1) t = X(t, B28[i]);
        T8[L] = t;
    }
}
static void scan_fast(TT g, int WD, int S, u64 seed, Scan2& sc) {
    memset(sc.hist, 0, sizeof sc.hist);
    for (auto& v : sc.res) v.clear();
    Rng rng(seed);
    TT base = g;
    for (u32 h = 0; h < (1u << 20); h++) {
        if (h) { unsigned long z; _BitScanForward(&z, h); base = X(base, B28[8 + z]); }
        const u32 hg = (h ^ (h >> 1)) << 8;
        for (u32 L = 0; L < 256; L++) {
            TT cur = X(base, T8[L]);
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

// ---------------------------------------------------------------------------------------------------------------
// Tests.

static int fails = 0;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

static std::vector<std::string> read_lines(const char* fn) {
    std::vector<std::string> r;
    std::ifstream in(fn);
    std::string line;
    while (std::getline(in, line)) {
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n' || line.back() == ' ')) line.pop_back();
        if (!line.empty()) r.push_back(line);
    }
    return r;
}

static TT rand_tt(Rng& r) { return {r.next(), r.next()}; }

// nl3 bound identity of Lemma 6: wt(F + C) = w + 2 wt_Z(f + a) for F = f + t g, C = a + t b
static void test_lemma6(Rng& r, TT g) {
    for (int it = 0; it < 2000; it++) {
        TT f = rand_tt(r);
        TT b = ZERO;
        for (int i = 0; i < 28; i++) if (r.next() & 1) b = X(b, B28[i]);
        if (r.next() & 1) b = X(b, ONES);
        TT a = ZERO;
        for (int k = 0; k < 64; k++) if (r.next() & 1) a = X(a, mono(M3[k]));
        // 8-variable F + C as two slices: t = 0 -> f + a, t = 1 -> f + g + a + b
        TT s0 = X(f, a), s1 = X(X(f, g), X(a, b));
        int direct = wt(s0) + wt(s1);
        TT q = X(g, b);
        TT Z = NOT(q);
        int formula = wt(q) + 2 * wt(AND(Z, X(f, a)));
        CHECK(direct == formula, "lemma6 %d vs %d", direct, formula);
    }
}

// Walsh-based weight distribution of g + RM(2,7), for comparison with the Gray scan
static void walsh_hist(TT g, long long* full) {
    memset(full, 0, 129 * sizeof(long long));
    TT Q2[21];
    int k = 0;
    for (int m = 1; m < 128; m++) if (__popcnt((unsigned)m) == 2) Q2[k++] = mono(m);
    TT cur = g;
    int v[128];
    for (u32 j = 0; j < (1u << 21); j++) {
        if (j) { unsigned long z; _BitScanForward(&z, j); cur = X(cur, Q2[z]); }
        for (int x = 0; x < 128; x++) v[x] = bit(cur, x) ? -1 : 1;
        for (int len = 1; len < 128; len <<= 1)
            for (int x = 0; x < 128; x++) if (!(x & len)) { int a = v[x], b = v[x | len]; v[x] = a + b; v[x | len] = a - b; }
        for (int u = 0; u < 128; u++) { full[(128 - v[u]) / 2]++; full[(128 + v[u]) / 2]++; }
    }
}

static int run_tests(const char* classfile) {
    init_tables();
    Rng r(12345);
    // xperm64 against its definition
    for (int it = 0; it < 2000; it++) {
        u64 v = r.next();
        unsigned hl = (unsigned)(r.next() & 63);
        u64 p = xperm64(v, hl), want = 0;
        for (int i = 0; i < 64; i++) if (v >> (i ^ hl) & 1) want |= 1ULL << i;
        CHECK(p == want, "xperm64");
    }
    // scalar vs AVX2 shift on random buffers, all four lane offsets
    {
        const size_t W = 64;
        u64* src = (u64*)_aligned_malloc(W * 8, 64);
        u64* d1 = (u64*)_aligned_malloc(W * 8, 64);
        u64* d2 = (u64*)_aligned_malloc(W * 8, 64);
        for (int it = 0; it < 4000; it++) {
            for (size_t i = 0; i < W; i++) { src[i] = r.next(); d1[i] = d2[i] = r.next() & r.next(); }
            size_t H = r.next() % W;
            unsigned hl = (unsigned)(r.next() & 63);
            shift_or_scalar(d1, src, W, H, hl);
            shift_or_avx(d2, src, W, H, hl);
            CHECK(memcmp(d1, d2, W * 8) == 0, "avx shift H=%zu hl=%u", H, hl);
            // and against the bit-level definition: d1 bit s |= src bit s ^ h
        }
        for (int it = 0; it < 200; it++) {
            for (size_t i = 0; i < W; i++) { src[i] = r.next() & r.next() & r.next(); d1[i] = 0; }
            u32 h = (u32)(r.next() % (W * 64));
            shift_or_avx(d1, src, W, h >> 6, h & 63);
            for (size_t s = 0; s < W * 64; s++) {
                size_t t = s ^ h;
                int want = (int)(src[t >> 6] >> (t & 63) & 1), got = (int)(d1[s >> 6] >> (s & 63) & 1);
                if (want != got) { CHECK(false, "bit-level shift s=%zu h=%u", s, h); break; }
            }
        }
        _aligned_free(src); _aligned_free(d1); _aligned_free(d2);
    }
    // cover: random column sets, against brute force, scalar and AVX2
    int ncmp = 0;
    for (int it = 0; it < 300; it++) {
        int d = 1 + (int)(r.next() % 16);
        int n = d + (int)(r.next() % 30);
        std::vector<u32> cols(n);
        for (auto& h : cols) h = (u32)(r.next() & ((1ULL << d) - 1));
        if (r.next() % 4 == 0) cols[r.next() % n] = 0;
        if (r.next() % 4 == 0) cols[r.next() % n] = cols[r.next() % n];
        int rmax = 6;
        int rb = cover_brute(cols, d, rmax);
        int rs = cover(cols, d, rmax, false);
        int ra = cover(cols, d, rmax, true);
        CHECK(rb == rs && rb == ra, "cover random d=%d n=%d brute %d scalar %d avx %d", d, n, rb, rs, ra);
        ncmp++;
    }
    // cover on duals of real point sets S (|S| 70..84), against brute force
    for (int it = 0; it < 60; it++) {
        int sz = 70 + (int)(r.next() % 15);
        TT S = ZERO;
        while (wt(S) < sz) setbit(S, (int)(r.next() % 128));
        Dual D = dual_of(S, 20);
        CHECK(D.ok, "dual checks |S|=%d d=%d", sz, D.d);
        if (D.d > 20 || D.d < 1) continue;
        int rmax = D.d <= 14 ? 5 : 4;
        int rb = cover_brute(D.cols, D.d, rmax);
        int ra = cover(D.cols, D.d, rmax, true);
        int rs = cover(D.cols, D.d, rmax, false);
        CHECK(rb == ra && rb == rs, "cover dual |S|=%d d=%d brute %d avx %d scalar %d", sz, D.d, rb, ra, rs);
        ncmp++;
    }
    // known codes: a 5-flat (extended Hamming [32,26], rho 2), a 4-flat (even weight [16,15], rho 1), a 6-flat
    // (RM(3,6) [64,42]) compared with brute force
    {
        TT F5 = ZERO, F4 = ZERO, F6 = ZERO;
        for (int x = 0; x < 128; x++) { if (x < 32) setbit(F5, x); if (x < 16) setbit(F4, x); if (x < 64) setbit(F6, x); }
        Dual D5 = dual_of(F5, 30), D4 = dual_of(F4, 30), D6 = dual_of(F6, 30);
        CHECK(D5.ok && D5.d == 6, "5-flat d=%d", D5.d);
        CHECK(D4.ok && D4.d == 1, "4-flat d=%d", D4.d);
        CHECK(D6.ok && D6.d == 22, "6-flat d=%d", D6.d);
        CHECK(cover(D5.cols, D5.d, 10, true) == 2, "5-flat rho");
        CHECK(cover(D4.cols, D4.d, 10, true) == 1, "4-flat rho");
        int r6 = cover(D6.cols, D6.d, 12, true), r6s = cover(D6.cols, D6.d, 12, false);
        CHECK(r6 == r6s, "6-flat avx %d scalar %d", r6, r6s);
        printf("6-flat: RM(3,6) covering radius by BFS %d\n", r6);
    }
    printf("cover comparisons: %d\n", ncmp);
    // classes: parse, degree, ANF round trip, Lemma 6 identity, one coset scan against the Walsh distribution
    auto L = read_lines(classfile);
    CHECK(L.size() == 68443, "class file lines %zu", L.size());
    int deg4 = 0;
    for (size_t i = 0; i < L.size(); i++) {
        TT g;
        CHECK(parse_anf(L[i], g), "parse %zu", i);
        int dg = degree(g);
        if (dg == 4) deg4++;
        if (i < 300) { TT h; parse_anf(anf_string(g), h); CHECK(EQ(g, h), "anf round trip %zu", i); }
    }
    CHECK(deg4 == 68431, "degree-4 classes %d", deg4);
    printf("degree-4 classes: %d\n", deg4);
    {
        TT g;
        parse_anf(L[12345], g);
        test_lemma6(r, g);
        auto t0 = std::chrono::steady_clock::now();
        Scan* sc = new Scan;
        scan_coset(g, 40, 4, 7, *sc);
        double ts = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        long long full[129];
        walsh_hist(g, full);
        long long fromscan[129] = {0};
        for (int w = 0; w <= 64; w++) {
            if (w < 64) { fromscan[w] += sc->hist[w]; fromscan[128 - w] += sc->hist[w]; }
            else fromscan[64] += 2 * sc->hist[64];
        }
        bool same = true;
        for (int w = 0; w <= 128; w++) if (full[w] != fromscan[w]) same = false;
        CHECK(same, "scan vs walsh histogram");
        int nl2 = 0;
        while (!sc->hist[nl2]) nl2++;
        printf("class 12345: nl2 %d, scan %.2f s, histogram matches Walsh: %s\n", nl2, ts, same ? "yes" : "NO");
        // samples decode to elements of the coset with the recorded weight and d
        int nsamp = 0;
        for (int w = 0; w <= 40; w++) for (int d = 0; d <= 64; d++) for (u32 code : sc->res[w][d]) {
            TT q = decode(g, code);
            CHECK(wt(q) == w, "sample weight");
            CHECK(degree(X(q, g)) <= 2, "sample in coset");
            CHECK(64 - rank_on(q) == d, "sample d");
            nsamp++;
        }
        printf("samples checked: %d\n", nsamp);
        // the main run's scan gives the same histogram, and its samples are coset elements of their weight
        init_T8();
        Scan2* s2 = new Scan2;
        t0 = std::chrono::steady_clock::now();
        scan_fast(g, 46, 8, 9, *s2);
        double tf = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        bool same2 = true;
        for (int w = 0; w <= 64; w++) if (s2->hist[w] != sc->hist[w]) same2 = false;
        CHECK(same2, "scan_fast histogram");
        int ns2 = 0;
        for (int w = 0; w <= 46; w++) {
            CHECK((long long)s2->res[w].size() == std::min<long long>(8, s2->hist[w]), "reservoir size w=%d", w);
            for (u32 code : s2->res[w]) {
                TT q = decode(g, code);
                CHECK(wt(q) == w && degree(X(q, g)) <= 2, "scan_fast sample");
                ns2++;
            }
        }
        printf("scan_fast %.2f s, histogram same: %s, samples checked: %d\n", tf, same2 ? "yes" : "NO", ns2);
        delete s2;
        delete sc;
    }
    printf("%s (%d failures)\n", fails ? "TESTS FAILED" : "all tests passed", fails);
    return fails ? 1 : 0;
}

// ---------------------------------------------------------------------------------------------------------------
// Pilot: exact rho(C_Z) for sampled candidates of random classes.

static void pilot_class(FILE* o, const std::string& anf, int idx, int WD, int S, int DMAX, u64 seed) {
    TT g;
    parse_anf(anf, g);
    Scan* sc = new Scan;
    auto t0 = std::chrono::steady_clock::now();
    scan_coset(g, WD, S, seed, *sc);
    double ts = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    int nl2 = 0;
    while (!sc->hist[nl2]) nl2++;
    fprintf(o, "class %d nl2 %d scan %.2fs hist", idx, nl2, ts);
    for (int w = nl2; w <= 48; w++) if (sc->hist[w]) fprintf(o, " %d:%lld", w, sc->hist[w]);
    fprintf(o, "\n  buckets");
    for (int w = 0; w <= WD; w++) for (int d = 0; d <= 64; d++) if (sc->cnt[w][d]) fprintf(o, " w%d/d%d:%lld", w, d, sc->cnt[w][d]);
    fprintf(o, "\n");
    fflush(o);
    for (int w = WD; w >= 0; w--) for (int d = 0; d <= DMAX; d++) for (u32 code : sc->res[w][d]) {
        TT q = decode(g, code);
        Dual D = dual_of(NOT(q), DMAX);
        auto t1 = std::chrono::steady_clock::now();
        CoverStats st;
        int rho = (D.ok && D.d == d) ? cover(D.cols, D.d, 20, true, &st) : -2;
        double tc = std::chrono::duration<double>(std::chrono::steady_clock::now() - t1).count();
        fprintf(o, "  cand w %d d %d rho %d w+2rho %d ok %d t %.3fs b %s\n", w, d, rho, w + 2 * rho, (int)D.ok, tc,
                anf_string(X(q, g)).c_str());
        fflush(o);
    }
    delete sc;
}

// ---------------------------------------------------------------------------------------------------------------
// The main run: per class, the scan, then candidates by the plan until one gives w + 2 rho(C_Z) <= 54.
// Plan "w:dmax:n,..." : n samples of lighter weight w whose d <= dmax, each tested at rmax = (54 - w) / 2.

struct PlanItem { int w, dmax, n; };
static std::vector<PlanItem> parse_plan(const std::string& s) {
    std::vector<PlanItem> p;
    size_t i = 0;
    while (i < s.size()) {
        size_t j = s.find(',', i);
        if (j == std::string::npos) j = s.size();
        PlanItem it;
        if (sscanf(s.substr(i, j - i).c_str(), "%d:%d:%d", &it.w, &it.dmax, &it.n) != 3) { fprintf(stderr, "bad plan\n"); exit(2); }
        p.push_back(it);
        i = j + 1;
    }
    return p;
}

static std::string do_class(const std::string& anf, int idx, const std::vector<PlanItem>& plan, u64 seed) {
    char buf[512];
    TT g;
    if (!parse_anf(anf, g)) { snprintf(buf, sizeof buf, "cls %d error parse\n", idx); return buf; }
    int dg = degree(g);
    if (dg != 4) { snprintf(buf, sizeof buf, "cls %d skip degree %d\n", idx, dg); return buf; }
    int WD = 18, S = 1;
    for (auto& it : plan) { WD = std::max(WD, it.w); S = std::max(S, it.n); }
    auto t0 = std::chrono::steady_clock::now();
    Scan2* sc = new Scan2;
    scan_fast(g, WD, S, seed, *sc);
    double ts = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    long long tot = 0;
    for (int w = 0; w <= 64; w++) tot += sc->hist[w];
    int nl2 = 0;
    while (!sc->hist[nl2]) nl2++;
    std::string out;
    snprintf(buf, sizeof buf, "cls %d nl2 %d scan %.2f hist", idx, nl2, ts);
    out += buf;
    for (int w = nl2; w <= 48; w++) if (sc->hist[w]) { snprintf(buf, sizeof buf, " %d:%lld", w, sc->hist[w]); out += buf; }
    if (tot != (1LL << 28)) out += " TOTAL-MISMATCH";
    out += "\n";
    std::string tried;
    std::string cert;
    int ntried = 0;
    for (size_t pi = 0; pi < plan.size() && cert.empty(); pi++) {
        const PlanItem& it = plan[pi];
        if (it.w < nl2 || it.w > 64) continue;
        int rmax = (54 - it.w) / 2;
        int used = 0;
        for (u32 code : sc->res[it.w]) {
            if (used >= it.n) break;
            TT q = decode(g, code);
            Dual D = dual_of(NOT(q), it.dmax);
            if (!D.ok) { snprintf(buf, sizeof buf, "cls %d error dual w %d\n", idx, it.w); out += buf; continue; }
            if (D.d > it.dmax) { snprintf(buf, sizeof buf, " %d/%d/skip", it.w, D.d); tried += buf; continue; }
            used++;
            ntried++;
            auto t1 = std::chrono::steady_clock::now();
            CoverStats st;
            int rho = cover(D.cols, D.d, rmax, true, &st);
            double tc = std::chrono::duration<double>(std::chrono::steady_clock::now() - t1).count();
            if (rho >= 0) {
                // the printed b is what was tested: q = g + b has the plan's weight and b has degree <= 2
                if (wt(q) != it.w || degree(X(q, g)) > 2) { snprintf(buf, sizeof buf, "cls %d error decode\n", idx); out += buf; continue; }
                std::string unc;
                for (int j = 1; j <= st.levels && j < 24; j++) unc += (j > 1 ? "," : "") + std::to_string(st.uncovered_at[j]);
                snprintf(buf, sizeof buf, "cert %d ordinary w %d d %d rho %d sum %d t %.3f unc %s b ", idx, it.w, D.d,
                         rho, it.w + 2 * rho, tc, unc.c_str());
                cert = buf + anf_string(X(q, g)) + "\n";
                break;
            }
            snprintf(buf, sizeof buf, " %d/%d/>%d", it.w, D.d, rmax);
            tried += buf;
        }
    }
    double tt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    if (cert.empty() && nl2 <= 18) {  // Lemma 7 (with Theorem 11) as the fallback for small nl2
        TT q = decode(g, sc->res[nl2][0]);
        snprintf(buf, sizeof buf, "cert %d lemma7 w %d tried %d b %s\n", idx, wt(q), ntried, anf_string(X(q, g)).c_str());
        cert = buf;
    }
    if (cert.empty()) { snprintf(buf, sizeof buf, "cert %d none tried %d:", idx, ntried); cert = buf + tried + "\n"; }
    out += cert;
    snprintf(buf, sizeof buf, "time %d %.2f tried %d\n", idx, tt, ntried);
    out += buf;
    delete sc;
    return out;
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: see the header\n"); return 2; }
    std::string mode = argv[1];
    if (mode == "test") return run_tests(argc > 2 ? argv[2] : "runs/rm38/langevin/B-3-4-7.dat");
    init_tables();
    if (mode == "pilot" && argc >= 9) {
        auto L = read_lines(argv[2]);
        FILE* o = fopen(argv[3], "w");
        int N = atoi(argv[4]);
        u64 seed = strtoull(argv[5], 0, 10);
        int WD = atoi(argv[6]), S = atoi(argv[7]), DMAX = atoi(argv[8]);
        std::vector<int> deg4;
        for (size_t i = 0; i < L.size(); i++) { TT g; parse_anf(L[i], g); if (degree(g) == 4) deg4.push_back((int)i); }
        Rng r(seed);
        for (int k = 0; k < N; k++) {
            int idx = deg4[r.next() % deg4.size()];
            pilot_class(o, L[idx], idx, WD, S, DMAX, seed + idx);
        }
        fclose(o);
        return 0;
    }
    if (mode == "class" && argc >= 5) {  // p8 class CLASSES IDX PLAN
        init_T8();
        auto L = read_lines(argv[2]);
        int idx = atoi(argv[3]);
        printf("%s", do_class(L.at(idx), idx, parse_plan(argv[4]), 7000 + (u64)idx).c_str());
        return 0;
    }
    if (mode == "scan" && argc >= 7) {  // p8 scan CLASSES OUTDIR JOB NJOBS PLAN [CHUNK]
        init_T8();
        auto L = read_lines(argv[2]);
        std::string outdir = argv[3];
        int job = atoi(argv[4]), njobs = atoi(argv[5]);
        auto plan = parse_plan(argv[6]);
        int CH = argc >= 8 ? atoi(argv[7]) : 64;
        int nch = ((int)L.size() + CH - 1) / CH;
        for (int task = 0; task < nch; task++) {
            if (task % njobs != job) continue;
            char fn[512];
            snprintf(fn, sizeof fn, "%s/chunk%04d.txt", outdir.c_str(), task);
            if (FILE* e = fopen(fn, "r")) { fclose(e); continue; }
            auto t0 = std::chrono::steady_clock::now();
            std::string body;
            for (int i = task * CH; i < std::min((int)L.size(), (task + 1) * CH); i++)
                body += do_class(L[i], i, plan, 7000 + (u64)i);
            double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            std::string tmp = std::string(fn) + ".tmp";
            FILE* o = fopen(tmp.c_str(), "w");
            if (!o) { fprintf(stderr, "cannot write %s\n", tmp.c_str()); return 4; }
            fprintf(o, "chunk %d lines %d..%d plan %s build %s_%s sec %.1f\n%s", task, task * CH,
                    std::min((int)L.size(), (task + 1) * CH) - 1, argv[6], __DATE__, __TIME__, sec, body.c_str());
            fprintf(o, "end chunk %d\n", task);
            fclose(o);
            if (rename(tmp.c_str(), fn) != 0) { remove(fn); rename(tmp.c_str(), fn); }
            printf("chunk %d sec %.1f\n", task, sec);
            fflush(stdout);
        }
        printf("done job %d of %d\n", job, njobs);
        return 0;
    }
    if (mode == "list" && argc >= 8) {  // p8 list CLASSES IDXFILE OUTDIR JOB NJOBS PLAN: one file per listed class
        init_T8();
        auto L = read_lines(argv[2]);
        auto I = read_lines(argv[3]);
        std::string outdir = argv[4];
        int job = atoi(argv[5]), njobs = atoi(argv[6]);
        auto plan = parse_plan(argv[7]);
        for (size_t t = 0; t < I.size(); t++) {
            if ((int)(t % njobs) != job) continue;
            int idx = atoi(I[t].c_str());
            char fn[512];
            snprintf(fn, sizeof fn, "%s/c%05d.txt", outdir.c_str(), idx);
            if (FILE* e = fopen(fn, "r")) { fclose(e); continue; }
            std::string body = do_class(L.at(idx), idx, plan, 7000 + (u64)idx);
            std::string tmp = std::string(fn) + ".tmp";
            FILE* o = fopen(tmp.c_str(), "w");
            if (!o) { fprintf(stderr, "cannot write %s\n", tmp.c_str()); return 4; }
            fprintf(o, "list plan %s build %s_%s\n%send %d\n", argv[7], __DATE__, __TIME__, body.c_str(), idx);
            fclose(o);
            if (rename(tmp.c_str(), fn) != 0) { remove(fn); rename(tmp.c_str(), fn); }
            printf("class %d done\n", idx);
            fflush(stdout);
        }
        printf("done job %d of %d\n", job, njobs);
        return 0;
    }
    if (mode == "one" && argc >= 7) {
        auto L = read_lines(argv[2]);
        int idx = atoi(argv[3]);
        pilot_class(stdout, L.at(idx), idx, atoi(argv[4]), atoi(argv[5]), atoi(argv[6]), 1000 + idx);
        return 0;
    }
    fprintf(stderr, "unknown mode or missing arguments\n");
    return 2;
}
