// For one survivor of the (5,3,0) test (first side with a lift, Q, P), decide whether the still-free blocks
// A_2(b) in Alt_3 = Alt(U_2), one per basis component b (8 x 3 = 24 bits), can be chosen so that the 8-dimensional
// space of alternating forms is APN, i.e. for every x != 0 the map b -> B_b(x,.) has rank 7.
// Input on the command line: L0 L1 L2 v0 v1 v2 M0..M4 P0 P1 P2  (same encodings as p530.cpp / verify_survivor.py)
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <intrin.h>
static inline int par(unsigned x) { return __popcnt(x) & 1; }
static uint8_t basisForm[8][8];   // rows of the 8 basis forms, U_2 x U_2 block zero

static void A1rows(int b, uint8_t m[5]) {
    memset(m, 0, 5);
    auto add = [&](int i, int j) { m[i] ^= 1 << j; m[j] ^= 1 << i; };
    for (int i = 0; i < 4; i++) if ((b >> i) & 1) add(0, i + 1);
    if ((b >> 4) & 1) { add(1, 4); add(2, 3); }
}
static int matvec5(const uint8_t m[5], int x) { int o = 0; for (int i = 0; i < 5; i++) o |= par(m[i] & x) << i; return o; }
static int applyL(uint32_t L, int b) { int o = 0; for (int i = 0; i < 5; i++) o |= par((L >> (5 * i)) & 31 & b) << i; return o; }

// a x y for a, y in F_2^3: the alternating 3x3 form with parameter a applied to y
static inline int cross(int a, int y) {
    int a0 = a & 1, a1 = (a >> 1) & 1, a2 = (a >> 2) & 1, y0 = y & 1, y1 = (y >> 1) & 1, y2 = (y >> 2) & 1;
    return ((a1 & y2) ^ (a2 & y1)) | (((a0 & y2) ^ (a2 & y0)) << 1) | (((a0 & y1) ^ (a1 & y0)) << 2);
}
static inline int rank8(const uint8_t r[8]) {
    uint8_t piv[8] = {0, 0, 0, 0, 0, 0, 0, 0}; int rk = 0;
    for (int i = 0; i < 8; i++) {
        uint8_t x = r[i];
        while (x) { unsigned long h; _BitScanReverse(&h, x); if (piv[h]) x ^= piv[h]; else { piv[h] = x; rk++; break; } }
    }
    return rk;
}

int main(int argc, char** argv) {
    if (argc < 15) { fprintf(stderr, "usage: complete530 L0 L1 L2 v0 v1 v2 M0 M1 M2 M3 M4 P0 P1 P2\n"); return 2; }
    uint32_t L[3]; int v[3], M[5], P[3];
    for (int j = 0; j < 3; j++) L[j] = strtoul(argv[1 + j], 0, 10);
    for (int j = 0; j < 3; j++) v[j] = atoi(argv[4 + j]);
    for (int i = 0; i < 5; i++) M[i] = atoi(argv[7 + i]);
    for (int a = 0; a < 3; a++) P[a] = atoi(argv[12 + a]);
    for (int k = 0; k < 5; k++) {
        uint8_t a[5]; A1rows(1 << k, a);
        int c[3]; for (int j = 0; j < 3; j++) c[j] = applyL(L[j], 1 << k) ^ matvec5(a, v[j]);
        for (int i = 0; i < 5; i++) { int r = a[i]; for (int j = 0; j < 3; j++) r |= ((c[j] >> i) & 1) << (5 + j); basisForm[k][i] = (uint8_t)r; }
        for (int j = 0; j < 3; j++) basisForm[k][5 + j] = (uint8_t)c[j];
    }
    int pi[10], pj[10], n = 0;
    for (int i = 0; i < 5; i++) for (int j = i + 1; j < 5; j++) { pi[n] = i; pj[n] = j; n++; }
    for (int a = 0; a < 3; a++) {
        uint8_t p[5] = {0, 0, 0, 0, 0};
        for (int t = 0; t < 10; t++) if ((P[a] >> t) & 1) { p[pi[t]] ^= 1 << pj[t]; p[pj[t]] ^= 1 << pi[t]; }
        int q[3] = {0, 0, 0};
        for (int b = 0; b < 3; b++) for (int i = 0; i < 5; i++) q[b] |= ((M[i] >> (3 * a + b)) & 1) << i;
        for (int i = 0; i < 5; i++) { int r = p[i]; for (int b = 0; b < 3; b++) r |= ((q[b] >> i) & 1) << (5 + b); basisForm[5 + a][i] = (uint8_t)r; }
        for (int b = 0; b < 3; b++) basisForm[5 + a][5 + b] = (uint8_t)q[b];
    }
    // known part of B_{b_k}(x, .) for every x: K[x][k] (8-bit covector)
    static uint8_t K[256][8];
    for (int x = 0; x < 256; x++) for (int k = 0; k < 8; k++) { int o = 0; for (int i = 0; i < 8; i++) o |= par(basisForm[k][i] & x) << i; K[x][k] = (uint8_t)o; }
    // sanity: x in U_1 already has rank 7
    for (int x = 1; x < 32; x++) if (rank8(K[x]) != 7) { printf("input does not pass the U_1 test at x=%d\n", x); return 1; }
    // x with a nonzero U_2 part; order: U_2 itself first (x_1 = 0), then the rest
    std::vector<int> xs;
    for (int y = 1; y < 8; y++) xs.push_back(y << 5);
    for (int y = 1; y < 8; y++) for (int x1 = 1; x1 < 32; x1++) xs.push_back((y << 5) | x1);
    long long apn = 0, tested = 0; long long depthHist[230]; memset(depthHist, 0, sizeof depthHist);
    for (uint32_t code = 0; code < (1u << 24); code++) {
        int a[8]; for (int k = 0; k < 8; k++) a[k] = (code >> (3 * k)) & 7;
        size_t t = 0;
        for (; t < xs.size(); t++) {
            int x = xs[t], y = x >> 5;
            uint8_t r[8];
            for (int k = 0; k < 8; k++) r[k] = K[x][k] ^ (uint8_t)(cross(a[k], y) << 5);
            if (rank8(r) != 7) break;
        }
        depthHist[t]++; tested++;
        if (t == xs.size()) {
            apn++;
            if (apn <= 5) { printf("APN completion: A_2 parameters (a_0..a_7) ="); for (int k = 0; k < 8; k++) printf(" %d", a[k]); printf("\n"); }
        }
    }
    int deepest = 0; for (int d = 0; d < 230; d++) if (depthHist[d]) deepest = d;
    printf("assignments tested %lld, APN completions %lld, deepest prefix of x's passed %d of %d\n", tested, apn, deepest, (int)xs.size());
    printf("passed all 7 vectors of U_2: %lld\n", [&] { long long s = 0; for (int d = 7; d < 230; d++) s += depthHist[d]; return s; }());
    return 0;
}
