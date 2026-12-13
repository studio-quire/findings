// m5f_dec: does a 5-space W of alternating forms on F_2^8 with pairwise disjoint radicals lie in an APN space?
// A6(W) = cosets f + W such that W + <f> still has pairwise disjoint radicals, i.e. for every radical point x of W,
// f(x, .) is not zero on K_x = {y : b(x,y) = 0 for all b in W}. An APN space above W is W + T, T a 3-dim subspace
// of Alt/W whose 7 nonzero cosets lie in A6(W). One Gray-code pass over the 2^23 cosets finds A6; then the 2- and
// 3-dim subspaces inside A6 u {0} are listed. No 3-dim subspace: W lies in no APN space (a proof for this W).
// A 3-dim subspace is printed as a candidate (CAND, three forms) and still needs the direct APN test of W + T.
//   m5f_dec <file> [max]     lines of m5_count's chains output (a | b | five hex forms) or bare lines of five hex
//                            forms; bit 8i+j of a form = entry (i,j). Eight forms on a line: a control, the
//                            last three a known extension; the search must then report solids > 0
// Claude Fable 5.2, 2026-12-13 (consult for Rowen).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <chrono>
#include <intrin.h>
typedef uint64_t u64; typedef uint32_t u32;

static int PI[28], PJ[28];
static inline int par(u32 v) { return __popcnt(v) & 1; }
static u32 to28(u64 f) { u32 r = 0; for (int k = 0; k < 28; k++) if (f >> (8 * PI[k] + PJ[k]) & 1) r |= 1u << k; return r; }
static u64 to64(u32 f) { u64 r = 0; for (int k = 0; k < 28; k++) if (f >> k & 1) r |= (1ull << (8 * PI[k] + PJ[k])) | (1ull << (8 * PJ[k] + PI[k])); return r; }
static u32 wedge(int x, int y) {
    u32 w = 0;
    for (int k = 0; k < 28; k++) if ((((x >> PI[k]) & (y >> PJ[k])) ^ ((x >> PJ[k]) & (y >> PI[k]))) & 1) w |= 1u << k;
    return w;
}

struct Res { int nrad, nA, nplanes, nsolids; bool valid; double ms; };

static Res decide(const u64 *forms, bool print, const u64 *extra = nullptr) {
    auto t0 = std::chrono::steady_clock::now();
    Res R = {0, 0, 0, 0, true, 0};
    u32 W[5]; for (int i = 0; i < 5; i++) W[i] = to28(forms[i]);
    // radical points and a basis of K_x / x
    int radx[255], rady[255][3], nr = 0;
    for (int x = 1; x < 256; x++) {
        int K[255], nk = 0;
        for (int y = 1; y < 256; y++) {
            u32 w = wedge(x, y); bool ok = true;
            for (int i = 0; i < 5 && ok; i++) ok = !par(W[i] & w);
            if (ok) K[nk++] = y;
        }
        if (nk == 7) continue;
        if (nk != 15) { R.valid = false; return R; }      // two radicals meet at x (or W is not 5-dim)
        int span[8] = {0, x}, ns = 2, nb = 0;             // span of x and chosen ys
        for (int i = 0; i < nk && nb < 3; i++) {
            bool in = false; for (int j = 0; j < ns; j++) if (span[j] == K[i]) in = true;
            if (in) continue;
            rady[nr][nb++] = K[i];
            if (ns < 8) { for (int j = 0; j < ns; j++) span[ns + j] = span[j] ^ K[i]; ns *= 2; }
        }
        radx[nr++] = x;
    }
    R.nrad = nr;
    if (nr > 128) { R.valid = false; return R; }
    // echelon basis of W, complement coordinates
    u32 wb[5]; int piv[5], nwb = 0;
    for (int i = 0; i < 5; i++) {
        u32 v = W[i];
        for (int j = 0; j < nwb; j++) if (v >> piv[j] & 1) v ^= wb[j];
        if (!v) { R.valid = false; return R; }
        unsigned long p; _BitScanReverse(&p, v);
        for (int j = 0; j < nwb; j++) if (wb[j] >> p & 1) wb[j] ^= v;
        wb[nwb] = v; piv[nwb++] = (int)p;
    }
    u32 comp[23]; int nc = 0;
    for (int k = 0; k < 28; k++) { bool isp = false; for (int j = 0; j < 5; j++) if (piv[j] == k) isp = true; if (!isp) comp[nc++] = 1u << k; }
    // signatures: 3 bit planes of nr bits (2 words each)
    u64 sig[23][6]; memset(sig, 0, sizeof sig);
    for (int t = 0; t < nr; t++) for (int i = 0; i < 3; i++) {
        u32 w = wedge(radx[t], rady[t][i]);
        for (int c = 0; c < 23; c++) if (par(comp[c] & w)) sig[c][2 * i + (t >> 6)] |= 1ull << (t & 63);
    }
    u64 full0 = nr >= 64 ? ~0ull : (1ull << nr) - 1, full1 = nr > 64 ? (nr == 128 ? ~0ull : (1ull << (nr - 64)) - 1) : 0;
    std::vector<u32> A;
    u64 c0 = 0, c1 = 0, c2 = 0, c3 = 0, c4 = 0, c5 = 0;
    for (u32 i = 1; i < (1u << 23); i++) {
        unsigned long z; _BitScanForward(&z, i);
        const u64 *s = sig[z];
        c0 ^= s[0]; c1 ^= s[1]; c2 ^= s[2]; c3 ^= s[3]; c4 ^= s[4]; c5 ^= s[5];
        if ((c0 | c2 | c4) == full0 && (c1 | c3 | c5) == full1) A.push_back(i ^ (i >> 1));
    }
    R.nA = (int)A.size();
    if (extra) {            // control: keep the 7 cosets of the known extension (if in A6) and 3000 other members
        std::vector<u32> keep; int hit = 0;
        for (int m = 1; m < 8; m++) {
            u32 f = 0; for (int q = 0; q < 3; q++) if (m >> q & 1) f ^= to28(extra[q]);
            for (int j = 0; j < 5; j++) if (f >> piv[j] & 1) f ^= wb[j];
            u32 idx = 0; for (int c = 0; c < 23; c++) if (f & comp[c]) idx |= 1u << c;
            bool found = false; for (u32 a : A) if (a == idx) found = true;
            if (found) { keep.push_back(idx); hit++; }
        }
        printf("control: %d of 7 known cosets in A6 (|A6| = %d)\n", hit, R.nA);
        for (size_t i = 0; i < A.size() && keep.size() < 3007; i += A.size() / 3000 + 1) {
            bool dup = false; for (int q = 0; q < hit; q++) if (keep[q] == A[i]) dup = true;
            if (!dup) keep.push_back(A[i]);
        }
        A = keep; print = false;
    }
    if (A.size() > 50000) { R.nplanes = R.nsolids = -1; }
    else {
        std::vector<u64> bm(1u << 17, 0);
        for (u32 a : A) bm[a >> 6] |= 1ull << (a & 63);
        auto in = [&](u32 a) { return (bm[a >> 6] >> (a & 63)) & 1; };
        std::vector<std::pair<u32, u32>> planes;
        for (size_t i = 0; i < A.size(); i++) for (size_t j = i + 1; j < A.size(); j++) {
            u32 a = A[i], b = A[j], c = a ^ b;
            if (in(c) && a < c && b < c) planes.push_back({a, b});   // each plane once: its largest element is the sum
        }
        R.nplanes = (int)planes.size();
        for (auto &pl : planes) for (u32 c : A) {
            u32 a = pl.first, b = pl.second;
            if (c == a || c == b || c == (a ^ b)) continue;
            if (in(c ^ a) && in(c ^ b) && in(c ^ a ^ b)) {
                R.nsolids++;
                if (print) {
                    u32 t[3] = {a, b, c};
                    printf("CAND");
                    for (int q = 0; q < 3; q++) { u32 f = 0; for (int k = 0; k < 23; k++) if (t[q] >> k & 1) f ^= comp[k]; printf(" %016llx", (unsigned long long)to64(f)); }
                    printf("\n");
                }
            }
        }
    }
    R.ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    return R;
}

int main(int argc, char **argv) {
    int k = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { PI[k] = i; PJ[k] = j; k++; }
    if (argc < 2) { fprintf(stderr, "m5f_dec <file> [max]\n"); return 1; }
    FILE *fp = fopen(argv[1], "r"); if (!fp) return 1;
    int mx = argc > 2 ? atoi(argv[2]) : 1 << 30, n = 0; double tot = 0, worst = 0; int cand = 0;
    char line[1024];
    while (n < mx && fgets(line, sizeof line, fp)) {
        char *p = strrchr(line, '|'); p = p ? p + 1 : line;
        u64 f[5]; char *e; int got = 0; const char *id = "";
        for (; got < 5; got++) { while (*p == ' ') p++; if (!isxdigit((unsigned char)*p)) break; f[got] = strtoull(p, &e, 16); p = e; }
        if (got < 5) continue;
        u64 ex[3]; int gx = 0;
        for (; gx < 3; gx++) { while (*p == ' ') p++; if (!isxdigit((unsigned char)*p)) break; ex[gx] = strtoull(p, &e, 16); p = e; }
        char idb[32]; sscanf(line, "%31s", idb);
        Res r = decide(f, true, gx == 3 ? ex : nullptr);
        if (!r.valid) { printf("%s INVALID (radicals meet)\n", idb); continue; }
        printf("%s radpts %d A6 %d planes %d solids %d %s %.1f ms\n", idb, r.nrad, r.nA, r.nplanes, r.nsolids,
               r.nsolids == 0 ? "UNSAT" : r.nsolids < 0 ? "BIG" : "CANDIDATE", r.ms);
        n++; tot += r.ms; if (r.ms > worst) worst = r.ms; if (r.nsolids) cand++;
    }
    printf("# %d spaces, mean %.1f ms, max %.1f ms, %d not UNSAT\n", n, n ? tot / n : 0, worst, cand);
    return 0;
}
