// t64_census: which quadratic (8,8) functions are EA-equivalent to a canonical triplicate, i.e. have a linear
// self-equivalence (A, I) with A fixed-point-free of order 3 (A^2 + A + I = 0). For quadratic F this is: A preserves
// every component's polar form, B_i(Ax, Ay) = B_i(x, y) (then F(Ax) = F(x) + an affine map). If F' = L1 F L2 + affine
// is a canonical triplicate, F has A = L2 zeta L2^-1; so the test is EA-invariant up to conjugacy and can be run on
// any one representative per class. Search: A column by column, a_t = A e_t with B(a_s, a_t) = B(e_s, e_t) for s < t
// (for APN F each step leaves <= 2 choices), then A invertible and A^2 + A + I = 0.
// Input: classify8 basis lines (28-bit masks of pairs i<j per coordinate). Output: one line per function with at least
// one such A ('<file>:<line> <count of A> basis ...'), then totals per file.
// Usage: t64_census <out> <in>...        Rowen (Claude Opus 5.5), 2026-11-24.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <omp.h>
#include <intrin.h>
typedef uint32_t u32;

static int KI[28], KJ[28];

struct Item { u32 b[8]; std::string src; };

// number of A (fixed-point-free order 3) preserving all polar forms
static long long count_A(const u32* b) {
    unsigned char bil[8][8]; memset(bil, 0, sizeof bil);
    for (int k = 0; k < 28; k++) {
        unsigned v = 0; for (int i = 0; i < 8; i++) v |= ((b[i] >> k) & 1u) << i;
        bil[KI[k]][KJ[k]] = bil[KJ[k]][KI[k]] = (unsigned char)v;
    }
    static thread_local unsigned char Bf[256][256];
    unsigned char be[256][8];                     // be[u][k] = B(u, e_k)
    for (int u = 0; u < 256; u++) for (int k = 0; k < 8; k++) { unsigned v = 0; for (int j = 0; j < 8; j++) if (u >> j & 1) v ^= bil[j][k]; be[u][k] = (unsigned char)v; }
    for (int u = 0; u < 256; u++) { Bf[u][0] = 0; for (int v = 1; v < 256; v++) { int low = (int)_tzcnt_u32((unsigned)v); Bf[u][v] = Bf[u][v & (v - 1)] ^ be[u][low]; } }
    long long cnt = 0;
    int a[8];
    // depth-first over columns
    std::vector<int> cand[8];
    int t = 0; int idx[8];
    for (int c = 1; c < 256; c++) cand[0].push_back(c);
    idx[0] = 0;
    while (t >= 0) {
        if (idx[t] >= (int)cand[t].size()) { t--; if (t >= 0) idx[t]++; continue; }
        a[t] = cand[t][idx[t]];
        if (t == 7) {
            // A: column t = a[t]; invertible and A^2 + A + I = 0
            int r = 0; int rows[8]; for (int i = 0; i < 8; i++) rows[i] = a[i];
            for (int bit = 7; bit >= 0; bit--) { int p = -1; for (int i = r; i < 8; i++) if (rows[i] >> bit & 1) { p = i; break; } if (p < 0) continue; int tmp = rows[r]; rows[r] = rows[p]; rows[p] = tmp; for (int i = 0; i < 8; i++) if (i != r && (rows[i] >> bit & 1)) rows[i] ^= rows[r]; r++; }
            if (r == 8) {
                bool ok = true;
                for (int i = 0; i < 8 && ok; i++) {
                    int x = 1 << i, Ax = a[i], AAx = 0; for (int j = 0; j < 8; j++) if (Ax >> j & 1) AAx ^= a[j];
                    if ((AAx ^ Ax ^ x) != 0) ok = false;
                }
                if (ok) cnt++;
            }
            idx[t]++; continue;
        }
        int nt = t + 1; cand[nt].clear();
        for (int c = 1; c < 256; c++) {
            bool ok = true;
            for (int s = 0; s <= t && ok; s++) if (Bf[a[s]][c] != bil[s][nt]) ok = false;
            if (ok) cand[nt].push_back(c);
        }
        t = nt; idx[t] = 0;
    }
    return cnt;
}

int main(int argc, char** argv) {
    { int k = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { KI[k] = i; KJ[k] = j; k++; } }
    if (argc < 3) { fprintf(stderr, "usage: t64_census <out> <in>...\n"); return 2; }
    FILE* o = fopen(argv[1], "w"); if (!o) { fprintf(stderr, "can't write %s\n", argv[1]); return 1; }
    static char line[1 << 16];
    const size_t BATCH = 1 << 15;
    for (int fi = 2; fi < argc; fi++) {
        FILE* f = fopen(argv[fi], "r"); if (!f) { fprintf(stderr, "can't open %s\n", argv[fi]); return 1; }
        long long ln = 0, nread = 0, hits = 0;
        std::vector<Item> items; items.reserve(BATCH);
        auto flush = [&]() {
            size_t n = items.size(); std::vector<long long> c(n);
            #pragma omp parallel for schedule(dynamic, 8)
            for (long i = 0; i < (long)n; i++) c[i] = count_A(items[i].b);
            for (size_t i = 0; i < n; i++) {
                nread++;
                if (c[i] > 0) { hits++; fprintf(o, "%s %lld basis", items[i].src.c_str(), c[i]); for (int k = 0; k < 8; k++) fprintf(o, " %07x", items[i].b[k]); fprintf(o, "\n"); }
            }
            fflush(o); items.clear();
        };
        while (fgets(line, sizeof line, f)) {
            ln++;
            char* p = strstr(line, "basis"); if (!p) continue;
            Item it; if (sscanf(p + 5, "%x %x %x %x %x %x %x %x", &it.b[0], &it.b[1], &it.b[2], &it.b[3], &it.b[4], &it.b[5], &it.b[6], &it.b[7]) != 8) continue;
            it.src = std::string(argv[fi]) + ":" + std::to_string(ln);
            items.push_back(it);
            if (items.size() == BATCH) flush();
        }
        flush(); fclose(f);
        printf("%s: %lld functions, %lld with a fixed-point-free order-3 (A, I)\n", argv[fi], nread, hits); fflush(stdout);
    }
    fclose(o);
    return 0;
}
