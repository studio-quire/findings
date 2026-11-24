// rv_enum: reviewer's independent enumeration for the dimension-8 triplicate classification.
// Counts the 8-dim F_2-subspaces V of Herm_4(F_4) that contain the IDENTITY (rank 4) and in which every nonzero
// element has rank >= 3 and the rank-3 elements have 85 distinct radicals. If the page's total N = 28,202,065,920
// is right, this count must be N * 170 / 38,080 = 125,902,080 (170 rank-4 elements per space; 38,080 nondegenerate
// Hermitian matrices, one orbit), and per class 26,438,400 / |Stab|.
// Differences from t64_solve: the root is rank 4 (not the rank-3 H1), points are taken in another order, rank and
// radical tables come from counting kernel vectors (no elimination), the level-1 symmetry is Stab(I, p0) inside
// U(4,2).<conj>, below level 4 the branching point is the most constrained one with forward checking, and each leaf
// is classified here by the differential spectrum of its ortho-derivative.
// Usage: rv_enum <checkpoint file>     (append-only; rerun to resume)
// Claude Fable 5.2 (review for Rowen), 2026-11-24.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <map>
#include <set>
#include <string>
#include <algorithm>
#include <omp.h>
typedef uint32_t u32; typedef uint8_t u8;

static int mul4(int a, int b) { // F_4 = {0,1,w,w+1} as 0..3: bit 0 the coefficient of 1, bit 1 of w
    int r = 0;
    if (b & 1) r ^= a;
    if (b & 2) r ^= ((a & 1) << 1) ^ ((a & 2) ? 3 : 0);   // a*w: 1 -> w, w -> w+1
    return r;
}
static int cj(int a) { return a == 2 ? 3 : a == 3 ? 2 : a; }
static int M4[4][4];

struct Mat { int a[4][4]; };
static Mat dec(u32 c) {
    Mat m; for (int i = 0; i < 4; i++) m.a[i][i] = (c >> i) & 1;
    int q = 4;
    for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) { int h = (c >> q) & 3; q += 2; m.a[i][j] = h; m.a[j][i] = cj(h); }
    return m;
}
static u32 enc(const Mat& m) {
    u32 c = 0; int q = 4;
    for (int i = 0; i < 4; i++) { if (m.a[i][i] > 1) { fprintf(stderr, "diag not in F_2\n"); exit(1); } c |= m.a[i][i] << i; }
    for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) {
        if (m.a[j][i] != cj(m.a[i][j])) { fprintf(stderr, "not Hermitian\n"); exit(1); }
        c |= (u32)m.a[i][j] << q; q += 2;
    }
    return c;
}
static u8 RK[65536]; static u8 RAD[65536];   // rank; for rank 3 the radical's point index
static int PT[256];                            // vector (2 bits per coordinate) -> point index
static std::vector<u32> CAND[85];

static void tables() {
    for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) M4[a][b] = mul4(a, b);
    // points: normalise so that the LAST nonzero coordinate is 1; index by descending code
    int norm[256]; std::vector<int> reps;
    for (int x = 1; x < 256; x++) {
        int last = 0; for (int i = 0; i < 4; i++) if ((x >> (2 * i)) & 3) last = (x >> (2 * i)) & 3;
        int inv = last == 1 ? 1 : last == 2 ? 3 : 2, y = 0;
        for (int i = 0; i < 4; i++) y |= M4[inv][(x >> (2 * i)) & 3] << (2 * i);
        norm[x] = y; if (y == x) reps.push_back(x);
    }
    std::sort(reps.rbegin(), reps.rend());
    if (reps.size() != 85) { fprintf(stderr, "points %zu\n", reps.size()); exit(1); }
    int idx[256]; for (int i = 0; i < 85; i++) idx[reps[i]] = i;
    PT[0] = -1; for (int x = 1; x < 256; x++) PT[x] = idx[norm[x]];
    long long byrank[5] = {0};
    for (u32 c = 0; c < 65536; c++) {
        Mat m = dec(c); int ker = 0, kv = 0;
        for (int x = 0; x < 256; x++) {
            bool z = true;
            for (int i = 0; i < 4 && z; i++) { int s = 0; for (int j = 0; j < 4; j++) s ^= M4[m.a[i][j]][(x >> (2 * j)) & 3]; if (s) z = false; }
            if (z) { ker++; if (x) kv = x; }
        }
        int r = ker == 1 ? 4 : ker == 4 ? 3 : ker == 16 ? 2 : ker == 64 ? 1 : 0;
        RK[c] = (u8)r; byrank[r]++; RAD[c] = 255;
        if (r == 3) { RAD[c] = (u8)PT[kv]; CAND[PT[kv]].push_back(c); }
    }
    if (byrank[0] != 1 || byrank[1] != 85 || byrank[2] != 3570 || byrank[3] != 23800 || byrank[4] != 38080) { fprintf(stderr, "rank counts wrong\n"); exit(1); }
    for (int p = 0; p < 85; p++) if (CAND[p].size() != 280) { fprintf(stderr, "cand size\n"); exit(1); }
}

struct G { int P[4][4]; int f; };
static u32 act(const G& g, u32 c) {   // P^* H^(f) P
    Mat h = dec(c), t, r;
    if (g.f) for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) h.a[i][j] = cj(h.a[i][j]);
    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { int s = 0; for (int k = 0; k < 4; k++) s ^= M4[h.a[i][k]][g.P[k][j]]; t.a[i][j] = s; }
    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { int s = 0; for (int k = 0; k < 4; k++) s ^= M4[cj(g.P[k][i])][t.a[k][j]]; r.a[i][j] = s; }
    return enc(r);
}
static void unitary(std::vector<G>& out, int col, int cols[4]) {
    if (col == 4) {
        for (int f = 0; f < 2; f++) { G g; g.f = f; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) g.P[i][j] = (cols[j] >> (2 * i)) & 3; out.push_back(g); }
        return;
    }
    for (int x = 1; x < 256; x++) {
        bool ok = true;
        for (int c = 0; c <= col && ok; c++) {
            int y = c == col ? x : cols[c], s = 0;
            for (int i = 0; i < 4; i++) s ^= M4[cj((y >> (2 * i)) & 3)][(x >> (2 * i)) & 3];
            if (s != (c == col ? 1 : 0)) ok = false;
        }
        if (ok) { cols[col] = x; unitary(out, col + 1, cols); }
    }
}

struct State {
    u32 el[256]; int owner[85]; int ncov; int k; u32 basis[8];
    long long nodes[9];
    void init() { for (int i = 0; i < 85; i++) owner[i] = -1; ncov = 0; k = 0; el[0] = 0; memset(nodes, 0, sizeof nodes); }
    // add h as basis element k; false (state unchanged) if a new element has rank < 3 or a radical already covered
    bool add(u32 h) {
        int sz = 1 << k, m = 0; int mk[128];
        for (int i = 0; i < sz; i++) {
            u32 c = el[i] ^ h; int r = RK[c];
            if (r < 3) goto fail;
            if (r == 3) { int q = RAD[c]; if (owner[q] >= 0) goto fail; owner[q] = sz + i; mk[m++] = q; }
        }
        for (int i = 0; i < sz; i++) el[sz + i] = el[i] ^ h;
        basis[k++] = h; ncov += m; return true;
    fail:
        for (int t = 0; t < m; t++) owner[mk[t]] = -1;
        return false;
    }
    void pop() {
        k--; int sz = 1 << k;
        for (int i = sz; i < 2 * sz; i++) if (RK[el[i]] == 3) { owner[RAD[el[i]]] = -1; ncov--; }
    }
    int nextpt() const { for (int p = 0; p < 85; p++) if (owner[p] < 0) return p; return -1; }
};

// differential spectrum of the ortho-derivative: pi(x) = coordinates (index in el) of the element with radical <x>
static std::string ods(const State& s) {
    u8 pi[256]; pi[0] = 0; for (int x = 1; x < 256; x++) pi[x] = (u8)s.owner[PT[x]];
    long long hist[130] = {0};
    for (int a = 1; a < 256; a++) {
        int cnt[256] = {0};
        for (int x = 0; x < 256; x++) cnt[pi[x] ^ pi[x ^ a]]++;
        for (int b = 0; b < 256; b++) hist[cnt[b] / 2]++;
    }
    std::string k; char buf[64];
    for (int v = 0; v < 130; v++) if (hist[v]) { snprintf(buf, sizeof buf, "%s%d^%lld", k.empty() ? "" : " ", 2 * v, hist[v]); k += buf; }
    return k;
}

struct Leafs { std::map<std::string, long long> cnt; std::map<std::string, std::string> rep; };
// Below a task the branching point is the uncovered point with the fewest candidates left (any rule that depends
// only on the partial space reaches each V once). A candidate for a point q that fails against V_k fails against
// every larger partial space, so each level filters its parent's lists; an empty list ends the branch.
struct Lists { std::vector<u32> at[9][85]; };
static bool test(const State& s, u32 h, int* stamp, int& epoch) {
    int sz = 1 << s.k; epoch++;
    for (int i = 0; i < sz; i++) {
        u32 c = s.el[i] ^ h; int r = RK[c];
        if (r < 3) return false;
        if (r == 3) { int q = RAD[c]; if (s.owner[q] >= 0 || stamp[q] == epoch) return false; stamp[q] = epoch; }
    }
    return true;
}
static void rec(State& s, Leafs& L, Lists& ls, int* stamp, int& epoch, bool root) {
    s.nodes[s.k]++;
    if (s.k == 8) {
        if (s.ncov != 85) return;
        std::string key = ods(s);
        if (!L.cnt[key]++) { char b[128]; int n = 0; for (int i = 0; i < 8; i++) n += snprintf(b + n, sizeof b - n, "%s%04x", i ? " " : "", s.basis[i]); L.rep[key] = b; }
        return;
    }
    int best = -1; size_t bestn = 1000;
    for (int q = 0; q < 85; q++) {
        if (s.owner[q] >= 0) continue;
        const std::vector<u32>& src = root ? CAND[q] : ls.at[s.k - 1][q];
        std::vector<u32>& dst = ls.at[s.k][q]; dst.clear();
        for (u32 h : src) if (test(s, h, stamp, epoch)) dst.push_back(h);
        if (dst.empty()) return;
        if (dst.size() < bestn) { bestn = dst.size(); best = q; }
    }
    if (best < 0) { fputs("all points covered below dimension 8\n", stderr); exit(1); }
    for (u32 h : ls.at[s.k][best]) {
        if (!s.add(h)) { fputs("tested candidate failed\n", stderr); exit(1); }
        rec(s, L, ls, stamp, epoch, false); s.pop();
    }
}

struct Task { u32 b[3]; int w; };
static std::map<std::string, long long> W, RAW; static std::map<std::string, std::string> REP; static long long NODES[9];
static void tally(const Task& t, long long c, const std::string& key, const std::string& rp) {
    RAW[key] += c; W[key] += c * t.w; if (!REP.count(key)) REP[key] = rp;
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: rv_enum <checkpoint file>\n"); return 2; }
    tables();
    const u32 ID = 0xF;
    if (RK[ID] != 4) return 1;
    std::vector<G> U; int cols[4]; unitary(U, 0, cols);
    for (auto& g : U) if (act(g, ID) != ID) { fprintf(stderr, "not in Stab(I)\n"); return 1; }
    State s0; s0.init(); if (!s0.add(ID)) return 1;
    int p0 = s0.nextpt();
    std::vector<G> Gp; for (auto& g : U) if (RAD[act(g, CAND[p0][0])] == p0) Gp.push_back(g);
    for (size_t i = 0; i < Gp.size(); i += 97) for (u32 h : CAND[p0]) if (RAD[act(Gp[i], h)] != p0) { fprintf(stderr, "Gp moves p0\n"); return 1; }
    std::vector<u32> lev1; for (u32 h : CAND[p0]) if (s0.add(h)) { lev1.push_back(h); s0.pop(); }
    std::set<u32> valid(lev1.begin(), lev1.end()), seen; std::vector<std::pair<u32, int>> reps; size_t tot = 0;
    for (u32 h : lev1) {
        if (seen.count(h)) continue;
        std::set<u32> orb; for (auto& g : Gp) { u32 c = act(g, h); if (!valid.count(c)) { fprintf(stderr, "image invalid\n"); return 1; } orb.insert(c); }
        for (u32 c : orb) { if (seen.count(c)) { fprintf(stderr, "orbits overlap\n"); return 1; } seen.insert(c); }
        reps.push_back({h, (int)orb.size()}); tot += orb.size();
    }
    printf("|Stab(I)| %zu (expect 155520), |Stab(I,p0)| %zu, level-1 valid %zu in %zu orbits:", U.size(), Gp.size(), lev1.size(), reps.size());
    for (auto& r : reps) printf(" %d", r.second);
    printf("\n"); fflush(stdout);
    if (U.size() != 155520 || tot != lev1.size()) return 1;

    // tasks: the nodes two levels below each orbit representative
    std::vector<Task> tasks; long long shallow3 = 0;
    for (auto& r : reps) {
        State s = s0; if (!s.add(r.first)) return 1;
        int p1 = s.nextpt();
        for (u32 h1 : CAND[p1]) if (s.add(h1)) {
            shallow3++;
            int p2 = s.nextpt();
            for (u32 h2 : CAND[p2]) if (s.add(h2)) { Task t; t.b[0] = r.first; t.b[1] = h1; t.b[2] = h2; t.w = r.second; tasks.push_back(t); s.pop(); }
            s.pop();
        }
    }
    printf("nodes at level 2: %zu, 3: %lld, 4 (tasks): %zu\n", reps.size(), shallow3, tasks.size()); fflush(stdout);

    // resume: a task counts once its T line is there; its L lines precede it
    std::vector<char> done(tasks.size(), 0); long long ndone = 0;
    if (FILE* f = fopen(argv[1], "r")) {
        char line[600]; std::map<long long, std::vector<std::string>> pend;
        while (fgets(line, sizeof line, f)) {
            size_t len = strlen(line); if (!len || line[len - 1] != '\n') break;   // torn last line
            long long idx = atoll(line + 2);
            if (line[0] == 'L') pend[idx].push_back(line);
            else if (line[0] == 'T') {
                if (!done[idx]) {
                    long long nd[5]; sscanf(line, "T %*d %lld %lld %lld %lld %lld", nd, nd + 1, nd + 2, nd + 3, nd + 4);
                    for (int i = 0; i < 5; i++) NODES[4 + i] += nd[i];
                    for (auto& l : pend[idx]) { long long c; char key[300], rp[100]; sscanf(l.c_str(), "L %*d %lld [%[^]]] [%[^]]]", &c, key, rp); tally(tasks[idx], c, key, rp); }
                    done[idx] = 1; ndone++;
                }
                pend.erase(idx);
            }
        }
        fclose(f);
    }
    printf("resuming: %lld tasks done\n", ndone); fflush(stdout);
    FILE* out = fopen(argv[1], "a");
    #pragma omp parallel for schedule(dynamic, 1)
    for (long long t = 0; t < (long long)tasks.size(); t++) {
        if (done[t]) continue;
        State s = s0; memset(s.nodes, 0, sizeof s.nodes);
        for (int i = 0; i < 3; i++) if (!s.add(tasks[t].b[i])) { fprintf(stderr, "task replay failed\n"); exit(1); }
        Leafs L; static thread_local Lists ls; int stamp[85] = {0}, epoch = 0; rec(s, L, ls, stamp, epoch, true);
        #pragma omp critical
        {
            for (auto& kv : L.cnt) {
                fprintf(out, "L %lld %lld [%s] [%s]\n", t, kv.second, kv.first.c_str(), L.rep[kv.first].c_str());
                tally(tasks[t], kv.second, kv.first, L.rep[kv.first]);
            }
            fprintf(out, "T %lld %lld %lld %lld %lld %lld\n", t, s.nodes[4], s.nodes[5], s.nodes[6], s.nodes[7], s.nodes[8]); fflush(out);
            for (int i = 4; i <= 8; i++) NODES[i] += s.nodes[i];
            ndone++; if (ndone % 5000 == 0) { printf("%lld / %zu tasks\n", ndone, tasks.size()); fflush(stdout); }
        }
    }
    fclose(out);
    long long total = 0, rawt = 0;
    printf("spectrum | leaves | weighted (spaces containing I) | 26438400/weighted | representative\n");
    for (auto& kv : W) { total += kv.second; rawt += RAW[kv.first]; printf("%s | %lld | %lld | %.6f | %s\n", kv.first.c_str(), RAW[kv.first], kv.second, 26438400.0 / kv.second, REP[kv.first].c_str()); }
    printf("classes %zu, leaves %lld, spaces containing I %lld (predicted 125902080), nodes at levels 4..8: %lld %lld %lld %lld %lld\n",
           W.size(), rawt, total, NODES[4], NODES[5], NODES[6], NODES[7], NODES[8]);
    return 0;
}
