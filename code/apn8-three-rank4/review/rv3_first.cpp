// rv3_first: the reviewer's own count of each first level of the r = 3 searches (apn/review-r3-classify.md).
// Claude Fable 5.2, 2026-12-06; own code throughout (the helpers are rv3_canon's).
//   rv3_first <f1> <f2> <f3> [pt=<hex point>]      the three rank-4 forms of S as 28-bit hex codes
// Enumerates all 2^25 cosets of Alt(8)/S, keeps the survivors (no form of the coset has a point of a radical of S in
// its radical), computes Stab(S), and counts orbits (by applying every group element to an unvisited coset) of:
//   every survivor under Stab(S)                         (search B's max-key nodes)
//   the survivors of weight <= floor(points / 31)        (search A's light tasks)
//   the survivors in N_R under Stab(S, R), R = each rank-4 radical, with the dimension of S restricted to R
//   the survivors with the given point in a radical, under its stabiliser (search B's uncovered-point nodes)
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <array>
#include <map>
#include <set>
#include <algorithm>
#include <intrin.h>
#include <omp.h>
using namespace std;
typedef uint8_t u8; typedef uint32_t u32; typedef uint64_t u64;
typedef array<u32, 8> B8;

static int PI[28], PJ[28];
static void initPairs() { int k = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { PI[k] = i; PJ[k] = j; k++; } }
struct Rows { u8 r[8]; };
static Rows toRows(u32 c) { Rows R; memset(R.r, 0, 8); for (int k = 0; k < 28; k++) if (c >> k & 1) { R.r[PI[k]] |= (u8)(1 << PJ[k]); R.r[PJ[k]] |= (u8)(1 << PI[k]); } return R; }
static inline int par(unsigned x) { return __popcnt(x) & 1; }
static inline u8 fvec(const Rows& R, unsigned u) { u8 w = 0; for (int i = 0; i < 8; i++) if (u >> i & 1) w ^= R.r[i]; return w; }
// kernel of the form: basis in kb, returns its dimension
static int kernel(u32 code, u8* kb) {
    Rows R = toRows(code); u8 v[8], c[8]; for (int i = 0; i < 8; i++) { v[i] = R.r[i]; c[i] = (u8)(1 << i); }
    int rank = 0;
    for (int col = 0; col < 8; col++) {
        int p = -1; for (int i = rank; i < 8; i++) if (v[i] >> col & 1) { p = i; break; }
        if (p < 0) continue;
        swap(v[p], v[rank]); swap(c[p], c[rank]);
        for (int i = 0; i < 8; i++) if (i != rank && (v[i] >> col & 1)) { v[i] ^= v[rank]; c[i] ^= c[rank]; }
        rank++;
    }
    int d = 0; for (int i = rank; i < 8; i++) kb[d++] = c[i];
    return d;
}
struct Lin { u8 c[8]; }; // columns: c[i] = image of e_i
static inline u8 lapply(const Lin& h, unsigned u) { u8 w = 0; for (int i = 0; i < 8; i++) if (u >> i & 1) w ^= h.c[i]; return w; }
static Lin compose(const Lin& g, const Lin& h) { Lin r; for (int i = 0; i < 8; i++) r.c[i] = lapply(g, h.c[i]); return r; } // g after h
static bool inverse(const Lin& h, Lin& out) {
    int pre[256]; for (int i = 0; i < 256; i++) pre[i] = -1;
    for (unsigned u = 0; u < 256; u++) { u8 w = lapply(h, u); if (pre[w] >= 0) return false; pre[w] = (int)u; }
    for (int i = 0; i < 8; i++) out.c[i] = (u8)pre[1 << i];
    return true;
}
// pullback (h*F)(u, v) = F(hu, hv)
static u32 pull(u32 code, const Lin& h) {
    Rows R = toRows(code); u8 w[8]; for (int i = 0; i < 8; i++) w[i] = fvec(R, h.c[i]);
    u32 o = 0; for (int k = 0; k < 28; k++) if (par(w[PI[k]] & h.c[PJ[k]])) o |= 1u << k;
    return o;
}
struct Act { u32 img[28]; };
static Act makeAct(const Lin& h) { Act A; for (int k = 0; k < 28; k++) A.img[k] = pull(1u << k, h); return A; }
static inline u32 act(const Act& A, u32 c) { u32 r = 0; while (c) { unsigned long k; _BitScanForward(&k, c); c &= c - 1; r ^= A.img[k]; } return r; }

static vector<Lin> GL4diag; // diag(h, h), h in GL(4,2)
static vector<Act> GL4act;
static void initGL4() {
    for (unsigned m = 0; m < 65536; m++) {
        u8 g[4]; for (int i = 0; i < 4; i++) g[i] = (u8)(m >> (4 * i) & 15);
        bool ok = true; { bool seen[16] = {false}; for (unsigned u = 0; u < 16; u++) { u8 w = 0; for (int i = 0; i < 4; i++) if (u >> i & 1) w ^= g[i]; if (seen[w]) { ok = false; break; } seen[w] = true; } }
        if (!ok) continue;
        Lin h; for (int i = 0; i < 4; i++) { h.c[i] = g[i]; h.c[4 + i] = (u8)(g[i] << 4); }
        GL4diag.push_back(h);
    }
    if (GL4diag.size() != 20160) { puts("GL(4,2) size"); exit(1); }
}

struct Rad { u8 kb[4]; bool in[256]; u32 form; };
static void radOf(u32 f, Rad& r) { u8 kb[8]; int d = kernel(f, kb); if (d != 4) { puts("radOf: not rank 4"); exit(1); } memcpy(r.kb, kb, 4); memset(r.in, 0, sizeof r.in); for (unsigned m = 1; m < 16; m++) { u8 v = 0; for (int i = 0; i < 4; i++) if (m >> i & 1) v ^= kb[i]; r.in[v] = true; } r.form = f; }
// P with P(low nibble) = R1, P(high nibble) = R2, P(diagonal) = R3
static Lin adapted(const Rad& R1, const Rad& R2, const Rad& R3) {
    Lin P;
    for (int i = 0; i < 4; i++) {
        int f = -1, cnt = 0;
        for (int v = 1; v < 256; v++) if (R2.in[v] && R3.in[R1.kb[i] ^ v]) { f = v; cnt++; }
        if (cnt != 1) { puts("adapted: radicals not pairwise complementary"); exit(1); }
        P.c[i] = R1.kb[i]; P.c[4 + i] = (u8)f;
    }
    Lin t; if (!inverse(P, t)) { puts("adapted: singular"); exit(1); }
    return P;
}


static u32 S3[3], sech[3]; static int spiv[3]; static u32 freeMask;
static inline u32 redS(u32 c) { for (int i = 0; i < 3; i++) if (c >> spiv[i] & 1) c ^= sech[i]; return c; }
static inline u32 cosetId(u32 c) { return _pext_u32(redS(c), freeMask); }
static inline u32 spreadId(u32 t) { return _pdep_u32(t, freeMask); }
struct CAct { u32 img[25]; };
static inline u32 cact(const CAct& A, u32 t) { u32 r = 0; while (t) { unsigned long k; _BitScanForward(&k, t); t &= t - 1; r ^= A.img[k]; } return r; }

static void orbits(const char* what, const vector<u32>& pool, const vector<CAct>& grp, const vector<u8>& wt) {
    vector<u64> inPool((1u << 25) / 64, 0), seen((1u << 25) / 64, 0);
    for (u32 t : pool) inPool[t >> 6] |= 1ull << (t & 63);
    map<long long, long long> hist; map<int, long long> byW; long long n = 0, total = 0;
    vector<u32> orb;
    for (u32 t : pool) {
        if (seen[t >> 6] >> (t & 63) & 1) continue;
        orb.clear();
        for (auto& A : grp) { u32 im = cact(A, t); if (!(inPool[im >> 6] >> (im & 63) & 1)) { printf("%s: the group leaves the set\n", what); exit(1); } if (!(seen[im >> 6] >> (im & 63) & 1)) { seen[im >> 6] |= 1ull << (im & 63); orb.push_back(im); } }
        if (grp.size() % orb.size()) { printf("%s: orbit size %zu does not divide %zu\n", what, orb.size(), grp.size()); exit(1); }
        hist[(long long)orb.size()]++; byW[wt[t]]++; n++; total += (long long)orb.size();
    }
    if (total != (long long)pool.size()) { printf("%s: orbits sum to %lld of %zu\n", what, total, pool.size()); exit(1); }
    printf("%s: set %zu, group %zu, ORBITS %lld; by weight:", what, pool.size(), grp.size(), n);
    for (auto& kv : byW) printf(" %d:%lld", kv.first, kv.second);
    printf("; orbit sizes:"); for (auto& kv : hist) printf(" %lld:%lld", kv.first, kv.second); printf("\n"); fflush(stdout);
}

int main(int argc, char** argv) {
    if (argc < 4) { puts("rv3_first <f1> <f2> <f3> [pt=<hex>]"); return 1; }
    initPairs(); initGL4();
    int pt = -1; for (int i = 4; i < argc; i++) if (!strncmp(argv[i], "pt=", 3)) pt = (int)strtol(argv[i] + 3, nullptr, 16);
    for (int i = 0; i < 3; i++) S3[i] = (u32)strtoul(argv[1 + i], nullptr, 16);
    { int k = 0; for (int i = 0; i < 3; i++) { u32 x = S3[i]; for (int j = 0; j < k; j++) if (x >> spiv[j] & 1) x ^= sech[j]; if (!x) { puts("S not 3-dim"); return 1; } unsigned long p; _BitScanReverse(&p, x); for (int j = 0; j < k; j++) if (sech[j] >> p & 1) sech[j] ^= x; sech[k] = x; spiv[k] = (int)p; k++; }
      freeMask = (1u << 28) - 1; for (int i = 0; i < 3; i++) freeMask &= ~(1u << spiv[i]); }
    u32 Sel[8]; for (unsigned m = 0; m < 8; m++) { Sel[m] = 0; for (int i = 0; i < 3; i++) if (m >> i & 1) Sel[m] ^= S3[i]; }
    bool covered[256] = {false}; int ncov = 0;
    for (unsigned m = 1; m < 8; m++) { u8 kb[8]; int d = kernel(Sel[m], kb); for (unsigned q = 1; q < (1u << d); q++) { u8 v = 0; for (int i = 0; i < d; i++) if (q >> i & 1) v ^= kb[i]; if (covered[v]) { puts("radicals of S meet"); return 1; } covered[v] = true; ncov++; } }
    int nP = 255 - ncov;
    // survivors and weights
    vector<u8> wt((size_t)1 << 25, 255);
    #pragma omp parallel for schedule(dynamic, 4096)
    for (long long t = 1; t < (1ll << 25); t++) {
        u32 c0 = spreadId((u32)t); int w = 0; bool ok = true;
        for (unsigned m = 0; m < 8 && ok; m++) { u8 kb[8]; int d = kernel(c0 ^ Sel[m], kb); for (unsigned q = 1; q < (1u << d); q++) { u8 v = 0; for (int i = 0; i < d; i++) if (q >> i & 1) v ^= kb[i]; if (covered[v]) { ok = false; break; } } w += (1 << d) - 1; }
        if (ok) wt[t] = (u8)w;
    }
    vector<u32> surv; for (u32 t = 1; t < (1u << 25); t++) if (wt[t] != 255) surv.push_back(t);
    printf("S %07x %07x %07x: covered points %d, to cover %d, survivors %zu\n", S3[0], S3[1], S3[2], ncov, nP, surv.size()); fflush(stdout);
    // Stab(S)
    Rad R[3]; for (int i = 0; i < 3; i++) radOf(S3[i], R[i]);
    Lin P0 = adapted(R[0], R[1], R[2]), P0inv; inverse(P0, P0inv);
    vector<Lin> G; int perm[3] = {0, 1, 2};
    do { Lin Ps = adapted(R[perm[0]], R[perm[1]], R[perm[2]]);
         for (size_t h = 0; h < GL4diag.size(); h++) { Lin g = compose(Ps, compose(GL4diag[h], P0inv)); bool ok = true; for (int i = 0; i < 3 && ok; i++) if (redS(pull(S3[i], g))) ok = false; if (ok) G.push_back(g); }
    } while (next_permutation(perm, perm + 3));
    vector<CAct> GA(G.size());
    for (size_t i = 0; i < G.size(); i++) for (int j = 0; j < 25; j++) GA[i].img[j] = cosetId(pull(spreadId(1u << j), G[i]));
    printf("|Stab(S)| %zu\n", G.size()); fflush(stdout);
    orbits("all survivors under Stab(S)", surv, GA, wt);
    { int wcap = nP / 31; vector<u32> pool; for (u32 t : surv) if (wt[t] <= wcap) pool.push_back(t); char nm[64]; snprintf(nm, sizeof nm, "light (weight <= %d) under Stab(S)", wcap); orbits(nm, pool, GA, wt); }
    for (int r = 0; r < 3; r++) {
        auto rho = [&](u32 c) { Rows F = toRows(c); int v = 0, o = 0; for (int a = 0; a < 4; a++) for (int b = a + 1; b < 4; b++) v |= par(fvec(F, R[r].kb[a]) & R[r].kb[b]) << o++; return v; };
        bool inSpan[64] = {false}; int nspan = 0; for (unsigned m = 0; m < 8; m++) { int v = rho(Sel[m]); if (!inSpan[v]) { inSpan[v] = true; nspan++; } }
        int d = nspan == 4 ? 2 : nspan == 2 ? 1 : nspan == 8 ? 3 : 0;
        int rb[25]; for (int j = 0; j < 25; j++) rb[j] = rho(spreadId(1u << j));
        vector<u32> pool; for (u32 t : surv) { int v = 0; u32 x = t; while (x) { unsigned long k; _BitScanForward(&k, x); x &= x - 1; v ^= rb[k]; } if (inSpan[v]) pool.push_back(t); }
        vector<CAct> GR; for (size_t i = 0; i < G.size(); i++) { bool ok = true; for (int q = 0; q < 4; q++) if (!R[r].in[lapply(G[i], R[r].kb[q])]) ok = false; if (ok) GR.push_back(GA[i]); }
        char nm[96]; snprintf(nm, sizeof nm, "N_R, R = radical of f%d (S restricts to dimension %d), under Stab(S, R)", r + 1, d); orbits(nm, pool, GR, wt);
    }
    if (pt > 0) {
        if (covered[pt]) { puts("pt is covered by S"); return 1; }
        vector<u32> pool;
        for (u32 t : surv) { u32 c0 = spreadId(t); bool has = false; for (unsigned m = 0; m < 8 && !has; m++) { Rows F = toRows(c0 ^ Sel[m]); if (fvec(F, pt) == 0) has = true; } if (has) pool.push_back(t); }
        vector<CAct> GP; for (size_t i = 0; i < G.size(); i++) if (lapply(G[i], pt) == pt) GP.push_back(GA[i]);
        char nm[96]; snprintf(nm, sizeof nm, "cosets with point %02x in a radical, under its stabiliser", pt); orbits(nm, pool, GP, wt);
    }
    return 0;
}
