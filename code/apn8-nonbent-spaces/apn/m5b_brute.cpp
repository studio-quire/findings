// m5b_brute: recount by brute force what m5b_lev5 counts by signatures (search B; Claude Opus 5.5, 2026-12-13).
// For a space W (3- or 4-dim DDR), every form f of all 2^28 is tested: W + <f> is DDR iff f is not in W, every form
// f + w (w in W) is degenerate, and the radicals of all forms of W + <f> are pairwise disjoint, tested as: the
// radical point sets have sizes adding up to the size of their union. Each extension is hit by |W| forms f.
//   m5b_brute e3 <lev3 prefix> <rep id>...        |E3(R)| (compare: E3 in runs/m5b/l5/rNNN.txt)
//   m5b_brute e4 <lev3 prefix> <rep id> <k>      DDR 5-spaces over the 4-spaces R + <g> for k cosets g of E3(R),
//                                                 brute force vs. the plane rule (g + h in E3, N(g), N(h) disjoint)
#include "m5b_core.h"
#include <omp.h>
#include <random>
#include <string>
using namespace m5b;

static Set256 radset(u32 f, int &n) {
    u8 b[8]; int d = kernel(f, b); Set256 s = {{1, 0, 0, 0}}; for (int i = 0; i < d; i++) s = extend256(s, b[i]);
    s.w[0] &= ~1ull; n = (1 << d) - 1; return s;
}

// number of forms f with span(W) + <f> DDR (k = dim W)
static long long brute(const u32 *w, int k, int threads) {
    u32 F[16]; combos(w, k, F); int nW = 1 << k;
    Set256 RW = {{0, 0, 0, 0}}; int sz = 0;
    for (int c = 1; c < nW; c++) { int n; Set256 s = radset(F[c], n); for (int q = 0; q < 4; q++) RW.w[q] |= s.w[q]; sz += n; }
    long long cnt = 0;
    omp_set_num_threads(threads);
    #pragma omp parallel for schedule(dynamic, 16) reduction(+:cnt)
    for (int hi = 0; hi < (1 << 12); hi++) for (u32 lo = 0; lo < (1u << 16); lo++) {
        u32 f = ((u32)hi << 16) | lo;
        bool ok = true;
        for (int c = 0; c < nW && ok; c++) if (pf8(f ^ F[c])) ok = false;   // also excludes f in W? no: f^F[c] = 0 has pf 0
        if (!ok) continue;
        bool inW = false; for (int c = 0; c < nW; c++) if (f == F[c]) inW = true;
        if (inW) continue;
        Set256 U = RW; int total = sz; bool disj = true;
        for (int c = 0; c < nW && disj; c++) {
            int n; Set256 s = radset(f ^ F[c], n);
            for (int q = 0; q < 4; q++) { if (U.w[q] & s.w[q]) disj = false; U.w[q] |= s.w[q]; }
            total += n;
        }
        if (disj) cnt++;
    }
    return cnt;
}

int main(int argc, char **argv) {
    init();
    if (argc < 4) { fprintf(stderr, "see header\n"); return 1; }
    std::string mode = argv[1], pre = argv[2];
    std::vector<std::array<u32, 3>> reps;
    { FILE *f = fopen((pre + "_reps.txt").c_str(), "r"); char line[1024];
      while (fgets(line, sizeof line, f)) { int id, b; long long st; unsigned long long orb, x, y, z;
        if (sscanf(line, "%d %d %lld %llu %llx %llx %llx", &id, &b, &st, &orb, &x, &y, &z) == 7) reps.push_back({to_packed(x), to_packed(y), to_packed(z)}); }
      fclose(f); }
    if (mode == "e3") {
        for (int a = 3; a < argc; a++) {
            int r = atoi(argv[a]); long long n = brute(reps[r].data(), 3, 4);
            printf("rep %d: forms giving a DDR 4-space %lld, so |E3| = %lld%s\n", r, n, n / 8, n % 8 ? " (NOT divisible by 8)" : "");
        }
        return 0;
    }
    if (mode == "e4") {
        int r = atoi(argv[3]), k = atoi(argv[4]);
        const u32 *R = reps[r].data();
        // E3(R) and N(g) the slow way: all cosets as forms f with zeros at R's RREF pivots
        u32 v[3] = {R[0], R[1], R[2]}; int pv[3];
        for (int i = 0; i < 3; i++) { for (int j = 0; j < i; j++) if (v[i] >> pv[j] & 1) v[i] ^= v[j]; unsigned long p; _BitScanReverse(&p, v[i]); pv[i] = (int)p; for (int j = 0; j < i; j++) if (v[j] >> pv[i] & 1) v[j] ^= v[i]; }
        u32 pm = 0x0FFFFFFF; for (int i = 0; i < 3; i++) pm &= ~(1u << pv[i]);
        std::vector<u32> E; std::vector<Set256> N;
        u32 F[8]; combos(R, 3, F);
        Set256 RW = {{0, 0, 0, 0}}; for (int c = 1; c < 8; c++) { int n; Set256 s = radset(F[c], n); for (int q = 0; q < 4; q++) RW.w[q] |= s.w[q]; }
        for (u32 ci = 1; ci < (1u << 25); ci++) {
            u32 g = (u32)_pdep_u32(ci, pm); u32 b4[4] = {R[0], R[1], R[2], g};
            bool deg = true; for (int c = 0; c < 8 && deg; c++) if (pf8(g ^ F[c])) deg = false;
            if (!deg || !is_ddr(b4, 4)) continue;
            Set256 s = {{0, 0, 0, 0}}; for (int c = 0; c < 8; c++) { int n; Set256 t = radset(g ^ F[c], n); for (int q = 0; q < 4; q++) s.w[q] |= t.w[q]; }
            E.push_back(g); N.push_back(s);
        }
        printf("rep %d: |E3| = %zu (slow test per coset)\n", r, E.size());
        std::mt19937_64 rng(99); int agree = 0;
        auto planes_of = [&](size_t i) {
            long long plane = 0;
            for (size_t j = 0; j < E.size(); j++) {
                if (j == i) continue; u32 x = E[i] ^ E[j];
                auto it = std::lower_bound(E.begin(), E.end(), x); if (it == E.end() || *it != x) continue;
                const Set256 &A = N[i], &B = N[j];
                if ((A.w[0] & B.w[0]) | (A.w[1] & B.w[1]) | (A.w[2] & B.w[2]) | (A.w[3] & B.w[3])) continue;
                plane++;
            }
            return plane / 2;
        };
        // mostly 4-spaces that extend (found by the plane rule among random members), and two that do not
        std::vector<std::pair<size_t, long long>> pick; int zeros = 0;
        for (int tries = 0; tries < 20000 && (int)pick.size() < k; tries++) {
            size_t i = rng() % E.size(); long long p = planes_of(i);
            if (p > 0 || zeros < 2) { pick.push_back({i, p}); if (!p) zeros++; }
        }
        for (int t = 0; t < (int)pick.size(); t++) {
            size_t i = pick[t].first; u32 g = E[i]; long long plane = pick[t].second;
            u32 w4[4] = {R[0], R[1], R[2], g}; long long n = brute(w4, 4, 4);
            printf("  4-space %d: DDR 5-spaces over it, brute force %lld (forms %lld), by the plane rule %lld %s\n", t, n / 16, n, plane, n / 16 == plane && n % 16 == 0 ? "ok" : "DIFF");
            agree += (n / 16 == plane && n % 16 == 0);
        }
        printf("# %d of %d agree\n", agree, k);
        return 0;
    }
    return 1;
}
