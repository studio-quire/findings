// t11.cpp: an independent check of Zhao-Wu (arXiv 2611.03186v1) Theorem 11: every 7-variable Boolean function of
// exact degree 6 has a cubic within distance 18. Over the 1,711 exact-sextic classes of RM(7,7)/RM(3,7)
// (Gillot-Langevin's B-4-7-7.dat; nl3 is constant on a coset of RM(3,7) and affine invariant), it looks for an
// explicit cubic c with wt(F + c) <= 18 by Lee-Brickell information-set decoding of the [128, 64] code RM(3,7): a
// random information set, the codeword agreeing with F there, then every flip of at most 2 information positions.
// Nothing about Reed-Muller structure is used. Every hit is checked from scratch: deg c <= 3 by the Moebius
// transform of c, and the weight of F + c recounted.
//
//   t11 CLASSES OUT [MAXIT] [TARGET] [DEG] [LIMIT]
//        for each line of exact degree DEG (default 6): the best distance found (stopping at TARGET, default 16, or
//        after MAXIT iterations, default 200000) and the cubic; the summary counts lines with best > LIMIT (default
//        18). DEG 7, LIMIT 17 checks the paper's Section IX-E: every odd class but the 11 endpoint classes is <= 17.
// Rowen (Claude Opus 5.5), 2026-12-17.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <fstream>
#include <chrono>
#include <intrin.h>
typedef uint64_t u64;

struct TT { u64 lo, hi; };
static inline TT X(TT a, TT b) { return {a.lo ^ b.lo, a.hi ^ b.hi}; }
static inline int wt(TT a) { return (int)(__popcnt64(a.lo) + __popcnt64(a.hi)); }
static inline int bit(TT a, int x) { return x < 64 ? (int)(a.lo >> x & 1) : (int)(a.hi >> (x - 64) & 1); }

static TT mono(int m) {
    TT t = {0, 0};
    for (int x = 0; x < 128; x++) if ((x & m) == m) { if (x < 64) t.lo |= 1ULL << x; else t.hi |= 1ULL << (x - 64); }
    return t;
}
static bool parse_anf(const std::string& s0, TT& f) {
    std::string s = s0;
    size_t eq = s.find('=');
    if (eq != std::string::npos) s = s.substr(eq + 1);
    f = {0, 0};
    size_t i = 0;
    while (i <= s.size()) {
        size_t j = s.find('+', i);
        if (j == std::string::npos) j = s.size();
        std::string term = s.substr(i, j - i);
        i = j + 1;
        while (!term.empty() && (term.back() == '\r' || term.back() == ' ')) term.pop_back();
        if (term.empty() || term == "0") continue;
        int m = 0;
        if (term != "1") for (char ch : term) { if (ch < 'a' || ch > 'g') return false; m |= 1 << (ch - 'a'); }
        f = X(f, mono(m));
    }
    return true;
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
static std::string anf_string(TT f) {
    int a[128];
    anf_coeffs(f, a);
    std::string s;
    for (int m = 0; m < 128; m++) if (a[m]) {
        if (!s.empty()) s += '+';
        if (m == 0) s += '1'; else for (int i = 0; i < 7; i++) if (m >> i & 1) s += (char)('a' + i);
    }
    return s.empty() ? "0" : s;
}

struct Rng {
    u64 s;
    explicit Rng(u64 seed) : s(seed * 0x9E3779B97F4A7C15ULL + 1) {}
    u64 next() { s ^= s >> 12; s ^= s << 25; s ^= s >> 27; return s * 0x2545F4914F6CDD1DULL; }
};

static TT GEN[64];

// one Lee-Brickell iteration: best (weight, codeword) found
static int iterate(TT y, Rng& r, TT& best_c) {
    int perm[128];
    for (int i = 0; i < 128; i++) perm[i] = i;
    for (int i = 127; i > 0; i--) { int j = (int)(r.next() % (u64)(i + 1)); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
    TT rows[64];
    memcpy(rows, GEN, sizeof rows);
    int piv[64], np = 0;
    for (int k = 0; k < 128 && np < 64; k++) {
        int col = perm[k], p = -1;
        for (int i = np; i < 64; i++) if (bit(rows[i], col)) { p = i; break; }
        if (p < 0) continue;
        TT t = rows[p]; rows[p] = rows[np]; rows[np] = t;
        for (int i = 0; i < 64; i++) if (i != np && bit(rows[i], col)) rows[i] = X(rows[i], rows[np]);
        piv[np++] = col;
    }
    if (np != 64) { fprintf(stderr, "rank %d\n", np); exit(3); }
    TT c0 = {0, 0};
    for (int i = 0; i < 64; i++) if (bit(y, piv[i])) c0 = X(c0, rows[i]);
    TT e0 = X(y, c0);
    int best = wt(e0);
    best_c = c0;
    for (int a = 0; a < 64; a++) {
        TT e1 = X(e0, rows[a]);
        int w1 = wt(e1);
        if (w1 < best) { best = w1; best_c = X(c0, rows[a]); }
        for (int b = a + 1; b < 64; b++) {
            int w2 = wt(X(e1, rows[b]));
            if (w2 < best) { best = w2; best_c = X(X(c0, rows[a]), rows[b]); }
        }
    }
    return best;
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: t11 CLASSES OUT [MAXIT] [TARGET]\n"); return 2; }
    int k = 0;
    for (int m = 0; m < 128; m++) if (__popcnt((unsigned)m) <= 3) GEN[k++] = mono(m);
    if (k != 64) return 3;
    long long MAXIT = argc > 3 ? atoll(argv[3]) : 200000;
    int TARGET = argc > 4 ? atoi(argv[4]) : 16;
    int DEG = argc > 5 ? atoi(argv[5]) : 6;
    int LIMIT = argc > 6 ? atoi(argv[6]) : 18;
    std::string over_list;
    std::ifstream in(argv[1]);
    FILE* o = fopen(argv[2], "w");
    std::string line;
    int idx = -1, n6 = 0, over18 = 0;
    long long hist[129] = {0};
    auto T0 = std::chrono::steady_clock::now();
    while (std::getline(in, line)) {
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n')) line.pop_back();
        if (line.empty()) continue;
        idx++;
        TT F;
        if (!parse_anf(line, F)) { fprintf(o, "cls %d parse-error\n", idx); continue; }
        if (degree(F) != DEG) continue;
        n6++;
        Rng r(1000003ULL * (idx + 1));
        int best = 129;
        TT bc = {0, 0};
        long long it = 0, it_found = 0;
        for (; it < MAXIT && best > TARGET; it++) {
            TT c;
            int w = iterate(F, r, c);
            if (w < best) { best = w; bc = c; it_found = it + 1; }
        }
        // check from scratch: c has degree <= 3, and wt(F + c) recounted bit by bit
        int dc = degree(bc), w = 0;
        for (int x = 0; x < 128; x++) w += bit(F, x) ^ bit(bc, x);
        bool ok = dc <= 3 && w == best;
        if (best > LIMIT) { over18++; over_list += " " + std::to_string(idx); }
        hist[best]++;
        fprintf(o, "cls %d best %d iters %lld found-at %lld check %s cubic %s\n", idx, best, it, it_found,
                ok ? "ok" : "FAIL", anf_string(bc).c_str());
        fflush(o);
    }
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - T0).count();
    fprintf(o, "summary build %s_%s degree %d classes %d over%d %d sec %.1f hist", __DATE__, __TIME__, DEG, n6, LIMIT,
            over18, sec);
    for (int w = 0; w <= 128; w++) if (hist[w]) fprintf(o, " %d:%lld", w, hist[w]);
    fprintf(o, "\nover%d lines (0-based):%s\n", LIMIT, over_list.c_str());
    fclose(o);
    printf("degree-%d classes %d, best found > %d: %d, %.1f s\n", DEG, n6, LIMIT, over18, sec);
    return over18 ? 1 : 0;
}
