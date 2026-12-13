// shittu_dim6_enum: every subspace of Alt_n(F_2) that contains one fixed form A0 of rank r and in which every nonzero
// form has rank exactly r, each subspace exactly once, level by level up to dimension dmax. No symmetry is used.
//
//   shittu_dim6_enum N R DMAX [OUTFILE]      (N <= 6; R = 2, 4 or 6; A0 = e0^e1 [+ e2^e3 [+ e4^e5]])
//
// For Shittu's Proposition 5.1 the case is N = 6, R = 4, DMAX = 6: since GL_6(F_2) is transitive on the alternating
// forms of rank four, every six-dimensional constant-rank-four subspace of Alt_6(F_2) is congruent to one that
// contains A0 = e0^e1 + e2^e3, and those are what this program lists.
//
// A form is a mask over the pairs i < j in lexicographic order ((0,1) is bit 0), the paper's encoding.
//
// How each subspace is met exactly once. Change coordinates on the space of forms by the linear involution
// psi(g) = g ^ ((g & 1) ? A0 ^ 1 : 0), so that psi(1) = A0; in g-coordinates the subspaces wanted are those containing
// the vector 1. A subspace K has exactly one basis whose members have distinct leading (highest) bits and are zero at
// each other's leading bit (the reduced echelon basis); for K containing 1 it is 1, g_1, ..., g_k with leading bits
// 0 < p_1 < ... < p_k. The search adds g_1, g_2, ... in that order, and every prefix spans a constant-rank subspace
// because the property is inherited by subspaces. So the nodes at depth k are exactly the constant-rank subspaces of
// dimension k through A0, once each.
//
// What is kept at a node K: R(K), the nonzero vectors w that are zero at every leading bit of K (one per coset of K)
// and whose whole coset w + K has rank r. Then |R(K)| is the number of constant-rank subspaces of one more dimension
// that contain K, and for a child K' = K + <g> (g in R(K), leading bit p above the last one)
//     R(K') = { w in R(K) : bit p of w is 0, and w ^ g in R(K) },
// since the coset w + K' is the union of w + K and (w ^ g) + K.
//
// The count checked two ways: summing |R(K)| over the nodes of depth k counts the pairs K < K' (dimensions k, k + 1,
// both through A0, K' constant rank) from below; from above it is (2^k - 1) times the number of nodes of depth k + 1,
// as K' has 2^k - 1 hyperplanes through A0. The two must be equal at every level, and they would not be if the
// echelon order lost or repeated a subspace.
//
// Claude Opus 5.5, 2026-12-08, for Rowen.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>

static int n, r, dmax, NB;
static int pairidx[8][8];
static uint8_t ok[1 << 15];             // in g-coordinates: psi(g) has rank r
static uint16_t A0;
static uint64_t cnt[9], extsum[9];
static uint32_t stamp[9][1 << 15], cur[9];
static std::vector<uint16_t> R[9];
static uint16_t basis[9];
static FILE *out = nullptr;

static int form_rank(int f) {
    unsigned row[8];
    for (int i = 0; i < n; i++) row[i] = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
            if (f >> pairidx[i][j] & 1) { row[i] |= 1u << j; row[j] |= 1u << i; }
    int rank = 0;
    for (int c = 0; c < n; c++) {
        int p = -1;
        for (int i = rank; i < n; i++) if (row[i] >> c & 1) { p = i; break; }
        if (p < 0) continue;
        unsigned t = row[p]; row[p] = row[rank]; row[rank] = t;
        for (int i = 0; i < n; i++) if (i != rank && (row[i] >> c & 1)) row[i] ^= row[rank];
        rank++;
    }
    return rank;
}

static inline uint16_t psi(uint16_t g) { return (g & 1) ? (uint16_t)(g ^ (A0 ^ 1)) : g; }

static inline int msb(unsigned v) { int p = -1; while (v) { v >>= 1; p++; } return p; }

static void node(int k, int lastpiv) {
    std::vector<uint16_t> &Rk = R[k];
    cnt[k]++;
    extsum[k] += Rk.size();
    if (k == dmax) {
        if (out) {
            for (int i = 1; i <= k; i++) fprintf(out, i == 1 ? "%04x" : " %04x", psi(basis[i]));
            fprintf(out, "\n");
        }
        return;
    }
    uint32_t id = ++cur[k];
    for (uint16_t w : Rk) stamp[k][w] = id;
    std::vector<uint16_t> &Rn = R[k + 1];
    for (size_t a = 0; a < Rk.size(); a++) {
        uint16_t g = Rk[a];
        int p = msb(g);
        if (p <= lastpiv) continue;
        Rn.clear();
        for (uint16_t w : Rk)
            if (!(w >> p & 1) && stamp[k][w ^ g] == id) Rn.push_back(w);
        basis[k + 1] = g;
        node(k + 1, p);
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: shittu_dim6_enum N R DMAX [OUTFILE]\n"); return 2; }
    n = atoi(argv[1]); r = atoi(argv[2]); dmax = atoi(argv[3]);
    if (n < 2 || n > 6 || (r != 2 && r != 4 && r != 6) || r > n || dmax < 1 || dmax > 8) { fprintf(stderr, "bad arguments\n"); return 2; }
    if (argc > 4) { out = fopen(argv[4], "w"); if (!out) { fprintf(stderr, "cannot write %s\n", argv[4]); return 2; } }
    NB = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) pairidx[i][j] = pairidx[j][i] = NB++;
    A0 = 0;
    for (int t = 0; t < r / 2; t++) A0 |= (uint16_t)(1u << pairidx[2 * t][2 * t + 1]);
    uint64_t byrank[8] = {0};
    for (int f = 0; f < (1 << NB); f++) byrank[form_rank(f)]++;
    printf("n = %d: forms by rank:", n);
    for (int q = 0; q <= n; q += 2) printf(" rank %d: %llu;", q, (unsigned long long)byrank[q]);
    printf("\nA0 = %04x (rank %d), target rank %d, up to dimension %d\n", A0, form_rank(A0), r, dmax);
    if (form_rank(A0) != r) { fprintf(stderr, "A0 has the wrong rank\n"); return 1; }
    for (int g = 0; g < (1 << NB); g++) ok[g] = (form_rank(psi((uint16_t)g)) == r);
    R[1].clear();
    for (int g = 2; g < (1 << NB); g += 2)          // bit 0 clear: one representative per coset of <A0>
        if (ok[g] && ok[g ^ 1]) R[1].push_back((uint16_t)g);
    basis[1] = 1;
    node(1, 0);
    bool good = true;
    for (int k = 1; k <= dmax; k++) {
        printf("dimension %d: %llu subspaces through A0; extensions summed: %llu", k, (unsigned long long)cnt[k],
               (unsigned long long)extsum[k]);
        if (k < dmax) {
            uint64_t above = ((1ull << k) - 1) * cnt[k + 1];
            printf("; (2^%d - 1) x [dimension %d] = %llu: %s", k, k + 1, (unsigned long long)above,
                   above == extsum[k] ? "equal" : "DIFFERENT");
            if (above != extsum[k]) good = false;
        }
        printf("\n");
    }
    printf("%s\n", good ? "two-way counts agree at every level" : "TWO-WAY COUNTS DISAGREE");
    if (out) fclose(out);
    return good ? 0 : 1;
}
