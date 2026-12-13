// Census of "subspace pairs" of the ortho-derivative for quadratic APN functions on F_2^8 given as look-up tables.
// For each function: all subspaces U of dimension d = 4, 5, 6 such that pi(U \ 0) u {0} is a d-dimensional subspace W
// (pi(x) = the unique nonzero b with x in rad B_b).  By Shittu's Lemma 3.2 a function CCZ-equivalent to a permutation
// has two such pairs (U_1,W_1), (U_2,W_2) with U_1 + U_2 = V, W_1 + W_2 = V^*, of dimensions (6,2),(6,4),(5,5),(5,3) or (4,4).
// usage: census <lut file> <first line (1-based)> <count> [threads]
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <fstream>
#include <algorithm>
#include <omp.h>
#include <intrin.h>
static inline int par(unsigned x) { return __popcnt(x) & 1; }

struct SubList { int d; std::vector<uint8_t> el; int per; size_t count; };   // el: nonzero elements, 'per' per subspace

static void gen(int d, SubList& out) {
    out.d = d; out.per = (1 << d) - 1; out.count = 0;
    std::vector<int> piv(d);
    // choose pivot positions (lowest set bit of each basis vector), free bits above the pivot at non-pivot positions
    std::vector<int> comb(d); for (int i = 0; i < d; i++) comb[i] = i;
    while (true) {
        bool isPiv[8] = {0}; for (int i = 0; i < d; i++) isPiv[comb[i]] = true;
        std::vector<std::vector<int>> fr(d); long long total = 1;
        for (int i = 0; i < d; i++) { for (int c = comb[i] + 1; c < 8; c++) if (!isPiv[c]) fr[i].push_back(c); total <<= fr[i].size(); }
        for (long long code = 0; code < total; code++) {
            long long t = code; uint8_t basis[8];
            for (int i = 0; i < d; i++) {
                int v = 1 << comb[i];
                for (size_t k = 0; k < fr[i].size(); k++) { if (t & 1) v |= 1 << fr[i][k]; t >>= 1; }
                basis[i] = (uint8_t)v;
            }
            // nonzero elements, basis first so that the image rank grows fast
            uint8_t sp[64]; int n = 0;
            for (int i = 0; i < d; i++) sp[n++] = basis[i];
            for (int m = 1; m < (1 << d); m++) if (m & (m - 1)) { uint8_t v = 0; for (int i = 0; i < d; i++) if ((m >> i) & 1) v ^= basis[i]; sp[n++] = v; }
            out.el.insert(out.el.end(), sp, sp + n); out.count++;
        }
        int i = d - 1; while (i >= 0 && comb[i] == 8 - d + i) i--;
        if (i < 0) break;
        comb[i]++; for (int j = i + 1; j < d; j++) comb[j] = comb[j - 1] + 1;
    }
}

struct Hit { uint64_t U[4], W[4]; bool linear; };
static inline void setbit(uint64_t m[4], int x) { m[x >> 6] |= 1ULL << (x & 63); }
static inline bool meet_trivially(const uint64_t a[4], const uint64_t b[4]) { return ((a[0] & b[0]) | (a[1] & b[1]) | (a[2] & b[2]) | (a[3] & b[3])) == 1ULL; }

int main(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "usage: census <lut file> <first> <count> [threads]\n"); return 2; }
    int first = atoi(argv[2]), count = atoi(argv[3]), threads = argc > 4 ? atoi(argv[4]) : 4;
    SubList S[3]; gen(4, S[0]); gen(5, S[1]); gen(6, S[2]);
    fprintf(stderr, "subspaces: d=4 %zu, d=5 %zu, d=6 %zu\n", S[0].count, S[1].count, S[2].count);
    std::vector<std::vector<uint8_t>> luts; std::vector<int> lineNo;
    {
        std::ifstream f(argv[1]); std::string line; int n = 0;
        while (std::getline(f, line)) {
            n++; if (n < first) continue; if (n >= first + count) break;
            std::vector<uint8_t> v; const char* p = line.c_str();
            while (*p) { if (*p >= '0' && *p <= '9') { v.push_back((uint8_t)strtol(p, (char**)&p, 10)); } else p++; }
            if (v.size() == 256) { luts.push_back(v); lineNo.push_back(n); }
        }
    }
    int N = (int)luts.size();
    std::vector<int> n4(N, 0), n5(N, 0), n6(N, 0), nlin4(N, 0), ncompl(N, 0), bad(N, 0);
    omp_set_num_threads(threads);
    #pragma omp parallel for schedule(dynamic, 16)
    for (int fi = 0; fi < N; fi++) {
        const uint8_t* F = luts[fi].data();
        uint8_t pi[256]; pi[0] = 0; bool ok = true;
        for (int a = 1; a < 256 && ok; a++) {
            uint8_t D[8]; for (int i = 0; i < 8; i++) D[i] = F[(1 << i) ^ a] ^ F[1 << i] ^ F[a] ^ F[0];
            // quadratic: the map is linear, so its image is spanned by D[i]; also spot-check linearity
            if ((F[3 ^ a] ^ F[3] ^ F[a] ^ F[0]) != (D[0] ^ D[1]) || (F[0xa5 ^ a] ^ F[0xa5] ^ F[a] ^ F[0]) != (D[0] ^ D[2] ^ D[5] ^ D[7])) ok = false;
            int found = 0, b0 = 0;
            for (int b = 1; b < 256; b++) { bool z = true; for (int i = 0; i < 8 && z; i++) if (par(b & D[i])) z = false; if (z) { found++; b0 = b; } }
            if (found != 1) ok = false;
            pi[a] = (uint8_t)b0;
        }
        if (!ok) { bad[fi] = 1; continue; }
        std::vector<Hit> hits4;
        for (int si = 0; si < 3; si++) {
            const SubList& L = S[si]; int d = L.d, per = L.per; int cnt = 0;
            for (size_t s = 0; s < L.count; s++) {
                const uint8_t* e = &L.el[s * per];
                uint8_t piv[8] = {0, 0, 0, 0, 0, 0, 0, 0}; int rk = 0; uint64_t seen[4] = {0, 0, 0, 0}; bool good = true;
                for (int k = 0; k < per; k++) {
                    uint8_t v = pi[e[k]];
                    if ((seen[v >> 6] >> (v & 63)) & 1) { good = false; break; }
                    seen[v >> 6] |= 1ULL << (v & 63);
                    while (v) { unsigned long h; _BitScanReverse(&h, v); if (piv[h]) v ^= piv[h]; else { piv[h] = v; rk++; break; } }
                    if (rk > d) { good = false; break; }
                }
                if (!good || rk != d) continue;
                cnt++;
                if (d == 4) {
                    Hit h; memset(&h, 0, sizeof h); setbit(h.U, 0); setbit(h.W, 0);
                    for (int k = 0; k < per; k++) { setbit(h.U, e[k]); setbit(h.W, pi[e[k]]); }
                    h.linear = true;
                    for (int i = 0; i < per && h.linear; i++) for (int j = i + 1; j < per; j++) if ((pi[e[i]] ^ pi[e[j]]) != pi[e[i] ^ e[j]]) { h.linear = false; break; }
                    hits4.push_back(h);
                }
            }
            if (d == 4) n4[fi] = cnt; else if (d == 5) n5[fi] = cnt; else n6[fi] = cnt;
        }
        for (auto& h : hits4) if (h.linear) nlin4[fi]++;
        for (size_t i = 0; i < hits4.size(); i++) for (size_t j = i + 1; j < hits4.size(); j++)
            if (meet_trivially(hits4[i].U, hits4[j].U) && meet_trivially(hits4[i].W, hits4[j].W)) ncompl[fi]++;
    }
    long long nb = 0, tot = 0, with4 = 0, with5 = 0, with6 = 0, withCompl = 0, lin = 0; int hist4[64] = {0};
    for (int i = 0; i < N; i++) {
        if (bad[i]) { nb++; continue; }
        tot++; if (n4[i]) with4++; if (n5[i]) with5++; if (n6[i]) with6++; if (ncompl[i]) withCompl++; lin += nlin4[i];
        hist4[std::min(n4[i], 63)]++;
        if (n5[i] || n6[i] || ncompl[i] || n4[i] >= 3) printf("line %d: d4=%d (linear %d) d5=%d d6=%d complementary (4,4) pairs=%d\n", lineNo[i], n4[i], nlin4[i], n5[i], n6[i], ncompl[i]);
    }
    printf("functions %lld (not quadratic-APN-shaped: %lld) | with a d=4 pair: %lld | d=5: %lld | d=6: %lld | with complementary (4,4) pairs: %lld | d=4 pairs with pi linear on U: %lld\n", tot, nb, with4, with5, with6, withCompl, lin);
    printf("number of d=4 pairs per function -> functions:"); for (int k = 0; k < 64; k++) if (hist4[k]) printf(" %d:%d", k, hist4[k]); printf("\n");
    return 0;
}
