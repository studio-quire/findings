// m5b_test: unit checks of m5b_core.h against naive definitions, and the rank census of all 2^28 forms.
//   m5b_test [census]
// Claude Opus 5.5, 2026-12-13 (search B).
#include "m5b_core.h"
#include <random>
#include <omp.h>
using namespace m5b;

static u64 naive_rows(u32 f) { u64 r = 0; for (int k = 0; k < 28; k++) if (f >> k & 1) r |= (1ull << (8 * PI[k] + PJ[k])) | (1ull << (8 * PJ[k] + PI[k])); return r; }
static int naive_val(u32 f, int x, int y) { u64 r = naive_rows(f); int v = 0; for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) if ((x >> i & 1) && (y >> j & 1) && (r >> (8 * i + j) & 1)) v ^= 1; return v; }
static int naive_raddim(u32 f) { int n = 0; for (int x = 0; x < 256; x++) { bool z = true; for (int y = 0; y < 256 && z; y++) if (naive_val(f, x, y)) z = false; n += z; } int d = 0; while ((1 << d) < n) d++; return d; }

int main(int argc, char **argv) {
    init();
    std::mt19937_64 rng(12345);
    int bad = 0;
    for (int t = 0; t < 20000; t++) {
        u32 f = (u32)(rng() & 0xFFFFFFF);
        if (to_rows(f) != naive_rows(f)) bad++;
        if (to_packed(to_rows(f)) != f) bad++;
        int x = (int)(rng() & 255), y = (int)(rng() & 255);
        if (fval(f, x, y) != naive_val(f, x, y)) bad++;
    }
    printf("rows/packed/values: %d bad\n", bad); bad = 0;
    // sparse forms too, so low ranks get tested
    for (int t = 0; t < 3000; t++) {
        u32 f = (u32)(rng() & 0xFFFFFFF); if (t % 3) f &= (u32)rng(); if (t % 5 == 0) f &= (u32)rng() & (u32)rng();
        int d = naive_raddim(f); u8 b[8]; int d2 = kernel(f, b);
        if (d != d2) bad++;
        u8 T[256]; ftab(f, T); for (int i = 0; i < d2; i++) if (T[b[i]]) bad++;
        if (dimspan(b, d2) != d2) bad++;
        if (pf8(f) != (d == 0)) bad++;
    }
    printf("kernel/pf8: %d bad\n", bad); bad = 0;
    for (int t = 0; t < 2000; t++) {
        u8 c[8]; do { for (int i = 0; i < 8; i++) c[i] = (u8)rng(); } while (dimspan(c, 8) < 8);
        u32 f = (u32)(rng() & 0xFFFFFFF), g = pullback(f, c);
        for (int q = 0; q < 20; q++) {
            int x = (int)(rng() & 255), y = (int)(rng() & 255);
            int gx = 0, gy = 0; for (int i = 0; i < 8; i++) { if (x >> i & 1) gx ^= c[i]; if (y >> i & 1) gy ^= c[i]; }
            if (fval(g, x, y) != fval(f, gx, gy)) bad++;
        }
    }
    printf("pullback: %d bad\n", bad); bad = 0;
    // isometry search: B = h*A, expect a g with g*B = A
    for (int k = 2; k <= 3; k++) {
        int found = 0, tried = 0;
        for (int t = 0; t < 300; t++) {
            u32 a[5]; for (int s = 0; s < k; s++) a[s] = (u32)(rng() & 0xFFFFFFF);
            u8 h[8]; do { for (int i = 0; i < 8; i++) h[i] = (u8)rng(); } while (dimspan(h, 8) < 8);
            u32 b[5]; for (int s = 0; s < k; s++) b[s] = pullback(a[s], h);
            Sp A, B; A.set(a, k); B.set(b, k);
            u8 g[8]; i64 n = count_isom(A, B, 4, g); tried++;
            if (n >= 1) { found++; for (int s = 0; s < k; s++) if (pullback(b[s], g) != a[s]) bad++; }
        }
        printf("isometry k=%d: %d of %d found, %d bad\n", k, found, tried, bad);
    }
    if (argc > 1 && !strcmp(argv[1], "census")) {
        long long cnt[9] = {0};
        omp_set_num_threads(4);
        #pragma omp parallel
        {
            long long c[9] = {0};
            #pragma omp for schedule(static)
            for (int hi = 0; hi < (1 << 12); hi++) for (u32 lo = 0; lo < (1u << 16); lo++) { u32 f = ((u32)hi << 16) | lo; c[rankf(f)]++; }
            #pragma omp critical
            for (int i = 0; i < 9; i++) cnt[i] += c[i];
        }
        for (int r = 0; r <= 8; r += 2) printf("rank %d: %lld\n", r, cnt[r]);
    }
    return 0;
}
