// Own reimplementation (not the paper's code) of the profile (5,3,0) test of Shittu's Prop. 6.4,
// with one extra parameter the paper's programs fix to zero: the lift of the first-side mixed columns,
// c_j -> c_j + A_1(.) v_j  (v_j in U_1), i.e. which complement of U_1 is taken to be U_2.
//
// Objects. U_1 = F_2^5, W_1 = F_2^5, U_2 = F_2^3, W_2 = F_2^3.
//   A_1(b) = sum_{i<4} b_i e0^e_{i+1} + b_4 (e1^e4 + e2^e3)                      (the star space V_B)
//   c_j(b) = L_j b + A_1(b) v_j  in U_1^*   (L_j: 25-bit code, row i = bits 5i..5i+4, as in the release)
//   D_x    = { (A_1(b) x, c_0(b)(x), c_1(b)(x), c_2(b)(x)) : b in W_1 }  in F_2^5 + F_2^3,   x in U_1 \ 0
//   Q      : W_2 x U_2 -> U_1^* bilinear with Q_w sigma(w) = 0 for a bijection sigma of the 7 nonzero vectors
//   test (5): for every w != 0 and x != 0:  (P_w x, Q_w^t x) not in D_x,   P : W_2 -> Alt_5 linear.
// Output per run: number of Q with all three basis lists nonempty, number of Q admitting a compatible P.
//
// usage: p530 L0 L1 L2 mode [args]
//   mode "one v0 v1 v2 [sigma1..sigma7]"   one lift
//   mode "rand N seed [sigma1..sigma7]"    N random lifts (lift 0 first)
//   mode "all first count [sigma1..7]"     lifts with index in [first, first+count), index = v0 | v1<<5 | v2<<10
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <intrin.h>

typedef uint64_t u64;
static inline int par(unsigned x) { return __popcnt(x) & 1; }

struct BS { u64 w[16]; };
static inline void bs_and(BS& a, const BS& b) { for (int i = 0; i < 16; i++) a.w[i] &= b.w[i]; }
static inline bool bs_any(const BS& a) { u64 o = 0; for (int i = 0; i < 16; i++) o |= a.w[i]; return o != 0; }
static inline bool bs_get(const BS& a, int i) { return (a.w[i >> 6] >> (i & 63)) & 1; }
static inline void bs_set(BS& a, int i) { a.w[i >> 6] |= 1ULL << (i & 63); }

static uint8_t A1[32][5];      // A1[b][i] = row i of A_1(b)
static uint8_t Prow[1024][5];  // rows of the alternating form with index m
static uint8_t Px[1024][32];   // Px[m][x] = P_m x

static void init_tables() {
    for (int b = 0; b < 32; b++) {
        uint8_t m[5] = {0, 0, 0, 0, 0};
        auto add = [&](int i, int j) { m[i] ^= 1 << j; m[j] ^= 1 << i; };
        for (int i = 0; i < 4; i++) if ((b >> i) & 1) add(0, i + 1);
        if ((b >> 4) & 1) { add(1, 4); add(2, 3); }
        memcpy(A1[b], m, 5);
    }
    int k = 0, pi[10], pj[10];
    for (int i = 0; i < 5; i++) for (int j = i + 1; j < 5; j++) { pi[k] = i; pj[k] = j; k++; }
    for (int m = 0; m < 1024; m++) {
        uint8_t r[5] = {0, 0, 0, 0, 0};
        for (int p = 0; p < 10; p++) if ((m >> p) & 1) { r[pi[p]] ^= 1 << pj[p]; r[pj[p]] ^= 1 << pi[p]; }
        memcpy(Prow[m], r, 5);
        for (int x = 0; x < 32; x++) { int o = 0; for (int i = 0; i < 5; i++) o |= par(r[i] & x) << i; Px[m][x] = (uint8_t)o; }
    }
}
static inline int applyA1(int b, int x) { int o = 0; for (int i = 0; i < 5; i++) o |= par(A1[b][i] & x) << i; return o; }
static inline int applyL(uint32_t L, int b) { int o = 0; for (int i = 0; i < 5; i++) o |= par((L >> (5 * i)) & 31 & b) << i; return o; }

struct Result { long long nonempty, withP; bool firstSideOk; };
static int g_show = 0;

// solution space, per output coordinate, of 3x3 bit matrices M (bit 3a+b = M[a][b], a = W_2 index, b = U_2 index)
// with sum_{a,b} w_a sigma(w)_b M[a][b] = 0 for all w
static std::vector<int> q_solutions(const int sigma[8]) {
    std::vector<int> sol;
    for (int m = 0; m < 512; m++) {
        bool ok = true;
        for (int w = 1; w < 8 && ok; w++) {
            int s = 0;
            for (int a = 0; a < 3; a++) if ((w >> a) & 1) for (int b = 0; b < 3; b++) if ((sigma[w] >> b) & 1) s ^= (m >> (3 * a + b)) & 1;
            if (s) ok = false;
        }
        if (ok) sol.push_back(m);
    }
    return sol;
}

static Result run(uint32_t L0, uint32_t L1, uint32_t L2, int v0, int v1, int v2, const std::vector<int>& sol, int nsolbits) {
    Result res = {0, 0, true};
    uint32_t L[3] = {L0, L1, L2}; int v[3] = {v0, v1, v2};
    int c[32][3];
    for (int b = 0; b < 32; b++) for (int j = 0; j < 3; j++) c[b][j] = applyL(L[j], b) ^ applyA1(b, v[j]);
    // first-side check: R_b meets U_1 in exactly one nonzero vector, distinct over b
    {
        int used[32]; memset(used, 0, sizeof used);
        for (int b = 1; b < 32; b++) {
            int cnt = 0, last = 0;
            for (int x = 1; x < 32; x++) {
                if (applyA1(b, x)) continue;
                if (par(c[b][0] & x) | par(c[b][1] & x) | par(c[b][2] & x)) continue;
                cnt++; last = x;
            }
            if (cnt != 1 || used[last]) res.firstSideOk = false; else used[last] = 1;
        }
    }
    // D_x as a 256-bit membership table
    static uint8_t inD[32][256];
    memset(inD, 0, sizeof inD);
    for (int x = 1; x < 32; x++) for (int b = 0; b < 32; b++) {
        int t = applyA1(b, x) | (par(c[b][0] & x) << 5) | (par(c[b][1] & x) << 6) | (par(c[b][2] & x) << 7);
        inD[x][t] = 1;
    }
    // okP[x][h]: set of P with (P x, h) not in D_x
    static BS okP[32][8];
    memset(okP, 0, sizeof okP);
    for (int x = 1; x < 32; x++) for (int h = 0; h < 8; h++) for (int m = 0; m < 1024; m++)
        if (!inD[x][Px[m][x] | (h << 5)]) bs_set(okP[x][h], m);

    // enumerate Q: for each of the 5 output coordinates i, a solution index; Q code = 5 digits base |sol|
    int ns = (int)sol.size();
    long long total = 1; for (int i = 0; i < 5; i++) total *= ns;
    std::vector<int> l1, l2, l4;
    for (long long qi = 0; qi < total; qi++) {
        int M[5]; { long long t = qi; for (int i = 0; i < 5; i++) { M[i] = sol[t % ns]; t /= ns; } }
        // h[w][x] = Q_w^t x in U_2^*: bit b = sum_i x_i * (sum_a w_a M_i[a][b])
        // A[w] = set of P in Alt_5 with (P x, Q_w^t x) outside D_x for every x != 0
        BS A[8];
        bool empty[8] = {false, false, false, false, false, false, false, false};
        static const int order[7] = {1, 2, 4, 3, 5, 6, 7};
        bool dead = false;
        for (int oi = 0; oi < 7; oi++) {
            int w = order[oi];
            if (oi >= 3 && dead) break;   // the three basis lists are always computed, for the count
            int col[5];                   // col[i] = (Q_w e_b)_i as a 3-bit vector over b
            for (int i = 0; i < 5; i++) { int o = 0; for (int a = 0; a < 3; a++) if ((w >> a) & 1) o ^= (M[i] >> (3 * a)) & 7; col[i] = o; }
            memset(&A[w], 0xff, sizeof(BS));
            for (int x = 1; x < 32; x++) {
                int h = 0; for (int i = 0; i < 5; i++) if ((x >> i) & 1) h ^= col[i];
                bs_and(A[w], okP[x][h]);
            }
            empty[w] = !bs_any(A[w]);
            if (empty[w]) dead = true;
        }
        if (!empty[1] && !empty[2] && !empty[4]) res.nonempty++;
        if (dead) continue;
        l1.clear(); l2.clear(); l4.clear();
        for (int m = 0; m < 1024; m++) { if (bs_get(A[1], m)) l1.push_back(m); if (bs_get(A[2], m)) l2.push_back(m); if (bs_get(A[4], m)) l4.push_back(m); }
        bool hit = false; long long ntrip = 0;
        for (size_t i = 0; i < l1.size() && (!hit || g_show); i++) for (size_t j = 0; j < l2.size() && (!hit || g_show); j++) {
            int p3 = l1[i] ^ l2[j]; if (!bs_get(A[3], p3)) continue;
            for (size_t k = 0; k < l4.size() && (!hit || g_show); k++) {
                int p4 = l4[k];
                if (bs_get(A[5], l1[i] ^ p4) && bs_get(A[6], l2[j] ^ p4) && bs_get(A[7], p3 ^ p4)) {
                    hit = true; ntrip++;
                    if (g_show && ntrip <= g_show) printf("  SURVIVOR Q(M_0..M_4)=(%d,%d,%d,%d,%d) P=(%d,%d,%d) lists %d,%d,%d\n", M[0], M[1], M[2], M[3], M[4], l1[i], l2[j], p4, (int)l1.size(), (int)l2.size(), (int)l4.size());
                }
            }
        }
        if (g_show && hit) printf("  Q(M_0..M_4)=(%d,%d,%d,%d,%d): %lld compatible P triples\n", M[0], M[1], M[2], M[3], M[4], ntrip);
        if (hit) res.withP++;
    }
    (void)nsolbits;
    return res;
}

int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage: p530 L0 L1 L2 mode ...\n"); return 2; }
    init_tables();
    uint32_t L0 = strtoul(argv[1], 0, 10), L1 = strtoul(argv[2], 0, 10), L2 = strtoul(argv[3], 0, 10);
    std::string mode = argv[4];
    int sigma[8] = {0, 1, 2, 3, 4, 5, 6, 7};
    int sigArg = (mode == "one" || mode == "show") ? 8 : 7;
    if (argc >= sigArg + 7) for (int i = 1; i < 8; i++) sigma[i] = atoi(argv[sigArg + i - 1]);
    std::vector<int> sol = q_solutions(sigma);
    printf("sigma = (%d,%d,%d,%d,%d,%d,%d), solutions per coordinate = %d, Q count = %lld\n",
           sigma[1], sigma[2], sigma[3], sigma[4], sigma[5], sigma[6], sigma[7], (int)sol.size(),
           (long long)sol.size() * sol.size() * sol.size() * sol.size() * sol.size());
    if (mode == "show") g_show = 3;
    if (mode == "one" || mode == "show") {
        int v0 = atoi(argv[5]), v1 = atoi(argv[6]), v2 = atoi(argv[7]);
        Result r = run(L0, L1, L2, v0, v1, v2, sol, 0);
        printf("lift (%d,%d,%d): first side ok %d | Q with basis lists nonempty %lld | Q with compatible P %lld\n", v0, v1, v2, r.firstSideOk, r.nonempty, r.withP);
    } else if (mode == "rand") {
        int N = atoi(argv[5]); unsigned seed = strtoul(argv[6], 0, 10);
        u64 s = seed * 2654435761ULL + 88172645463325252ULL;
        long long lifts = 0, liftsWithP = 0, firstBad = 0;
        for (int t = 0; t < N; t++) {
            int v0 = 0, v1 = 0, v2 = 0;
            if (t > 0) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; v0 = (s >> 10) & 31; v1 = (s >> 20) & 31; v2 = (s >> 30) & 31; }
            Result r = run(L0, L1, L2, v0, v1, v2, sol, 0);
            lifts++; if (r.withP) liftsWithP++; if (!r.firstSideOk) firstBad++;
            printf("lift (%2d,%2d,%2d): first side ok %d | nonempty %lld | with P %lld\n", v0, v1, v2, r.firstSideOk, r.nonempty, r.withP);
            fflush(stdout);
        }
        printf("TOTAL lifts %lld, lifts with a surviving (Q,P) %lld, first-side failures %lld\n", lifts, liftsWithP, firstBad);
    } else if (mode == "all") {
        int first = atoi(argv[5]), count = atoi(argv[6]);
        long long lifts = 0, liftsWithP = 0, sumP = 0;
        for (int id = first; id < first + count && id < 32768; id++) {
            Result r = run(L0, L1, L2, id & 31, (id >> 5) & 31, (id >> 10) & 31, sol, 0);
            lifts++; sumP += r.withP;
            if (r.withP) { liftsWithP++; printf("SURVIVOR lift index %d (%d,%d,%d): Q with P %lld\n", id, id & 31, (id >> 5) & 31, (id >> 10) & 31, r.withP); fflush(stdout); }
        }
        printf("TOTAL lifts %lld, lifts with a surviving (Q,P) %lld, sum of surviving Q %lld\n", lifts, liftsWithP, sumP);
    }
    return 0;
}
