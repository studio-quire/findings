// m5b_pencils: DDR pencils (2-dim DDR spaces) by type, exactly.
// For a fixed rank-6 form a6 and a fixed rank-4 form a4, scan every b and count the DDR pencils <a, b> by their
// type = (sorted ranks, dim of the span of the three radicals). With the rank census this gives N_2 per type two ways
// for types holding a rank-4 form. One representative per type, its stabiliser by the isometry search, and the check
// |GL(8,2)| / |Stab| = N_2(type), i.e. each type is a single orbit.
//   m5b_pencils <out file>
// Claude Opus 5.5, 2026-12-13 (search B).
#include "m5b_core.h"
#include <omp.h>
#include <map>
using namespace m5b;

static const long long NR6 = 149920960, NR4 = 5622036;   // rank census (m5b_test census)

struct Key { int r[3]; int span; bool operator<(const Key &o) const { return memcmp(this, &o, sizeof *this) < 0; } };

static bool pencil_key(u32 a, u32 b, Key &K) {
    u32 F[3] = {a, b, a ^ b}; u8 bas[3][8]; int d[3];
    for (int i = 0; i < 3; i++) { d[i] = kernel(F[i], bas[i]); if (d[i] == 0) return false; }
    // pairwise disjoint radicals <=> no common radical vector of a and b
    u8 v[16]; int n = 0; for (int i = 0; i < 3; i++) for (int j = 0; j < d[i]; j++) v[n++] = bas[i][j];
    int sp = dimspan(v, n);
    // disjoint iff the radicals' dims add up pairwise: check dim(R_a + R_b) = d0 + d1 (then the third is disjoint too)
    u8 w[16]; int m = 0; for (int j = 0; j < d[0]; j++) w[m++] = bas[0][j]; for (int j = 0; j < d[1]; j++) w[m++] = bas[1][j];
    if (dimspan(w, m) != d[0] + d[1]) return false;
    int r[3] = {8 - 2 * 0, 0, 0}; for (int i = 0; i < 3; i++) r[i] = 8 - d[i];
    std::sort(r, r + 3);
    K.r[0] = r[0]; K.r[1] = r[1]; K.r[2] = r[2]; K.span = sp;
    return true;
}

int main(int argc, char **argv) {
    init();
    if (argc < 2) { fprintf(stderr, "m5b_pencils <out>\n"); return 1; }
    u32 a6 = (1u << KIDX[0][1]) | (1u << KIDX[2][3]) | (1u << KIDX[4][5]);
    u32 a4 = (1u << KIDX[0][1]) | (1u << KIDX[2][3]);
    printf("rank a6 %d, a4 %d\n", rankf(a6), rankf(a4));
    std::map<Key, long long> cnt[2]; std::map<Key, u32> ex[2];
    for (int base = 0; base < 2; base++) {
        u32 a = base ? a4 : a6;
        omp_set_num_threads(4);
        #pragma omp parallel
        {
            std::map<Key, long long> c; std::map<Key, u32> e;
            #pragma omp for schedule(dynamic, 16)
            for (int hi = 0; hi < (1 << 12); hi++) for (u32 lo = 0; lo < (1u << 16); lo++) {
                u32 b = ((u32)hi << 16) | lo;
                if (b == 0 || b == a || pf8(b) || pf8(a ^ b)) continue;
                Key K; if (!pencil_key(a, b, K)) continue;
                if (!c[K]++) e[K] = b;
            }
            #pragma omp critical
            for (auto &kv : c) { cnt[base][kv.first] += kv.second; if (!ex[base].count(kv.first)) ex[base][kv.first] = e[kv.first]; }
        }
    }
    FILE *fo = fopen(argv[1], "w");
    auto ob = ordered_bases(2);
    // union of keys
    std::map<Key, int> keys; for (int b = 0; b < 2; b++) for (auto &kv : cnt[b]) keys[kv.first] = 1;
    int t = 0; bool allok = true;
    for (auto &kk : keys) {
        const Key &K = kk.first;
        long long c6 = cnt[0].count(K) ? cnt[0][K] / 2 : 0, c4 = cnt[1].count(K) ? cnt[1][K] / 2 : 0;
        int n6 = (K.r[0] == 6) + (K.r[1] == 6) + (K.r[2] == 6), n4 = (K.r[0] == 4) + (K.r[1] == 4) + (K.r[2] == 4);
        // N_2(type) from each base: (number of rank-r forms) * (pencils through the base) / (rank-r members per pencil)
        double N6 = n6 ? (double)NR6 * c6 / n6 : -1, N4 = n4 ? (double)NR4 * c4 / n4 : -1;
        unsigned long long N = 0; bool exact = true;
        if (n6) { unsigned long long hi, lo = _umul128((unsigned long long)NR6, (unsigned long long)c6, &hi); if (hi) exact = false; if (lo % n6) exact = false; N = lo / n6; }
        if (n4) { unsigned long long hi, lo = _umul128((unsigned long long)NR4, (unsigned long long)c4, &hi); if (hi) exact = false; if (lo % n4) exact = false; unsigned long long M = lo / n4; if (n6 && M != N) { exact = false; printf("  MISMATCH N from rank 6 %llu vs rank 4 %llu\n", N, M); } N = M; }
        u32 a = n6 ? a6 : a4, b = n6 ? ex[0][K] : ex[1][K];
        u32 P[2] = {a, b};
        i64 st = stabilizer_order(P, 2, ob);
        bool single = st > 0 && GL8 % (u64)st == 0 && GL8 / (u64)st == N;
        if (!single || !exact) allok = false;
        printf("type %d: ranks %d,%d,%d span %d | through a6 %lld, through a4 %lld | N_2 %llu (%s) | stab %lld | GL/stab %llu %s\n",
               t, K.r[0], K.r[1], K.r[2], K.span, c6, c4, N, exact ? "exact" : "INEXACT", st, st ? GL8 / (u64)st : 0, single ? "= N_2: one orbit" : "!= N_2");
        fprintf(fo, "%d %d %d %d %d %llu %lld %016llx %016llx\n", t, K.r[0], K.r[1], K.r[2], K.span, N, st, (unsigned long long)to_rows(a), (unsigned long long)to_rows(b));
        (void)N6; (void)N4;
        t++;
    }
    fclose(fo);
    printf(allok ? "ALL OK\n" : "SOME CHECK FAILED\n");
    return 0;
}
