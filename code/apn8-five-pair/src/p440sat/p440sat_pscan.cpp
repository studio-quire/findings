// p440sat_pscan: for a first side (A_1, C) in dimension 8, the P = A_2|W_1 (2^24 choices) whose 15 first-side forms
// pass the conditions that involve them alone: (b) pairwise disjoint punctured radicals (APN), and (c) for every
// y in U_2 \ 0 the four vectors B_{e_j} y, j < 4, independent (APN at y, whose owner lies in W_2 by Lemma 3.2), which
// includes R_w missing U_2.  Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).  A pilot tool: counts only.
//
//   p440sat_pscan <16 hex rows: fs[j][k], j major> [out file]
// P bit 6j + t is entry (k, l) of c_j for the t-th pair of (4,5),(4,6),(4,7),(5,6),(5,7),(6,7).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>

static int rank8(const uint8_t* v, int n) {
    uint8_t a[8];
    memcpy(a, v, n);
    int r = 0;
    for (int bit = 7; bit >= 0 && r < n; bit--) {
        int p = -1;
        for (int i = r; i < n; i++) if (a[i] >> bit & 1) { p = i; break; }
        if (p < 0) continue;
        uint8_t t = a[p]; a[p] = a[r]; a[r] = t;
        for (int i = 0; i < n; i++) if (i != r && (a[i] >> bit & 1)) a[i] ^= a[r];
        r++;
    }
    return r;
}

// radical of a symmetric 8x8 matrix: all x with XOR of rows over x = 0; returns count of nonzero vectors, fills out
static int radical(const uint8_t* rows, uint8_t* out) {
    uint8_t r[8], t[8];
    int np = 0;
    uint8_t pr[8], pt[8], ph[8];
    int nk = 0;
    uint8_t ker[8];
    for (int i = 0; i < 8; i++) {
        uint8_t v = rows[i], tag = (uint8_t)(1u << i);
        for (int p = 0; p < np; p++) if (v >> ph[p] & 1) { v ^= pr[p]; tag ^= pt[p]; }
        if (v) {
            int h = 7; while (!(v >> h & 1)) h--;
            pr[np] = v; pt[np] = tag; ph[np] = (uint8_t)h; np++;
        } else ker[nk++] = tag;
    }
    (void)r; (void)t;
    int cnt = 0;
    for (int s = 1; s < (1 << nk); s++) {
        uint8_t x = 0;
        for (int i = 0; i < nk; i++) if (s >> i & 1) x ^= ker[i];
        out[cnt++] = x;
    }
    return cnt;
}

int main(int argc, char** argv) {
    if (argc < 17) { fprintf(stderr, "usage: p440sat_pscan <16 hex rows> [out]\n"); return 2; }
    uint8_t fs[4][4];
    for (int i = 0; i < 16; i++) fs[i / 4][i % 4] = (uint8_t)strtoul(argv[1 + i], 0, 16);
    FILE* out = argc > 17 ? fopen(argv[17], "w") : 0;
    static const int PK[6] = {4, 4, 4, 5, 5, 6}, PL[6] = {5, 6, 7, 6, 7, 7};
    uint8_t base[4][8];
    for (int j = 0; j < 4; j++) {
        for (int k = 0; k < 8; k++) base[j][k] = 0;
        for (int k = 0; k < 4; k++) base[j][k] = fs[j][k];
        for (int k = 4; k < 8; k++)
            for (int l = 0; l < 4; l++) if (fs[j][l] >> k & 1) base[j][k] |= (uint8_t)(1u << l);
    }
    long long valid = 0;
    long long hist_rank[16] = {0};
    for (uint32_t P = 0; P < (1u << 24); P++) {
        uint8_t c[4][8];
        memcpy(c, base, sizeof c);
        for (int j = 0; j < 4; j++)
            for (int t = 0; t < 6; t++)
                if (P >> (6 * j + t) & 1) { c[j][PK[t]] |= (uint8_t)(1u << PL[t]); c[j][PL[t]] |= (uint8_t)(1u << PK[t]); }
        bool ok = true;
        // (c) y-rows
        for (int y = 1; y < 16 && ok; y++) {
            uint8_t yy = (uint8_t)(y << 4), v[4];
            for (int j = 0; j < 4; j++) {
                uint8_t s = 0;
                for (int k = 0; k < 8; k++) if (yy >> k & 1) s ^= c[j][k];
                v[j] = s;
            }
            if (rank8(v, 4) < 4) ok = false;
        }
        if (!ok) continue;
        // (b) disjoint radicals
        uint32_t seen[8] = {0};
        int nrank4 = 0;
        for (int w = 1; w < 16 && ok; w++) {
            uint8_t B[8] = {0}, rad[255];
            for (int j = 0; j < 4; j++) if (w >> j & 1) for (int k = 0; k < 8; k++) B[k] ^= c[j][k];
            int nr = radical(B, rad);
            if (nr >= 15) nrank4++;
            for (int i = 0; i < nr && ok; i++) {
                uint8_t x = rad[i];
                if (seen[x >> 5] >> (x & 31) & 1) ok = false;
                seen[x >> 5] |= 1u << (x & 31);
            }
        }
        if (!ok) continue;
        valid++;
        hist_rank[nrank4]++;
        if (out) fprintf(out, "%06x\n", P);
    }
    printf("valid P: %lld of %u\n", valid, 1u << 24);
    for (int i = 0; i < 16; i++) if (hist_rank[i]) printf("  with %d rank-4 first-side forms: %lld\n", i, hist_rank[i]);
    if (out) fclose(out);
    return 0;
}
