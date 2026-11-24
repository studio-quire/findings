// t64_solve: the type-64 problem for Herm_n(F_4), n = 3, 4, 5: every F_2-subspace V of dimension 2n such that each
// point of PG(n-1, 4) is the radical of exactly one nonzero element of V (Bellini's Prop. 18; n = 5 is his open
// type 64 in dimension 10, n = 4 the dimension-8 analogue, n = 3 dimension 6).
// Search: V contains H1 = diag(0, 1, ..., 1); then, point by point, the lowest uncovered point p gets the element of
// V with radical p, chosen among all rank-(n-1) matrices with radical p, such that every element of the new coset
// has rank >= n-1 and the rank-(n-1) ones have radicals not yet covered. Each V containing H1 is reached by exactly
// one path (the element with a given radical is unique), so leaves count spaces exactly.
// Codes: bits 0..n-1 the diagonal (in F_2), then two bits per upper entry (i<j lexicographic), F_4 = 0,1,w,w^2 as
// 0..3 (coordinates in the basis 1, w). Same layout as Bellini's seeds64.txt.
// Usage: t64_solve count <n> <out>            exhaustive; S lines (2n hex codes) and node counts per level
//        t64_solve knuth <n> <probes> <seed>  Knuth's estimate of the tree size
// Rowen (Claude Opus 5.5), 2026-11-24.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <random>
#include <chrono>
#include <array>
#include <set>
#include <map>
typedef uint32_t u32; typedef uint64_t u64;

static const int MUL[4][4] = {{0,0,0,0},{0,1,2,3},{0,2,3,1},{0,3,1,2}};
static const int INV[4] = {0, 1, 3, 2};
static const int CONJ[4] = {0, 1, 3, 2};

static int n, NB, P, D;                 // n, bits per code (n^2), points, dim V = 2n
static std::vector<uint8_t> rk;         // rank of every code
static std::vector<uint16_t> rad;       // radical point of rank-(n-1) codes
static std::vector<std::vector<u32>> cand;   // per point: codes of rank n-1 with that radical
static std::vector<int> ptidx;          // base-4 vector -> point index

static void decode(u32 c, int H[5][5]) {
    for (int i = 0; i < n; i++) H[i][i] = (c >> i) & 1;
    int q = n;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) {
        int h = ((c >> q) & 1) | (((c >> (q + 1)) & 1) << 1); q += 2;
        H[i][j] = h; H[j][i] = CONJ[h];
    }
}

// rank over F_4; if rank == n-1, the normalized kernel vector as a base-4 number in *kv
static int rank_ker(u32 c, int* kv) {
    int M[5][5]; decode(c, M);
    int piv[5], r = 0;
    for (int col = 0; col < n; col++) {
        int p = -1; for (int i = r; i < n; i++) if (M[i][col]) { p = i; break; }
        if (p < 0) continue;
        for (int k = 0; k < n; k++) { int t = M[r][k]; M[r][k] = M[p][k]; M[p][k] = t; }
        int iv = INV[M[r][col]]; for (int k = 0; k < n; k++) M[r][k] = MUL[iv][M[r][k]];
        for (int i = 0; i < n; i++) if (i != r && M[i][col]) { int f = M[i][col]; for (int k = 0; k < n; k++) M[i][k] ^= MUL[f][M[r][k]]; }
        piv[r++] = col;
    }
    if (r == n - 1 && kv) {
        int isp[5] = {0}; for (int i = 0; i < r; i++) isp[piv[i]] = 1;
        int fcol = 0; while (isp[fcol]) fcol++;
        int x[5] = {0}; x[fcol] = 1;
        for (int i = 0; i < r; i++) x[piv[i]] = M[i][fcol];
        int k = 0; while (!x[k]) k++;
        int iv = INV[x[k]]; int v = 0, b = 1;
        for (int i = 0; i < n; i++) { v += MUL[iv][x[i]] * b; b *= 4; }
        *kv = v;
    }
    return r;
}

static void setup(int n_) {
    n = n_; NB = n * n; D = 2 * n;
    int V4 = 1; for (int i = 0; i < n; i++) V4 *= 4;
    ptidx.assign(V4, -1); P = 0;
    for (int v = 1; v < V4; v++) {       // normalized: first nonzero coordinate (lowest index) is 1
        int t = v, first = -1; for (int i = 0; i < n; i++) { if (t % 4 && first < 0) first = t % 4; t /= 4; }
        if (first == 1) ptidx[v] = P++;
    }
    u32 NC = 1u << NB; rk.assign(NC, 0); rad.assign(NC, 0xFFFF); cand.assign(P, {});
    for (u32 c = 0; c < NC; c++) {
        int kv = -1; int r = rank_ker(c, &kv); rk[c] = (uint8_t)r;
        if (r == n - 1) { int p = ptidx[kv]; rad[c] = (uint16_t)p; cand[p].push_back(c); }
    }
}

static u32 el[1 << 10];
static uint8_t cov[512];
static int ncov;
static long long nodes[12];
static FILE* out;
static long long nsol;

// try to add H to V_k (2^k elements in el); on success extend el and cov, return number of points covered
static int try_add(u32 H, int k, int* marked) {
    int m = 0, sz = 1 << k;
    for (int i = 0; i < sz; i++) {
        u32 c = el[i] ^ H; int r = rk[c];
        if (r < n - 1) goto fail;
        if (r == n - 1) { int q = rad[c]; if (cov[q]) goto fail; cov[q] = 1; marked[m++] = q; }
    }
    for (int i = 0; i < sz; i++) el[sz + i] = el[i] ^ H;
    return m;
fail:
    for (int t = 0; t < m; t++) cov[marked[t]] = 0;
    return -1;
}
static void undo(int* marked, int m) { for (int t = 0; t < m; t++) cov[marked[t]] = 0; }

static u32 basis[12];
static void search(int k) {
    nodes[k]++;
    if (k == D) {
        if (ncov == P) {
            nsol++;
            if (out) { fprintf(out, "S"); for (int i = 0; i < D; i++) fprintf(out, " %07x", basis[i]); fprintf(out, "\n"); }
        }
        return;
    }
    int p = 0; while (cov[p]) p++;
    int marked[1024];
    for (u32 H : cand[p]) {
        int m = try_add(H, k, marked);
        if (m < 0) continue;
        ncov += m; basis[k] = H;
        search(k + 1);
        ncov -= m; undo(marked, m);
    }
}

static u32 h1code() { u32 c = 0; for (int i = 1; i < n; i++) c |= 1u << i; return c; }

// ---- the group, for n = 4: g = (P, f), H -> P^* H^(f) P (H^(1) = entrywise conjugate). G1 = Stab(H1):
// P = [[a, r], [0, Q]] with Q in U(3,2) (Q^* Q = I), a in F_4^*, r in F_4^3; 3 * 64 * 648 * 2 = 248,832 elements.
struct Gel { int P[4][4]; int f; };
static u32 encode(int H[5][5]) {
    u32 c = 0;
    for (int i = 0; i < n; i++) { if (H[i][i] > 1) { fprintf(stderr, "non-Hermitian diagonal\n"); exit(1); } c |= (u32)H[i][i] << i; }
    int q = n;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) {
        if (H[j][i] != CONJ[H[i][j]]) { fprintf(stderr, "not Hermitian\n"); exit(1); }
        c |= (u32)(H[i][j] & 1) << q; c |= (u32)(H[i][j] >> 1) << (q + 1); q += 2;
    }
    return c;
}
static u32 act(const Gel& g, u32 c) {
    int H[5][5], M[5][5], R[5][5]; decode(c, H);
    if (g.f) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) H[i][j] = CONJ[H[i][j]];
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { int s = 0; for (int l = 0; l < n; l++) s ^= MUL[H[i][l]][g.P[l][j]]; M[i][j] = s; }
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { int s = 0; for (int k = 0; k < n; k++) s ^= MUL[CONJ[g.P[k][i]]][M[k][j]]; R[i][j] = s; }
    return encode(R);
}
static std::vector<Gel> stab_h1() {
    std::vector<std::array<int, 9>> U;
    for (int code = 0; code < (1 << 18); code++) {
        int Q[3][3]; for (int t = 0; t < 9; t++) Q[t / 3][t % 3] = (code >> (2 * t)) & 3;
        bool ok = true;
        for (int i = 0; i < 3 && ok; i++) for (int j = 0; j < 3 && ok; j++) {
            int s = 0; for (int k = 0; k < 3; k++) s ^= MUL[CONJ[Q[k][i]]][Q[k][j]];
            if (s != (i == j)) ok = false;
        }
        if (ok) { std::array<int, 9> a; for (int t = 0; t < 9; t++) a[t] = Q[t / 3][t % 3]; U.push_back(a); }
    }
    std::vector<Gel> G;
    for (auto& q : U) for (int a = 1; a < 4; a++) for (int r = 0; r < 64; r++) for (int f = 0; f < 2; f++) {
        Gel g; memset(&g, 0, sizeof g); g.f = f; g.P[0][0] = a;
        for (int j = 0; j < 3; j++) g.P[0][j + 1] = (r >> (2 * j)) & 3;
        for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) g.P[i + 1][j + 1] = q[3 * i + j];
        G.push_back(g);
    }
    return G;
}
// classify8 basis line of a dimension-8 solution: for each code, the 28-bit mask of pairs (i<j) of F_2-coordinates
// with Tr(e_i^* H e_j) = 1; F_2-coordinate 2m is the 1-part of x_m, 2m+1 its w-part.
static void basis_line(FILE* f, const u32* bs) {
    fprintf(f, "basis");
    for (int t = 0; t < D; t++) {
        int H[5][5]; decode(bs[t], H); u32 m = 0; int k = 0;
        for (int i = 0; i < 2 * n; i++) for (int j = i + 1; j < 2 * n; j++) {
            int ai = (i & 1) ? 2 : 1, aj = (j & 1) ? 2 : 1;
            int z = MUL[MUL[CONJ[ai]][H[i >> 1][j >> 1]]][aj];
            if (z >> 1) m |= 1u << k;
            k++;
        }
        fprintf(f, " %07x", m);
    }
    fprintf(f, "\n");
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: t64_solve count <n> <out> | knuth <n> <probes> <seed>\n"); return 2; }
    auto t0 = std::chrono::steady_clock::now();
    setup(atoi(argv[2]));
    u32 H1 = h1code();
    printf("n %d: %d points, codes %u, rank-(n-1) with each radical %zu, H1 = %07x (rank %d, radical %d)\n",
           n, P, 1u << NB, cand[0].size(), H1, rk[H1], rad[H1]);
    memset(cov, 0, sizeof cov); el[0] = 0; ncov = 0;
    int marked[1024]; int m = try_add(H1, 0, marked); ncov = m; basis[0] = H1;
    if (!strcmp(argv[1], "orbit")) {
        // n = 4: level 1 up to Stab(H1, p*), p* the lowest uncovered point; one subtree per orbit, weighted.
        if (n != 4 || argc < 5) { fprintf(stderr, "orbit 4 <S out> <basis out>\n"); return 2; }
        std::vector<Gel> G1 = stab_h1();
        for (auto& g : G1) if (act(g, H1) != H1) { fprintf(stderr, "G1 element moves H1\n"); return 1; }
        int ps = 0; while (cov[ps]) ps++;
        u32 k0 = cand[ps][0];
        std::vector<Gel> G1p; for (auto& g : G1) if (rad[act(g, k0)] == ps) G1p.push_back(g);
        std::vector<u32> lev1; int mk[1024];
        for (u32 K : cand[ps]) { int mm = try_add(K, 1, mk); if (mm >= 0) { lev1.push_back(K); undo(mk, mm); } }
        std::set<u32> valid(lev1.begin(), lev1.end()), seen;
        std::vector<std::pair<u32, long long>> reps;
        for (u32 K : lev1) {
            if (seen.count(K)) continue;
            std::set<u32> orb; for (auto& g : G1p) { u32 c = act(g, K); if (!valid.count(c)) { fprintf(stderr, "image not valid\n"); return 1; } orb.insert(c); }
            for (u32 c : orb) seen.insert(c);
            reps.push_back({K, (long long)orb.size()});
        }
        printf("|G1| %zu, |G1 fixing point %d| %zu, level-1 candidates %zu in %zu orbits\n", G1.size(), ps, G1p.size(), lev1.size(), reps.size());
        out = fopen(argv[3], "w");
        long long total = 0;
        for (auto& rp : reps) {
            long long before = nsol; long long nb[12]; memcpy(nb, nodes, sizeof nb);
            int mm = try_add(rp.first, 1, mk); ncov += mm; basis[1] = rp.first;
            search(2);
            ncov -= mm; undo(mk, mm);
            long long sub = nsol - before; total += sub * rp.second;
            printf("rep %07x orbit %lld: subtree solutions %lld, nodes", rp.first, rp.second, sub);
            for (int k = 2; k <= D; k++) printf(" %lld", nodes[k] - nb[k]); printf("\n"); fflush(stdout);
        }
        fclose(out);
        // basis lines for classify8, from the S lines just written
        FILE* in = fopen(argv[3], "r"); FILE* fb = fopen(argv[4], "w"); char line[512]; long long nl = 0;
        while (fgets(line, sizeof line, in)) {
            u32 bs[12]; char* p = line + 1; for (int t = 0; t < D; t++) bs[t] = (u32)strtoul(p, &p, 16);
            basis_line(fb, bs); nl++;
        }
        fclose(in); fclose(fb);
        double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        printf("spaces containing H1 (weighted): %lld; solutions written %lld; %.1f s\n", total, nl, s);
    } else if (!strcmp(argv[1], "stab")) {
        // n = 4: |Stab(V)| in GammaL(4,4) for each S line of the file (V must contain H1)
        if (n != 4 || argc < 4) { fprintf(stderr, "stab 4 <S file>\n"); return 2; }
        std::vector<Gel> G1 = stab_h1();
        FILE* in = fopen(argv[3], "r"); char line[512];
        while (fgets(line, sizeof line, in)) {
            if (line[0] != 'S') continue;
            u32 bs[12]; char* p = line + 1; for (int t = 0; t < D; t++) bs[t] = (u32)strtoul(p, &p, 16);
            std::vector<uint8_t> inV(1u << NB, 0); std::vector<u32> els(1, 0);
            for (int t = 0; t < D; t++) { size_t sz = els.size(); for (size_t i = 0; i < sz; i++) els.push_back(els[i] ^ bs[t]); }
            for (u32 e : els) inV[e] = 1;
            if (!inV[H1]) { fprintf(stderr, "V doesn't contain H1\n"); return 1; }
            long long stab = 0; int nr = 0;
            for (u32 h : els) {
                if (!h || rk[h] != n - 1) continue;
                nr++;
                // c_h: P with columns (radical, then an h-orthonormal basis of a complement): P^* h P = H1
                int Hm[5][5]; decode(h, Hm); int kv = -1; rank_ker(h, &kv);
                int vec[4][4]; int t = kv; for (int i = 0; i < 4; i++) { vec[0][i] = t % 4; t /= 4; }
                int nb = 1;
                auto herm = [&](const int* x, const int* y) { int s = 0; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) s ^= MUL[MUL[CONJ[x[i]]][Hm[i][j]]][y[j]]; return s; };
                for (int v = 1; v < 256 && nb < 4; v++) {
                    int x[4]; int u = v; for (int i = 0; i < 4; i++) { x[i] = u % 4; u /= 4; }
                    if (herm(x, x) != 1) continue;
                    bool orth = true; for (int b = 1; b < nb; b++) if (herm(vec[b], x)) orth = false;
                    if (!orth) continue;
                    memcpy(vec[nb++], x, sizeof x);
                }
                if (nb < 4) { fprintf(stderr, "no orthonormal basis\n"); return 1; }
                Gel c; c.f = 0; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) c.P[i][j] = vec[j][i];
                if (act(c, h) != H1) { fprintf(stderr, "c_h wrong\n"); return 1; }
                u32 cb[12]; for (int t2 = 0; t2 < D; t2++) cb[t2] = act(c, bs[t2]);
                for (auto& g : G1) {
                    bool ok = true;
                    for (int t2 = 0; t2 < D && ok; t2++) if (!inV[act(g, cb[t2])]) ok = false;
                    if (ok) stab++;
                }
            }
            printf("stab %lld (rank-%d elements %d) %s", stab, n - 1, nr, line);
            fflush(stdout);
        }
        fclose(in);
    } else if (!strcmp(argv[1], "count")) {
        out = fopen(argv[3], "w");
        search(1);
        fclose(out);
        double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        printf("solutions %lld; nodes by level:", nsol); for (int k = 1; k <= D; k++) printf(" %lld", nodes[k]); printf("; %.1f s\n", s);
    } else if (!strcmp(argv[1], "knuth")) {
        int probes = atoi(argv[3]); std::mt19937_64 rng(atoll(argv[4]));
        std::vector<double> est(D + 1, 0.0); double leaves = 0;
        for (int pr = 0; pr < probes; pr++) {
            double w = 1; int k = 1;
            std::vector<std::pair<u32,int>> stack;
            int saved_ncov = ncov;
            std::vector<std::vector<int>> marks;
            while (true) {
                est[k] += w;
                if (k == D) { if (ncov == P) leaves += w; break; }
                int p = 0; while (cov[p]) p++;
                std::vector<u32> ok; int mk[1024];
                for (u32 H : cand[p]) { int mm = try_add(H, k, mk); if (mm >= 0) { ok.push_back(H); undo(mk, mm); } }
                if (ok.empty()) break;
                w *= ok.size();
                u32 H = ok[rng() % ok.size()];
                std::vector<int> mv(1024); int mm = try_add(H, k, mv.data()); mv.resize(mm);
                ncov += mm; marks.push_back(mv); k++;
            }
            for (auto& mv : marks) { undo(mv.data(), (int)mv.size()); ncov -= (int)mv.size(); }
            (void)saved_ncov;
        }
        printf("Knuth (%d probes): nodes by level", probes);
        double tot = 0; for (int k = 1; k <= D; k++) { printf(" %.3g", est[k] / probes); tot += est[k] / probes; }
        printf("; total %.3g; solutions %.3g\n", tot, leaves / probes);
    }
    return 0;
}
