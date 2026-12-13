// Count admissible first sides for the profiles with d_1 = 5: for a class of mixed columns (release encoding),
// how many choices of A_2|W_1 : W_1 -> Alt_3 (2^15) give 31 forms B_b, b in W_1 \ 0, on F_2^8 whose punctured
// radicals are pairwise disjoint?  (A shear of U_2 is a congruence of these 31 forms, so the count does not depend
// on the lift.)  Also reports the rank patterns that occur.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include <intrin.h>
static inline int par(unsigned x) { return __popcnt(x) & 1; }
static void A1rows(int b, uint8_t m[5]) {
    memset(m, 0, 5);
    auto add = [&](int i, int j) { m[i] ^= 1 << j; m[j] ^= 1 << i; };
    for (int i = 0; i < 4; i++) if ((b >> i) & 1) add(0, i + 1);
    if ((b >> 4) & 1) { add(1, 4); add(2, 3); }
}
static int applyL(uint32_t L, int b) { int o = 0; for (int i = 0; i < 5; i++) o |= par((L >> (5 * i)) & 31 & b) << i; return o; }

int main(int argc, char** argv) {
    if (argc < 4) return 2;
    uint32_t L[3]; for (int j = 0; j < 3; j++) L[j] = strtoul(argv[1 + j], 0, 10);
    // rows of B_b without the U_2 x U_2 block, for all b
    static uint8_t base[32][8];
    for (int b = 0; b < 32; b++) {
        uint8_t a[5]; A1rows(b, a);
        int c[3]; for (int j = 0; j < 3; j++) c[j] = applyL(L[j], b);
        for (int i = 0; i < 5; i++) { int r = a[i]; for (int j = 0; j < 3; j++) r |= ((c[j] >> i) & 1) << (5 + j); base[b][i] = (uint8_t)r; }
        for (int j = 0; j < 3; j++) base[b][5 + j] = (uint8_t)c[j];
    }
    // radical of (base[b] + Alt_3 block with parameter a) as a 256-bit mask, for each b and a in 0..7
    static uint64_t rad[32][8][4]; static int rdim[32][8];
    for (int b = 1; b < 32; b++) for (int a = 0; a < 8; a++) {
        uint8_t rows[8]; memcpy(rows, base[b], 8);
        int a01 = a & 1, a02 = (a >> 1) & 1, a12 = (a >> 2) & 1;
        rows[5] |= (uint8_t)((a01 << 6) | (a02 << 7));
        rows[6] |= (uint8_t)((a01 << 5) | (a12 << 7));
        rows[7] |= (uint8_t)((a02 << 5) | (a12 << 6));
        uint64_t m[4] = {0, 0, 0, 0}; int cnt = 0;
        for (int x = 1; x < 256; x++) {
            bool z = true;
            for (int i = 0; i < 8 && z; i++) if (par(rows[i] & x)) z = false;
            if (z) { m[x >> 6] |= 1ULL << (x & 63); cnt++; }
        }
        memcpy(rad[b][a], m, sizeof m);
        rdim[b][a] = cnt == 3 ? 2 : cnt == 15 ? 4 : cnt == 63 ? 6 : cnt == 0 ? 0 : -1;
    }
    long long valid = 0; std::map<std::string, long long> pattern;
    for (int code = 0; code < (1 << 15); code++) {
        int ab[5]; for (int k = 0; k < 5; k++) ab[k] = (code >> (3 * k)) & 7;
        uint64_t acc[4] = {0, 0, 0, 0}; bool ok = true; int n2 = 0, n4 = 0, n6 = 0;
        for (int b = 1; b < 32 && ok; b++) {
            int a = 0; for (int k = 0; k < 5; k++) if ((b >> k) & 1) a ^= ab[k];
            const uint64_t* m = rad[b][a];
            if ((acc[0] & m[0]) | (acc[1] & m[1]) | (acc[2] & m[2]) | (acc[3] & m[3])) ok = false;
            for (int q = 0; q < 4; q++) acc[q] |= m[q];
            int d = rdim[b][a]; if (d == 2) n2++; else if (d == 4) n4++; else if (d == 6) n6++; else ok = false;
        }
        if (!ok) continue;
        valid++;
        if (argc > 4) {
            // print the five basis forms (b = 1, 2, 4, 8, 16) as 64-bit hex, bit 8*i+j = entry (i,j) of the 8x8 matrix
            printf("S5 %d", code);
            for (int k = 0; k < 5; k++) {
                uint8_t rows[8]; memcpy(rows, base[1 << k], 8);
                int a = ab[k], a01 = a & 1, a02 = (a >> 1) & 1, a12 = (a >> 2) & 1;
                rows[5] |= (uint8_t)((a01 << 6) | (a02 << 7));
                rows[6] |= (uint8_t)((a01 << 5) | (a12 << 7));
                rows[7] |= (uint8_t)((a02 << 5) | (a12 << 6));
                unsigned long long f = 0; for (int i = 0; i < 8; i++) f |= (unsigned long long)rows[i] << (8 * i);
                printf(" %016llx", f);
            }
            printf(" r4=%d\n", n4);
        }
        char buf[64]; sprintf(buf, "rank6:%d rank4:%d rank2:%d", n2, n4, n6); pattern[buf]++;
    }
    printf("valid A_2|W_1: %lld of 32768\n", valid);
    for (auto& kv : pattern) printf("   %s : %lld\n", kv.first.c_str(), kv.second);
    return 0;
}
