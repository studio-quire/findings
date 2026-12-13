// m5b_lev5: every DDR 5-space up to GL(8,2), each at least once, as 5-spaces over the 3-space representatives.
//
// Anchor rule. The buckets of tau3 (m5b_lev3) are put in a total order (prio file, higher = preferred). For a DDR
// 5-space W5 let tmax(W5) be the highest bucket among its 155 3-subspaces. Over the representative R of each 3-orbit
// this program keeps exactly the DDR 5-spaces W5 > R with tmax(W5) = bucket(R). Every DDR W5 is GL-equivalent to a
// kept one: take a 3-subspace U of W5 in the top bucket, g with gU = R for the representative R of U's orbit; then
// gW5 > R is DDR and tmax(gW5) = tmax(W5) = bucket(R).
// Weights. m(W5) = number of 3-subspaces of W5 in bucket tmax(W5). Double counting (3-subspace, 5-space) pairs gives
//     N_5 = sum_R |orbit(R)| * sum_{kept W5 > R} 1 / m(W5),
// and independently, from all DDR 5-spaces over R (filtered or not), N_5 = sum_R |orbit(R)| * #{W5 > R} / 155.
//
// Over R: E3 = cosets g + R (zeros at R's RREF pivots) with R + <g> DDR. Disjoint radicals <=> at each radical point
// x of R, g(x,.) is not zero on K_x = {y : r(x,y) = 0 for r in R} (5 bits); then the 8 new forms must be degenerate.
// N(g) = radical points of R + <g> outside R's (24 or 36). W5 = R + <g, h> is DDR iff g, h, g+h in E3 and N(g), N(h)
// are disjoint (at R's radical points the rank condition is exactly g, h, g+h in E3; at the other points it is that
// not both g and h vanish on K_x, i.e. x not in N(g) n N(h)). A g whose 4-space R + <g> holds a 3-subspace above
// bucket(R) is dropped before pairing (every 5-space through it has a higher tmax).
//
//   m5b_lev5 samples <lev3 prefix> <prio or -> <est300.txt>        bucket statistics over sample 5-spaces
//   m5b_lev5 run <lev3 prefix> <prio> <outdir> <first> <last> [threads]   (resumable: skips reps whose file is DONE)
// Claude Opus 5.5, 2026-12-13 (search B).
#include "m5b_tau.h"
#include "m5b_u128.h"
#include <omp.h>
#include <random>
#include <chrono>
#include <string>
#include <atomic>
#include <unordered_map>
#include <map>
using namespace m5b;

struct RepInfo { int id, bucket; i64 stab; u64 orbit; u32 f[3]; };
static std::vector<RepInfo> REPS;
static std::unordered_map<Code3, int, Code3Hash> BUCKET_OF;
static std::vector<u64> BCOARSE;
static std::vector<int> RANK;                     // per bucket
static std::unordered_map<u64, int> CRANK;        // per coarse value: a rank inside its (contiguous) block

static void load(const std::string &pre, const char *prio) {
    { FILE *f = fopen((pre + "_buckets.txt").c_str(), "r"); char line[1024];
      while (fgets(line, sizeof line, f)) {
          int b; unsigned long long co; char code[128];
          if (sscanf(line, "%d %llx %127s", &b, &co, code) != 3) continue;
          Code3 c; for (int i = 0; i < 50; i++) { char h = code[i]; c[i] = (u8)(h <= '9' ? h - '0' : h - 'a' + 10); }
          BUCKET_OF[c] = b; if ((int)BCOARSE.size() <= b) BCOARSE.resize(b + 1); BCOARSE[b] = co;
      } fclose(f); }
    { FILE *f = fopen((pre + "_reps.txt").c_str(), "r"); char line[1024];
      while (fgets(line, sizeof line, f)) {
          RepInfo r; long long st; unsigned long long orb, a, b, c;
          if (sscanf(line, "%d %d %lld %llu %llx %llx %llx", &r.id, &r.bucket, &st, &orb, &a, &b, &c) != 7) continue;
          r.stab = st; r.orbit = orb; r.f[0] = to_packed(a); r.f[1] = to_packed(b); r.f[2] = to_packed(c); REPS.push_back(r);
      } fclose(f); }
    RANK.assign(BCOARSE.size(), -1);
    if (prio && strcmp(prio, "-")) {
        FILE *f = fopen(prio, "r"); char line[256];
        while (fgets(line, sizeof line, f)) { int b, r; if (sscanf(line, "%d %d", &b, &r) == 2) RANK[b] = r; }
        fclose(f);
        // ranks distinct, every bucket ranked, coarse classes contiguous
        std::vector<std::pair<int, int>> v; for (int b = 0; b < (int)RANK.size(); b++) { if (RANK[b] < 0) { fprintf(stderr, "bucket %d unranked\n", b); exit(1); } v.push_back({RANK[b], b}); }
        std::sort(v.begin(), v.end());
        for (size_t i = 1; i < v.size(); i++) if (v[i].first == v[i - 1].first) { fprintf(stderr, "rank tie\n"); exit(1); }
        std::unordered_map<u64, int> seen; u64 last = ~0ull;
        for (auto &p : v) { u64 c = BCOARSE[p.second]; if (c != last) { if (seen.count(c)) { fprintf(stderr, "coarse class not contiguous in prio\n"); exit(1); } seen[c] = p.first; last = c; } }
        CRANK = seen;
    }
}

// compare the 3-subspace with labels L against R (bucket bR): +1 above, 0 same bucket, -1 below; -2 unknown (a bug)
static inline int cmp_bucket(const Labels3 &L, int bR, int *bout = nullptr) {
    u64 c = coarse3(L);
    if (c != BCOARSE[bR]) {
        auto it = CRANK.find(c); if (it == CRANK.end()) return -2;
        return it->second > CRANK[BCOARSE[bR]] ? 1 : -1;
    }
    Code3 code; code3(L, code);
    auto it = BUCKET_OF.find(code); if (it == BUCKET_OF.end()) return -2;
    if (bout) *bout = it->second;
    if (it->second == bR) return 0;
    return RANK[it->second] > RANK[bR] ? 1 : -1;
}
static inline int bucket_of_labels(const Labels3 &L) { Code3 code; code3(L, code); auto it = BUCKET_OF.find(code); return it == BUCKET_OF.end() ? -1 : it->second; }

// ---------------------------------------------------------------------------------------------------------------
struct E3e { u32 ci, g; Set256 N; u8 rdim[8]; u8 rbas[8][4]; u8 pruned, cnt4, bad; };

struct RepWork {
    const RepInfo *R; int bR;
    u32 F[8]; Rads RR;
    int pos[25]; int npr; u64 S[25][5]; u64 full;
    Set256 nonrad; Set256 NS[25][4];
    std::vector<E3e> E;
    std::string err;
    // stats
    long long nplanes_all = 0, nplanes = 0, nkept = 0, npruned = 0; long long mhist[156] = {0}; int spotbad = 0;
    double t_scan = 0, t_prune = 0, t_pairs = 0;

    bool setup() {
        combos(R->f, 3, F); rads_of(F, 8, RR);
        u32 v[3] = {R->f[0], R->f[1], R->f[2]}; int piv[3];
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < i; j++) if (v[i] >> piv[j] & 1) v[i] ^= v[j];
            if (!v[i]) { err = "rep forms dependent"; return false; }
            unsigned long p; _BitScanReverse(&p, v[i]); piv[i] = (int)p;
            for (int j = 0; j < i; j++) if (v[j] >> piv[i] & 1) v[j] ^= v[i];
        }
        int n = 0; for (int q = 0; q < 28; q++) if (q != piv[0] && q != piv[1] && q != piv[2]) pos[n++] = q;
        u8 T[3][256]; for (int s = 0; s < 3; s++) ftab(R->f[s], T[s]);
        npr = 0; memset(S, 0, sizeof S); memset(NS, 0, sizeof NS); nonrad = {{0, 0, 0, 0}};
        for (int x = 1; x < 256; x++) {
            u8 vv[3] = {T[0][x], T[1][x], T[2][x]}; int r = dimspan(vv, 3);
            if (r < 2) { err = "rep not DR"; return false; }
            int need = r == 2 ? 5 : 4;
            Set256 sp = {{1, 0, 0, 0}}; sp = extend256(sp, x); u8 ys[5]; int ny = 0;
            for (int y = 1; y < 256 && ny < need; y++) {
                if (par32(T[0][x] & y) || par32(T[1][x] & y) || par32(T[2][x] & y) || in256(sp, y)) continue;
                ys[ny++] = (u8)y; sp = extend256(sp, y);
            }
            if (ny != need) { err = "K_x wrong"; return false; }
            if (r == 2) {
                if (npr >= 64) { err = "too many radical points"; return false; }
                for (int l = 0; l < 5; l++) { u32 m = WEDGE[x][ys[l]]; for (int j = 0; j < 25; j++) if (m >> pos[j] & 1) S[j][l] |= 1ull << npr; }
                npr++;
            } else {
                add256(nonrad, x);
                for (int l = 0; l < 4; l++) { u32 m = WEDGE[x][ys[l]]; for (int j = 0; j < 25; j++) if (m >> pos[j] & 1) add256(NS[j][l], x); }
            }
        }
        full = (1ull << npr) - 1;
        return true;
    }
    u32 form_of(u32 ci) const { return (u32)_pdep_u32(ci, posmask()); }
    u32 posmask() const { u32 m = 0; for (int j = 0; j < 25; j++) m |= 1u << pos[j]; return m; }

    void scan() {
        u32 pm = posmask();
        u32 g = 0; u64 s[5] = {0};
        for (u32 i = 1; i < (1u << 25); i++) {
            unsigned long j; _BitScanForward(&j, i);
            g ^= 1u << pos[j]; for (int l = 0; l < 5; l++) s[l] ^= S[j][l];
            if ((s[0] | s[1] | s[2] | s[3] | s[4]) != full) continue;
            bool deg = true; for (int c = 0; c < 8 && deg; c++) if (pf8(g ^ F[c])) deg = false;
            if (!deg) continue;
            E3e e; e.ci = (u32)_pext_u32(g, pm); e.g = g; e.pruned = 0; e.cnt4 = 0; e.bad = 0;
            E.push_back(e);
        }
        std::sort(E.begin(), E.end(), [](const E3e &a, const E3e &b) { return a.ci < b.ci; });
    }
    // spot check of the scan against the slow test: random cosets, and members
    int spot_scan(std::mt19937_64 &rng) {
        u32 pm = posmask(); int bad = 0;
        for (int q = 0; q < 3000; q++) {
            u32 ci = (u32)(rng() & ((1u << 25) - 1)); if (!ci) continue;
            if (q % 3 == 0 && !E.empty()) ci = E[rng() % E.size()].ci;
            u32 g = (u32)_pdep_u32(ci, pm);
            size_t lo = 0, hi = E.size(); while (lo < hi) { size_t mid = (lo + hi) / 2; if (E[mid].ci < ci) lo = mid + 1; else hi = mid; }
            bool in = lo < E.size() && E[lo].ci == ci;
            u32 b4[4] = {R->f[0], R->f[1], R->f[2], g};
            if (in != is_ddr(b4, 4)) bad++;
        }
        return bad;
    }

    // radicals, N(g), pruning and cnt4 for each g
    bool prune() {
        for (auto &e : E) {
            Rads Q; // 16 entries: 0..7 R's forms, 8..15 g + F[c]
            for (int c = 1; c < 8; c++) { Q.dim[c] = RR.dim[c]; memcpy(Q.bas[c], RR.bas[c], 8); }
            Set256 radpts = {{0, 0, 0, 0}};
            for (int c = 0; c < 8; c++) {
                u8 b[8]; int d = kernel(e.g ^ F[c], b);
                if (d != 2 && d != 4) { err = "new form rank"; return false; }
                e.rdim[c] = (u8)d; memcpy(e.rbas[c], b, 4); Q.dim[8 + c] = d; memcpy(Q.bas[8 + c], b, 8);
                Set256 sp = {{1, 0, 0, 0}}; for (int i = 0; i < d; i++) sp = extend256(sp, b[i]);
                for (int w = 0; w < 4; w++) radpts.w[w] |= sp.w[w];
            }
            radpts.w[0] &= ~1ull;
            // N(g) from the signature planes, cross-checked against the new radicals
            Set256 P[4]; memset(P, 0, sizeof P);
            for (int j = 0; j < 25; j++) if (e.ci >> j & 1) for (int l = 0; l < 4; l++) for (int w = 0; w < 4; w++) P[l].w[w] ^= NS[j][l].w[w];
            for (int w = 0; w < 4; w++) e.N.w[w] = nonrad.w[w] & ~(P[0].w[w] | P[1].w[w] | P[2].w[w] | P[3].w[w]);
            if (memcmp(&e.N, &radpts, sizeof radpts)) { err = "N(g) mismatch"; return false; }
            // the 14 other 3-subspaces of R + <g>
            for (int l = 0; l < 7 && !e.pruned; l++) {
                int p = FANO.lines[l][0], q = FANO.lines[l][1];
                int w0 = FANO.quads[l][0];
                for (int wi = 0; wi < 2; wi++) {
                    int w = wi ? w0 : 0; int idx[8];
                    for (int m = 0; m < 8; m++) { int rp = ((m & 1) ? p : 0) ^ ((m & 2) ? q : 0); idx[m] = (m & 4) ? 8 + (w ^ rp) : rp; }
                    Labels3 L; if (!labels3(Q, idx, L)) { err = "4-space line not DDR"; return false; }
                    int c = cmp_bucket(L, bR);
                    if (c == -2) { err = "unknown bucket (level 3 incomplete?)"; return false; }
                    if (c > 0) { e.pruned = 1; break; }
                    if (c == 0) e.cnt4++;
                }
            }
            if (e.pruned) npruned++;
        }
        return true;
    }

    // fills Rads for W5 = R + <g, h> from three E3 entries (g, h, g+h)
    void w5rads(const E3e &a, const E3e &b, const E3e &c, Rads &W) const {
        for (int i = 1; i < 8; i++) { W.dim[i] = RR.dim[i]; memcpy(W.bas[i], RR.bas[i], 8); }
        const E3e *ee[3] = {&a, &b, &c};
        for (int t = 0; t < 3; t++) for (int i = 0; i < 8; i++) { int k = 8 * (t + 1) + i; W.dim[k] = ee[t]->rdim[i]; memcpy(W.bas[k], ee[t]->rbas[i], 4); }
    }

    bool pairs(FILE *out, bool count_all) {
        std::vector<u64> bm(1u << 19, 0), bmall(count_all ? (1u << 19) : 0, 0);
        std::vector<int> live;
        for (int i = 0; i < (int)E.size(); i++) { if (count_all) bmall[E[i].ci >> 6] |= 1ull << (E[i].ci & 63); if (!E[i].pruned) { bm[E[i].ci >> 6] |= 1ull << (E[i].ci & 63); live.push_back(i); } }
        auto find = [&](u32 ci) { int lo = 0, hi = (int)E.size() - 1; while (lo < hi) { int mid = (lo + hi) / 2; if (E[mid].ci < ci) lo = mid + 1; else hi = mid; } return lo; };
        // unfiltered count of DDR 5-spaces over R: planes in E3 with disjoint N
        if (count_all) {
            int chk_yes = 0, chk_no = 0;
            for (size_t a = 0; a < E.size(); a++) for (size_t b = a + 1; b < E.size(); b++) {
                u32 x = E[a].ci ^ E[b].ci; if (x < E[b].ci) continue;
                if (!(bmall[x >> 6] >> (x & 63) & 1)) continue;
                const Set256 &A = E[a].N, &B = E[b].N;
                bool meet = (A.w[0] & B.w[0]) | (A.w[1] & B.w[1]) | (A.w[2] & B.w[2]) | (A.w[3] & B.w[3]);
                // spot checks: the first planes either way against the slow test
                if ((!meet && chk_yes < 150) || (meet && chk_no < 150)) {
                    u32 b5[5] = {R->f[0], R->f[1], R->f[2], E[a].g, E[b].g};
                    if (is_ddr(b5, 5) == meet) spotbad++;
                    if (meet) chk_no++; else chk_yes++;
                }
                if (meet) continue;
                nplanes_all++;
            }
        }
        std::vector<std::array<int, 8>> trans;   // the 112 transversal 3-subspaces as 5-bit index tuples
        for (int p = 1; p < 8; p++) {
            int reps[4], nr = 0; for (int w = 0; w < 8; w++) if (w < (w ^ p)) reps[nr++] = w;
            for (int i1 = 0; i1 < 4; i1++) for (int i2 = 0; i2 < 4; i2++) {
                std::array<int, 8> t; int b0 = p, b1 = 8 | reps[i1], b2 = 16 | reps[i2];
                for (int m = 0; m < 8; m++) t[m] = ((m & 1) ? b0 : 0) ^ ((m & 2) ? b1 : 0) ^ ((m & 4) ? b2 : 0);
                trans.push_back(t);
            }
        }
        for (size_t ai = 0; ai < live.size(); ai++) for (size_t bi = ai + 1; bi < live.size(); bi++) {
            const E3e &A = E[live[ai]], &B = E[live[bi]];
            u32 x = A.ci ^ B.ci; if (x < B.ci) continue;
            if (!(bm[x >> 6] >> (x & 63) & 1)) continue;
            if ((A.N.w[0] & B.N.w[0]) | (A.N.w[1] & B.N.w[1]) | (A.N.w[2] & B.N.w[2]) | (A.N.w[3] & B.N.w[3])) continue;
            const E3e &C = E[find(x)];
            if (C.ci != x || C.pruned) { err = "plane lookup"; return false; }
            nplanes++;
            Rads W; w5rads(A, B, C, W);
            int m = 1 + A.cnt4 + B.cnt4 + C.cnt4; bool keep = true;
            for (auto &t : trans) {
                Labels3 L; if (!labels3(W, t.data(), L)) { err = "5-space line not DDR"; return false; }
                int c = cmp_bucket(L, bR);
                if (c == -2) { err = "unknown bucket in a 5-space (level 3 incomplete?)"; return false; }
                if (c > 0) { keep = false; break; }
                if (c == 0) m++;
            }
            if (!keep) continue;
            if (nkept < 50) { u32 b5[5] = {R->f[0], R->f[1], R->f[2], A.g, B.g}; if (!is_ddr(b5, 5)) spotbad++; }
            nkept++; mhist[m]++;
            fprintf(out, "W %016llx %016llx %016llx %016llx %016llx %d\n", (unsigned long long)to_rows(R->f[0]), (unsigned long long)to_rows(R->f[1]),
                    (unsigned long long)to_rows(R->f[2]), (unsigned long long)to_rows(A.g), (unsigned long long)to_rows(B.g), m);
        }
        return true;
    }
};

static bool file_done(const std::string &fn) {
    FILE *f = fopen(fn.c_str(), "r"); if (!f) return false;
    char line[4096]; bool done = false; while (fgets(line, sizeof line, f)) if (!strncmp(line, "DONE", 4)) done = true;
    fclose(f); return done;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "see header\n"); return 1; }
    init(); FANO.build();
    std::string mode = argv[1];
    if (mode == "samples") {
        load(argv[2], argv[3]);
        auto sub = subspaces3(5);
        FILE *f = fopen(argv[4], "r"); char line[1024]; int ns = 0;
        std::vector<long long> occ(BCOARSE.size(), 0), cont(BCOARSE.size(), 0);
        while (fgets(line, sizeof line, f)) {
            char *p = strrchr(line, '|'); p = p ? p + 1 : line;
            u64 r[5]; int got = 0; char *e;
            for (; got < 5; got++) { while (*p == ' ') p++; if (!isxdigit((unsigned char)*p)) break; r[got] = strtoull(p, &e, 16); p = e; }
            if (got < 5) continue;
            u32 b[5]; for (int i = 0; i < 5; i++) b[i] = to_packed(r[i]);
            if (!is_ddr(b, 5)) { printf("sample %d not DDR\n", ns); continue; }
            u32 F[32]; combos(b, 5, F); Rads W; rads_of(F, 32, W);
            std::vector<int> seen(BCOARSE.size(), 0); int top = -1, toprank = -1, m = 0;
            printf("subs %d", ns);
            for (auto &t : sub) {
                Labels3 L; if (!labels3(W, t.data(), L)) { printf("bad labels\n"); return 1; }
                int bk = bucket_of_labels(L); if (bk < 0) { printf("sample %d: UNKNOWN BUCKET\n", ns); return 1; }
                occ[bk]++; seen[bk]++; printf(" %d", bk);
                if (RANK[bk] > toprank) { toprank = RANK[bk]; top = bk; m = 0; }
                if (bk == top) m++;
            }
            printf("\n");
            for (size_t i = 0; i < seen.size(); i++) if (seen[i]) cont[i]++;
            printf("sample %d top bucket %d rank %d m %d\n", ns, top, toprank, m);
            ns++;
        }
        for (size_t i = 0; i < occ.size(); i++) printf("bucket %zu occ %lld in %lld samples\n", i, occ[i], cont[i]);
        return 0;
    }
    if (mode == "run") {
        load(argv[2], argv[3]);
        std::string outdir = argv[4]; int first = atoi(argv[5]), last = atoi(argv[6]); int threads = argc > 7 ? atoi(argv[7]) : 1;
        bool count_all = true;
        std::vector<int> todo; for (int i = first; i <= last && i < (int)REPS.size(); i++) { char fn[64]; sprintf(fn, "/r%03d.txt", i); if (!file_done(outdir + fn)) todo.push_back(i); }
        printf("%zu reps to do\n", todo.size()); fflush(stdout);
        std::atomic<int> fails(0);
        omp_set_num_threads(threads);
        #pragma omp parallel for schedule(dynamic, 1)
        for (int ti = 0; ti < (int)todo.size(); ti++) {
            int i = todo[ti]; char fn[64]; sprintf(fn, "/r%03d.txt", i);
            std::string path = outdir + fn, tmp = path + ".tmp";
            auto t0 = std::chrono::steady_clock::now();
            auto el = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
            RepWork *W = new RepWork(); W->R = &REPS[i]; W->bR = REPS[i].bucket;
            FILE *out = fopen(tmp.c_str(), "w");
            fprintf(out, "R %d bucket %d rank %d stab %lld orbit %llu\n", i, W->bR, RANK[W->bR], (long long)REPS[i].stab, (unsigned long long)REPS[i].orbit);
            bool ok = W->setup();
            std::mt19937_64 rng(1000 + i);
            if (ok) { W->scan(); W->t_scan = el(); W->spotbad += W->spot_scan(rng); ok = W->prune(); W->t_prune = el(); }
            if (ok) { ok = W->pairs(out, count_all); W->t_pairs = el(); }
            if (ok && W->spotbad) { ok = false; W->err = "spot checks against the slow DDR test failed: " + std::to_string(W->spotbad); }
            if (!ok) { fprintf(out, "ERROR %s\n", W->err.c_str()); fclose(out); fails++; printf("rep %d ERROR %s\n", i, W->err.c_str()); fflush(stdout); delete W; continue; }
            fprintf(out, "MHIST"); for (int m = 1; m <= 155; m++) if (W->mhist[m]) fprintf(out, " %d:%lld", m, W->mhist[m]); fprintf(out, "\n");
            fprintf(out, "DONE %d E3 %zu pruned %lld planes_all %lld planes %lld kept %lld radpts %d time %.2f %.2f %.2f\n", i, W->E.size(), W->npruned, W->nplanes_all,
                    W->nplanes, W->nkept, W->npr, W->t_scan, W->t_prune, W->t_pairs);
            fclose(out);
            remove(path.c_str()); rename(tmp.c_str(), path.c_str());
            printf("rep %d: E3 %zu pruned %lld all5 %lld planes %lld kept %lld, %.1f s (scan %.1f prune %.1f)\n", i, W->E.size(), W->npruned, W->nplanes_all, W->nplanes, W->nkept, el(), W->t_scan, W->t_prune - W->t_scan);
            fflush(stdout);
            delete W;
        }
        return fails ? 1 : 0;
    }
    if (mode == "check") {
        // end to end: each given DDR 5-space, moved onto the representative R of its top 3-subspace's orbit, must be
        // in R's kept list, with the same m
        load(argv[2], argv[3]);
        std::string l5 = argv[4];
        auto sub = subspaces3(5); auto ob3 = ordered_bases(3);
        auto rref5 = [](const u32 *b) { std::array<u32, 5> r; u32 v[5]; memcpy(v, b, sizeof v); int pv[5];
            for (int i = 0; i < 5; i++) { for (int j = 0; j < i; j++) if (v[i] >> pv[j] & 1) v[i] ^= v[j];
                unsigned long p; _BitScanReverse(&p, v[i]); pv[i] = (int)p; for (int j = 0; j < i; j++) if (v[j] >> pv[i] & 1) v[j] ^= v[i]; }
            for (int i = 0; i < 5; i++) r[i] = v[i]; std::sort(r.begin(), r.end()); return r; };
        std::map<int, std::map<std::array<u32, 5>, int>> kept;   // per rep: rref -> m
        auto load_rep = [&](int r) {
            if (kept.count(r)) return; auto &K = kept[r];
            char fn[64]; sprintf(fn, "/r%03d.txt", r); FILE *f = fopen((l5 + fn).c_str(), "r"); if (!f) return; char line[1024];
            while (fgets(line, sizeof line, f)) { if (line[0] != 'W') continue; unsigned long long a[5]; int m;
                if (sscanf(line + 2, "%llx %llx %llx %llx %llx %d", &a[0], &a[1], &a[2], &a[3], &a[4], &m) != 6) continue;
                u32 b[5]; for (int i = 0; i < 5; i++) b[i] = to_packed(a[i]); K[rref5(b)] = m; }
            fclose(f); };
        FILE *f = fopen(argv[5], "r"); char line[1024]; int ns = 0, found = 0, mok = 0;
        while (fgets(line, sizeof line, f)) {
            char *p = strrchr(line, '|'); p = p ? p + 1 : line; while (*p == ' ') p++; if (p[0] == 'W' && p[1] == ' ') p += 2;
            u64 r[5]; int got = 0; char *e;
            for (; got < 5; got++) { while (*p == ' ') p++; if (!isxdigit((unsigned char)*p)) break; r[got] = strtoull(p, &e, 16); p = e; }
            if (got < 5) continue;
            u32 b[5]; for (int i = 0; i < 5; i++) b[i] = to_packed(r[i]);
            u32 F[32]; combos(b, 5, F); Rads Wr; rads_of(F, 32, Wr);
            int top = -1, toprank = -1, m = 0, topsub = -1;
            for (int si = 0; si < (int)sub.size(); si++) {
                Labels3 L; labels3(Wr, sub[si].data(), L); int bk = bucket_of_labels(L);
                if (bk < 0) { printf("sample %d: unknown bucket\n", ns); return 1; }
                if (RANK[bk] > toprank) { toprank = RANK[bk]; top = bk; m = 0; topsub = si; }
                if (bk == top) m++;
            }
            u32 U[3] = {F[sub[topsub][1]], F[sub[topsub][2]], F[sub[topsub][4]]};
            int rep = -1; u8 cols[8];
            for (auto &R : REPS) if (R.bucket == top && isomorphic(R.f, U, 3, ob3, cols)) { rep = R.id; break; }
            if (rep < 0) { printf("sample %d: no representative isomorphic to its top 3-subspace\n", ns); ns++; continue; }
            u32 g5[5]; for (int i = 0; i < 5; i++) g5[i] = pullback(b[i], cols);
            u32 R3[3]; memcpy(R3, REPS[rep].f, sizeof R3);
            // g*W5 must contain R
            u32 G[32]; combos(g5, 5, G); int hit = 0; for (int q = 0; q < 3; q++) for (int c = 1; c < 32; c++) if (G[c] == R3[q]) { hit++; break; }
            load_rep(rep);
            auto key = rref5(g5); auto it = kept[rep].find(key);
            bool in = it != kept[rep].end();
            found += in; if (in && it->second == m) mok++;
            printf("sample %d: top bucket %d m %d rep %d contains R %s, in kept list %s%s\n", ns, top, m, rep, hit == 3 ? "yes" : "NO", in ? "yes" : "NO",
                   in ? (it->second == m ? " (m agrees)" : " (m DIFFERS)") : "");
            ns++;
        }
        printf("# %d samples, %d found in the kept lists, %d with m agreeing\n", ns, found, mok);
        return found == ns && mok == ns ? 0 : 1;
    }
    fprintf(stderr, "unknown mode\n"); return 1;
}
