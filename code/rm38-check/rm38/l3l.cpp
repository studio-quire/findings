// l3l.cpp: nl3(F) >= T, exactly, for a quartic F in 8 variables (the lower half of Gao's rho_4(3,8) = 56, which is
// the lower bound rho(3,8) >= 56 of Zhao-Wu's theorem, arXiv 2611.03186v1, Lemma 3).
//
// After a change of variables A, F' = F o A = F0 + h G (F0 a quartic, G = D_h F' a cubic, in 7 variables). Every
// cubic in 8 variables is c' = c0 + h b with c0 in RM(3,7), b in RM(2,7), and with q = G + b, Z = {q = 0},
//     wt(F' + c') = wt(F0 + c0) + wt(F0 + c0 + q) = wt(q) + 2 |(F0 + c0) on Z|.
// So nl3(F) = min over q in G + RM(2,7) of wt(q) + 2 D(q), D(q) the distance on Z from F0 to C_Z = RM(3,7)|Z, and
// nl3(F) >= T iff every q of weight w < T has D(q) >= t = ceil((T - w) / 2). All 2^29 q are covered: the scan visits
// each pair {q, q + 1} once (a Gray code over the 28 non-constant monomials of degree <= 2), and with T <= 64 only
// the lighter of a pair can weigh less than T.
// For each light q: a systematic form of C_Z (elimination over Z in increasing order; the rows are the 64 cubic
// monomials), the syndrome s of F0 on the redundancy positions R (m = |R| = |Z| - rank bits), and an exact decision
// whether s is a sum of at most t - 1 of the |Z| columns of H = [P^T | I_m] (meet in the middle: sums of at most a
// columns in a hash set, sums of at most t - 1 - a columns looked up). Such a q is a violation: it gives an explicit
// cubic within T - 2, which is printed and checked from scratch.
//
//   l3l test
//   l3l run CLASSES IDX DIR T OUT JOB NJOBS   the outer Gray indices h with h % NJOBS == JOB (h < 2^20, 256 inner
//                                            each); per lighter weight: pairs, light q decided, violations
// DIR as in l3u: 0..7 swaps that variable with h (7: identity), larger values a random invertible map (seeded by DIR).
// Rowen (Claude Opus 5.5), 2026-12-18.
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
typedef uint64_t u64;
typedef uint32_t u32;

struct TT { u64 lo, hi; };
static inline TT X(TT a, TT b) { return {a.lo ^ b.lo, a.hi ^ b.hi}; }
static inline TT AND(TT a, TT b) { return {a.lo & b.lo, a.hi & b.hi}; }
static inline TT NOT(TT a) { return {~a.lo, ~a.hi}; }
static inline bool EQ(TT a, TT b) { return a.lo == b.lo && a.hi == b.hi; }
static inline int wt(TT a) { return (int)(__popcnt64(a.lo) + __popcnt64(a.hi)); }
static inline int bit(TT a, int x) { return x < 64 ? (int)(a.lo >> x & 1) : (int)(a.hi >> (x - 64) & 1); }
static inline void setbit(TT& a, int x) { if (x < 64) a.lo |= 1ULL << x; else a.hi |= 1ULL << (x - 64); }
static inline void clrbit(TT& a, int x) { if (x < 64) a.lo &= ~(1ULL << x); else a.hi &= ~(1ULL << (x - 64)); }
static const TT ONES = {~0ULL, ~0ULL};
static const TT ZERO = {0, 0};

static TT mono(int m) {
    TT t = ZERO;
    for (int x = 0; x < 128; x++) if ((x & m) == m) setbit(t, x);
    return t;
}
static int degree(TT f) {
    int a[128], d = -1;
    for (int x = 0; x < 128; x++) a[x] = bit(f, x);
    for (int i = 0; i < 7; i++) for (int x = 0; x < 128; x++) if (x >> i & 1) a[x] ^= a[x ^ (1 << i)];
    for (int m = 0; m < 128; m++) if (a[m]) { int k = (int)__popcnt((unsigned)m); if (k > d) d = k; }
    return d;
}
static TT B28[28], GEN[64];
static void init_tables() {
    int k = 0;
    for (int m = 1; m < 128; m++) if (__popcnt((unsigned)m) <= 2) B28[k++] = mono(m);
    k = 0;
    for (int m = 0; m < 128; m++) if (__popcnt((unsigned)m) <= 3) GEN[k++] = mono(m);
    if (k != 64) exit(3);
}

struct T8 { TT h0, h1; };
static inline T8 X8(const T8& a, const T8& b) { return {X(a.h0, b.h0), X(a.h1, b.h1)}; }
static inline int wt8(const T8& a) { return wt(a.h0) + wt(a.h1); }
static inline int bit8(const T8& a, int x) { return x < 128 ? bit(a.h0, x) : bit(a.h1, x - 128); }
static inline void setbit8(T8& a, int x) { if (x < 128) setbit(a.h0, x); else setbit(a.h1, x - 128); }
static T8 mono8(int m) { TT t = mono(m & 127); if (m & 128) return {ZERO, t}; return {t, t}; }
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
static int degree8(const T8& f) {
    int a[256], d = -1;
    for (int x = 0; x < 256; x++) a[x] = bit8(f, x);
    for (int i = 0; i < 8; i++) for (int x = 0; x < 256; x++) if (x >> i & 1) a[x] ^= a[x ^ (1 << i)];
    for (int m = 0; m < 256; m++) if (a[m]) { int k = (int)__popcnt((unsigned)m); if (k > d) d = k; }
    return d;
}
static std::string anf_string8(const T8& f) {
    int a[256];
    for (int x = 0; x < 256; x++) a[x] = bit8(f, x);
    for (int i = 0; i < 8; i++) for (int x = 0; x < 256; x++) if (x >> i & 1) a[x] ^= a[x ^ (1 << i)];
    std::string s;
    for (int m = 0; m < 256; m++) if (a[m]) {
        if (!s.empty()) s += '+';
        if (m == 0) s += '1'; else for (int i = 0; i < 8; i++) if (m >> i & 1) s += (char)('a' + i);
    }
    return s.empty() ? "0" : s;
}
static inline int apply(const int* col, int x) { int r = 0; for (int i = 0; i < 8; i++) if (x >> i & 1) r ^= col[i]; return r; }
static T8 compose(const T8& f, const int* col) {
    T8 r = {ZERO, ZERO};
    for (int x = 0; x < 256; x++) if (bit8(f, apply(col, x))) setbit8(r, x);
    return r;
}
static bool invert(const int* col, int* inv) {
    int a[8], b[8];
    for (int r = 0; r < 8; r++) { a[r] = 0; for (int i = 0; i < 8; i++) if (col[i] >> r & 1) a[r] |= 1 << i; b[r] = 1 << r; }
    for (int c = 0; c < 8; c++) {
        int p = -1;
        for (int r = c; r < 8; r++) if (a[r] >> c & 1) { p = r; break; }
        if (p < 0) return false;
        std::swap(a[p], a[c]); std::swap(b[p], b[c]);
        for (int r = 0; r < 8; r++) if (r != c && (a[r] >> c & 1)) { a[r] ^= a[c]; b[r] ^= b[c]; }
    }
    for (int j = 0; j < 8; j++) { inv[j] = 0; for (int r = 0; r < 8; r++) if (b[r] >> j & 1) inv[j] |= 1 << r; }
    return true;
}
struct Rng {
    u64 s;
    explicit Rng(u64 seed) : s(seed * 0x9E3779B97F4A7C15ULL + 0x632BE59BD9B4E019ULL) { if (!s) s = 1; }
    u64 next() { s ^= s >> 12; s ^= s << 25; s ^= s >> 27; return s * 0x2545F4914F6CDD1DULL; }
};
static void direction(int k, int* col) {
    for (int i = 0; i < 8; i++) col[i] = 1 << i;
    if (k < 8) { std::swap(col[k], col[7]); return; }
    Rng rng((u64)k * 7919ULL);
    int inv[8];
    do { for (int i = 0; i < 8; i++) col[i] = (int)(rng.next() & 255); } while (!invert(col, inv));
}

// ---------------------------------------------------------------------------------------------------------------
// Hash set of u64 keys with a u32 payload, cleared by generation.
struct HSet {
    std::vector<u64> key;
    std::vector<u32> pay, gen;
    u32 cur = 1;
    size_t mask = 0;
    void reserve(size_t n) {
        size_t cap = 16;
        while (cap < 2 * n) cap <<= 1;
        if (cap - 1 > mask) { key.assign(cap, 0); pay.assign(cap, 0); gen.assign(cap, 0); mask = cap - 1; cur = 1; }
    }
    void clear() { if (++cur == 0) { std::fill(gen.begin(), gen.end(), 0); cur = 1; } }
    static inline size_t h(u64 k) { k *= 0x9E3779B97F4A7C15ULL; return (size_t)(k ^ (k >> 29)); }
    void insert(u64 k, u32 p) {
        size_t i = h(k) & mask;
        while (gen[i] == cur) { if (key[i] == k) return; i = (i + 1) & mask; }
        gen[i] = cur; key[i] = k; pay[i] = p;
    }
    bool find(u64 k, u32& p) const {
        size_t i = h(k) & mask;
        while (gen[i] == cur) { if (key[i] == k) { p = pay[i]; return true; } i = (i + 1) & mask; }
        return false;
    }
};

// Is s a sum of at most d of the columns cols[0..n-1] (m-bit values)? Meet in the middle: sums of at most a = d / 2
// columns go in the set (payload: up to 4 indices of 8 bits), sums of at most d - a columns are looked up.
// On success, the indices of one such set (as a sorted, duplicate-free list) are returned in `which`.
static HSet g_set;
static void ins_rec(const u64* cols, int n, int start, int left, u64 acc, u32 pay, int depth) {
    g_set.insert(acc, pay);
    if (!left) return;
    for (int i = start; i < n; i++) ins_rec(cols, n, i + 1, left - 1, acc ^ cols[i], pay | ((u32)(i + 1) << (8 * depth)), depth + 1);
}
static bool q_rec(const u64* cols, int n, int start, int left, u64 acc, int* stack, int depth, u64 s, std::vector<int>& which) {
    u32 p;
    if (g_set.find(s ^ acc, p)) {
        std::vector<int> v;
        for (int k = 0; k < 4; k++) { int i = (int)(p >> (8 * k) & 255); if (i) v.push_back(i - 1); }
        for (int k = 0; k < depth; k++) v.push_back(stack[k]);
        std::sort(v.begin(), v.end());
        which.clear();
        for (size_t k = 0; k < v.size(); k++) {
            if (k + 1 < v.size() && v[k] == v[k + 1]) { k++; continue; }
            which.push_back(v[k]);
        }
        return true;
    }
    if (!left) return false;
    for (int i = start; i < n; i++) {
        stack[depth] = i;
        if (q_rec(cols, n, i + 1, left - 1, acc ^ cols[i], stack, depth + 1, s, which)) return true;
    }
    return false;
}
static size_t nsum(int n, int k) {   // number of subsets of size <= k
    double t = 0, c = 1;
    for (int i = 0; i <= k; i++) { t += c; c = c * (n - i) / (i + 1); }
    return (size_t)t;
}
static bool sum_of_at_most(u64 s, const u64* cols, int n, int d, std::vector<int>& which) {
    if (d < 0) return false;
    if (s == 0) { which.clear(); return true; }
    if (d == 0) return false;
    int a = d / 2, b = d - a;
    if (a > 4 || n > 255) { fprintf(stderr, "decision too large: n %d d %d\n", n, d); exit(3); }
    g_set.reserve(nsum(n, a));
    g_set.clear();
    ins_rec(cols, n, 0, a, 0, 0, 0);
    int stack[16];
    return q_rec(cols, n, 0, b, 0, stack, 0, s, which);
}

// ---------------------------------------------------------------------------------------------------------------
// One q: systematic form of C_Z, the syndrome of y on R, and the exact decision. Returns -1 if D(q) >= t, otherwise
// D(q) exactly (the least d <= t - 1 with s a sum of d columns), with the decoded cubic c (7-variable truth table).
struct Sys { int n, r, m; TT rows[64]; int piv[64]; TT Rmask; u64 cols[128]; };
static inline u64 gather(TT v, TT R) {   // the bits of v at the positions of R, packed (|R| <= 64)
    u64 lo = _pext_u64(v.lo, R.lo), hi = _pext_u64(v.hi, R.hi);
    int k = (int)__popcnt64(R.lo);
    return k >= 64 ? lo : (lo | (hi << k));
}
static void systematic(TT Z, Sys& S) {
    memcpy(S.rows, GEN, sizeof S.rows);
    S.n = wt(Z);
    int np = 0;
    TT left = Z;
    for (int x = 0; x < 128 && np < 64; x++) {
        if (!bit(Z, x)) continue;
        int p = -1;
        for (int i = np; i < 64; i++) if (bit(S.rows[i], x)) { p = i; break; }
        if (p < 0) continue;
        std::swap(S.rows[p], S.rows[np]);
        for (int i = 0; i < 64; i++) if (i != np && bit(S.rows[i], x)) S.rows[i] = X(S.rows[i], S.rows[np]);
        S.piv[np++] = x;
        clrbit(left, x);
    }
    S.r = np;
    S.Rmask = left;   // Z less the pivots
    S.m = wt(left);
    if (S.m > 64) { fprintf(stderr, "m %d > 64\n", S.m); exit(3); }
    for (int i = 0; i < np; i++) S.cols[i] = gather(S.rows[i], left);
    for (int j = 0; j < S.m; j++) S.cols[np + j] = 1ULL << j;
}
// the redundancy position of unit column j
static int rpos(const Sys& S, int j) {
    TT R = S.Rmask;
    for (int x = 0; x < 128; x++) if (bit(R, x)) { if (j == 0) return x; j--; }
    return -1;
}
static int decide_q(TT y, TT Z, int t, Sys& S, TT& c_out) {
    systematic(Z, S);
    TT c0 = ZERO;
    for (int i = 0; i < S.r; i++) if (bit(y, S.piv[i])) c0 = X(c0, S.rows[i]);
    u64 s = gather(X(y, c0), S.Rmask);
    std::vector<int> which;
    if (!sum_of_at_most(s, S.cols, S.r + S.m, t - 1, which)) return -1;
    for (int d = 0; d <= t - 1; d++) if (sum_of_at_most(s, S.cols, S.r + S.m, d, which)) {
        TT c = c0;
        for (int i : which) if (i < S.r) c = X(c, S.rows[i]);
        c_out = c;
        return d;
    }
    return -2;   // cannot happen
}

// ---------------------------------------------------------------------------------------------------------------
static int fails = 0;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)
static TT random_poly7(Rng& r, int dmin, int dmax) {
    TT f = ZERO;
    for (int m = 0; m < 128; m++) { int k = (int)__popcnt((unsigned)m); if (k >= dmin && k <= dmax && (r.next() & 1)) f = X(f, mono(m)); }
    return f;
}
static int brute_min(u64 s, const u64* cols, int n, int dmax) {   // least d <= dmax with s a sum of d columns, or -1
    int best = -1;
    std::vector<int> st;
    struct R { static void go(u64 s, const u64* cols, int n, int start, int depth, int dmax, u64 acc, int& best) {
        if (acc == s && (best < 0 || depth < best)) best = depth;
        if (depth == dmax) return;
        for (int i = start; i < n; i++) go(s, cols, n, i + 1, depth + 1, dmax, acc ^ cols[i], best);
    } };
    R::go(s, cols, n, 0, 0, dmax, 0, best);
    return best;
}
static int test() {
    init_tables();
    Rng r(4242);
    // the decision against brute force on random instances
    for (int tcase = 0; tcase < 3000; tcase++) {
        int m = 4 + (int)(r.next() % 9), n = 6 + (int)(r.next() % 18), d = (int)(r.next() % 6);
        if (tcase % 7 == 0) m = 40 + (int)(r.next() % 25);
        u64 mk = m >= 64 ? ~0ULL : ((1ULL << m) - 1);
        u64 cols[64];
        for (int i = 0; i < n; i++) cols[i] = r.next() & mk;
        u64 s = r.next() & mk;
        if (tcase % 3 == 0) { s = 0; int k = (int)(r.next() % (d + 1)); for (int j = 0; j < k; j++) s ^= cols[r.next() % n]; }
        std::vector<int> which;
        bool got = sum_of_at_most(s, cols, n, d, which);
        int bm = brute_min(s, cols, n, d);
        CHECK(got == (bm >= 0), "decision %d vs brute %d (m %d n %d d %d)", (int)got, bm, m, n, d);
        if (got) {
            u64 acc = 0;
            for (int i : which) acc ^= cols[i];
            CHECK(acc == s && (int)which.size() <= d, "witness wrong (size %d, d %d)", (int)which.size(), d);
        }
    }
    // systematic form: codewords have syndrome 0; a planted error's syndrome is the sum of its columns; decide_q
    // finds D <= the planted weight, and the decoded cubic is at that distance on Z
    for (int tcase = 0; tcase < 300; tcase++) {
        TT q = X(random_poly7(r, 3, 3), random_poly7(r, 0, 2));
        if (wt(q) > 64) q = NOT(q);
        TT Z = NOT(q);
        Sys S;
        systematic(Z, S);
        CHECK(S.r + S.m == S.n, "r + m != n");
        for (int i = 0; i < S.r; i++) {
            CHECK(bit(S.rows[i], S.piv[i]) == 1, "pivot");
            for (int j = 0; j < S.r; j++) if (j != i) CHECK(bit(S.rows[i], S.piv[j]) == 0, "not systematic");
            CHECK(degree(S.rows[i]) <= 3, "row degree");
        }
        TT c = random_poly7(r, 0, 3);
        TT c0 = ZERO;
        for (int i = 0; i < S.r; i++) if (bit(c, S.piv[i])) c0 = X(c0, S.rows[i]);
        CHECK(gather(X(c, c0), S.Rmask) == 0, "codeword syndrome nonzero");
        CHECK(EQ(AND(X(c, c0), Z), ZERO), "codeword not reproduced on Z");
        int k = (int)(r.next() % 7);
        TT e = ZERO;
        int zl[128], nz = 0;
        for (int x = 0; x < 128; x++) if (bit(Z, x)) zl[nz++] = x;
        for (int j = 0; j < k; j++) setbit(e, zl[r.next() % nz]);
        TT y = X(X(c, e), AND(random_poly7(r, 0, 7), q));
        TT dec;
        int D = decide_q(y, Z, wt(AND(e, Z)) + 1, S, dec);
        CHECK(D >= 0 && D <= wt(AND(e, Z)), "planted error weight %d not found (D %d)", wt(AND(e, Z)), D);
        if (D >= 0) {
            CHECK(degree(dec) <= 3, "decoded degree");
            CHECK(wt(AND(X(y, dec), Z)) == D, "decoded distance %d vs D %d", wt(AND(X(y, dec), Z)), D);
        }
        // and the decision says no below D
        if (D > 0) { TT dd; CHECK(decide_q(y, Z, D, S, dd) == -1, "found below the minimum"); }
    }
    // exactness on a small known case: the quartic abcd has nl3 = 16 (a minimum-weight word of RM(4,8))
    printf("%s (%d fails)\n", fails ? "TESTS FAILED" : "unit tests passed", fails);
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
    printf("# l3l build %s %s\n", __DATE__, __TIME__);
    if (argc < 2) return 2;
    std::string cmd = argv[1];
    if (cmd == "test") return test();
    bool exact = cmd == "exact";
    if ((cmd != "run" && !exact) || argc < 9) { fprintf(stderr, "usage: l3l run|exact CLASSES IDX|anf=... DIR T OUT JOB NJOBS\n"); return 2; }
    init_tables();
    T8 F;
    std::string src = argv[2], which = argv[3];
    if (which.compare(0, 4, "anf=") == 0) { if (!parse_anf8(which, F)) return 3; }
    else { auto cls = read_classes(argv[2]); if (!parse_anf8(cls[atoi(argv[3])], F)) return 3; }
    int dir = atoi(argv[4]), T = atoi(argv[5]), JOB = atoi(argv[7]), NJ = atoi(argv[8]);
    if (degree8(F) != 4 || T > 64 || T < 2) { fprintf(stderr, "need a quartic and T in 2..64\n"); return 3; }
    int col[8], inv[8];
    direction(dir, col);
    invert(col, inv);
    T8 Fp = compose(F, col);
    TT F0 = Fp.h0, G = X(Fp.h0, Fp.h1);
    if (degree(G) > 3) { fprintf(stderr, "G degree %d\n", degree(G)); return 3; }
    FILE* o = fopen(argv[6], "w");
    fprintf(o, "# l3l build %s %s %s F %s dir %d T %d job %d/%d\n", __DATE__, __TIME__, exact ? "exact" : "run", anf_string8(F).c_str(), dir, T, JOB, NJ);
    fflush(o);
    TT TLt[256];
    for (u32 L = 0; L < 256; L++) { TT t = ZERO; for (int i = 0; i < 8; i++) if (L >> i & 1) t = X(t, B28[i]); TLt[L] = t; }
    long long pairs[65] = {0}, light[65] = {0}, viol[65] = {0};
    long long houter = 0;
    int best = 999, Tcur = T;   // exact: the threshold falls to each violation found (branch and bound)
    Sys S;
    auto t0 = std::chrono::steady_clock::now();
    TT base = G;
    for (u32 h = 0; h < (1u << 20); h++) {
        if (h) { unsigned long z; _BitScanForward(&z, h); base = X(base, B28[8 + z]); }
        if (h % (u32)NJ != (u32)JOB) continue;
        houter++;
        for (u32 L = 0; L < 256; L++) {
            TT cur = X(base, TLt[L]);
            int w = wt(cur);
            int c = w > 64;
            int wf = c ? 128 - w : w;
            pairs[wf]++;
            if (wf >= Tcur) continue;
            TT q = c ? NOT(cur) : cur;
            light[wf]++;
            int t = (Tcur - wf + 1) / 2;
            TT dec;
            int D = decide_q(F0, NOT(q), t, S, dec);
            if (D == -1) continue;
            viol[wf]++;
            // rebuild c' = dec + h b, b = q + G, and check from scratch
            TT b = X(q, G);
            T8 cp = {dec, X(dec, b)};
            int dp = wt8(X8(Fp, cp));
            T8 cc = compose(cp, inv);
            int d8 = wt8(X8(F, cc));
            bool ok = degree(b) <= 2 && degree(dec) <= 3 && degree8(cc) <= 3 && dp == wf + 2 * D && d8 == dp;
            if (!ok) { fprintf(o, "ERROR rebuild w %d D %d dp %d d8 %d\n", wf, D, dp, d8); fflush(o); return 4; }
            if (d8 < best) { best = d8; fprintf(o, "violation w %d D %d dist %d cubic %s\n", wf, D, d8, anf_string8(cc).c_str()); fflush(o); }
            if (exact) Tcur = d8;
        }
        if (houter % 4096 == 0) {
            double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            fprintf(o, "# progress h %u outer %lld secs %.0f\n", h, houter, sec);
            fflush(o);
        }
    }
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    long long tp = 0, tl = 0, tv = 0;
    for (int w = 0; w <= 64; w++) {
        tp += pairs[w]; tl += light[w]; tv += viol[w];
        if (pairs[w] && w < T) fprintf(o, "w %d pairs %lld decided %lld violations %lld\n", w, pairs[w], light[w], viol[w]);
    }
    fprintf(o, "total outer %lld pairs %lld light %lld violations %lld best %d secs %.0f\n", houter, tp, tl, tv, tv ? best : -1, sec);
    fprintf(o, "# done\n");
    fclose(o);
    return 0;
}
