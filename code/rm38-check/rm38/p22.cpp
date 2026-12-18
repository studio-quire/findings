// p22.cpp: an independent check of Zhao-Wu (arXiv 2611.03186v1) Proposition 22 / Table III: for each nontrivial
// class g of RM(3,7)/RM(2,7) (Langevin's rep-2-3-7.txt), a quadratic compensation b with q = g + b of weight 44 or
// 40, such that on Z = {q = 0} every even target lies within radius 6 (resp. 8) of the punctured cubic code C_Z.
//
// Dual of C_Z = cubics supported in Z (RM(3,7) is self-dual; shortening), restricted to Z: d = its dimension, columns
// h_z (z in Z) as d-bit integers. N_e(s) = number of e-subsets of Z with column sum s, by the exact recurrence
//   e N_e(s) = sum_z N_{e-1}(s ^ h_z) - (|Z| - e + 2) N_{e-2}(s).
// The even-target radius is the least even r with sum_{e<=r} N_e(s) > 0 for every even syndrome s (target parity
// is <1_Z, t>, a linear function of the syndrome since 1_Z = 1 + q is a cubic supported in Z).
//   p22 scan "ANF" W SAMPLES SEED    ANF in digits 1..7 (x1 = bit 0), e.g. "123+456"; samples b with wt(g+b) = W
// Rowen (Claude Opus 5.5), 2026-12-17.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <random>
#include <algorithm>
#include <intrin.h>
typedef uint64_t u64;

struct TT { u64 lo, hi; };
static inline int wt(TT a) { return (int)(__popcnt64(a.lo) + __popcnt64(a.hi)); }
static inline TT X(TT a, TT b) { return {a.lo ^ b.lo, a.hi ^ b.hi}; }
static inline int bit(TT a, int x) { return x < 64 ? (int)(a.lo >> x & 1) : (int)(a.hi >> (x - 64) & 1); }

static TT mono(int m) {
    TT t = {0, 0};
    for (int x = 0; x < 128; x++) if ((x & m) == m) { if (x < 64) t.lo |= 1ULL << x; else t.hi |= 1ULL << (x - 64); }
    return t;
}

static TT parse_digits(const std::string& s) {
    TT t = {0, 0};
    size_t i = 0;
    while (i <= s.size()) {
        size_t j = s.find('+', i); if (j == std::string::npos) j = s.size();
        std::string term = s.substr(i, j - i); i = j + 1;
        if (term.empty() || term == "0") continue;
        int m = 0;
        for (char c : term) m |= 1 << (c - '1');
        t = X(t, mono(m));
    }
    return t;
}

int main(int argc, char** argv) {
    if (argc < 6 || std::string(argv[1]) != "scan") { fprintf(stderr, "usage: p22 scan ANF W SAMPLES SEED\n"); return 2; }
    TT g = parse_digits(argv[2]);
    int W = atoi(argv[3]), S = atoi(argv[4]);
    std::mt19937_64 rng(strtoull(argv[5], 0, 10));
    // RM(2,7) basis: 1, x_i, x_i x_j (29 functions); RM(3,7) basis: 64 monomials of degree <= 3
    std::vector<TT> b2, b3;
    std::vector<int> m3;
    for (int m = 0; m < 128; m++) {
        int d = (int)__popcnt(m);
        if (d <= 2) b2.push_back(mono(m));
        if (d <= 3) { b3.push_back(mono(m)); m3.push_back(m); }
    }
    // weight distribution of the coset g + RM(2,7); for weight W, the dual dimension d of each element (cubics
    // supported in Z = |Z| - 64 + dim{cubics supported in supp q}), reservoir samples per distinct d
    long long hist[129] = {0};
    std::vector<unsigned> samp;
    long long seenD[65] = {0};
    std::vector<unsigned> sampD[65];
    TT cur = g;
    for (unsigned k = 0; k < (1u << 29); k++) {
        if (k) { unsigned long z; _BitScanForward(&z, k); cur = X(cur, b2[z]); }
        int w = wt(cur);
        hist[w]++;
        if (w == W) {
            // dim of cubics vanishing on supp(cur): rank of the evaluation rows at the support points
            u64 rws[128]; int n = 0;
            for (int x = 0; x < 128; x++) if (bit(cur, x)) { u64 r = 0; for (int kk = 0; kk < 64; kk++) if ((x & m3[kk]) == m3[kk]) r |= 1ULL << kk; rws[n++] = r; }
            int rank = 0;
            for (int c = 0; c < 64 && rank < n; c++) {
                int p = -1; for (int i = rank; i < n; i++) if (rws[i] >> c & 1) { p = i; break; }
                if (p < 0) continue;
                std::swap(rws[rank], rws[p]);
                for (int i = rank + 1; i < n; i++) if (rws[i] >> c & 1) rws[i] ^= rws[rank];
                rank++;
            }
            int d = 64 - rank;  // dual dimension (cubics supported in Z)
            unsigned gray = k ^ (k >> 1);
            seenD[d]++;
            if ((long long)sampD[d].size() < S) sampD[d].push_back(gray);
            else { std::uniform_int_distribution<long long> U(0, seenD[d] - 1); long long r = U(rng); if (r < S) sampD[d][(size_t)r] = gray; }
        }
    }
    printf("coset %s + RM(2,7): weights", argv[2]);
    for (int w = 0; w <= 128; w++) if (hist[w]) printf(" %d:%lld", w, hist[w]);
    printf("\nweight %d elements by dual dimension:", W);
    for (int d = 0; d <= 64; d++) if (seenD[d]) printf(" d%d:%lld", d, seenD[d]);
    printf("\n");
    fflush(stdout);
    for (int d = 0; d <= 64; d++) for (unsigned gg : sampD[d]) samp.push_back(gg);
    for (unsigned gray : samp) {
        TT q = g;
        for (int z = 0; z < 29; z++) if (gray >> z & 1) q = X(q, b2[z]);
        // cubics supported in Z: kernel of evaluation at supp(q)
        std::vector<int> supp, Z;
        for (int x = 0; x < 128; x++) (bit(q, x) ? supp : Z).push_back(x);
        // rows: one equation per support point over 64 unknowns (cubic coefficients); find the kernel
        std::vector<u64> rows;
        for (int x : supp) { u64 r = 0; for (int k = 0; k < 64; k++) if ((x & m3[k]) == m3[k]) r |= 1ULL << k; rows.push_back(r); }
        std::vector<int> piv; int rank = 0;
        for (int c = 0; c < 64; c++) {
            int p = -1;
            for (int i = rank; i < (int)rows.size(); i++) if (rows[i] >> c & 1) { p = i; break; }
            if (p < 0) continue;
            std::swap(rows[rank], rows[p]);
            for (int i = 0; i < (int)rows.size(); i++) if (i != rank && (rows[i] >> c & 1)) rows[i] ^= rows[rank];
            piv.push_back(c); rank++;
        }
        std::vector<u64> ker;
        for (int f = 0; f < 64; f++) {
            if (std::find(piv.begin(), piv.end(), f) != piv.end()) continue;
            u64 v = 1ULL << f;
            for (int i = 0; i < rank; i++) if (rows[i] >> f & 1) v |= 1ULL << piv[i];
            ker.push_back(v);
        }
        int d = (int)ker.size();
        // columns h_z
        std::vector<unsigned> col;
        for (int x : Z) {
            unsigned h = 0;
            for (int k = 0; k < d; k++) {
                int val = 0;
                for (int c = 0; c < 64; c++) if ((ker[k] >> c & 1) && (x & m3[c]) == m3[c]) val ^= 1;
                h |= (unsigned)val << k;
            }
            col.push_back(h);
        }
        // parity functional: the syndrome of 1_Z restricted... target parity = <1_Z, t>; find coefficients of 1_Z
        // in the kernel basis by solving, then parity(s) = <coeffs, s>.
        TT oneZ = X(q, TT{~0ULL, ~0ULL});
        // express oneZ (a cubic supported in Z) in the ker basis: evaluate on Z positions
        // simple: Gaussian elimination on the d basis vectors as functions on Z
        std::vector<std::vector<int>> basisvals(d, std::vector<int>(Z.size()));
        for (int k = 0; k < d; k++) for (size_t i = 0; i < Z.size(); i++) basisvals[k][i] = (col[i] >> k) & 1;
        // solve sum_k a_k basisvals[k] = 1 on Z by brute elimination over GF(2)
        int nZ = (int)Z.size();
        std::vector<std::vector<int>> M(nZ, std::vector<int>(d + 1));
        for (int i = 0; i < nZ; i++) { for (int k = 0; k < d; k++) M[i][k] = basisvals[k][i]; M[i][d] = 1; }
        int r2 = 0; std::vector<int> pc2;
        for (int c = 0; c < d && r2 < nZ; c++) {
            int p = -1; for (int i = r2; i < nZ; i++) if (M[i][c]) { p = i; break; }
            if (p < 0) continue;
            std::swap(M[r2], M[p]);
            for (int i = 0; i < nZ; i++) if (i != r2 && M[i][c]) for (int k = 0; k <= d; k++) M[i][k] ^= M[r2][k];
            pc2.push_back(c); r2++;
        }
        bool consistent = true;
        for (int i = r2; i < nZ; i++) if (M[i][d]) consistent = false;
        unsigned a = 0;
        for (int i = 0; i < r2; i++) if (M[i][d]) a |= 1u << pc2[i];
        // dual pairing: target parity = <1_Z, t> = sum_k a_k <basis_k, t> = <a, syndrome(t)>
        size_t N = (size_t)1 << d;
        std::vector<u64> Nm2(N, 0), Nm1(N, 0), Ne(N, 0), ball(N, 0);
        Nm1[0] = 1; ball[0] = 1;  // N_0
        int nz = (int)col.size();
        int found = -1;
        u64 minball_at = 0;
        printf("  b=%07x w=%d |Z|=%d d=%d 1_Z in dual: %s;", gray, wt(q), nz, d, consistent ? "yes" : "NO");
        for (int e = 1; e <= 12; e++) {
            std::fill(Ne.begin(), Ne.end(), 0);
            for (int z = 0; z < nz; z++) { unsigned h = col[z]; for (size_t s = 0; s < N; s++) Ne[s] += Nm1[s ^ h]; }
            for (size_t s = 0; s < N; s++) {
                u64 v = Ne[s] - (u64)(nz - e + 2) * Nm2[s];
                if (v % e) { printf(" NONDIVISIBLE"); }
                Ne[s] = v / e;
                ball[s] += Ne[s];
            }
            if (e % 2 == 0) {
                long long unc = 0; u64 mn = ~0ULL;
                for (size_t s = 0; s < N; s++) if (!(__popcnt((unsigned)(s & a)) & 1)) { if (!ball[s]) unc++; mn = std::min(mn, ball[s]); }
                printf(" r%d:uncovered %lld", e, unc);
                if (!unc) { found = e; minball_at = mn; break; }
            }
            std::swap(Nm2, Nm1); std::swap(Nm1, Ne);
        }
        printf(" -> even radius %d, w+2R = %d, min even ball count %llu\n", found, wt(q) + 2 * found, (unsigned long long)minball_at);
        fflush(stdout);
    }
    return 0;
}
