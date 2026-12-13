// p440b_search: a second program for the search stage of Shittu's profile (4,4,0).
// Claude Fable 5.2, 2026-12-11, for Rowen; brief apn/shittu440-third-brief.md, write-up apn/shittu440-third.md.
// Written from the mathematics (apn/shittu440.md "The search, for one first side", the review's line-by-line), without
// reading apn/shittu440.cpp or its outputs.  First sides: the Opus agent's runs/shittu/p440sat/sides_m4.txt.
//
// Coordinates.  A point p of V is a byte, x = p & 15 in U_1, y = p >> 4 in U_2.  A form is given by its 8 rows; the
// value of B at p is the byte B(p, .), the XOR of the rows over the bits of p.
//   first side, generator j of W_1: rows k < 4 are fs[j][k] (bits 0-3 A_1, bits 4-7 C); P_j is an alternating form
//     on U_2, 6 bits in the order (0,1) (0,2) (0,3) (1,2) (1,3) (2,3); P = P_0 | P_1 << 6 | P_2 << 12 | P_3 << 18.
//   second-side form, key = Q | D << 6 | A << 22: Q alternating on U_1, A on U_2 (6 bits each), D 16 bits, nibble i
//     = row i, B_f(e_i, e_{4+l}) = bit l of nibble i.
//
// Modes:
//   p440b_search auts SIDES
//   p440b_search one SIDES CLASS P [generic]           every branch of one P, one line per branch
//   p440b_search sample SIDES CLASS N SEED [generic]   N random valid orbit representatives with a branch, timed
//   p440b_search run SIDES OUT THREADS [count] [classes...]   every piece (class, P_0, P_1); resumable
//   p440b_search relaxed FILE                          the known functions (U_2 conditions off, pool in a subspace)
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <thread>
#include <mutex>
#include <atomic>
#include <chrono>
#include <set>
#include <map>
#include <intrin.h>
#include <immintrin.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint64_t u64;

static inline int par(u32 v) { return (int)(__popcnt(v) & 1); }
static inline int pc64(u64 v) { return (int)__popcnt64(v); }
static inline int ctz64(u64 v) { unsigned long i; _BitScanForward64(&i, v); return (int)i; }

static const int PA[6] = {0, 0, 0, 1, 1, 2}, PB[6] = {1, 2, 3, 2, 3, 3};

// ---------------------------------------------------------------- global tables
static u8 ALTROW[64][4];      // rows of the alternating 4x4 form with bits q
static u8 ALTV[64][16];       // the form applied to a vector: bit i = form(e_i, x)
static u8 PL[16][16];         // Pluecker bits of y ^ y': form(y, y') = par(q & PL[y][y'])
static u64 *DY, *DX;          // DY[D]: nibble y = D y (bit i = row i . y); DX[D]: nibble x = D^t x (XOR of rows in x)
static u8 PVAL[64][256];      // values of the form that is q on U_2 and 0 elsewhere
static u8 PERP[16][8];        // the 8 nibbles orthogonal to y
static int NA;                // 36: the zero form and the 35 of rank 2
static u8 A6[36];             // their bits
static u8 ARAD[36][3];        // radical points of a rank-2 form
static int FAM[16][7];        // for r: the indices of the seven nonzero forms with r in the radical
static int TWO[35][2];        // the 35 two-spaces of U_2, by two of their points
static u64 U2MASK[4];         // the points 16 y

static void init_tables() {
    for (int q = 0; q < 64; q++) {
        for (int i = 0; i < 4; i++) ALTROW[q][i] = 0;
        for (int t = 0; t < 6; t++) if (q >> t & 1) { ALTROW[q][PA[t]] |= (u8)(1 << PB[t]); ALTROW[q][PB[t]] |= (u8)(1 << PA[t]); }
        for (int x = 0; x < 16; x++) {
            u8 v = 0;
            for (int i = 0; i < 4; i++) if (par(ALTROW[q][i] & x)) v |= (u8)(1 << i);
            ALTV[q][x] = v;
        }
        for (int p = 0; p < 256; p++) PVAL[q][p] = (u8)(ALTV[q][p >> 4] << 4);
    }
    for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) {
        u8 v = 0;
        for (int t = 0; t < 6; t++) if (((y >> PA[t] & z >> PB[t]) ^ (y >> PB[t] & z >> PA[t])) & 1) v |= (u8)(1 << t);
        PL[y][z] = v;
    }
    DY = (u64*)malloc(65536 * 8); DX = (u64*)malloc(65536 * 8);
    for (int D = 0; D < 65536; D++) {
        u64 dy = 0, dx = 0;
        for (int v = 1; v < 16; v++) {
            u64 a = 0, b = 0;
            for (int i = 0; i < 4; i++) {
                int row = D >> (4 * i) & 15;
                if (par(row & v)) a |= 1ull << i;
                if (v >> i & 1) b ^= (u64)row;
            }
            dy |= a << (4 * v); dx |= b << (4 * v);
        }
        DY[D] = dy; DX[D] = dx;
    }
    for (int y = 1; y < 16; y++) { int n = 0; for (int v = 0; v < 16; v++) if (!par(v & y)) PERP[y][n++] = (u8)v; }
    NA = 0; A6[NA++] = 0;
    for (int q = 1; q < 64; q++) {
        int n = 0; u8 rad[16];
        for (int y = 1; y < 16; y++) if (ALTV[q][y] == 0) rad[n++] = (u8)y;
        if (n == 3) { A6[NA] = (u8)q; for (int i = 0; i < 3; i++) ARAD[NA][i] = rad[i]; NA++; }
        else if (n != 0) { fprintf(stderr, "alt form with %d radical points\n", n); exit(3); }
    }
    if (NA != 36) { fprintf(stderr, "NA %d\n", NA); exit(3); }
    for (int r = 1; r < 16; r++) {
        int n = 0;
        for (int a = 1; a < 36; a++) if (ALTV[A6[a]][r] == 0) FAM[r][n++] = a;
        if (n != 7) { fprintf(stderr, "family of %d\n", n); exit(3); }
    }
    int n2 = 0;
    for (int y = 1; y < 16; y++) for (int z = y + 1; z < 16; z++) if ((y ^ z) > z) { TWO[n2][0] = y; TWO[n2][1] = z; n2++; }
    if (n2 != 35) { fprintf(stderr, "two-spaces %d\n", n2); exit(3); }
    for (int y = 1; y < 16; y++) U2MASK[(16 * y) >> 6] |= 1ull << ((16 * y) & 63);
}

// ---------------------------------------------------------------- first sides
struct Aut { u8 kcol[4]; u8 hact[64]; u8 g[4], h[4]; };
struct Side {
    int cls; bool alt3; int autfile; int r1;
    u8 fs[4][4];
    u8 base[4][256];          // values of generator j with P = 0
    u8 u1[16];
    std::vector<Aut> auts;
};
static std::vector<Side> SIDES;

static void form_vals(const u8* rows, u8* v) {
    v[0] = 0;
    for (int p = 1; p < 256; p++) v[p] = (u8)(v[p & (p - 1)] ^ rows[ctz64((u64)p)]);
}
static void side_rows(const Side& s, int j, int q, u8* rows) {
    for (int k = 0; k < 4; k++) rows[k] = s.fs[j][k];
    for (int l = 0; l < 4; l++) {
        u8 r = 0;
        for (int k = 0; k < 4; k++) if (s.fs[j][k] >> (4 + l) & 1) r |= (u8)(1 << k);
        rows[4 + l] = (u8)(r | ALTROW[q][l] << 4);
    }
}
// B(p, q) for a form given by its values
static inline int bil(const u8* v, int p, int q) { return par(v[p] & q); }

static bool gl4_next(u8* c) {      // odometer over 4-tuples of nibbles; returns false at the end
    for (int i = 0; i < 4; i++) { if (++c[i] < 16) return true; c[i] = 0; }
    return false;
}
static bool indep4(const u8* c) {
    bool seen[16] = {false}; seen[0] = true; int n = 1; u8 sp[16]; sp[0] = 0;
    for (int i = 0; i < 4; i++) {
        if (seen[c[i]]) return false;
        for (int t = 0; t < n; t++) { sp[n + t] = (u8)(sp[t] ^ c[i]); seen[sp[n + t]] = true; }
        n *= 2;
    }
    return true;
}

static void find_auts(Side& s) {
    u8 val[16][256];
    for (int j = 0; j < 4; j++) memcpy(val[1 << j], s.base[j], 256);
    memset(val[0], 0, 256);
    for (int b = 1; b < 16; b++) if (b & (b - 1)) for (int p = 0; p < 256; p++) val[b][p] = (u8)(val[b & (b - 1)][p] ^ val[b & -b][p]);
    u8 k[4] = {0, 0, 0, 0};
    do {
        if (!indep4(k)) continue;
        u8 kb[16]; kb[0] = 0;
        for (int b = 1; b < 16; b++) kb[b] = (u8)(kb[b & (b - 1)] ^ k[ctz64((u64)b)]);
        // g u_1(b) = u_1(k b)
        u8 gp[16]; gp[0] = 0;
        for (int b = 1; b < 16; b++) gp[s.u1[b]] = s.u1[kb[b]];
        bool lin = true;
        for (int x = 1; x < 16 && lin; x++) if (x & (x - 1)) lin = gp[x] == (gp[x & (x - 1)] ^ gp[x & -x]);
        if (!lin) continue;
        u8 g[4] = {gp[1], gp[2], gp[4], gp[8]};
        // h, column by column: B_{k e_j}(g e_i, h e_c) = B_{e_j}(e_i, e_c) for all j, i
        u8 h[4]; bool ok = true;
        for (int c = 0; c < 4 && ok; c++) {
            int found = -1, nf = 0;
            for (int cand = 1; cand < 16; cand++) {
                bool good = true;
                for (int j = 0; j < 4 && good; j++) for (int i = 0; i < 4 && good; i++)
                    good = bil(val[kb[1 << j]], g[i], cand << 4) == bil(val[1 << j], 1 << i, 16 << c);
                if (good) { found = cand; nf++; }
            }
            if (nf != 1) ok = false; else h[c] = (u8)found;
        }
        if (!ok || !indep4(h)) continue;
        // the whole first side as a congruence by T = diag(g, h): B_{k e_j}(T e_a, T e_b) = B_{e_j}(e_a, e_b), P = 0
        u8 T[8];
        for (int i = 0; i < 4; i++) { T[i] = g[i]; T[4 + i] = (u8)(h[i] << 4); }
        for (int j = 0; j < 4 && ok; j++) for (int a = 0; a < 8 && ok; a++) for (int b = 0; b < 8 && ok; b++)
            ok = bil(val[kb[1 << j]], T[a], T[b]) == bil(val[1 << j], 1 << a, 1 << b);
        if (!ok) continue;
        Aut au;
        memcpy(au.kcol, k, 4); memcpy(au.g, g, 4); memcpy(au.h, h, 4);
        for (int q = 0; q < 64; q++) {
            u8 r = 0;
            for (int t = 0; t < 6; t++) if (par(q & PL[h[PA[t]]][h[PB[t]]])) r |= (u8)(1 << t);
            au.hact[q] = r;
        }
        s.auts.push_back(au);
    } while (gl4_next(k));
}

static inline u32 image(const Aut& a, u32 P) {
    u8 q[4] = {(u8)(P & 63), (u8)(P >> 6 & 63), (u8)(P >> 12 & 63), (u8)(P >> 18 & 63)};
    u32 r = 0;
    for (int j = 0; j < 4; j++) {
        u8 c = 0, kc = a.kcol[j];
        for (int t = 0; t < 4; t++) if (kc >> t & 1) c ^= q[t];
        r |= (u32)a.hact[c] << (6 * j);
    }
    return r;
}

static void load_sides(const char* path) {
    FILE* f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); exit(2); }
    char line[512];
    while (fgets(line, sizeof line, f)) {
        int id, aut, nmin, kh; char hex[64];
        if (sscanf(line, "side %d aut %d nmin %d kh %d rows %40s", &id, &aut, &nmin, &kh, hex) != 5) continue;
        Side s; s.cls = id; s.autfile = aut;
        for (int i = 0; i < 16; i++) { unsigned v; sscanf(hex + 2 * i, "%2x", &v); s.fs[i / 4][i % 4] = (u8)v; }
        // a common right radical: y with C(b) y = 0 for all b
        bool common = false;
        for (int y = 1; y < 16 && !common; y++) {
            bool all = true;
            for (int j = 0; j < 4 && all; j++) for (int k = 0; k < 4 && all; k++) all = !par((s.fs[j][k] >> 4) & y);
            common = all;
        }
        if (common) continue;
        bool zero = true;
        for (int j = 0; j < 4; j++) for (int k = 0; k < 4; k++) if (s.fs[j][k] & 15) zero = false;
        s.alt3 = !zero;
        for (int j = 0; j < 4; j++) { u8 rows[8]; side_rows(s, j, 0, rows); form_vals(rows, s.base[j]); }
        // u_1: the one point x of U_1 with B_b(x, .) = 0 whatever P is
        bool seen[16] = {false};
        for (int b = 1; b < 16; b++) {
            int n = 0, at = 0;
            for (int x = 1; x < 16; x++) {
                u8 v = 0;
                for (int j = 0; j < 4; j++) if (b >> j & 1) v ^= s.base[j][x];
                if (v == 0) { n++; at = x; }
            }
            if (n != 1 || seen[at]) { fprintf(stderr, "class %d is not a first side\n", id); exit(3); }
            seen[at] = true; s.u1[b] = (u8)at;
        }
        s.r1 = 0;
        if (s.alt3) {
            // the image of A_1: the 8 forms with r_1 in the radical, kernel b_0, and u_1(b_0) = r_1
            int nr = 0, r = 0, nk = 0, b0 = 0;
            for (int x = 1; x < 16; x++) {
                bool all = true;
                for (int j = 0; j < 4 && all; j++) all = (s.base[j][x] & 15) == 0;
                if (all) { nr++; r = x; }
            }
            std::set<int> img;
            for (int b = 0; b < 16; b++) {
                int key = 0;
                for (int x = 1; x < 16; x++) { u8 v = 0; for (int j = 0; j < 4; j++) if (b >> j & 1) v ^= s.base[j][x]; key = key * 16 + (v & 15); if (x == 8) break; }
                bool z = true;
                for (int x = 1; x < 16; x++) { u8 v = 0; for (int j = 0; j < 4; j++) if (b >> j & 1) v ^= s.base[j][x]; if (v & 15) z = false; }
                if (z && b) { nk++; b0 = b; }
                img.insert(key);
            }
            if (nr != 1 || nk != 1 || img.size() != 8 || s.u1[b0] != r) {
                fprintf(stderr, "class %d: not of Alt_3 type with the axis matched to itself (nr %d nk %d img %d)\n", id, nr, nk, (int)img.size()); exit(3);
            }
            s.r1 = r;
        }
        find_auts(s);
        if ((int)s.auts.size() != aut) { fprintf(stderr, "class %d: %d automorphisms, the file says %d\n", id, (int)s.auts.size(), aut); exit(3); }
        SIDES.push_back(s);
    }
    fclose(f);
    if (SIDES.size() != 18) { fprintf(stderr, "%d sides without a common right radical, expected 18\n", (int)SIDES.size()); exit(3); }
}

// ---------------------------------------------------------------- the pool of a branch and the search in it
struct Heavy { u32 key; u32 w14; u64 z[4]; };

struct KeySet {
    std::vector<u32> tab; u32 shift; size_t n;
    void init(size_t count) {
        int bits = 4; while (((size_t)1 << bits) < 2 * count + 8) bits++;
        tab.assign((size_t)1 << bits, 0); shift = 32 - bits; n = 0;
    }
    inline void ins(u32 k) {
        u32 m = (u32)tab.size() - 1, i = (k * 2654435761u) >> shift;
        while (tab[i]) { if (tab[i] == k + 1) return; i = (i + 1) & m; }
        tab[i] = k + 1; n++;
    }
    inline bool has(u32 k) const {
        u32 m = (u32)tab.size() - 1, i = (k * 2654435761u) >> shift;
        while (tab[i]) { if (tab[i] == k + 1) return true; i = (i + 1) & m; }
        return false;
    }
};
// a one-hash filter in front of the exact tables: scan() lists the j for which keys[j] ^ x may be present
struct Filter {
    std::vector<u32> w; int nb;
    void init(int nbits) { nb = nbits; w.assign((size_t)1 << (nbits - 5), 0); }
    inline void ins(u32 k) { u32 h = (k * 2654435761u) >> (32 - nb); w[h >> 5] |= 1u << (h & 31); }
    inline bool has(u32 k) const { u32 h = (k * 2654435761u) >> (32 - nb); return w[h >> 5] >> (h & 31) & 1; }
    int scan(const u32* keys, int n, u32 x, int* out) const {
        int cnt = 0, j = 0;
        const __m256i vx = _mm256_set1_epi32((int)x), mul = _mm256_set1_epi32((int)2654435761u), m31 = _mm256_set1_epi32(31);
        const __m128i sh = _mm_cvtsi32_si128(32 - nb);
        for (; j + 8 <= n; j += 8) {
            __m256i k = _mm256_xor_si256(_mm256_loadu_si256((const __m256i*)(keys + j)), vx);
            __m256i h = _mm256_srl_epi32(_mm256_mullo_epi32(k, mul), sh);
            __m256i g = _mm256_i32gather_epi32((const int*)w.data(), _mm256_srli_epi32(h, 5), 4);
            __m256i bit = _mm256_slli_epi32(_mm256_srlv_epi32(g, _mm256_and_si256(h, m31)), 31);
            u32 mm = (u32)_mm256_movemask_ps(_mm256_castsi256_ps(bit));
            while (mm) { unsigned long t; _BitScanForward(&t, mm); mm &= mm - 1; out[cnt++] = j + (int)t; }
        }
        if (j < n) {
            u32 tail[8] = {0, 0, 0, 0, 0, 0, 0, 0};
            for (int t = 0; j + t < n; t++) tail[t] = keys[j + t];
            __m256i k = _mm256_xor_si256(_mm256_loadu_si256((const __m256i*)tail), vx);
            __m256i h = _mm256_srl_epi32(_mm256_mullo_epi32(k, mul), sh);
            __m256i g = _mm256_i32gather_epi32((const int*)w.data(), _mm256_srli_epi32(h, 5), 4);
            __m256i bit = _mm256_slli_epi32(_mm256_srlv_epi32(g, _mm256_and_si256(h, m31)), 31);
            u32 mm = (u32)_mm256_movemask_ps(_mm256_castsi256_ps(bit)) & ((1u << (n - j)) - 1);
            while (mm) { unsigned long t; _BitScanForward(&t, mm); mm &= mm - 1; out[cnt++] = j + (int)t; }
        }
        return cnt;
    }
};
struct KeyMap {
    std::vector<u32> tk, tv; u32 shift;
    void init(size_t count) {
        int bits = 4; while (((size_t)1 << bits) < 2 * count + 8) bits++;
        tk.assign((size_t)1 << bits, 0); tv.assign((size_t)1 << bits, 0); shift = 32 - bits;
    }
    inline void ins(u32 k, u32 v) {
        u32 m = (u32)tk.size() - 1, i = (k * 2654435761u) >> shift;
        while (tk[i]) i = (i + 1) & m;
        tk[i] = k + 1; tv[i] = v;
    }
    inline int get(u32 k) const {
        u32 m = (u32)tk.size() - 1, i = (k * 2654435761u) >> shift;
        while (tk[i]) { if (tk[i] == k + 1) return (int)tv[i]; i = (i + 1) & m; }
        return -1;
    }
};

struct Res { u64 pool, heavy, h14, linesA, linesB, planesA, planesB, spaces, spacesB; };
struct Found { u32 gen[4]; };

struct Group { std::vector<u32> ent; std::vector<u64> entm; std::vector<Heavy> hv; u64 pool; bool done; };

static inline bool meets(const u64* a, const u64* b) {
    return !_mm256_testz_si256(_mm256_loadu_si256((const __m256i*)a), _mm256_loadu_si256((const __m256i*)b));
}
static inline void orin(u64* a, const u64* b) { a[0] |= b[0]; a[1] |= b[1]; a[2] |= b[2]; a[3] |= b[3]; }

struct Ctx {
    const Side* s;
    u8 val[16][256];                 // B_b(p, .), b in W_1
    u64 zm[16][4];                   // radical of b, punctured
    u64 radu[4];                     // their union
    u64 inX[256][4];                 // the set X_p
    u8 cls[256][256];                // the coset of X_p a byte lies in
    u64 T[256][32];                  // T[p][c]: the Q with (Q x, 0) in coset c
    std::vector<u8> radp, freep;     // W_1-radical points; the other points with x != 0 and y != 0
    int k4;                          // forms of rank 4 in W_1
    Group grp[36][16];
    u64 anomalies;
    // one branch
    KeySet pool; KeyMap hmap; Filter pf, hf;
    std::vector<int> buf, buf4;
    std::vector<u32> pkeys;                              // the pool as a list
    std::map<std::vector<u32>, std::vector<u32>> pcache; // a plane's fourth generators, by its seven forms
    std::vector<Heavy> hv;
    std::vector<Found> found;
    bool generic_lines;
    u64 tk[6], tq[4];

    void set_gen(int j, int q) { const u8* b = s->base[j]; const u8* pv = PVAL[q]; u8* v = val[1 << j]; for (int p = 0; p < 256; p++) v[p] = (u8)(b[p] ^ pv[p]); }
    void combine(int b) { const u8* a = val[b & (b - 1)]; const u8* c = val[b & -b]; u8* v = val[b]; for (int p = 0; p < 256; p++) v[p] = (u8)(a[p] ^ c[p]); }
    void zeros(int b) {
        const __m256i z = _mm256_setzero_si256();
        for (int i = 0; i < 8; i++) {
            u32 m = (u32)_mm256_movemask_epi8(_mm256_cmpeq_epi8(_mm256_loadu_si256((const __m256i*)(val[b] + 32 * i)), z));
            if (i & 1) zm[b][i >> 1] |= (u64)m << 32; else zm[b][i >> 1] = m;
        }
        zm[b][0] &= ~1ull;
    }
    // the forms b in [lo, hi): radicals off U_2 and disjoint from those of the forms below lo and each other
    bool level(int lo, int hi) {
        u64 acc[4] = {0, 0, 0, 0};
        for (int b = 1; b < lo; b++) orin(acc, zm[b]);
        for (int b = lo; b < hi; b++) {
            if (b & (b - 1)) combine(b);
            zeros(b);
            if (meets(zm[b], U2MASK) || meets(zm[b], acc)) return false;
            orin(acc, zm[b]);
        }
        return true;
    }
    bool load_P(u32 P, bool strict) {      // all of val and zm; returns validity
        memset(val[0], 0, 256);
        for (int j = 0; j < 4; j++) set_gen(j, P >> (6 * j) & 63);
        bool ok = true;
        u64 acc[4] = {0, 0, 0, 0};
        for (int b = 1; b < 16; b++) {
            if (b & (b - 1)) combine(b);
            zeros(b);
            if ((strict && meets(zm[b], U2MASK)) || meets(zm[b], acc)) ok = false;
            orin(acc, zm[b]);
        }
        return ok;
    }
    bool covered(int y, int z) const {
        for (int b = 1; b < 16; b <<= 1) if (par((val[b][16 * y] >> 4) & z)) return true;
        return false;
    }
    void prepare() {
        memset(radu, 0, sizeof radu); k4 = 0;
        for (int b = 1; b < 16; b++) {
            orin(radu, zm[b]);
            int n = pc64(zm[b][0]) + pc64(zm[b][1]) + pc64(zm[b][2]) + pc64(zm[b][3]);
            if (n == 15) k4++; else if (n != 3) { fprintf(stderr, "a radical of %d points\n", n); exit(3); }
        }
        radp.clear(); freep.clear();
        memset(inX, 0, sizeof inX);
        for (int p = 1; p < 256; p++) {
            for (int b = 0; b < 16; b++) { u8 v = val[b][p]; inX[p][v >> 6] |= 1ull << (v & 63); }
            bool rad = radu[p >> 6] >> (p & 63) & 1;
            if (rad) radp.push_back((u8)p); else if ((p & 15) && (p >> 4)) freep.push_back((u8)p);
            u8 xs[16]; int nx = 0; u8 mark[256]; memset(mark, 255, 256);
            for (int v = 0; v < 256; v++) if (inX[p][v >> 6] >> (v & 63) & 1) xs[nx++] = (u8)v;
            if (nx != (rad ? 8 : 16)) { fprintf(stderr, "X_p of %d elements at a %s point\n", nx, rad ? "radical" : "free"); exit(3); }
            int id = 0;
            for (int v = 0; v < 256; v++) if (mark[v] == 255) { for (int t = 0; t < nx; t++) mark[v ^ xs[t]] = (u8)id; id++; }
            memcpy(cls[p], mark, 256);
            for (int c = 0; c < 32; c++) T[p][c] = 0;
            int x = p & 15;
            for (int Q = 0; Q < 64; Q++) T[p][cls[p][ALTV[Q][x]]] |= 1ull << Q;
        }
        if ((int)radp.size() != 45 + 12 * k4) { fprintf(stderr, "radical points %d, k %d\n", (int)radp.size(), k4); exit(3); }
        for (int a = 0; a < 36; a++) for (int y = 1; y < 16; y++) grp[a][y].done = false;
    }
    void zset(u32 key, u64* z) const {     // Z of any form: the points p != 0 with B_f(p, .) in X_p
        u8 rows[8], v[256];
        int Q = key & 63, D = key >> 6 & 0xFFFF, A = key >> 22;
        for (int i = 0; i < 4; i++) rows[i] = (u8)(ALTROW[Q][i] | (D >> (4 * i) & 15) << 4);
        for (int l = 0; l < 4; l++) {
            u8 r = 0;
            for (int i = 0; i < 4; i++) if (D >> (4 * i + l) & 1) r |= (u8)(1 << i);
            rows[4 + l] = (u8)(r | ALTROW[A][l] << 4);
        }
        form_vals(rows, v);
        z[0] = z[1] = z[2] = z[3] = 0;
        for (int p = 1; p < 256; p++) if (inX[p][v[p] >> 6] >> (v[p] & 63) & 1) z[p >> 6] |= 1ull << (p & 63);
    }
    // the pool forms with A = A6[a] and kernel point y on U_2 (y in the radical of A), their heavy ones with Z
    void make_group(int a, int y) {
        Group& G = grp[a][y];
        G.ent.clear(); G.entm.clear(); G.hv.clear(); G.pool = 0; G.done = true;
        const int A = A6[a];
        u16 bad[16];                   // bad[y']: the nibbles d with (d, A y') in X_{y'}
        for (int yy = 1; yy < 16; yy++) {
            u16 m = 0; int hi = ALTV[A][yy] << 4, p = 16 * yy;
            for (int d = 0; d < 16; d++) { int v = d | hi; if (inX[p][v >> 6] >> (v & 63) & 1) m |= (u16)(1 << d); }
            bad[yy] = m;
        }
        const u8* pe = PERP[y];
        const int nr = (int)radp.size(), nf = (int)freep.size();
        u64 mk[256];
        for (int i0 = 0; i0 < 4096; i0++) {
            const u32 D = pe[i0 & 7] | pe[i0 >> 3 & 7] << 4 | pe[i0 >> 6 & 7] << 8 | pe[i0 >> 9 & 7] << 12;
            const u64 dy = DY[D], dx = DX[D];
            bool ok = true;
            for (int yy = 1; yy < 16 && ok; yy++) if (yy != y && (bad[yy] >> (dy >> (4 * yy) & 15) & 1)) ok = false;
            if (!ok) continue;
            u64 m = ~0ull;
            for (int i = 0; i < nr && m; i++) {
                int p = radp[i], x = p & 15, yy = p >> 4;
                int v = (int)(dy >> (4 * yy) & 15) | (int)((dx >> (4 * x) & 15) ^ ALTV[A][yy]) << 4;
                m &= ~T[p][cls[p][v]];
            }
            if (!m) continue;
            G.ent.push_back(D); G.entm.push_back(m); G.pool += pc64(m);
            u64 c0 = 0, c1 = 0, c2 = 0, c3 = 0, over = 0; int i = 0;
            for (; i < nf; i++) {
                int p = freep[i], x = p & 15, yy = p >> 4;
                int v = (int)(dy >> (4 * yy) & 15) | (int)((dx >> (4 * x) & 15) ^ ALTV[A][yy]) << 4;
                u64 h = T[p][cls[p][v]] & m, t;
                mk[i] = h;
                t = c0 & h; c0 ^= h; h = t;
                t = c1 & h; c1 ^= h; h = t;
                t = c2 & h; c2 ^= h; h = t;
                t = c3 & h; c3 ^= h; over |= t;
                if ((i & 15) == 15 && !(m & ~(over | (c3 & c2)))) break;
            }
            if (i < nf) continue;
            u64 hm = m & ~(over | (c3 & c2));      // at most 11 points beside the kernel point
            while (hm) {
                int Q = ctz64(hm); hm &= hm - 1;
                Heavy h; h.key = (u32)Q | D << 6 | (u32)A << 22;
                h.z[0] = h.z[1] = h.z[2] = h.z[3] = 0;
                int p = 16 * y, n = 1;
                h.z[p >> 6] |= 1ull << (p & 63);
                for (int t = 0; t < nf; t++) if (mk[t] >> Q & 1) { p = freep[t]; h.z[p >> 6] |= 1ull << (p & 63); n++; }
                if (n != 6 && n != 12) anomalies++;
                h.w14 = n <= 6;
                G.hv.push_back(h);
            }
        }
    }
    Group& group(int a, int y) { if (!grp[a][y].done) { u64 t = __rdtsc(); make_group(a, y); tk[0] += __rdtsc() - t; } return grp[a][y]; }

    void add_group(Group& G, int a) {
        for (size_t i = 0; i < G.ent.size(); i++) {
            u64 m = G.entm[i]; u32 base = G.ent[i] << 6 | (u32)A6[a] << 22;
            while (m) { u32 k = base | (u32)ctz64(m); pool.ins(k); pf.ins(k); pkeys.push_back(k); m &= m - 1; }
        }
        hv.insert(hv.end(), G.hv.begin(), G.hv.end());
    }
    // branch 0: A_2 = 0; branch r: A_2 of Alt_3 type at r
    Res branch(int r) {
        std::vector<std::pair<int, int>> gs;
        if (r == 0) for (int y = 1; y < 16; y++) gs.push_back({0, y});
        else {
            gs.push_back({0, r});
            for (int i = 0; i < 7; i++) { int a = FAM[r][i]; for (int t = 0; t < 3; t++) if (ARAD[a][t] != r) gs.push_back({a, ARAD[a][t]}); }
        }
        size_t n = 0;
        for (auto& g : gs) n += group(g.first, g.second).pool;
        u64 t0 = __rdtsc();
        pool.init(n); pf.init(22); hv.clear(); pkeys.clear();
        for (auto& g : gs) add_group(grp[g.first][g.second], g.first);
        tk[1] += __rdtsc() - t0;
        if (pool.n != n) { fprintf(stderr, "pool count\n"); exit(3); }
        return search();
    }

    bool seven(const Heavy& f, const Heavy& g, const Heavy& g2, u64* acc) const {
        acc[0] = f.z[0] | g.z[0] | g2.z[0]; acc[1] = f.z[1] | g.z[1] | g2.z[1];
        acc[2] = f.z[2] | g.z[2] | g2.z[2]; acc[3] = f.z[3] | g.z[3] | g2.z[3];
        u32 e[4] = {f.key ^ g.key, f.key ^ g2.key, g.key ^ g2.key, f.key ^ g.key ^ g2.key};
        for (int i = 0; i < 4; i++) { u64 z[4]; zset(e[i], z); if (meets(z, acc)) return false; orin(acc, z); }
        return true;
    }
    u64 fourth(u32 a, u32 b, u32 c, const u64* acc) {
        u32 pl[8] = {0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c};
        std::vector<u32> sig(pl + 1, pl + 8);
        std::sort(sig.begin(), sig.end());
        auto it = pcache.find(sig);
        if (it == pcache.end()) {
            std::vector<u32> gens;
            buf4.resize(pkeys.size() + 8);
            int np = pf.scan(pkeys.data(), (int)pkeys.size(), pl[1], buf4.data());
            for (int i = 0; i < np; i++) {
                u32 f = pkeys[buf4[i]]; bool ok = true;
                for (int t = 1; t < 8 && ok; t++) ok = f != pl[t] && pool.has(f ^ pl[t]);
                if (!ok) continue;
                u64 a2[4] = {acc[0], acc[1], acc[2], acc[3]};
                for (int t = 0; t < 8 && ok; t++) { u64 z[4]; zset(f ^ pl[t], z); if (meets(z, a2)) ok = false; else orin(a2, z); }
                if (ok) gens.push_back(f);
            }
            it = pcache.insert({sig, gens}).first;
        }
        for (u32 f : it->second) { Found F; F.gen[0] = a; F.gen[1] = b; F.gen[2] = c; F.gen[3] = f; found.push_back(F); }
        return it->second.size();
    }
    Res search() {
        Res R; memset(&R, 0, sizeof R);
        pcache.clear();
        const int n = (int)hv.size();
        R.pool = pool.n; R.heavy = n;
        hmap.init(n); hf.init(18);
        std::vector<int> h12;
        std::vector<u32> hkeys(n), nkeys;
        buf.resize(n + 8);
        for (int i = 0; i < n; i++) { hmap.ins(hv[i].key, i); hkeys[i] = hv[i].key; if (hv[i].w14) R.h14++; else { h12.push_back(i); hf.ins(hv[i].key); } }
        u64 acc[4];
        u64 t0 = __rdtsc();
        // (A)
        std::vector<int> near;
        for (int i = 0; i < n; i++) if (hv[i].w14) {
            const Heavy& f = hv[i];
            near.clear(); nkeys.clear();
            u64 q0 = __rdtsc();
            int cnt = pf.scan(hkeys.data(), n, f.key, buf.data());
            for (int t = 0; t < cnt; t++) {
                int j = buf[t];
                if (j != i && !meets(f.z, hv[j].z) && pool.has(f.key ^ hv[j].key)) { near.push_back(j); nkeys.push_back(hv[j].key); }
            }
            R.linesA += near.size();
            tq[0] += __rdtsc() - q0;
            const int nn = (int)near.size();
            for (int a = 0; a + 1 < nn; a++) {
                const Heavy& g = hv[near[a]];
                cnt = pf.scan(nkeys.data() + a + 1, nn - a - 1, g.key, buf.data());
                for (int t = 0; t < cnt; t++) {
                    const Heavy& g2 = hv[near[a + 1 + buf[t]]];
                    if ((g.key ^ g2.key) == f.key || meets(g.z, g2.z)) continue;
                    if (!pool.has(g.key ^ g2.key) || !pool.has(f.key ^ g.key ^ g2.key)) continue;
                    u64 q1 = __rdtsc();
                    tq[2]++;
                    if (seven(f, g, g2, acc)) { R.planesA++; R.spaces += fourth(f.key, g.key, g2.key, acc); }
                    tq[1] += __rdtsc() - q1;
                }
            }
        }
        tk[2] += __rdtsc() - t0; t0 = __rdtsc();
        // (B): lines of three forms of weight 12 with disjoint Z, then two lines through a point
        const int m = (int)h12.size();
        std::vector<std::vector<int>> thr(n);
        if (generic_lines) {
            for (int a = 0; a < m; a++) for (int b = a + 1; b < m; b++) {
                const Heavy& f = hv[h12[a]]; const Heavy& g = hv[h12[b]];
                if (meets(f.z, g.z)) continue;
                int c = hmap.get(f.key ^ g.key);
                if (c <= h12[b] || hv[c].w14) continue;
                if (meets(hv[c].z, f.z) || meets(hv[c].z, g.z)) continue;
                R.linesB++;
                thr[h12[a]].push_back(h12[b]); thr[h12[b]].push_back(h12[a]); thr[c].push_back(h12[a]);
            }
        } else lines_by_kernel(h12, thr, R);
        tk[3] += __rdtsc() - t0; t0 = __rdtsc();
        for (int i = 0; i < n; i++) {
            const std::vector<int>& t = thr[i];
            for (size_t a = 0; a < t.size(); a++) for (size_t b = a + 1; b < t.size(); b++) {
                const Heavy& f = hv[i]; const Heavy& g = hv[t[a]]; const Heavy& g2 = hv[t[b]];
                if (!pool.has(g.key ^ g2.key) || !pool.has(f.key ^ g.key ^ g2.key)) continue;
                if (meets(g.z, g2.z)) continue;
                if (seven(f, g, g2, acc)) { R.planesB++; u64 k = fourth(f.key, g.key, g2.key, acc); R.spaces += k; R.spacesB += k; }
            }
        }
        tk[4] += __rdtsc() - t0;
        return R;
    }
    // the same lines, found through the kernel points: three forms f + g = h of a pool have three different kernel
    // points y_f, y_g, y_h on U_2, and D_f y_h = D_g y_h.  For each line the pair with the two smaller kernel points
    // is taken, and the forms with a given kernel point are sorted by the nibble D y_h.
    void lines_by_kernel(const std::vector<int>& h12, std::vector<std::vector<int>>& thr, Res& R) {
        struct Cls { int A; std::vector<int> idx; };
        std::vector<Cls> by[16];
        std::vector<u64> dyv(hv.size());
        std::vector<u8> kerv(hv.size());
        for (int i : h12) {
            u32 key = hv[i].key; u32 D = key >> 6 & 0xFFFF; int A = key >> 22;
            u64 dy = DY[D]; int ker = 0, nk = 0;
            for (int y = 1; y < 16; y++) if ((dy >> (4 * y) & 15) == 0 && ALTV[A][y] == 0) { ker = y; nk++; }
            if (nk != 1) { fprintf(stderr, "a pool form with %d kernel points\n", nk); exit(3); }
            dyv[i] = dy; kerv[i] = (u8)ker;
            size_t t = 0;
            while (t < by[ker].size() && by[ker][t].A != A) t++;
            if (t == by[ker].size()) { Cls c; c.A = A; by[ker].push_back(c); }
            by[ker][t].idx.push_back(i);
        }
        std::vector<int> bucket[16];
        std::vector<u32> bkey[16];
        for (int y3 = 3; y3 < 16; y3++) for (int y1 = 1; y1 < y3; y1++) for (const Cls& cf : by[y1]) {
            for (int d = 0; d < 16; d++) { bucket[d].clear(); bkey[d].clear(); }
            for (int i : cf.idx) { int d = dyv[i] >> (4 * y3) & 15; bucket[d].push_back(i); bkey[d].push_back(hv[i].key); }
            for (int y2 = y1 + 1; y2 < y3; y2++) for (const Cls& cg : by[y2]) {
                if (ALTV[cf.A ^ cg.A][y3]) continue;          // y_3 is in the radical of A_f + A_g
                for (int j : cg.idx) {
                    const Heavy& g = hv[j];
                    const int d = dyv[j] >> (4 * y3) & 15;
                    const int cnt = hf.scan(bkey[d].data(), (int)bkey[d].size(), g.key, buf.data());
                    for (int t = 0; t < cnt; t++) {
                        const int i = bucket[d][buf[t]];
                        const Heavy& f = hv[i];
                        if (meets(f.z, g.z)) continue;
                        int c = hmap.get(f.key ^ g.key);
                        if (c < 0 || hv[c].w14 || kerv[c] != y3) continue;
                        if (meets(hv[c].z, f.z) || meets(hv[c].z, g.z)) continue;
                        R.linesB++;
                        thr[i].push_back(j); thr[j].push_back(i); thr[c].push_back(i);
                    }
                }
            }
        }
    }
};

// which branches a valid P has: bit 0 for A_2 = 0 (every two-space covered), bit r for Alt_3 at r
static u32 branches_of(const Ctx& c) {
    bool cov[16][16];
    for (int y = 1; y < 16; y++) for (int z = 1; z < 16; z++) cov[y][z] = y != z && c.covered(y, z);
    u32 m = 0; bool all = true;
    for (int r = 1; r < 16; r++) {
        bool t = true;
        for (int z = 1; z < 16; z++) if (z != r && !cov[r][z]) t = false;
        if (t) m |= 1u << r; else all = false;
    }
    if (all) m |= 1;
    if (!c.s->alt3) m &= 1;
    return m;
}
static bool is_rep(const Side& s, u32 P) {
    for (const Aut& a : s.auts) if (image(a, P) < P) return false;
    return true;
}
static const Side* side_of(int cls) {
    for (const Side& s : SIDES) if (s.cls == cls) return &s;
    fprintf(stderr, "class %d is not one of the 18\n", cls); exit(2);
}

static void print_res(const char* name, int r, const Res& R) {
    printf("  branch %s%d: pool %llu heavy %llu h14 %llu linesA %llu linesB %llu planesA %llu planesB %llu spaces %llu\n", name, r,
           (unsigned long long)R.pool, (unsigned long long)R.heavy, (unsigned long long)R.h14, (unsigned long long)R.linesA,
           (unsigned long long)R.linesB, (unsigned long long)R.planesA, (unsigned long long)R.planesB, (unsigned long long)R.spaces);
}

static int mode_one(int cls, u32 P, bool generic, Ctx& c) {
    c.s = side_of(cls); c.generic_lines = generic; c.anomalies = 0;
    if (!c.load_P(P, true)) { printf("class %d P %u: not valid\n", cls, P); return 1; }
    u32 br = branches_of(c);
    c.prepare();
    printf("class %d P %u k %d branches %x\n", cls, P, c.k4, br);
    for (int r = 0; r < 16; r++) if (br >> r & 1) { Res R = c.branch(r); print_res(r ? "r=" : "A2=", r, R); }
    if (c.anomalies) printf("  ANOMALIES %llu\n", (unsigned long long)c.anomalies);
    return 0;
}

// ---------------------------------------------------------------- the run
struct Tot { u64 nP, nBr; Res R; };
static void add(Tot& t, const Res& R) {
    t.nBr++; t.R.pool += R.pool; t.R.heavy += R.heavy; t.R.h14 += R.h14; t.R.linesA += R.linesA; t.R.linesB += R.linesB;
    t.R.planesA += R.planesA; t.R.planesB += R.planesB; t.R.spaces += R.spaces;
}
static std::mutex OUTMX;

static void do_piece(Ctx& c, const Side& s, int p0, int p1, bool count_only, FILE* out, const char* foundpath) {
    auto t0 = std::chrono::steady_clock::now();
    c.s = &s; c.anomalies = 0;
    u64 valid = 0, reps = 0, gold = 0, any = 0;
    Tot Z, Rr; memset(&Z, 0, sizeof Z); memset(&Rr, 0, sizeof Rr);
    memset(c.val[0], 0, 256);
    c.set_gen(0, p0); c.set_gen(1, p1);
    if (c.level(1, 4)) for (int p2 = 0; p2 < 64; p2++) {
        c.set_gen(2, p2);
        if (!c.level(4, 8)) continue;
        for (int p3 = 0; p3 < 64; p3++) {
            c.set_gen(3, p3);
            if (!c.level(8, 16)) continue;
            valid++;
            u32 P = (u32)p0 | (u32)p1 << 6 | (u32)p2 << 12 | (u32)p3 << 18;
            u32 br = branches_of(c);
            if (br & 1) gold++;
            if (br) any++;
            if (!is_rep(s, P)) continue;
            reps++;
            if (!br) continue;
            if (br & 1) Z.nP++;
            if (br >> 1) Rr.nP++;
            if (count_only) { Z.nBr += br & 1; Rr.nBr += pc64(br >> 1); continue; }
            c.prepare();
            for (int r = 0; r < 16; r++) if (br >> r & 1) {
                c.found.clear();
                Res R = c.branch(r);
                add(r ? Rr : Z, R);
                if (R.spaces) {
                    std::lock_guard<std::mutex> lk(OUTMX);
                    FILE* f = fopen(foundpath, "a");
                    for (const Found& F : c.found) fprintf(f, "class %d P %u branch %d gens %u %u %u %u\n", s.cls, P, r, F.gen[0], F.gen[1], F.gen[2], F.gen[3]);
                    fclose(f);
                }
            }
        }
    }
    double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    std::lock_guard<std::mutex> lk(OUTMX);
    fprintf(out, "piece %d %d %d valid %llu any %llu gold %llu reps %llu", s.cls, p0, p1, (unsigned long long)valid, (unsigned long long)any, (unsigned long long)gold, (unsigned long long)reps);
    const Tot* ts[2] = {&Z, &Rr};
    for (int i = 0; i < 2; i++) {
        const Tot& t = *ts[i];
        fprintf(out, " %s %llu %llu %llu %llu %llu %llu %llu %llu %llu %llu", i ? "R" : "Z", (unsigned long long)t.nP, (unsigned long long)t.nBr,
                (unsigned long long)t.R.pool, (unsigned long long)t.R.heavy, (unsigned long long)t.R.h14, (unsigned long long)t.R.linesA,
                (unsigned long long)t.R.linesB, (unsigned long long)t.R.planesA, (unsigned long long)t.R.planesB, (unsigned long long)t.R.spaces);
    }
    fprintf(out, " anom %llu ms %.0f end\n", (unsigned long long)c.anomalies, ms);
    fflush(out);
}

static int mode_run(const char* outpath, int threads, bool count_only, const std::vector<int>& classes) {
    std::vector<int> todo;            // cls << 12 | p0 << 6 | p1
    std::set<int> done;
    if (FILE* f = fopen(outpath, "r")) {
        char line[1024];
        while (fgets(line, sizeof line, f)) {
            int a, b, c2; size_t L = strlen(line);
            if (L > 5 && !strcmp(line + L - 5, " end\n") && sscanf(line, "piece %d %d %d", &a, &b, &c2) == 3) done.insert(a << 12 | b << 6 | c2);
        }
        fclose(f);
    }
    for (const Side& s : SIDES) {
        if (!classes.empty() && std::find(classes.begin(), classes.end(), s.cls) == classes.end()) continue;
        for (int i = 0; i < 4096; i++) if (!done.count(s.cls << 12 | i)) todo.push_back(s.cls << 12 | i);
    }
    fprintf(stderr, "%d pieces done, %d to do\n", (int)done.size(), (int)todo.size());
    FILE* out = fopen(outpath, "a");
    std::string fp = std::string(outpath) + ".found";
    std::atomic<size_t> next(0);
    std::vector<std::thread> th;
    for (int t = 0; t < threads; t++) th.emplace_back([&]() {
        Ctx* c = new Ctx(); c->generic_lines = false; memset(c->tk, 0, sizeof c->tk); memset(c->tq, 0, sizeof c->tq);
        for (;;) {
            size_t i = next.fetch_add(1);
            if (i >= todo.size()) break;
            int id = todo[i];
            do_piece(*c, *side_of(id >> 12), id >> 6 & 63, id & 63, count_only, out, fp.c_str());
        }
        delete c;
    });
    for (auto& t : th) t.join();
    fclose(out);
    return 0;
}

static int mode_sample(int cls, int N, u32 seed, bool generic, int kmin) {
    const Side& s = *side_of(cls);
    Ctx* c = new Ctx(); c->s = &s; c->generic_lines = generic; c->anomalies = 0; memset(c->tk, 0, sizeof c->tk); memset(c->tq, 0, sizeof c->tq);
    u64 st = seed * 0x9E3779B97F4A7C15ull + 12345;
    int got = 0; double total = 0; int nbr = 0;
    while (got < N) {
        st ^= st << 13; st ^= st >> 7; st ^= st << 17;
        u32 P = (u32)(st >> 20) & 0xFFFFFF;
        if (!c->load_P(P, true)) continue;
        u32 br = branches_of(*c);
        if (!br) continue;
        { int k = 0; for (int b = 1; b < 16; b++) if (pc64(c->zm[b][0]) + pc64(c->zm[b][1]) + pc64(c->zm[b][2]) + pc64(c->zm[b][3]) == 15) k++; if (k < kmin) continue; }
        const u32 P0 = P;
        for (const Aut& a : s.auts) { u32 q = image(a, P); if (q < P) P = q; }
        if (!c->load_P(P, true) || branches_of(*c) == 0) { fprintf(stderr, "the least image of a valid P is not valid\n"); return 3; }
        br = branches_of(*c);
        auto t0 = std::chrono::steady_clock::now();
        c->prepare();
        printf("class %d P %u k %d branches %x from %u\n", cls, P, c->k4, br, P0);
        for (int r = 0; r < 16; r++) if (br >> r & 1) { Res R = c->branch(r); print_res(r ? "r=" : "A2=", r, R); nbr++; }
        double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
        printf("  time %.1f ms\n", ms);
        total += ms; got++;
    }
    { u64 t = 0; for (int i = 0; i < 5; i++) t += c->tk[i]; printf("  share of time: groups %.2f pool %.2f A %.2f lines %.2f planesB %.2f\n", (double)c->tk[0] / t, (double)c->tk[1] / t, (double)c->tk[2] / t, (double)c->tk[3] / t, (double)c->tk[4] / t); }
    printf("  A: partners %.2f planes %.2f of all, seven called %llu\n", (double)c->tq[0] / (c->tk[0]+c->tk[1]+c->tk[2]+c->tk[3]+c->tk[4]), (double)c->tq[1] / (c->tk[0]+c->tk[1]+c->tk[2]+c->tk[3]+c->tk[4]), (unsigned long long)c->tq[2]);
    printf("class %d: %d P, %d branches, %.1f ms per P, %.2f ms per branch, anomalies %llu\n", cls, got, nbr, total / got, total / nbr, (unsigned long long)c->anomalies);
    return 0;
}

// ---------------------------------------------------------------- the known functions
// FILE: one function per line: name, 16 hex bytes fs, P, m, then m keys (the first four the real second side)
static int mode_relaxed(const char* path) {
    FILE* f = fopen(path, "r");
    if (!f) return 2;
    static char line[1 << 16];
    Ctx* c = new Ctx(); memset(c->tk, 0, sizeof c->tk); memset(c->tq, 0, sizeof c->tq);
    int bad = 0;
    while (fgets(line, sizeof line, f)) {
        char name[128], hex[64]; u32 P; int m, off = 0;
        if (sscanf(line, "%127s %40s %u %d%n", name, hex, &P, &m, &off) != 4) continue;
        std::vector<u32> basis;
        char* q = line + off;
        for (int i = 0; i < m; i++) basis.push_back((u32)strtoul(q, &q, 10));
        Side s; s.cls = -1; s.alt3 = false;
        for (int i = 0; i < 16; i++) { unsigned v; sscanf(hex + 2 * i, "%2x", &v); s.fs[i / 4][i % 4] = (u8)v; }
        for (int j = 0; j < 4; j++) { u8 rows[8]; side_rows(s, j, 0, rows); form_vals(rows, s.base[j]); }
        c->s = &s; c->generic_lines = true; c->anomalies = 0;
        if (!c->load_P(P, false)) { printf("%s: the radicals of W_1 meet\n", name); bad++; continue; }
        // prepare, without the U_2 conditions
        memset(c->radu, 0, sizeof c->radu);
        for (int b = 1; b < 16; b++) orin(c->radu, c->zm[b]);
        memset(c->inX, 0, sizeof c->inX);
        for (int p = 1; p < 256; p++) for (int b = 0; b < 16; b++) { u8 v = c->val[b][p]; c->inX[p][v >> 6] |= 1ull << (v & 63); }
        std::vector<u32> keys(1, 0);
        for (u32 b : basis) { size_t n = keys.size(); for (size_t i = 0; i < n; i++) keys.push_back(keys[i] ^ b); }
        c->pool.init(keys.size()); c->pf.init(22); c->hv.clear(); c->found.clear(); c->pkeys.clear();
        u64 hist[8] = {0};
        for (u32 key : keys) {
            u64 z[4]; c->zset(key, z);
            if (meets(z, c->radu)) continue;
            c->pool.ins(key); c->pf.ins(key); c->pkeys.push_back(key);
            int n = pc64(z[0]) + pc64(z[1]) + pc64(z[2]) + pc64(z[3]);
            if (n % 6) c->anomalies++;
            if (n <= 12) { Heavy h; h.key = key; h.w14 = n <= 6; memcpy(h.z, z, 32); c->hv.push_back(h); hist[n / 6]++; }
        }
        Res R = c->search();
        // the distinct 4-spaces found
        std::set<std::vector<u32>> spaces;
        for (const Found& F : c->found) {
            std::vector<u32> sp(1, 0);
            for (int i = 0; i < 4; i++) { size_t n = sp.size(); for (size_t t = 0; t < n; t++) sp.push_back(sp[t] ^ F.gen[i]); }
            std::sort(sp.begin(), sp.end()); spaces.insert(sp);
        }
        std::vector<u32> real(1, 0);
        for (int i = 0; i < 4; i++) { size_t n = real.size(); for (size_t t = 0; t < n; t++) real.push_back(real[t] ^ basis[i]); }
        std::sort(real.begin(), real.end());
        bool has = spaces.count(real) > 0;
        if (!has) bad++;
        printf("%s: pool %llu heavy %llu (Z empty %llu, 6 points %llu, 12 points %llu) linesA %llu linesB %llu planesA %llu planesB %llu spaces %llu (%llu from planes of case B), distinct %d, the real second side %s, odd weights %llu\n",
               name, (unsigned long long)R.pool, (unsigned long long)R.heavy, (unsigned long long)hist[0], (unsigned long long)hist[1], (unsigned long long)hist[2],
               (unsigned long long)R.linesA, (unsigned long long)R.linesB, (unsigned long long)R.planesA, (unsigned long long)R.planesB,
               (unsigned long long)R.spaces, (unsigned long long)R.spacesB, (int)spaces.size(), has ? "FOUND" : "MISSED", (unsigned long long)c->anomalies);
        fflush(stdout);
    }
    fclose(f);
    return bad ? 1 : 0;
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "see the head of the source\n"); return 2; }
    init_tables();
    std::string mode = argv[1];
    if (mode == "relaxed") return mode_relaxed(argv[2]);
    load_sides(argv[2]);
    if (mode == "auts") {
        for (const Side& s : SIDES) printf("class %d %s automorphisms %d (file %d) r1 %d u1 linear %d\n", s.cls, s.alt3 ? "alt3" : "zero", (int)s.auts.size(), s.autfile, s.r1,
                                           (int)[&]() { for (int b = 1; b < 16; b++) if ((b & (b - 1)) && s.u1[b] != (s.u1[b & (b - 1)] ^ s.u1[b & -b])) return 0; return 1; }());
        return 0;
    }
    if (mode == "one") { Ctx* c = new Ctx(); memset(c->tk, 0, sizeof c->tk); memset(c->tq, 0, sizeof c->tq); return mode_one(atoi(argv[3]), (u32)strtoul(argv[4], 0, 10), argc > 5, *c); }
    if (mode == "sample") return mode_sample(atoi(argv[3]), atoi(argv[4]), (u32)atoi(argv[5]), argc > 6 && !strcmp(argv[6], "generic"), argc > 7 ? atoi(argv[7]) : 0);
    if (mode == "run") {
        bool count_only = false; std::vector<int> classes;
        for (int i = 5; i < argc; i++) { if (!strcmp(argv[i], "count")) count_only = true; else classes.push_back(atoi(argv[i])); }
        return mode_run(argv[3], atoi(argv[4]), count_only, classes);
    }
    return 2;
}
