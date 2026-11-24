// t64_calib: Bellini's three search strategies for type 64 (ePrint 2026/2889, Sec. VII-B), run one size down, in
// dimension 8, where the canonical triplicates are classified (28 classes, apn10/type64.md). Which classes does each
// strategy find? A found function is named by its ortho-derivative's differential spectrum (ODS), which takes 28
// distinct values on the 28 classes, so in dimension 8 it is a complete invariant of canonical triplicates; a
// spectrum outside the 28 would contradict the classification and is printed.
// Modes:
//   sparse <b> <field bits 2|4|8> <tmin> <tmax> <odds file>
//          x^b + sum_k c_k x^(e_k): every set of t (tmin..tmax) exponents e_k among the 15 others of the form
//          2^i + 2^j (j - i odd), every tuple of nonzero c_k in F_(2^bits)
//   random <N> <seed> <odds file>
//          N polynomials, each with 2..14 of the 16 exponents (uniform), coefficients uniform in the nonzero
//          elements of F_4, F_16 or F_256 (each a third of the time)
//   switch <S file> <odds file>
//          for each space V (t64_solve's S lines): every 8-dim V' != V of type 64 containing a 6-dim subspace of V
//          (Bellini's switching: all completions of every codimension-2 subspace), counted as pairs (V6, V')
// Output: APN functions (or pairs) found per class, the class named by its line in the odds file.
// Field: F_256 = F_2[g]/(g^8 + g^4 + g^3 + g^2 + 1), zeta = g^85. Rowen (Claude Opus 5.5), 2026-11-24.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <atomic>
#include <omp.h>
#include <intrin.h>
typedef uint32_t u32; typedef uint64_t u64;

static int EXP[512], LOG[256];
static void field() {
    int x = 1;
    for (int i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 0x100) x ^= 0x11D; }
    for (int i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
    LOG[0] = -1;
}
static int E16[16];                     // the 16 exponents 2^i + 2^j, j - i odd
static void exps() { int n = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) if ((j - i) & 1) E16[n++] = (1 << i) + (1 << j); }

// ---- ortho-derivative differential spectrum of a quadratic APN F (LUT over F_2^8, F(0) = 0)
static bool ods(const unsigned* F, std::string& out) {
    unsigned pi[256]; pi[0] = 0;
    for (unsigned a = 1; a < 256; a++) {
        unsigned d[8]; for (int j = 0; j < 8; j++) { unsigned x = 1u << j; d[j] = F[x ^ a] ^ F[x] ^ F[a] ^ F[0]; }
        unsigned found = 0; int n = 0;
        for (unsigned c = 1; c < 256; c++) { bool ok = true; for (int j = 0; j < 8 && ok; j++) if (__popcnt(c & d[j]) & 1) ok = false; if (ok) { found = c; n++; } }
        if (n != 1) return false;
        pi[a] = found;
    }
    long long h[257]; memset(h, 0, sizeof h); int cnt[256];
    for (unsigned a = 1; a < 256; a++) {
        memset(cnt, 0, sizeof cnt);
        for (unsigned x = 0; x < 256; x++) cnt[pi[x] ^ pi[x ^ a]]++;
        for (int b = 0; b < 256; b++) h[cnt[b]]++;
    }
    out.clear();
    for (int v = 0; v <= 256; v++) if (h[v]) { if (!out.empty()) out += ' '; out += std::to_string(v) + "^" + std::to_string(h[v]); }
    return true;
}

static std::vector<std::string> cls_hash, cls_ods;
static std::map<std::string, int> ods_index;
static void load_odds(const char* path) {
    FILE* f = fopen(path, "r"); if (!f) { fprintf(stderr, "can't open %s\n", path); exit(1); }
    char line[1024];
    while (fgets(line, sizeof line, f)) {
        std::string s(line); while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back();
        size_t sp = s.find(' '); if (sp == std::string::npos) continue;
        ods_index[s.substr(sp + 1)] = (int)cls_hash.size(); cls_hash.push_back(s.substr(0, sp)); cls_ods.push_back(s.substr(sp + 1));
    }
    fclose(f);
    if (cls_hash.size() != 28) { fprintf(stderr, "expected 28 classes in %s, got %zu\n", path, cls_hash.size()); exit(1); }
}

struct Tally {
    std::vector<std::atomic<long long>> per; std::atomic<long long> apn{0}, cand{0}, other{0};
    Tally() : per(28) { for (auto& p : per) p = 0; }
};
static void name_and_count(const unsigned* F, Tally& T, const char* what) {
    std::string s;
    if (!ods(F, s)) { fprintf(stderr, "a 3-to-1 function that isn't APN-shaped (%s)\n", what); exit(1); }
    auto it = ods_index.find(s);
    if (it == ods_index.end()) {
        T.other++;
        #pragma omp critical
        { printf("OUTSIDE THE 28: %s ods %s lut", what, s.c_str()); for (int x = 0; x < 256; x++) printf(" %u", F[x]); printf("\n"); fflush(stdout); }
        return;
    }
    T.per[it->second]++;
}
static void report(Tally& T, const char* title) {
    printf("%s: candidates %lld, APN %lld; outside the 28: %lld\n", title, (long long)T.cand, (long long)T.apn, (long long)T.other);
    int found = 0;
    for (int c = 0; c < 28; c++) { long long v = T.per[c]; if (v) found++; printf("  class %2d %s %lld\n", c + 1, cls_hash[c].c_str(), v); }
    printf("classes found: %d of 28\n", found); fflush(stdout);
}

// values of a canonical triplicate at the 85 point representatives g^0..g^84 determine it: F(g^m) = val[m mod 85]
static void lut_from_vals(const int* val, unsigned* F) { F[0] = 0; for (int m = 0; m < 255; m++) F[EXP[m]] = (unsigned)val[m % 85]; }
static inline bool three_to_one(const int* val) {
    u64 seen[4] = {0, 0, 0, 0};
    for (int r = 0; r < 85; r++) { int v = val[r]; if (!v) return false; u64 b = 1ull << (v & 63); if (seen[v >> 6] & b) return false; seen[v >> 6] |= b; }
    return true;
}

static void mode_sparse(int b, int bits, int tmin, int tmax) {
    int others[15], no = 0; for (int k = 0; k < 16; k++) if (E16[k] != b) others[no++] = E16[k];
    if (no != 15) { fprintf(stderr, "b must be one of the 16 exponents\n"); exit(1); }
    std::vector<int> K;                 // nonzero elements of the subfield, as logs
    int step = 255 / ((1 << bits) - 1); for (int i = 0; i < 255; i += step) K.push_back(i);
    int q = (int)K.size();
    Tally T;
    std::vector<int> subsets; for (int s = 0; s < (1 << 15); s++) { int t = __popcnt((unsigned)s); if (t >= tmin && t <= tmax) subsets.push_back(s); }
    #pragma omp parallel for schedule(dynamic, 1)
    for (long si = 0; si < (long)subsets.size(); si++) {
        int s = subsets[si]; int ek[15], t = 0; for (int k = 0; k < 15; k++) if (s >> k & 1) ek[t++] = others[k];
        int val[85];
        int dig[15] = {0}, dir[15]; for (int k = 0; k < t; k++) dir[k] = 1;
        for (int r = 0; r < 85; r++) { int v = EXP[(r * b) % 255]; for (int k = 0; k < t; k++) v ^= EXP[(K[0] + r * ek[k]) % 255]; val[r] = v; }
        long long cand = 0, apn = 0;
        while (true) {
            cand++;
            if (three_to_one(val)) { apn++; unsigned F[256]; lut_from_vals(val, F); name_and_count(F, T, "sparse"); }
            // reflected mixed-radix Gray code over q^t tuples: move the lowest digit that can move
            int k = 0;
            while (k < t && ((dir[k] > 0 && dig[k] == q - 1) || (dir[k] < 0 && dig[k] == 0))) { dir[k] = -dir[k]; k++; }
            if (k == t) break;
            int oldc = K[dig[k]]; dig[k] += dir[k]; int newc = K[dig[k]];
            int d = EXP[oldc] ^ EXP[newc]; int ld = LOG[d];
            for (int r = 0; r < 85; r++) val[r] ^= EXP[(ld + r * ek[k]) % 255];
        }
        T.cand += cand; T.apn += apn;
    }
    char title[128]; snprintf(title, sizeof title, "sparse b=%d F_%d t=%d..%d", b, 1 << bits, tmin, tmax);
    report(T, title);
}

static void mode_random(long long N, u64 seed) {
    Tally T;
    #pragma omp parallel
    {
        u64 st = seed * 0x9E3779B97F4A7C15ull + (u64)omp_get_thread_num() * 0xD1B54A32D192ED03ull + 1;
        auto rnd = [&]() { st += 0x9E3779B97F4A7C15ull; u64 z = st; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return z ^ (z >> 31); };
        long long cand = 0, apn = 0;
        #pragma omp for schedule(dynamic, 4096)
        for (long long i = 0; i < N; i++) {
            int t = 2 + (int)(rnd() % 13);
            int idx[16]; for (int k = 0; k < 16; k++) idx[k] = k;
            for (int k = 0; k < t; k++) { int j = k + (int)(rnd() % (16 - k)); int tmp = idx[k]; idx[k] = idx[j]; idx[j] = tmp; }
            int bits = (int)(rnd() % 3); int qm1 = bits == 0 ? 3 : bits == 1 ? 15 : 255; int step = 255 / qm1;
            int lc[16]; for (int k = 0; k < t; k++) lc[k] = (int)(rnd() % qm1) * step;
            int val[85];
            for (int r = 0; r < 85; r++) { int v = 0; for (int k = 0; k < t; k++) v ^= EXP[(lc[k] + r * E16[idx[k]]) % 255]; val[r] = v; }
            cand++;
            if (three_to_one(val)) { apn++; unsigned F[256]; lut_from_vals(val, F); name_and_count(F, T, "random"); }
        }
        T.cand += cand; T.apn += apn;
    }
    report(T, "random");
}

// ---- switching, in the Hermitian picture (codes as in t64_solve: bits 0-3 the diagonal, then two bits per upper entry)
static const int MUL[4][4] = {{0,0,0,0},{0,1,2,3},{0,2,3,1},{0,3,1,2}};
static const int INV4[4] = {0, 1, 3, 2};
static const int CONJ[4] = {0, 1, 3, 2};
static uint8_t RK[1 << 16]; static uint8_t RAD[1 << 16]; static std::vector<u32> CAND[85];
static int ptidx[256];
static void decode(u32 c, int H[4][4]) {
    for (int i = 0; i < 4; i++) H[i][i] = (c >> i) & 1;
    int q = 4;
    for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) { int h = ((c >> q) & 1) | (((c >> (q + 1)) & 1) << 1); q += 2; H[i][j] = h; H[j][i] = CONJ[h]; }
}
static int rank_ker(u32 c, int* kv) {
    int M[4][4]; decode(c, M); int piv[4], r = 0;
    for (int col = 0; col < 4; col++) {
        int p = -1; for (int i = r; i < 4; i++) if (M[i][col]) { p = i; break; }
        if (p < 0) continue;
        for (int k = 0; k < 4; k++) { int t = M[r][k]; M[r][k] = M[p][k]; M[p][k] = t; }
        int iv = INV4[M[r][col]]; for (int k = 0; k < 4; k++) M[r][k] = MUL[iv][M[r][k]];
        for (int i = 0; i < 4; i++) if (i != r && M[i][col]) { int f = M[i][col]; for (int k = 0; k < 4; k++) M[i][k] ^= MUL[f][M[r][k]]; }
        piv[r++] = col;
    }
    if (r == 3 && kv) {
        int isp[4] = {0}; for (int i = 0; i < r; i++) isp[piv[i]] = 1;
        int fc = 0; while (isp[fc]) fc++;
        int x[4] = {0}; x[fc] = 1; for (int i = 0; i < r; i++) x[piv[i]] = M[i][fc];
        int k = 0; while (!x[k]) k++; int iv = INV4[x[k]]; int v = 0, bb = 1;
        for (int i = 0; i < 4; i++) { v += MUL[iv][x[i]] * bb; bb *= 4; }
        *kv = v;
    }
    return r;
}
static void herm_setup() {
    int P = 0; for (int v = 0; v < 256; v++) ptidx[v] = -1;
    for (int v = 1; v < 256; v++) { int t = v, first = -1; for (int i = 0; i < 4; i++) { if (t % 4 && first < 0) first = t % 4; t /= 4; } if (first == 1) ptidx[v] = P++; }
    for (u32 c = 0; c < (1u << 16); c++) { int kv = -1; int r = rank_ker(c, &kv); RK[c] = (uint8_t)r; RAD[c] = 0xFF; if (r == 3) { RAD[c] = (uint8_t)ptidx[kv]; CAND[ptidx[kv]].push_back(c); } }
}
static void herm_lut(const u32* bs, unsigned* F) {      // F(x)_s = x* H_s x, x in F_4^4 = F_2^8 (coordinate 2m: 1-part of x_m)
    int KI[28], KJ[28]; { int k = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { KI[k] = i; KJ[k] = j; k++; } }
    u32 mask[8];
    for (int t = 0; t < 8; t++) {
        int H[4][4]; decode(bs[t], H); u32 m = 0; int k = 0;
        for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) {
            int ai = (i & 1) ? 2 : 1, aj = (j & 1) ? 2 : 1;
            int z = MUL[MUL[CONJ[ai]][H[i >> 1][j >> 1]]][aj];
            if (z >> 1) m |= 1u << k;
            k++;
        }
        mask[t] = m;
    }
    for (unsigned x = 0; x < 256; x++) {
        unsigned y = 0;
        for (int s = 0; s < 8; s++) { int v = 0; for (int k = 0; k < 28; k++) if (mask[s] >> k & 1) v ^= (x >> KI[k] & 1) & (x >> KJ[k] & 1); y |= (unsigned)v << s; }
        F[x] = y;
    }
}
static void mode_switch(const char* sfile) {
    herm_setup();
    FILE* f = fopen(sfile, "r"); if (!f) { fprintf(stderr, "can't open %s\n", sfile); exit(1); }
    char line[512]; std::vector<std::vector<u32>> spaces;
    while (fgets(line, sizeof line, f)) { if (line[0] != 'S') continue; std::vector<u32> b(8); char* p = line + 1; for (int t = 0; t < 8; t++) b[t] = (u32)strtoul(p, &p, 16); spaces.push_back(b); }
    fclose(f);
    // 2-dim subspaces of the dual F_2^8: {u1, u2, u1^u2} with u1 < u2 < u1^u2
    std::vector<std::pair<int,int>> duals;
    for (int u1 = 1; u1 < 256; u1++) for (int u2 = u1 + 1; u2 < 256; u2++) if ((u1 ^ u2) > u2) duals.push_back({u1, u2});
    printf("switch: %zu spaces, %zu subspaces of codimension 2 each\n", spaces.size(), duals.size());
    for (size_t si = 0; si < spaces.size(); si++) {
        const std::vector<u32>& B = spaces[si];
        std::vector<u32> elV(256); for (int x = 0; x < 256; x++) { u32 e = 0; for (int t = 0; t < 8; t++) if (x >> t & 1) e ^= B[t]; elV[x] = e; }
        std::vector<uint8_t> inV(1 << 16, 0); for (u32 e : elV) inV[e] = 1;
        unsigned F0[256]; herm_lut(B.data(), F0); std::string s0; ods(F0, s0);
        int self = ods_index.count(s0) ? ods_index[s0] : -1;
        Tally T;
        #pragma omp parallel for schedule(dynamic, 16)
        for (long di = 0; di < (long)duals.size(); di++) {
            int u1 = duals[di].first, u2 = duals[di].second;
            u32 el[256]; int n = 0; uint8_t cov[85]; memset(cov, 0, sizeof cov); int ncov = 0;
            for (int x = 0; x < 256; x++) if (!(__popcnt(x & u1) & 1) && !(__popcnt(x & u2) & 1)) { el[n++] = elV[x]; }
            if (n != 64) { fprintf(stderr, "V6 size %d\n", n); exit(1); }
            for (int i = 0; i < 64; i++) if (el[i] && RK[el[i]] == 3) { cov[RAD[el[i]]] = 1; ncov++; }
            int p = 0; while (p < 85 && cov[p]) p++;
            long long found = 0;
            for (u32 H : CAND[p]) {
                int mk[64], m = 0; bool ok = true;
                for (int i = 0; i < 64 && ok; i++) { u32 c = el[i] ^ H; int r = RK[c]; if (r < 3) ok = false; else if (r == 3) { int q = RAD[c]; if (cov[q]) ok = false; else { cov[q] = 1; mk[m++] = q; } } }
                if (ok) {
                    u32 el2[128]; for (int i = 0; i < 64; i++) { el2[i] = el[i]; el2[64 + i] = el[i] ^ H; }
                    int p2 = 0; while (p2 < 85 && cov[p2]) p2++;
                    if (p2 < 85) for (u32 H2 : CAND[p2]) {
                        int mk2[128], m2 = 0; bool ok2 = true;
                        for (int i = 0; i < 128 && ok2; i++) { u32 c = el2[i] ^ H2; int r = RK[c]; if (r < 3) ok2 = false; else if (r == 3) { int q = RAD[c]; if (cov[q]) ok2 = false; else { cov[q] = 1; mk2[m2++] = q; } } }
                        if (ok2 && ncov + m + m2 == 85 && !(inV[H] && inV[H2])) {   // every completion but V itself
                            found++;
                            u32 bs[8]; int k = 0;
                            // a basis of V': 6 of V6 (from the 64 elements) + H + H2
                            u32 piv[16] = {0};
                            for (int i = 0; i < 64 && k < 6; i++) { u32 v = el[i]; for (int bt = 15; bt >= 0; bt--) if (v >> bt & 1) { if (piv[bt]) v ^= piv[bt]; else { piv[bt] = v; bs[k++] = el[i]; break; } } }
                            bs[6] = H; bs[7] = H2;
                            unsigned F[256]; herm_lut(bs, F); name_and_count(F, T, "switch");
                        }
                        for (int t = 0; t < m2; t++) cov[mk2[t]] = 0;
                    }
                }
                for (int t = 0; t < m; t++) cov[mk[t]] = 0;
            }
            T.cand += 1; T.apn += found;
        }
        char title[160]; snprintf(title, sizeof title, "switch from space %zu (class %d %s): pairs (V6, V')", si + 1, self + 1, self >= 0 ? cls_hash[self].c_str() : "?");
        report(T, title);
    }
}

int main(int argc, char** argv) {
    field(); exps();
    if (argc < 2) { fprintf(stderr, "usage: see the head of t64_calib.cpp\n"); return 2; }
    std::string m = argv[1];
    if (m == "sparse" && argc >= 7) { load_odds(argv[6]); mode_sparse(atoi(argv[2]), atoi(argv[3]), atoi(argv[4]), atoi(argv[5])); }
    else if (m == "random" && argc >= 5) { load_odds(argv[4]); mode_random(atoll(argv[2]), strtoull(argv[3], 0, 10)); }
    else if (m == "switch" && argc >= 4) { load_odds(argv[3]); mode_switch(argv[2]); }
    else { fprintf(stderr, "bad arguments\n"); return 2; }
    return 0;
}
