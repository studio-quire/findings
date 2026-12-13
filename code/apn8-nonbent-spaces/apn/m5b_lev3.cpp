// m5b_lev3: the GL(8,2)-orbits of DDR 3-spaces, with an exact mass check per invariant bucket.
// Every DDR 3-space contains a DDR pencil, and every pencil is in the orbit of one of the four representatives P_t
// (m5b_pencils). For each P_t, a Gray-code pass over the 2^26 cosets g + P_t lists every DDR 3-space <P_t, g>:
// disjoint radicals <=> at each radical point x of P_t, g(x, .) is not zero on K_x = {y : a(x,y) = b(x,y) = 0}
// (6 bits per point), and then the four new forms must be degenerate. Each 3-space gets tau3 (m5b_tau.h).
// For a bucket B of equal tau3, double counting pencils gives its exact size
//     |B| = (1/7) sum_t N_2(t) * #{3-spaces over P_t in B}.
// Representatives are drawn from B (each new one tested against those found, isomorphism by the isometry search),
// with stabilisers by the same search, until the orbit sizes |GL(8,2)|/|Stab| add up to |B| exactly.
//   m5b_lev3 <pencils.txt> <out prefix> [threads]
// Claude Opus 5.5, 2026-12-13 (search B).
#include "m5b_tau.h"
#include "m5b_u128.h"
#include <omp.h>
#include <random>
#include <chrono>
using namespace m5b;

struct Pencil { int t; u64 N; i64 stab; u32 a, b; };

struct Scan {   // the DDR 3-spaces <a, b, g> over a pencil, g = coset reps with zeros at a, b's pivots
    u32 a, b; int pos[26]; int npts; u64 S[26][6]; u64 full;
    void setup(u32 a_, u32 b_) {
        a = a_; b = b_;
        // RREF of {a, b}: pivots = highest bits
        u32 x = a, y = b; unsigned long p1, p2;
        _BitScanReverse(&p1, x); if (y >> p1 & 1) y ^= x; _BitScanReverse(&p2, y); if (x >> p2 & 1) x ^= y;
        int n = 0; for (int q = 0; q < 28; q++) if (q != (int)p1 && q != (int)p2) pos[n++] = q;
        // radical points and K_x / x
        u8 Ta[256], Tb[256]; ftab(a, Ta); ftab(b, Tb);
        npts = 0; memset(S, 0, sizeof S);
        for (int xp = 1; xp < 256; xp++) {
            u8 v[2] = {Ta[xp], Tb[xp]}; int r = dimspan(v, 2);
            if (r == 2) continue;
            if (r != 1) { fprintf(stderr, "pencil not DR\n"); exit(1); }
            Set256 sp = {{1, 0, 0, 0}}; sp = extend256(sp, xp); int ny = 0; u8 ys[6];
            for (int yp = 1; yp < 256 && ny < 6; yp++) {
                if (par32(Ta[xp] & yp) || par32(Tb[xp] & yp) || in256(sp, yp)) continue;
                ys[ny++] = (u8)yp; sp = extend256(sp, yp);
            }
            if (ny != 6) { fprintf(stderr, "K_x wrong\n"); exit(1); }
            for (int l = 0; l < 6; l++) { u32 m = WEDGE[xp][ys[l]]; for (int j = 0; j < 26; j++) if (m >> pos[j] & 1) S[j][l] |= 1ull << npts; }
            npts++;
        }
        full = (1ull << npts) - 1;
    }
    u32 form_of(u32 idx) const { u32 g = 0; for (int j = 0; j < 26; j++) if (idx >> j & 1) g |= 1u << pos[j]; return g; }
    // all DDR 3-spaces: returns the g's
    void run(std::vector<u32> &out, int threads) const {
        const int CH = 64; const u32 per = 1u << 20;
        std::vector<std::vector<u32>> part(CH);
        omp_set_num_threads(threads);
        #pragma omp parallel for schedule(dynamic, 1)
        for (int q = 0; q < CH; q++) {
            u32 i0 = (u32)q * per, gi = i0 ^ (i0 >> 1);
            u32 g = form_of(gi); u64 s[6] = {0};
            for (int j = 0; j < 26; j++) if (gi >> j & 1) for (int l = 0; l < 6; l++) s[l] ^= S[j][l];
            std::vector<u32> &o = part[q];
            for (u32 i = i0; i < i0 + per; i++) {
                if (i != i0) { unsigned long j; _BitScanForward(&j, i); g ^= 1u << pos[j]; for (int l = 0; l < 6; l++) s[l] ^= S[j][l]; }
                if (!g) continue;
                if ((s[0] | s[1] | s[2] | s[3] | s[4] | s[5]) != full) continue;
                if (pf8(g) || pf8(g ^ a) || pf8(g ^ b) || pf8(g ^ a ^ b)) continue;
                o.push_back(g);
            }
        }
        for (auto &p : part) out.insert(out.end(), p.begin(), p.end());
    }
};

static bool code_of(u32 a, u32 b, u32 g, Code3 &code, u64 &coarse) {
    u32 F[8]; u32 bb[3] = {a, b, g}; combos(bb, 3, F);
    Rads R; rads_of(F, 8, R);
    int idx[8]; for (int c = 0; c < 8; c++) idx[c] = c;
    Labels3 L; if (!labels3(R, idx, L)) return false;
    coarse = coarse3(L); code3(L, code); return true;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "m5b_lev3 <pencils.txt> <out prefix> [threads]\n"); return 1; }
    int threads = argc > 3 ? atoi(argv[3]) : 4;
    init(); FANO.build();
    std::vector<Pencil> P;
    { FILE *f = fopen(argv[1], "r"); char line[512];
      while (fgets(line, sizeof line, f)) { Pencil p; int r0, r1, r2, sp; unsigned long long N, ra, rb; long long st;
        if (sscanf(line, "%d %d %d %d %d %llu %lld %llx %llx", &p.t, &r0, &r1, &r2, &sp, &N, &st, &ra, &rb) == 9) { p.N = N; p.stab = st; p.a = to_packed(ra); p.b = to_packed(rb); P.push_back(p); } }
      fclose(f); }
    printf("%zu pencil types\n", P.size());
    auto T0 = std::chrono::steady_clock::now();
    auto secs = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - T0).count(); };
    std::unordered_map<Code3, int, Code3Hash> bid; std::vector<Code3> bcode; std::vector<u64> bcoarse;
    std::vector<std::array<u64, 4>> bcnt;
    struct Mem { u32 bucket, g; u8 t; };
    std::vector<Mem> mem;
    std::mt19937_64 rng(777);
    for (auto &p : P) {
        Scan sc; sc.setup(p.a, p.b);
        // spot check of the fast test against the slow one
        int bad = 0;
        for (int q = 0; q < 3000; q++) {
            u32 g = sc.form_of((u32)(rng() & ((1u << 26) - 1))); if (!g) continue;
            u64 s[6] = {0}; for (int j = 0; j < 26; j++) if (g >> sc.pos[j] & 1) for (int l = 0; l < 6; l++) s[l] ^= sc.S[j][l];
            bool fast = (s[0] | s[1] | s[2] | s[3] | s[4] | s[5]) == sc.full && !pf8(g) && !pf8(g ^ p.a) && !pf8(g ^ p.b) && !pf8(g ^ p.a ^ p.b);
            u32 bb[3] = {p.a, p.b, g};
            if (fast != is_ddr(bb, 3)) bad++;
        }
        std::vector<u32> gs; sc.run(gs, threads);
        // force some positives through the slow test too
        for (int q = 0; q < 2000 && !gs.empty(); q++) { u32 g = gs[rng() % gs.size()]; u32 bb[3] = {p.a, p.b, g}; if (!is_ddr(bb, 3)) bad++; }
        printf("type %d: %zu DDR 3-spaces over P_t (radical points %d), spot checks bad %d, %.1f s\n", p.t, gs.size(), sc.npts, bad, secs());
        if (bad) { printf("FAIL\n"); return 1; }
        // codes
        const size_t B = 1 << 20;
        std::vector<Code3> codes(B); std::vector<u64> co(B); std::vector<char> okv(B);
        for (size_t s0 = 0; s0 < gs.size(); s0 += B) {
            size_t n = std::min(B, gs.size() - s0);
            #pragma omp parallel for schedule(dynamic, 4096)
            for (long long i = 0; i < (long long)n; i++) okv[i] = code_of(p.a, p.b, gs[s0 + i], codes[i], co[i]);
            for (size_t i = 0; i < n; i++) {
                if (!okv[i]) { printf("FAIL: a line of a DDR 3-space is not a DDR pencil type\n"); return 1; }
                auto it = bid.find(codes[i]); int id;
                if (it == bid.end()) { id = (int)bcode.size(); bid[codes[i]] = id; bcode.push_back(codes[i]); bcoarse.push_back(co[i]); bcnt.push_back({0, 0, 0, 0}); }
                else id = it->second;
                bcnt[id][p.t]++;
                mem.push_back({(u32)id, gs[s0 + i], (u8)p.t});
            }
        }
        printf("  coded, %zu buckets so far, %.1f s\n", bcode.size(), secs());
    }
    // group members by bucket
    int nb = (int)bcode.size();
    std::vector<std::vector<u32>> byb(nb);   // indices into mem
    for (u32 i = 0; i < mem.size(); i++) byb[mem[i].bucket].push_back(i);
    // exact bucket sizes
    std::vector<U128> bsize(nb); U128 N3; bool intok = true;
    for (int b = 0; b < nb; b++) {
        U128 s; for (auto &p : P) s += U128::mul(p.N, bcnt[b][p.t]);
        if (s.divmod(7)) intok = false;
        bsize[b] = s; N3 += s;
    }
    printf("%d buckets; N_3 = %s; bucket sizes integral: %s; %.1f s\n", nb, N3.str().c_str(), intok ? "yes" : "NO", secs());
    // representatives
    auto ob3 = ordered_bases(3);
    struct Rep { int bucket; u32 f[3]; i64 stab; u64 orbit; int t; u32 g; };
    std::vector<std::vector<Rep>> reps(nb); std::vector<int> tested(nb, 0), status(nb, 0);
    #pragma omp parallel for schedule(dynamic, 1)
    for (int b = 0; b < nb; b++) {
        U128 sum;
        for (u32 mi : byb[b]) {
            if (sum == bsize[b]) break;
            const Mem &m = mem[mi]; const Pencil *pp = nullptr; for (auto &p : P) if (p.t == m.t) pp = &p;
            u32 f[3] = {pp->a, pp->b, m.g};
            bool isnew = true;
            for (auto &r : reps[b]) { tested[b]++; if (isomorphic(f, r.f, 3, ob3)) { isnew = false; break; } }
            if (!isnew) continue;
            i64 st = stabilizer_order(f, 3, ob3);
            Rep r; r.bucket = b; memcpy(r.f, f, sizeof f); r.stab = st; r.orbit = (st > 0 && GL8 % (u64)st == 0) ? GL8 / (u64)st : 0; r.t = m.t; r.g = m.g;
            if (!r.orbit) { status[b] = 2; break; }
            reps[b].push_back(r); sum += U128::mul(r.orbit, 1);
            if (bsize[b] < sum) { status[b] = 4; break; }
        }
        status[b] = status[b] ? status[b] : (sum == bsize[b] ? 1 : 3);
    }
    int nrep = 0, nfail = 0; U128 mass;
    std::string pre = argv[2];
    FILE *fb = fopen((pre + "_buckets.txt").c_str(), "w"), *fr = fopen((pre + "_reps.txt").c_str(), "w");
    for (int b = 0; b < nb; b++) {
        fprintf(fb, "%d %016llx ", b, (unsigned long long)bcoarse[b]); for (u8 v : bcode[b]) fprintf(fb, "%x", v);
        fprintf(fb, " %llu %llu %llu %llu %s %zu %d %s\n", bcnt[b][0], bcnt[b][1], bcnt[b][2], bcnt[b][3], bsize[b].str().c_str(), reps[b].size(), tested[b],
                status[b] == 1 ? "OK" : status[b] == 2 ? "BADSTAB" : status[b] == 4 ? "OVER" : "SHORT");
        if (status[b] != 1) nfail++;
        for (auto &r : reps[b]) {
            fprintf(fr, "%d %d %lld %llu %016llx %016llx %016llx %d %07x\n", nrep, b, (long long)r.stab, (unsigned long long)r.orbit,
                    (unsigned long long)to_rows(r.f[0]), (unsigned long long)to_rows(r.f[1]), (unsigned long long)to_rows(r.f[2]), r.t, r.g);
            mass += U128::mul(r.orbit, 1); nrep++;
        }
    }
    fclose(fb); fclose(fr);
    printf("%d representatives in %d buckets; %d buckets failed; sum of orbit sizes %s %s N_3; %.1f s\n", nrep, nb, nfail, mass.str().c_str(), mass == N3 ? "==" : "!=", secs());
    return nfail || mass != N3;
}
