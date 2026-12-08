// r3k: r4k3 (a80a1f0) with three solids, for quadratic APN functions on F_2^8 with three rank-4 components
// (apn/r3-classify.md). Their radicals are three pairwise complementary solids, up to GL(8,2) X, Y, D = the first three
// of every configuration (buildConfig with r = 3); Gamma3 = their stabiliser (120,960: diag(A, A) and S_3). Added:
//   orbits3 <out>                                  Gamma3-orbits of the 28^3 triples of rank-4 forms on X, Y, D, with
//                                                  admissibility (S's radicals pairwise disjoint) and B1+B2+B3's radical
//   where3 <file>                                  each triple of rank-4 forms of each S8 in the file, by orbit
//   survey triple <d1> <d2> <d3>, search triple <d1> <d2> <d3> <out> [options as below]
// Everything below is r4k3's, unchanged but for the argument parsing. Rowen (Claude Opus 5.5), 2026-11-25.
//
// r4k3: the Gamma-orbit of form tuples that the r = 4 classification skipped (apn/r4-classify.md, "The skipped orbit").
// Class 2's representative 325 (tuple 5 21 12 21) has B1+B2+B3+B4 = 0, so S = span(B_i) has dimension 3 and T has
// dimension 5; fivecheck_sieve packs e = 8 - dim S bits a point into 4-bit slots, so its leaf skips it (skippedK3).
//
// A generic search for one S of any dimension k, sharing only fivecheck_sieve's helpers (forms, radical, verifyS8):
// - survivors: every coset t + S of Alt(V)/S, by computing the radicals of its 2^k forms directly (no words). A coset
//   survives iff none of them has a radical point on a radical of S (each point lies in one radical only); masks U.
// - T by exact cover with subspace closure: at each depth branch on the uncovered point with the fewest covering cosets
//   of the current T_j, one branch per coset, so each T is reached exactly once. Not fivecheck's lightest-first search.
// - every S8 found goes through verifyS8 (plain evaluation at every point).
// Modes:
//   survey tuple <cfg> <d1> <d2> <d3> <d4>              survivors and cover counts for S = span of the tuple's forms
//   search tuple <cfg> <d1> <d2> <d3> <d4> <out> [sym] [max=N]
//   plant <file> <line> <k> <out> [max=N]                S = span of the first k rank-4 forms of the S8 on that line
//                                                        (1-based, last 8 hex tokens); says whether that S8 is found
// sym: first level only up to H = the stabiliser of the chosen point in Stab(S) (Stab(S) <= Gamma, as S's rank-4 radicals
// are the solids). Every solution T has one coset covering the point p0, z(hT) = h z(T), so a solution in each H-orbit
// is reached. out: "done <z>" per finished first-level branch, S8 lines as fivecheck's; a rerun skips done branches.
#define main sieve_main
#include "fivecheck_sieve.cpp"
#undef main
#include <functional>

// ---- group helpers, copied unchanged from fivecheck_classes.cpp
struct Lin { u8 col[8]; };
static inline u8 linApply(const Lin& A, int v) { u8 r = 0; while (v) { int i = ctz64((u64)v); v &= v - 1; r ^= A.col[i]; } return r; }
static Lin linInverse(const Lin& A) {
    u8 m[8], id[8];
    for (int i = 0; i < 8; i++) { m[i] = A.col[i]; id[i] = (u8)(1 << i); }
    for (int c = 0; c < 8; c++) {
        int p = -1;
        for (int i = c; i < 8; i++) if (m[i] >> c & 1) { p = i; break; }
        if (p < 0) { puts("singular"); exit(1); }
        swap(m[p], m[c]); swap(id[p], id[c]);
        for (int i = 0; i < 8; i++) if (i != c && (m[i] >> c & 1)) { m[i] ^= m[c]; id[i] ^= id[c]; }
    }
    Lin R; for (int i = 0; i < 8; i++) R.col[i] = id[i];
    return R;
}
static u64 actForm(const Lin& Ainv, u64 f) {
    u64 out = 0;
    for (int i = 0; i < 8; i++) {
        u8 row = ::apply(f, (int)Ainv.col[i]), o = 0;
        for (int j = 0; j < 8; j++) o |= (u8)(par(row & Ainv.col[j]) << j);
        out |= (u64)o << (8 * i);
    }
    return out;
}
static u16 mat4mul(u16 a, u16 b) {
    u16 r = 0;
    for (int i = 0; i < 4; i++) {
        int row = (a >> (4 * i)) & 15, acc = 0;
        for (int k = 0; k < 4; k++) if (row >> k & 1) acc ^= (b >> (4 * k)) & 15;
        r |= (u16)(acc << (4 * i));
    }
    return r;
}
static vector<u16> GL4; static u16 inv4[65536];
static void buildGL4() {
    for (int a = 0; a < 65536; a++) {
        int rows[4]; for (int i = 0; i < 4; i++) rows[i] = (a >> (4 * i)) & 15;
        int rank = 0;
        for (int c = 0; c < 4; c++) {
            int p = -1;
            for (int i = rank; i < 4; i++) if (rows[i] >> c & 1) { p = i; break; }
            if (p < 0) continue;
            swap(rows[p], rows[rank]);
            for (int i = 0; i < 4; i++) if (i != rank && (rows[i] >> c & 1)) rows[i] ^= rows[rank];
            rank++;
        }
        if (rank == 4) GL4.push_back((u16)a);
    }
    for (u16 a : GL4) { u16 x = a, prev = 0x8421; while (x != 0x8421) { prev = x; x = mat4mul(x, a); } inv4[a] = prev; }
    inv4[0x8421] = 0x8421;
}
static bool normaliser(const vector<Mask>& W, Lin& N, vector<u16>& Ts) {
    int e[4], f[4], ne = 0;
    {
        u8 b[4]; Mask sp;
        for (int v = 1; v < 256 && ne < 4; v++) if (W[0].get(v) && !sp.get(v)) { b[ne] = (u8)v; e[ne++] = v; sp = spanMask(b, ne); }
    }
    for (int i = 0; i < 4; i++) {
        f[i] = -1;
        for (int v = 1; v < 256; v++) if (W[1].get(v) && W[2].get(v ^ e[i])) f[i] = v;
        if (f[i] < 0) return false;
    }
    Lin Ninv; for (int i = 0; i < 4; i++) { Ninv.col[i] = (u8)e[i]; Ninv.col[4 + i] = (u8)f[i]; }
    N = linInverse(Ninv);
    Ts.clear();
    for (size_t j = 3; j < W.size(); j++) {
        u16 T = 0;
        for (int b = 0; b < 4; b++) {
            int found = -1;
            for (int v = 1; v < 256; v++) if (W[j].get(v)) { int w = linApply(N, v); if ((w & 15) == (1 << b)) found = w >> 4; }
            if (found < 0) return false;
            for (int i = 0; i < 4; i++) if (found >> i & 1) T |= (u16)(1 << (4 * i + b));
        }
        Ts.push_back(T);
    }
    return true;
}
struct GEl { Lin A, Ainv; int perm[5]; };
static vector<GEl> mapsOnto(const Config& c, const vector<Mask>& W, bool all) {
    vector<GEl> out; int r = c.r;
    int p[5] = {0, 1, 2, 3, 4};
    vector<u16> target; for (int j = 1; j <= r - 3; j++) target.push_back(c.T[j]);
    do {
        vector<Mask> Wp; for (int i = 0; i < r; i++) Wp.push_back(W[p[i]]);
        Lin N; vector<u16> Ts;
        if (!normaliser(Wp, N, Ts)) { puts("normaliser failed"); exit(1); }
        for (u16 g : GL4) {
            bool ok = true;
            for (size_t j = 0; j < Ts.size() && ok; j++) if (mat4mul(mat4mul(g, Ts[j]), inv4[g]) != target[j]) ok = false;
            if (!ok) continue;
            Lin A;
            for (int i = 0; i < 8; i++) {
                int w = N.col[i];
                A.col[i] = (u8)(matVec(g, w & 15) | (matVec(g, w >> 4) << 4));
            }
            GEl el; el.A = A; el.Ainv = linInverse(A); memcpy(el.perm, p, sizeof p);
            out.push_back(el);
            if (!all) return out;
        }
    } while (next_permutation(p, p + r));
    return out;
}
static vector<Mask> repSolids(const Config& c) { vector<Mask> W; for (int i = 0; i < c.r; i++) W.push_back(c.solid[i]); return W; }
static vector<u64> rref(vector<u64> b) {
    Ech e; for (u64 f : b) e.add(f);
    for (int i = 0; i < e.n; i++) for (int j = 0; j < e.n; j++) if (i != j && (e.row[j] >> e.piv[i] & 1)) e.row[j] ^= e.row[i];
    vector<u64> o(e.row, e.row + e.n); sort(o.begin(), o.end());
    return o;
}

// ---- the problem: S, its radicals, a complement and coordinates mod S
struct Problem {
    int k = 0, e = 0, ng = 0;
    u64 Sb[8];
    vector<u64> Sel;
    Mask US, P;
    u64 gen[28];
    u64 erow[28]; u32 etag[28]; int epiv[28]; int en = 0;
    Ech Sech; // S alone, for membership (the rows above also hold the complement)
    bool inS(u64 f) const { return Sech.reduce(f) == 0; }
    void addRow(u64 f, u32 t) {
        for (int i = 0; i < en; i++) if (f >> epiv[i] & 1) { f ^= erow[i]; t ^= etag[i]; }
        if (!f) { puts("addRow: dependent"); exit(1); }
        epiv[en] = ctz64(f); erow[en] = f; etag[en] = t; en++;
    }
    bool depends(u64 f) const { for (int i = 0; i < en; i++) if (f >> epiv[i] & 1) f ^= erow[i]; return f == 0; }
    // from any spanning forms; false if S's radicals are not pairwise disjoint (then nothing can contain it)
    bool init(const vector<u64>& forms) {
        Sech = Ech(); k = 0;
        for (u64 f : forms) if (Sech.add(f)) Sb[k++] = f;
        e = 8 - k;
        Sel.assign(1, 0);
        for (int i = 0; i < k; i++) { size_t n = Sel.size(); for (size_t j = 0; j < n; j++) Sel.push_back(Sel[j] ^ Sb[i]); }
        US = Mask(); bool ok = true;
        for (size_t i = 1; i < Sel.size(); i++) {
            u8 bb[8]; int d = radical(Sel[i], bb);
            if (!d) continue;
            Mask m = spanMask(bb, d);
            if (m.meets(US)) ok = false;
            US.add(m);
        }
        P = Mask(); for (int v = 1; v < 256; v++) if (!US.get(v)) P.set(v);
        en = 0; for (int i = 0; i < k; i++) addRow(Sb[i], 0);
        ng = 0;
        for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) {
            u64 f = (1ull << (8 * i + j)) | (1ull << (8 * j + i));
            if (depends(f)) continue;
            gen[ng] = f; addRow(f, 1u << ng); ng++;
        }
        if (ng != 28 - k) { puts("complement size"); exit(1); }
        return ok;
    }
    u64 form(u32 key) const { u64 f = 0; while (key) { int i = ctz64(key); key &= key - 1; f ^= gen[i]; } return f; }
    u32 keyOf(u64 f) const {
        u32 t = 0;
        for (int i = 0; i < en; i++) if (f >> epiv[i] & 1) { f ^= erow[i]; t ^= etag[i]; }
        if (f) { puts("keyOf: not an alternating form"); exit(1); }
        return t;
    }
    // the coset's radicals avoid US (hence each other); U = their union
    bool test(u64 t, Mask& U) const {
        U = Mask();
        for (u64 s : Sel) {
            u8 bb[8]; int d = radical(t ^ s, bb);
            if (!d) continue;
            Mask m = spanMask(bb, d);
            if (m.meets(US) || m.meets(U)) return false;
            U.add(m);
        }
        return true;
    }
};

struct Surv {
    vector<u32> key; vector<Mask> U; vector<int> idx; vector<u64> inX;
    inline bool has(u32 x) const { return inX[x >> 6] >> (x & 63) & 1; }
};
static void survivors(const Problem& pr, Surv& X) {
    int ng = pr.ng; size_t nk = (size_t)1 << ng;
    int lb = ng > 16 ? ng - 8 : ng; // blocks of 2^lb keys
    int nb = 1 << (ng - lb);
    vector<vector<u32>> K(nb); vector<vector<Mask>> M(nb);
    #pragma omp parallel for schedule(dynamic, 1)
    for (int b = 0; b < nb; b++) {
        u32 x = (u32)b << lb; u64 t = pr.form(x);
        for (u32 i = 0; i < (1u << lb); i++) {
            if (i) { int g = ctz64(i); x ^= 1u << g; t ^= pr.gen[g]; }
            if (!x) continue;
            Mask U;
            if (pr.test(t, U)) { K[b].push_back(x); M[b].push_back(U); }
        }
    }
    X.key.clear(); X.U.clear();
    for (int b = 0; b < nb; b++) for (size_t i = 0; i < K[b].size(); i++) { X.key.push_back(K[b][i]); X.U.push_back(M[b][i]); }
    vector<int> ord(X.key.size()); for (size_t i = 0; i < ord.size(); i++) ord[i] = (int)i;
    sort(ord.begin(), ord.end(), [&](int a, int b) { return X.key[a] < X.key[b]; });
    vector<u32> k2(ord.size()); vector<Mask> u2(ord.size());
    for (size_t i = 0; i < ord.size(); i++) { k2[i] = X.key[ord[i]]; u2[i] = X.U[ord[i]]; }
    X.key.swap(k2); X.U.swap(u2);
    X.idx.assign(nk, -1); X.inX.assign((nk + 63) / 64, 0);
    for (size_t i = 0; i < X.key.size(); i++) { X.idx[X.key[i]] = (int)i; X.inX[X.key[i] >> 6] |= 1ull << (X.key[i] & 63); }
}

// Candidates at depth j, kept sorted by key, as separate arrays (a scan reads keys alone and touches masks only for
// the few entries whose partner exists). G: union of the radicals over the entry's coset of T_j; ex: |G| - 2^j wmin;
// xi: the entry's index in X (its own radicals).
struct CList {
    vector<u32> key; vector<Mask> G; vector<int> ex, xi;
    size_t size() const { return key.size(); }
    void push(u32 k, const Mask& g, int e, int x) { key.push_back(k); G.push_back(g); ex.push_back(e); xi.push_back(x); }
};
// Position of a key in a sorted candidate list. Big lists: a bitmap over the key space with a count per word, so a
// lookup is a bit test and a popcount. Small lists: blocks by the top bits, binary search inside.
struct SortedIdx {
    bool big = false;
    vector<u64> bits; vector<u32> cum;
    const vector<u32>* keys = nullptr; vector<int> start; int s = 0;
    void build(const vector<u32>& k, int ng) {
        size_t n = k.size(); keys = &k;
        for (size_t i = 1; i < n; i++) if (k[i] <= k[i - 1]) { puts("candidates not sorted"); exit(1); }
        big = n >= (1u << 16) && ng >= 6;
        if (big) {
            size_t W = (size_t)1 << (ng - 6);
            bits.assign(W, 0); cum.resize(W);
            for (size_t i = 0; i < n; i++) bits[k[i] >> 6] |= 1ull << (k[i] & 63);
            u32 acc = 0; for (size_t w = 0; w < W; w++) { cum[w] = acc; acc += (u32)__popcnt64(bits[w]); }
            return;
        }
        int lg = 0; while ((1ull << (lg + 1)) <= n) lg++;
        int b = max(0, min(ng, lg - 8)); s = ng - b; // about 256 entries a block
        start.assign((1u << b) + 1, 0);
        for (size_t i = 0; i < n; i++) start[(k[i] >> s) + 1]++;
        for (size_t i = 1; i < start.size(); i++) start[i] += start[i - 1];
    }
    inline int find(u32 key) const {
        if (big) {
            u64 b = bits[key >> 6], m = 1ull << (key & 63);
            if (!(b & m)) return -1;
            return (int)(cum[key >> 6] + __popcnt64(b & (m - 1)));
        }
        const vector<u32>& k = *keys;
        u32 blk = key >> s;
        int lo = start[blk], hi = start[blk + 1];
        while (lo < hi) { int mid = (lo + hi) >> 1; if (k[mid] < key) lo = mid + 1; else hi = mid; }
        return (lo < start[blk + 1] && k[lo] == key) ? lo : -1;
    }
};

struct RunStats { long long nodes[9] = {0}, cand[9] = {0}, scan[9] = {0}, found = 0, why[9][3] = {{0}}; }; // why: budget, too few, a point uncoverable

// Exact cover with subspace closure. State at depth j: T_j (basis Tb), covered points M, the candidates C: every y
// outside T_j with y + T_j inside X, the radicals of y + T_j pairwise disjoint and off M, closed under adding T_j.
// Every coset of T has weight >= wmin; the excesses over wmin sum to at most the budget E.
struct Search {
    const Problem& pr; const Surv& X;
    FILE* out = nullptr; set<vector<u64>>* foundSet = nullptr;
    Search(const Problem& p, const Surv& x) : pr(p), X(x) {}

    void report(const vector<u32>& Tb, RunStats& st) {
        vector<u64> b(pr.Sb, pr.Sb + pr.k);
        for (u32 x : Tb) b.push_back(pr.form(x));
        int cnt[9]; bool ok = verifyS8(b, cnt);
        st.found++;
        #pragma omp critical(out)
        {
            fprintf(out, "S8 %s rad0 %d rad2 %d rad4 %d rad6 %d :", ok ? "APN" : "notAPN", cnt[0], cnt[2], cnt[4], cnt[6]);
            for (u64 x : b) fprintf(out, " %016llx", (unsigned long long)x);
            fprintf(out, "\n"); fflush(out);
            if (foundSet) foundSet->insert(rref(b));
        }
    }

    void rec(int j, vector<u32>& Tb, const Mask& M, int E, const CList& C, RunStats& st) {
        int e = pr.e;
        if (j == e) { report(Tb, st); return; }
        if (E < 0) { st.why[j][0]++; return; }
        if ((long long)C.size() < (1ll << e) - (1ll << j)) { st.why[j][1]++; return; }
        size_t n = C.size(), words = (n + 63) / 64;
        // per point, the entries whose coset covers it
        vector<u64> pb(256 * words, 0);
        for (size_t i = 0; i < n; i++) for (int q = 0; q < 4; q++) {
            u64 x = C.G[i].w[q];
            while (x) { int b = ctz64(x); x &= x - 1; pb[(size_t)(64 * q + b) * words + (i >> 6)] |= 1ull << (i & 63); }
        }
        int best = -1; long long bc = 0;
        for (int v = 1; v < 256; v++) if (pr.P.get(v) && !M.get(v)) {
            long long c = 0; const u64* row = &pb[(size_t)v * words];
            for (size_t t = 0; t < words; t++) c += (long long)__popcnt64(row[t]);
            if (!c) { st.why[j][2]++; return; } // an uncovered point that no candidate covers
            if (best < 0 || c < bc) { best = v; bc = c; }
        }
        if (best < 0) { puts("all covered before T is full"); exit(1); }
        SortedIdx H; H.build(C.key, pr.ng);
        vector<u64> dis(words);
        const u64* brow = &pb[(size_t)best * words];
        bool prog = j == 1 && getenv("FC_PROG"), dry = j == 1 && getenv("FC_DRY");
        auto tp = chrono::steady_clock::now(); long long nb = 0, nbr = 0;
        if (prog || dry) {
            for (size_t t = 0; t < words; t++) { u64 x = brow[t]; while (x) { int b = ctz64(x); x &= x - 1; size_t zi = t * 64 + b; if (X.U[C.xi[zi]].get(best) && C.ex[zi] <= E) nbr++; } }
            #pragma omp critical(out)
            { printf("    level 1: %zu candidates, point %d, %lld branches, wmin budget %d\n", n, best, nbr, E); fflush(stdout); }
            if (dry) return; // planning: the size of each task, no search
        }
        bool stop2 = j == 1 && getenv("FC_STOP2");
        // branches: the entries whose coset covers best, one per coset (the member whose own radicals hold it)
        for (size_t bt = 0; bt < words; bt++) {
            u64 bx = brow[bt];
            while (bx) {
                int bb = ctz64(bx); bx &= bx - 1;
                size_t zi = bt * 64 + bb;
                if (!X.U[C.xi[zi]].get(best)) continue;
                if (C.ex[zi] > E) continue;
                st.nodes[j]++;
                if (prog && ++nb % 2000 == 0) { printf("    %lld of %lld branches, %.1f s; scanned %lld, C2 %lld, level-2 branches %lld, C3 %lld\n", nb, nbr, chrono::duration<double>(chrono::steady_clock::now() - tp).count(), st.scan[1], st.cand[2], st.nodes[2], st.cand[3]); fflush(stdout); }
                u32 zk = C.key[zi]; const Mask& Gz = C.G[zi];
                int E2 = E - C.ex[zi];
                fill(dis.begin(), dis.end(), 0);
                for (int q = 0; q < 4; q++) {
                    u64 x = Gz.w[q];
                    while (x) { int b = ctz64(x); x &= x - 1; const u64* row = &pb[(size_t)(64 * q + b) * words]; for (size_t t = 0; t < words; t++) dis[t] |= row[t]; }
                }
                CList C2;
                for (size_t t = 0; t < words; t++) {
                    u64 x = ~dis[t];
                    if (t == words - 1 && (n & 63)) x &= (1ull << (n & 63)) - 1;
                    while (x) {
                        int b = ctz64(x); x &= x - 1;
                        size_t i = t * 64 + b; st.scan[j]++;
                        u32 yk = C.key[i];
                        int i2 = H.find(yk ^ zk); if (i2 < 0) continue;
                        if (dis[i2 >> 6] >> (i2 & 63) & 1) continue; // its partner meets z's coset
                        if (C.G[i].meets(C.G[i2])) continue;
                        int ex = C.ex[i] + C.ex[i2]; if (ex > E2) continue;
                        Mask g = C.G[i]; g.add(C.G[i2]);
                        C2.push(yk, g, ex, C.xi[i]);
                    }
                }
                st.cand[j + 1] += C2.size();
                if (stop2) continue; // profiling: level 1 alone
                Tb.push_back(zk);
                Mask M2 = M; M2.add(Gz);
                rec(j + 1, Tb, M2, E2, C2, st);
                Tb.pop_back();
            }
        }
    }
    // first level: T contains z (index into X); every coset of T weighs >= wmin, excesses sum to <= E
    void first(int zi, int wmin, int E, RunStats& st) {
        u32 z = X.key[zi]; const Mask& Uz = X.U[zi];
        st.nodes[0]++;
        int E1 = E - (Uz.count() - wmin);
        CList C1;
        size_t n = X.key.size();
        for (size_t i = 0; i < n; i++) {
            u32 y = X.key[i]; u32 w = y ^ z;
            if (!w || !X.has(w)) continue;
            const Mask& Uy = X.U[i];
            int wy = Uy.count(); if (wy < wmin) continue;
            int i2 = X.idx[w];
            const Mask& Uw = X.U[i2];
            int ww = Uw.count(); if (ww < wmin) continue;
            int ex = wy + ww - 2 * wmin; if (ex > E1) continue;
            if (Uy.meets(Uz) || Uw.meets(Uz) || Uy.meets(Uw)) continue;
            Mask g = Uy; g.add(Uw);
            C1.push(y, g, ex, (int)i);
        }
        st.cand[1] += C1.size();
        vector<u32> Tb{z};
        rec(1, Tb, Uz, E1, C1, st);
    }
};

static void coverCounts(const Problem& pr, const Surv& X, vector<long long>& cov) {
    cov.assign(256, 0);
    for (auto& U : X.U) for (int q = 0; q < 4; q++) { u64 x = U.w[q]; while (x) { int b = ctz64(x); x &= x - 1; cov[64 * q + b]++; } }
}

static void describe(const Problem& pr, const Surv& X, double sec) {
    printf("k %d e %d: S's radicals cover %d points, %d to cover; cosets 2^%d, survivors %zu (%.1f s)\n", pr.k, pr.e, pr.US.count(), pr.P.count(), pr.ng, X.key.size(), sec);
    printf("  S basis:"); for (int i = 0; i < pr.k; i++) printf(" %016llx", (unsigned long long)pr.Sb[i]); printf("\n");
    for (size_t i = 1; i < pr.Sel.size(); i++) { u8 bb[8]; printf("  S element %zu: radical dim %d\n", i, radical(pr.Sel[i], bb)); }
    map<int, long long> wh; for (auto& U : X.U) wh[U.count()]++;
    printf("  weights:"); for (auto& kv : wh) printf(" %d:%lld", kv.first, kv.second); printf("\n");
    vector<long long> cov; coverCounts(pr, X, cov);
    long long mn = -1, mx = 0, sum = 0; int np = 0;
    for (int v = 1; v < 256; v++) if (pr.P.get(v)) { long long c = cov[v]; if (mn < 0 || c < mn) mn = c; mx = max(mx, c); sum += c; np++; }
    printf("  cosets covering a point: min %lld max %lld mean %.1f\n", mn, mx, np ? (double)sum / np : 0.0);
}

static vector<string> splitTokens(char* line) { vector<string> t; char* p = strtok(line, " \r\n"); while (p) { t.push_back(p); p = strtok(nullptr, " \r\n"); } return t; }

// ---- Gamma3 on the 84 rank-4 forms of X, Y, D: img[84 g + 28 s + d] = 28 s' + d' for g's image of form d on solid s.
// A triple t = 784 d1 + 28 d2 + d3 (d_i the form on solid i); its canonical form is its least image.
struct Gamma3 {
    Config c; vector<GEl> G; map<u64, int> idx; vector<u8> img; size_t ng = 0;
    void build() {
        buildConfig(c, 3, 0, 0);
        G = mapsOnto(c, repSolids(c), true); ng = G.size();
        for (int s = 0; s < 3; s++) for (int d = 0; d < 28; d++) idx[c.forms[s][d]] = 28 * s + d;
        if (idx.size() != 84) { puts("forms not distinct"); exit(1); }
        img.assign(ng * 84, 0);
        #pragma omp parallel for schedule(static)
        for (long long g = 0; g < (long long)ng; g++) for (int a = 0; a < 84; a++) {
            auto it = idx.find(actForm(G[g].Ainv, c.forms[a / 28][a % 28]));
            if (it == idx.end()) { puts("an image is not a rank-4 form on X, Y or D"); exit(1); }
            img[g * 84 + a] = (u8)it->second;
        }
    }
    int image(size_t g, int t) const {
        int d[3] = {t / 784, t / 28 % 28, t % 28}, e[3] = {-1, -1, -1};
        for (int s = 0; s < 3; s++) { int a = img[g * 84 + 28 * s + d[s]]; e[a / 28] = a % 28; }
        if (e[0] < 0 || e[1] < 0 || e[2] < 0) { puts("g does not permute the solids"); exit(1); }
        return 784 * e[0] + 28 * e[1] + e[2];
    }
    int canon(int t) const { int best = t; for (size_t g = 0; g < ng; g++) best = min(best, image(g, t)); return best; }
};

// ---- orbits3: Gamma3-orbits of the 28^3 triples, with admissibility
static int orbits3(const char* outPath) {
    Gamma3 g3; g3.build(); size_t ng = g3.ng; const Config& c = g3.c;
    printf("|Gamma3| %zu\n", ng); fflush(stdout);
    const int N = 28 * 28 * 28;
    vector<int> canon(N), osize(N);
    #pragma omp parallel for schedule(dynamic, 16)
    for (int t = 0; t < N; t++) {
        int best = N, cnt = 0;
        vector<u64> seen((N + 63) / 64, 0);
        for (size_t g = 0; g < ng; g++) {
            int u = g3.image(g, t);
            if (!(seen[u >> 6] >> (u & 63) & 1)) { seen[u >> 6] |= 1ull << (u & 63); cnt++; }
            best = min(best, u);
        }
        canon[t] = best; osize[t] = cnt;
    }
    FILE* o = fopen(outPath, "w"); if (!o) { puts("can't open out"); return 1; }
    long long sum = 0; int reps = 0, adm = 0; double burn = 0;
    for (int t = 0; t < N; t++) {
        if (canon[canon[t]] != canon[t] || osize[canon[t]] != osize[t] || ng % osize[t]) { puts("canon inconsistent"); return 1; }
        burn += 1.0 / osize[t];
        if (canon[t] != t) continue;
        reps++; sum += osize[t];
        int d[3] = {t / 784, t / 28 % 28, t % 28};
        vector<u64> f = {c.forms[0][d[0]], c.forms[1][d[1]], c.forms[2][d[2]]};
        u8 bb[8];
        int r12 = radical(f[0] ^ f[1], bb), r13 = radical(f[0] ^ f[2], bb), r23 = radical(f[1] ^ f[2], bb), r123 = radical(f[0] ^ f[1] ^ f[2], bb);
        Problem pr; bool ok = pr.init(f);
        // for exactly three rank-4 components: S's radicals pairwise disjoint, and B1+B2+B3 not of rank 4 (such an S has
        // four rank-4 forms summing to zero: the r = 4 classification's dependent orbit, searched there)
        bool a3 = ok && r123 != 4;
        adm += a3;
        fprintf(o, "%d %d %d orbit %d stab %zu rad12 %d rad13 %d rad23 %d rad123 %d disjoint %d adm %d\n", d[0], d[1], d[2], osize[t], ng / osize[t], r12, r13, r23, r123, (int)ok, (int)a3);
    }
    fclose(o);
    printf("triples %d, orbits %d (sum of 1/orbit size %.6f), orbit sizes sum to %lld; admissible orbits %d\n", N, reps, burn, sum, adm);
    return 0;
}

// ---- where3 <file>: lines '<label> <n> <8 hex forms>' (an S8's basis); each triple of its rank-4 forms is mapped onto
// X, Y, D and named by its canonical triple. Prints '<label> <number of rank-4 forms> d1.d2.d3 ...'.
static int where3(const char* path) {
    Gamma3 g3; g3.build(); const Config& c = g3.c;
    Lin N0; vector<u16> Ts0; if (!normaliser(repSolids(c), N0, Ts0)) { puts("normaliser failed"); return 1; }
    Lin N0inv = linInverse(N0);
    FILE* f = fopen(path, "r"); if (!f) { puts("no file"); return 1; }
    char line[4096]; int nl = 0;
    while (fgets(line, sizeof line, f)) {
        vector<string> tok = splitTokens(line); if (tok.size() < 10) continue;
        u64 B[8]; for (int i = 0; i < 8; i++) B[i] = strtoull(tok[tok.size() - 8 + i].c_str(), nullptr, 16);
        vector<u64> r4; vector<Mask> rad;
        for (int m = 1; m < 256; m++) {
            u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= B[i];
            u8 bb[8]; if (radical(x, bb) == 4) { r4.push_back(x); rad.push_back(spanMask(bb, 4)); }
        }
        printf("%s %zu", tok[0].c_str(), r4.size());
        for (size_t a = 0; a < r4.size(); a++) for (size_t b = a + 1; b < r4.size(); b++) for (size_t e = b + 1; e < r4.size(); e++) {
            size_t ix[3] = {a, b, e};
            vector<Mask> W = {rad[a], rad[b], rad[e]};
            Lin N; vector<u16> Ts;
            if (!normaliser(W, N, Ts)) { printf(" radicals-not-complementary"); continue; }
            Lin M; for (int i = 0; i < 8; i++) M.col[i] = linApply(N0inv, N.col[i]); // W[i] -> solid i
            Lin Minv = linInverse(M);
            int t = 0;
            for (int i = 0; i < 3; i++) {
                auto it = g3.idx.find(actForm(Minv, r4[ix[i]]));
                if (it == g3.idx.end() || it->second / 28 != i) { puts("mapped form not on its solid"); return 1; }
                t = 28 * t + it->second % 28;
            }
            int cn = g3.canon(t);
            printf(" %d.%d.%d", cn / 784, cn / 28 % 28, cn % 28);
        }
        printf("\n"); nl++;
    }
    fclose(f);
    fprintf(stderr, "%d lines\n", nl);
    return 0;
}

#ifndef R3K_NO_MAIN // r3a.cpp includes this file for its helpers and has its own main
int main(int argc, char** argv) {
    buildAlt(); buildGens(); buildGL4();
    if (argc < 2) { puts("modes: orbits3 | where3 | survey triple | search triple | survey tuple | search tuple | plant"); return 1; }
    string mode = argv[1];
    Problem pr; Config cfgC; bool haveCfg = false; int cfg = -1;
    vector<u64> forms; vector<u64> plantS8; string outPath; bool sym = false; long long maxFirst = -1;
    int ai = 2;
    if (mode == "orbits3" && argc >= 3) return orbits3(argv[2]);
    if (mode == "where3" && argc >= 3) return where3(argv[2]);
    if ((mode == "survey" || mode == "search") && argc >= 6 && string(argv[2]) == "triple") {
        buildConfig(cfgC, 3, 0, 0); haveCfg = true;
        for (int i = 0; i < 3; i++) forms.push_back(cfgC.forms[i][atoi(argv[3 + i])]);
        ai = 6;
    } else if ((mode == "survey" || mode == "search") && argc >= 8 && string(argv[2]) == "tuple") {
        cfg = atoi(argv[3]);
        vector<Config> cs = loadConfigs(4); cfgC = cs[cfg]; haveCfg = true;
        for (int i = 0; i < 4; i++) forms.push_back(cfgC.forms[i][atoi(argv[4 + i])]);
        ai = 8;
    } else if (mode == "plant" && argc >= 6) {
        FILE* f = fopen(argv[2], "r"); if (!f) { puts("no file"); return 1; }
        int want = atoi(argv[3]), kk = atoi(argv[4]); char line[4096]; int ln = 0;
        while (fgets(line, sizeof line, f)) {
            vector<string> tok = splitTokens(line);
            if (tok.size() < 8) continue;
            if (++ln != want) continue;
            for (size_t i = tok.size() - 8; i < tok.size(); i++) plantS8.push_back(strtoull(tok[i].c_str(), nullptr, 16));
        }
        fclose(f);
        if (plantS8.size() != 8) { puts("line not found"); return 1; }
        for (int m = 1; m < 256 && (int)forms.size() < kk; m++) {
            u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= plantS8[i];
            u8 bb[8]; if (radical(x, bb) == 4) forms.push_back(x);
        }
        if ((int)forms.size() != kk) { puts("not enough rank-4 forms"); return 1; }
        ai = 5;
    } else { puts("bad arguments"); return 1; }
    if (mode != "survey") { if (ai >= argc) { puts("no out file"); return 1; } outPath = argv[ai++]; }
    string firstMode; bool planted = false; int sampleK = 0, fromIdx = 0;
    for (; ai < argc; ai++) {
        if (!strcmp(argv[ai], "sym")) sym = true;
        else if (!strncmp(argv[ai], "max=", 4)) maxFirst = atoll(argv[ai] + 4);
        else if (!strncmp(argv[ai], "first=", 6)) firstMode = argv[ai] + 6;
        else if (!strcmp(argv[ai], "planted")) planted = true;
        else if (!strncmp(argv[ai], "sample=", 7)) sampleK = atoi(argv[ai] + 7);
        else if (!strncmp(argv[ai], "from=", 5)) fromIdx = atoi(argv[ai] + 5);
        else { printf("unknown option %s\n", argv[ai]); return 1; }
    }
    if (firstMode.empty()) firstMode = sym ? "light" : "point";
    if (firstMode != "light" && firstMode != "point") { puts("first=light or first=point"); return 1; }
    if (planted && plantS8.empty()) { puts("planted needs plant mode"); return 1; }

    if (!pr.init(forms)) { puts("S's radicals meet: no S8 contains S"); return 0; }
    for (int i = 0; i < 1000; i++) { u32 x = ((u32)rand() * 32768u + (u32)rand()) & ((1u << pr.ng) - 1); if (pr.keyOf(pr.form(x)) != x) { puts("key check failed"); return 1; } }
    auto t0 = chrono::steady_clock::now();
    Surv X; survivors(pr, X);
    double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    describe(pr, X, sec); fflush(stdout);
    if (mode == "survey") {
        if (haveCfg) {
            vector<GEl> Gam = mapsOnto(cfgC, repSolids(cfgC), true);
            int gs = 0; for (auto& g : Gam) { bool ok = true; for (int i = 0; i < pr.k && ok; i++) if (!pr.inS(actForm(g.Ainv, pr.Sb[i]))) ok = false; gs += ok; }
            printf("|Gamma| %zu, |Stab(S)| %d\n", Gam.size(), gs);
        }
        return 0;
    }

    // first-level branches: tasks (index into X, wmin, budget)
    struct Task { int xi; int wmin; int E; };
    vector<Task> tasks;
    int nP = pr.P.count(), cosetsT = (1 << pr.e) - 1;
    vector<GEl> G;
    if (sym) {
        if (!haveCfg) { puts("sym needs a tuple"); return 1; }
        vector<GEl> Gam = mapsOnto(cfgC, repSolids(cfgC), true);
        for (auto& g : Gam) { bool ok = true; for (int i = 0; i < pr.k && ok; i++) if (!pr.inS(actForm(g.Ainv, pr.Sb[i]))) ok = false; if (ok) G.push_back(g); }
        printf("|Stab(S)| %zu of |Gamma| %zu\n", G.size(), Gam.size());
    }
    // image of coset i under g, checking that g moves cosets and their radicals together
    auto imageOf = [&](const GEl& g, int i) -> int {
        u32 im = pr.keyOf(actForm(g.Ainv, pr.form(X.key[i])));
        if (!X.has(im)) { puts("action leaves the survivors"); exit(1); }
        Mask m; for (int q = 0; q < 4; q++) { u64 x = X.U[i].w[q]; while (x) { int b = ctz64(x); x &= x - 1; m.set(linApply(g.A, 64 * q + b)); } }
        int j = X.idx[im];
        if (!(m == X.U[j])) { puts("action and radicals disagree"); exit(1); }
        return j;
    };
    // the planted T's cosets (plant mode)
    vector<int> plantedCosets;
    if (!plantS8.empty()) {
        set<u32> ks;
        for (int m = 1; m < 256; m++) { u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= plantS8[i]; u32 kq = pr.keyOf(x); if (kq) ks.insert(kq); }
        for (u32 kq : ks) { if (!X.has(kq)) { puts("a planted coset is not a survivor"); return 1; } plantedCosets.push_back(X.idx[kq]); }
        printf("planted T: %zu cosets, all survivors\n", plantedCosets.size());
        if ((int)plantedCosets.size() != cosetsT) { puts("planted T has the wrong size"); return 1; }
    }
    if (firstMode == "point") {
        vector<long long> cov; coverCounts(pr, X, cov);
        int p0 = -1; double bestScore = 0; size_t hsz = 1;
        for (int v = 1; v < 256; v++) if (pr.P.get(v)) {
            size_t h = 1;
            if (sym) { h = 0; for (auto& g : G) if (linApply(g.A, v) == v) h++; }
            double score = (double)cov[v] / h;
            if (p0 < 0 || score < bestScore) { p0 = v; bestScore = score; hsz = h; }
        }
        vector<GEl> H; if (sym) for (auto& g : G) if (linApply(g.A, p0) == p0) H.push_back(g);
        long long orbitSum = 0;
        for (size_t i = 0; i < X.key.size(); i++) {
            if (!X.U[i].get(p0)) continue;
            if (planted && find(plantedCosets.begin(), plantedCosets.end(), (int)i) == plantedCosets.end()) continue;
            if (!sym) { tasks.push_back({(int)i, 0, nP}); continue; }
            bool rep = true; set<int> orb;
            for (auto& h : H) { int j = imageOf(h, (int)i); orb.insert(j); if (X.key[j] < X.key[i]) rep = false; }
            if (rep) { tasks.push_back({(int)i, 0, nP}); orbitSum += (long long)orb.size(); }
        }
        printf("first=point: point %d, %lld cosets cover it; |H| %zu; branches %zu\n", p0, cov[p0], hsz, tasks.size());
        if (sym) printf("  orbit sizes of the branches sum to %lld (should be %lld)\n", orbitSum, cov[p0]);
    } else {
        // T's lightest coset weighs at most nP / (2^e - 1); every solution is reached from one of them, up to G
        int wcap = nP / cosetsT;
        vector<int> light, lidx(X.key.size(), -1);
        for (size_t i = 0; i < X.key.size(); i++) if (X.U[i].count() <= wcap) { lidx[i] = (int)light.size(); light.push_back((int)i); }
        vector<int> comp(light.size());
        for (size_t a = 0; a < light.size(); a++) comp[a] = (int)a;
        function<int(int)> findc = [&](int a) { while (comp[a] != a) { comp[a] = comp[comp[a]]; a = comp[a]; } return a; };
        if (sym) {
            // generators of G, checked by closing the matrices up
            auto pack = [](const Lin& A) { u64 r = 0; for (int i = 0; i < 8; i++) r |= (u64)A.col[i] << (8 * i); return r; };
            vector<GEl> gens; set<u64> grp; vector<Lin> list;
            Lin I; for (int i = 0; i < 8; i++) I.col[i] = (u8)(1 << i);
            grp.insert(pack(I)); list.push_back(I);
            for (auto& g : G) {
                if (grp.count(pack(g.A))) continue;
                gens.push_back(g);
                for (size_t q = 0; q < list.size(); q++) for (auto& s2 : gens) {
                    Lin b; for (int i = 0; i < 8; i++) b.col[i] = linApply(s2.A, list[q].col[i]);
                    if (grp.insert(pack(b)).second) list.push_back(b);
                }
            }
            if (list.size() != G.size()) { printf("generated %zu, |G| %zu\n", list.size(), G.size()); return 1; }
            printf("  %zu generators give |G| = %zu\n", gens.size(), list.size());
            for (size_t a = 0; a < light.size(); a++) for (auto& g : gens) {
                int j = imageOf(g, light[a]);
                int b = lidx[j]; if (b < 0) { puts("image not light"); return 1; }
                int ra = findc((int)a), rb = findc(b); if (ra != rb) comp[max(ra, rb)] = min(ra, rb);
            }
        }
        // one task per orbit, from its least key (light is in key order, and a root is its component's least index)
        map<int, long long> csize; for (size_t a = 0; a < light.size(); a++) csize[findc((int)a)]++;
        map<int, int> perW; map<long long, int> sizeHist;
        for (auto& kv : csize) {
            if (sym && G.size() % kv.second) { puts("orbit size does not divide |G|"); return 1; }
            sizeHist[kv.second]++;
            int xi = light[kv.first]; int w = X.U[xi].count();
            if (planted) continue;
            tasks.push_back({xi, w, nP - cosetsT * w}); perW[w]++;
        }
        if (planted) { // the planted T from (one of) its lightest cosets
            int bi = -1; for (int i : plantedCosets) if (bi < 0 || X.U[i].count() < X.U[bi].count()) bi = i;
            int w = X.U[bi].count(); tasks.push_back({bi, w, nP - cosetsT * w});
        }
        printf("first=light: %zu cosets of weight <= %d, %zu orbits%s; tasks by weight:", light.size(), wcap, csize.size(), sym ? "" : " (no symmetry)");
        for (auto& kv : perW) printf(" %d:%d", kv.first, kv.second);
        printf("; orbit sizes:"); for (auto& kv : sizeHist) printf(" %lld:%d", kv.first, kv.second);
        printf("\n");
        sort(tasks.begin(), tasks.end(), [&](const Task& a, const Task& b) { return a.wmin != b.wmin ? a.wmin < b.wmin : a.xi < b.xi; });
    }
    fflush(stdout);
    if (sampleK > 1) { vector<Task> t2; for (size_t i = 0; i < tasks.size(); i += sampleK) t2.push_back(tasks[i]); tasks.swap(t2); maxFirst = (long long)tasks.size(); } // planning only: marks the run PARTIAL
    if (fromIdx > 0) { tasks.erase(tasks.begin(), tasks.begin() + min((size_t)fromIdx, tasks.size())); if (maxFirst < 0) maxFirst = (long long)tasks.size(); } // planning: marks the run PARTIAL
    if (maxFirst >= 0 && (long long)tasks.size() > maxFirst) tasks.resize((size_t)maxFirst);

    set<u32> done;
    { FILE* f = fopen(outPath.c_str(), "r"); if (f) { char line[4096]; while (fgets(line, sizeof line, f)) { unsigned z; if (sscanf(line, "done %u", &z) == 1) done.insert(z); } fclose(f); } }
    FILE* out = fopen(outPath.c_str(), "a"); if (!out) { puts("can't open out"); return 1; }
    fprintf(out, "# r4k3 %s first=%s%s k %d e %d survivors %zu tasks %zu done before %zu\n", mode.c_str(), firstMode.c_str(), sym ? " sym" : "", pr.k, pr.e, X.key.size(), tasks.size(), done.size());
    fflush(out);
    set<vector<u64>> foundSet;
    Search S(pr, X); S.out = out; S.foundSet = &foundSet;
    RunStats tot; long long fin = 0;
    auto t1 = chrono::steady_clock::now();
    #pragma omp parallel
    {
        RunStats st;
        #pragma omp for schedule(dynamic, 1)
        for (int i = 0; i < (int)tasks.size(); i++) {
            u32 z = X.key[tasks[i].xi];
            if (done.count(z)) continue;
            auto ts = chrono::steady_clock::now();
            RunStats s1; S.first(tasks[i].xi, tasks[i].wmin, tasks[i].E, s1);
            double tsec = chrono::duration<double>(chrono::steady_clock::now() - ts).count();
            #pragma omp critical(out)
            {
                fprintf(out, "done %u w %d found %lld c1 %lld cand %lld %lld why3 %lld %lld %lld nodes", z, tasks[i].wmin, s1.found, s1.cand[1], s1.cand[2], s1.cand[3], s1.why[3][0], s1.why[3][1], s1.why[3][2]);
                for (int d = 0; d < pr.e; d++) fprintf(out, " %lld", s1.nodes[d]);
                fprintf(out, " %.1f s\n", tsec); fflush(out);
                fin++;
                if (fin % 100 == 0) { printf("  %lld branches, %.0f s\n", fin, chrono::duration<double>(chrono::steady_clock::now() - t1).count()); fflush(stdout); }
            }
            for (int d = 0; d < 9; d++) { st.nodes[d] += s1.nodes[d]; st.cand[d] += s1.cand[d]; }
            st.found += s1.found;
        }
        #pragma omp critical(tot)
        { for (int d = 0; d < 9; d++) { tot.nodes[d] += st.nodes[d]; tot.cand[d] += st.cand[d]; } tot.found += st.found; }
    }
    double sec2 = chrono::duration<double>(chrono::steady_clock::now() - t1).count();
    printf("branches run %lld in %.1f s; found %lld (distinct S8 %zu); nodes", fin, sec2, tot.found, foundSet.size());
    for (int d = 0; d < pr.e; d++) printf(" %lld", tot.nodes[d]);
    printf("; candidates"); for (int d = 1; d <= pr.e; d++) printf(" %lld", tot.cand[d]);
    printf("\n");
    if (!plantS8.empty()) printf("planted S8 %s\n", foundSet.count(rref(plantS8)) ? "FOUND" : "NOT FOUND");
    bool complete = maxFirst < 0;
    fprintf(out, "%s\n", complete ? "ALLDONE" : "PARTIAL");
    fclose(out);
    puts(complete ? "ALLDONE" : "PARTIAL");
    return 0;
}
#endif
