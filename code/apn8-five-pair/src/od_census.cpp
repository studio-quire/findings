// od_census: the ortho-derivative of every function in lists of quadratic APN functions on F_2^8, and the subspace
// pairs that a function CCZ-equivalent to a permutation would need.
//
// For a quadratic APN F with polar forms B_b, pi(a) is the nonzero b with a in rad B_b; N = pi(V \ 0) is the set of
// non-bent components. For each function this computes
//   M      the largest dimension of a subspace of N u {0}                       (Bellini's M(F))
//   nW[k]  the number of k-dimensional subspaces W of N u {0}, k = 4, 5, 6
//   pairs  for every such W, every subspace U of V of dimension k on which pi is a bijection U \ 0 -> W \ 0
//          (the "radical incidence" pairs of Shittu's Lemma 3.2: R_b meets U in a line for every b in W \ 0)
//   comp   for k = 4: the number of unordered pairs of pairs (U1, W1), (U2, W2) with U1 + U2 = V and W1 + W2 = V^*
// It is a test from outside of two statements made elsewhere without any list of functions: that no quadratic APN
// function on F_2^8 has such a pair of dimension 5 (apn/shittu_s5.py and the two solvers) or 6 (Shittu's Prop. 5.1).
// It shares no code with those. The enumeration of subspaces inside a set is by greedy bases (b_k the smallest
// element of W_k outside W_{k-1}), so every subspace is met exactly once; --selftest checks it on planted cases.
//
// Inputs: lookup tables, one per line: 'key<TAB>v0,v1,...' (Bellini's n8/luts, after an 'inv<TAB>lut' header),
//   'TT= v0 v1 ...' (Langevin's file), '{v0, v1, ...}' (Beierle and Leander's lists); and files ending in .bin, the
//   export of Baudrin, Galissant and Perrin's database made by apn/r3b_extract.py: records <u32 id><u32 ccz_id>
//   <28 bytes>, bit 28k+m of the little-endian word = coefficient of x_i x_j (pairs i<j in lexicographic order) in
//   output coordinate k. '-' reads lines from stdin.
// Usage: od_census <out> <in> [<in> ...]        od_census --selftest
//   out: one line for every function with M >= 4, or not quadratic or not APN:
//        '<key> M <M> W4 <n> W5 <n> W6 <n> P4 <pairs> P5 <pairs> P6 <pairs> comp <n>' then each pair as
//        ' U=<hex basis>;W=<hex basis>'. Keys: the line's own key, or '<file tag>:<line or record number>'.
//   stdout: totals, the histogram of M, the numbers of functions by pairs.
// Rowen (Claude Opus 5.5), 2026-12-08.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <omp.h>

typedef unsigned char u8;

struct Pair { int k; u8 U[6], W[6]; };
struct Res {
    int bad, quad, apn, M;
    long long nW[7], nP[7], comp;
    std::vector<Pair> pairs;
};

// ---- subspaces inside a set, each once ---------------------------------------------------------------------------
// S[x] != 0: x may be used (S[0] must be 1). lab: if not null, the labels of the nonzero elements of a subspace must
// be pairwise distinct. Calls back for every subspace of dimension >= minReport; maxDim caps the depth.
struct Dfs {
    const u8* S; const u8* lab; int maxDim, minReport;
    u8 el[64]; u8 basis[6]; u8 used[256];
    long long count[7]; int best;
    std::vector<std::vector<u8> >* found;      // bases of the reported subspaces
    void go(int k) {
        if (k > best) best = k;
        count[k]++;
        if (k >= minReport && found) found->push_back(std::vector<u8>(basis, basis + k));
        if (k == maxDim) return;
        int n = 1 << k;
        for (int c = (k ? basis[k - 1] + 1 : 1); c < 256; c++) {
            if (!S[c]) continue;
            bool ok = true;
            for (int t = 1; t < n && ok; t++) { int y = c ^ el[t]; if (y < c || !S[y]) ok = false; }
            if (!ok) continue;
            if (lab) {
                int t = 0;
                for (; t < n; t++) { u8 l = lab[c ^ el[t]]; if (used[l]) break; used[l] = 1; }
                if (t < n) { for (int s = 0; s < t; s++) used[lab[c ^ el[s]]] = 0; continue; }
            }
            for (int t = 0; t < n; t++) el[n + t] = (u8)(c ^ el[t]);
            basis[k] = (u8)c;
            go(k + 1);
            if (lab) for (int t = 0; t < n; t++) used[lab[c ^ el[t]]] = 0;
        }
    }
    void run(const u8* S_, const u8* lab_, int maxDim_, int minReport_, std::vector<std::vector<u8> >* found_) {
        S = S_; lab = lab_; maxDim = maxDim_; minReport = minReport_; found = found_;
        memset(count, 0, sizeof count); memset(used, 0, sizeof used); best = 0; el[0] = 0;
        go(0);
    }
};

static void span(const u8* basis, int k, u8* mask /*256*/) {
    memset(mask, 0, 256); mask[0] = 1;
    u8 el[64]; el[0] = 0;
    for (int i = 0; i < k; i++) for (int t = 0; t < (1 << i); t++) { el[(1 << i) + t] = (u8)(el[t] ^ basis[i]); mask[el[t] ^ basis[i]] = 1; }
}

// ---- one function --------------------------------------------------------------------------------------------------
// d[i][j] = B(e_i, e_j), a byte over the eight components (symmetric, zero diagonal)
static void census(const u8 d[8][8], Res& r) {
    u8 pi[256]; int cnt[256]; memset(cnt, 0, sizeof cnt); pi[0] = 0;
    r.apn = 1;
    for (unsigned a = 1; a < 256; a++) {
        u8 m[8];
        for (int j = 0; j < 8; j++) { unsigned v = 0; for (int i = 0; i < 8; i++) if (a >> i & 1) v ^= d[i][j]; m[j] = (u8)v; }
        int piv[8], rk = 0;                                // reduced echelon form of the eight values B(a, e_j)
        for (int col = 0; col < 8 && rk < 8; col++) {
            int p = -1;
            for (int i = rk; i < 8; i++) if (m[i] >> col & 1) { p = i; break; }
            if (p < 0) continue;
            u8 t = m[p]; m[p] = m[rk]; m[rk] = t;
            for (int i = 0; i < 8; i++) if (i != rk && (m[i] >> col & 1)) m[i] ^= m[rk];
            piv[rk++] = col;
        }
        if (rk != 7) { r.apn = 0; return; }                // APN: B(a, .) has rank 7 for every a != 0
        unsigned usedc = 0; for (int t = 0; t < 7; t++) usedc |= 1u << piv[t];
        int f = 0; while (usedc >> f & 1) f++;
        unsigned c = 1u << f;                              // the one nonzero c orthogonal to the image
        for (int t = 0; t < 7; t++) if (m[t] >> f & 1) c |= 1u << piv[t];
        pi[a] = (u8)c; cnt[c]++;
    }
    u8 S[256]; S[0] = 1;
    for (int c = 1; c < 256; c++) { S[c] = cnt[c] > 0; if (cnt[c] && cnt[c] != 3 && cnt[c] != 15 && cnt[c] != 63) { r.apn = 0; return; } }
    Dfs w; std::vector<std::vector<u8> > Ws;
    w.run(S, 0, 6, 4, &Ws);
    r.M = w.best;
    for (int k = 4; k <= 6; k++) r.nW[k] = w.count[k];
    for (size_t wi = 0; wi < Ws.size(); wi++) {
        int k = (int)Ws[wi].size();
        u8 wm[256]; span(Ws[wi].data(), k, wm);
        u8 T[256]; T[0] = 1;
        for (int x = 1; x < 256; x++) T[x] = wm[pi[x]];    // the union of the radicals of W's components
        Dfs u; std::vector<std::vector<u8> > Us;
        u.run(T, pi, k, k, &Us);
        for (size_t ui = 0; ui < Us.size(); ui++) {
            Pair p; p.k = k; memset(p.U, 0, 6); memset(p.W, 0, 6);
            memcpy(p.U, Us[ui].data(), k); memcpy(p.W, Ws[wi].data(), k);
            r.pairs.push_back(p); r.nP[k]++;
        }
    }
    for (size_t i = 0; i < r.pairs.size(); i++) for (size_t j = i + 1; j < r.pairs.size(); j++) {
        if (r.pairs[i].k != 4 || r.pairs[j].k != 4) continue;
        u8 a[256], b[256]; bool meet = false;
        span(r.pairs[i].U, 4, a); span(r.pairs[j].U, 4, b);
        for (int x = 1; x < 256 && !meet; x++) if (a[x] && b[x]) meet = true;
        span(r.pairs[i].W, 4, a); span(r.pairs[j].W, 4, b);
        for (int x = 1; x < 256 && !meet; x++) if (a[x] && b[x]) meet = true;
        if (!meet) r.comp++;
    }
}

static void clear(Res& r) { r.bad = 0; r.quad = 1; r.apn = 0; r.M = 0; r.comp = 0; memset(r.nW, 0, sizeof r.nW); memset(r.nP, 0, sizeof r.nP); r.pairs.clear(); }

static void from_lut(const unsigned* F, Res& r) {
    clear(r);
    unsigned c = F[0], lin[8]; u8 d[8][8];
    for (int i = 0; i < 8; i++) lin[i] = F[1u << i] ^ c;
    for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++)
        d[i][j] = (i == j) ? 0 : (u8)(F[(1u << i) ^ (1u << j)] ^ F[1u << i] ^ F[1u << j] ^ c);
    for (unsigned x = 0; x < 256; x++) {                   // quadratic: F is its own degree-two expansion
        unsigned y = c;
        for (int i = 0; i < 8; i++) if (x >> i & 1) { y ^= lin[i]; for (int j = i + 1; j < 8; j++) if (x >> j & 1) y ^= d[i][j]; }
        if (y != F[x]) { r.quad = 0; return; }
    }
    census(d, r);
}

static void from_bgp(const u8* rep, Res& r) {
    clear(r);
    u8 d[8][8]; memset(d, 0, sizeof d);
    int m = 0;
    for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++, m++)
        for (int k = 0; k < 8; k++) { int b = 28 * k + m; if (rep[b >> 3] >> (b & 7) & 1) { d[i][j] |= (u8)(1u << k); d[j][i] |= (u8)(1u << k); } }
    census(d, r);
}

// values after a tab, after 'TT=', or between braces; separated by commas or blanks
static bool parse(const std::string& line, std::string& key, unsigned* F) {
    const char* p = line.c_str();
    size_t tab = line.find('\t');
    key.clear();
    if (tab != std::string::npos) { key = line.substr(0, tab); p += tab + 1; }
    else if (line.compare(0, 3, "TT=") == 0) p += 3;
    for (int i = 0; i < 256; i++) {
        while (*p == ' ' || *p == ',' || *p == '\t' || *p == '{') p++;
        if (*p < '0' || *p > '9') return false;
        char* e; long v = strtol(p, &e, 10);
        if (v < 0 || v > 255) return false;
        F[i] = (unsigned)v; p = e;
    }
    while (*p == ' ' || *p == ',' || *p == '\r' || *p == '\n' || *p == '\t' || *p == '}') p++;
    return *p == 0;
}

static bool getline_file(FILE* f, std::string& s) {
    s.clear();
    char buf[4096];
    while (fgets(buf, sizeof buf, f)) {
        s += buf;
        if (!s.empty() && s.back() == '\n') { s.pop_back(); if (!s.empty() && s.back() == '\r') s.pop_back(); return true; }
    }
    return !s.empty();
}

static std::string tag_of(const char* path) {
    std::string s(path);
    size_t a = s.find_last_of("/\\");
    return a == std::string::npos ? s : s.substr(a + 1);
}

struct Totals {
    long long total, bad, notquad, notapn, histM[8], withPairs[7], nPairs[7], withComp, withW[7];
    Totals() { memset(this, 0, sizeof *this); }
};

static void report(FILE* out, const std::string& key, const Res& r, Totals& t) {
    t.total++;
    if (r.bad) { t.bad++; printf("BAD LINE %s\n", key.c_str()); return; }
    if (!r.quad) { t.notquad++; printf("NOT QUADRATIC %s\n", key.c_str()); fprintf(out, "%s NOT QUADRATIC\n", key.c_str()); return; }
    if (!r.apn) { t.notapn++; printf("NOT APN %s\n", key.c_str()); fprintf(out, "%s NOT APN\n", key.c_str()); return; }
    t.histM[r.M]++;
    for (int k = 4; k <= 6; k++) { if (r.nW[k]) t.withW[k]++; if (r.nP[k]) t.withPairs[k]++; t.nPairs[k] += r.nP[k]; }
    if (r.comp) t.withComp++;
    if (r.M >= 4) {
        fprintf(out, "%s M %d W4 %lld W5 %lld W6 %lld P4 %lld P5 %lld P6 %lld comp %lld", key.c_str(), r.M, r.nW[4], r.nW[5], r.nW[6],
                r.nP[4], r.nP[5], r.nP[6], r.comp);
        for (size_t i = 0; i < r.pairs.size(); i++) {
            fprintf(out, " U=");
            for (int j = 0; j < r.pairs[i].k; j++) fprintf(out, "%02x", r.pairs[i].U[j]);
            fprintf(out, ";W=");
            for (int j = 0; j < r.pairs[i].k; j++) fprintf(out, "%02x", r.pairs[i].W[j]);
        }
        fprintf(out, "\n");
    }
    if (r.nP[5] || r.nP[6]) printf("PAIR OF DIMENSION 5 OR 6: %s\n", key.c_str());
    if (r.comp) printf("COMPLEMENTARY PAIRS: %s\n", key.c_str());
}

static long long gauss(int n, int k) {                     // the number of k-subspaces of F_2^n
    double num = 1, den = 1;
    for (int i = 0; i < k; i++) { num *= (double)((1LL << (n - i)) - 1); den *= (double)((1LL << (i + 1)) - 1); }
    return (long long)(num / den + 0.5);
}

static int selftest() {
    int fails = 0;
    // 1. a set that is a subspace: every count is a Gaussian binomial
    for (int n = 4; n <= 7; n++) {
        u8 S[256]; memset(S, 0, sizeof S);
        // an n-space that is not a coordinate space: e_i + e_{i+1}, i < n (together the even-weight vectors)
        u8 gen[7] = {0x03, 0x06, 0x0c, 0x18, 0x30, 0x60, 0xc0};
        u8 el[128]; el[0] = 0; S[0] = 1;
        for (int i = 0; i < n; i++) for (int t = 0; t < (1 << i); t++) { el[(1 << i) + t] = (u8)(el[t] ^ gen[i]); S[el[t] ^ gen[i]] = 1; }
        int size = 0; for (int x = 0; x < 256; x++) size += S[x];
        if (size != (1 << n)) { printf("selftest: generators dependent for n = %d\n", n); fails++; continue; }
        Dfs w; w.run(S, 0, 6, 7, 0);
        for (int k = 0; k <= 6 && k <= n; k++) if (w.count[k] != gauss(n, k)) { printf("selftest FAIL: n %d k %d count %lld expected %lld\n", n, k, w.count[k], gauss(n, k)); fails++; }
        if (w.best != (n < 6 ? n : 6)) { printf("selftest FAIL: best %d for n = %d\n", w.best, n); fails++; }
    }
    // 2. a planted 5-space in random points: found, and the counts equal a brute-force count over all bases
    unsigned seed = 12345;
    for (int trial = 0; trial < 200; trial++) {
        u8 S[256]; memset(S, 0, sizeof S); S[0] = 1;
        u8 b[5]; int k = 0; u8 el[32]; el[0] = 0;
        while (k < 5) {
            seed = seed * 1664525u + 1013904223u; u8 c = (u8)(seed >> 16);
            bool in = false; for (int t = 0; t < (1 << k); t++) if (el[t] == c) in = true;
            if (in) continue;
            for (int t = 0; t < (1 << k); t++) el[(1 << k) + t] = (u8)(el[t] ^ c);
            b[k++] = c;
        }
        for (int t = 0; t < 32; t++) S[el[t]] = 1;
        for (int e = 0; e < 60; e++) { seed = seed * 1664525u + 1013904223u; S[(u8)(seed >> 16)] = 1; }
        Dfs w; w.run(S, 0, 6, 7, 0);
        if (w.best < 5 || w.count[5] < 1) { printf("selftest FAIL: planted 5-space not found (trial %d)\n", trial); fails++; }
        // brute force for dimensions 1 to 3: ordered independent tuples inside S with all sums inside, over the group order
        long long c2 = 0, c3 = 0;
        for (int x = 1; x < 256; x++) if (S[x]) for (int y = 1; y < 256; y++) if (S[y] && y != x && S[x ^ y]) {
            c2++;
            for (int z = 1; z < 256; z++) if (S[z] && z != x && z != y && z != (x ^ y) && S[x ^ z] && S[y ^ z] && S[x ^ y ^ z]) c3++;
        }
        if (c2 % 6 || c3 % 168 || w.count[2] != c2 / 6 || w.count[3] != c3 / 168) {
            printf("selftest FAIL: trial %d: 2-spaces %lld against %lld, 3-spaces %lld against %lld\n", trial, w.count[2], c2 / 6, w.count[3], c3 / 168); fails++;
        }
    }
    // 3. labels: inside a 4-space with labels constant on a coset pair nothing of dimension 4 is injective; with
    //    distinct labels everything is
    {
        u8 S[256]; memset(S, 0, sizeof S); u8 lab[256]; memset(lab, 0, sizeof lab);
        for (int x = 0; x < 16; x++) { S[x] = 1; lab[x] = (u8)x; }
        Dfs u; u.run(S, lab, 4, 7, 0);
        if (u.count[4] != 1 || u.count[3] != 15 || u.count[2] != 35) { printf("selftest FAIL: distinct labels\n"); fails++; }
        lab[5] = lab[9];
        u.run(S, lab, 4, 7, 0);
        long long with = 0;                                 // 2-spaces of F_2^4 holding both 5 and 9: only <5, 9>
        if (u.count[4] != 0 || u.count[2] != 35 - 1) { printf("selftest FAIL: equal labels: %lld %lld\n", u.count[4], u.count[2]); fails++; }
        (void)with;
    }
    printf(fails ? "SELFTEST FAILED (%d)\n" : "selftest passed\n", fails);
    return fails ? 1 : 0;
}

int main(int argc, char** argv) {
    if (argc == 2 && strcmp(argv[1], "--selftest") == 0) return selftest();
    if (argc < 3) { fprintf(stderr, "usage: od_census <out> <in> [<in> ...] | od_census --selftest\n"); return 2; }
    FILE* out = fopen(argv[1], "w");
    if (!out) { fprintf(stderr, "cannot write %s\n", argv[1]); return 2; }
    Totals all;
    const size_t BATCH = 65536;
    for (int f = 2; f < argc; f++) {
        std::string path = argv[f], tag = tag_of(argv[f]);
        Totals t;
        bool bin = path.size() > 4 && path.substr(path.size() - 4) == ".bin";
        if (bin) {
            FILE* in = fopen(argv[f], "rb");
            if (!in) { fprintf(stderr, "cannot read %s\n", argv[f]); return 2; }
            std::vector<u8> buf(36 * BATCH); long long base = 0; size_t got;
            while ((got = fread(buf.data(), 36, BATCH, in)) > 0) {
                std::vector<Res> res(got);
                #pragma omp parallel for schedule(dynamic, 256)
                for (long long i = 0; i < (long long)got; i++) from_bgp(&buf[36 * i + 8], res[i]);
                for (size_t i = 0; i < got; i++) {
                    uint32_t id, ccz; memcpy(&id, &buf[36 * i], 4); memcpy(&ccz, &buf[36 * i + 4], 4);
                    report(out, tag + ":" + std::to_string(id) + "/" + std::to_string(ccz), res[i], t);
                }
                base += (long long)got;
            }
            fclose(in);
        } else {
            FILE* in = strcmp(argv[f], "-") == 0 ? stdin : fopen(argv[f], "r");
            if (!in) { fprintf(stderr, "cannot read %s\n", argv[f]); return 2; }
            long long lineno = 0; bool more = true;
            std::vector<std::string> lines, keys; std::vector<long long> nums; std::vector<Res> res;
            while (more) {
                lines.clear(); nums.clear(); std::string s;
                while (lines.size() < BATCH) {
                    if (!getline_file(in, s)) { more = false; break; }
                    lineno++;
                    if (s.empty()) continue;
                    if (s.compare(0, 4, "inv\t") == 0) continue;      // a header line (one per file of Bellini's luts)
                    lines.push_back(s); nums.push_back(lineno);
                }
                long long n = (long long)lines.size();
                res.resize(n); keys.assign(n, std::string());
                #pragma omp parallel for schedule(dynamic, 256)
                for (long long i = 0; i < n; i++) {
                    unsigned F[256];
                    if (!parse(lines[i], keys[i], F)) { clear(res[i]); res[i].bad = 1; continue; }
                    from_lut(F, res[i]);
                }
                for (long long i = 0; i < n; i++)
                    report(out, keys[i].empty() ? tag + ":" + std::to_string(nums[i]) : keys[i], res[i], t);
            }
            if (in != stdin) fclose(in);
        }
        printf("%s: functions %lld bad %lld not-quadratic %lld not-APN %lld | M:", tag.c_str(), t.total, t.bad, t.notquad, t.notapn);
        for (int m = 0; m < 8; m++) if (t.histM[m]) printf(" %d: %lld", m, t.histM[m]);
        printf(" | with a pair of dim 4: %lld (%lld pairs), dim 5: %lld, dim 6: %lld | with two complementary: %lld\n",
               t.withPairs[4], t.nPairs[4], t.withPairs[5], t.withPairs[6], t.withComp);
        fflush(stdout);
        all.total += t.total; all.bad += t.bad; all.notquad += t.notquad; all.notapn += t.notapn; all.withComp += t.withComp;
        for (int m = 0; m < 8; m++) all.histM[m] += t.histM[m];
        for (int k = 4; k <= 6; k++) { all.withPairs[k] += t.withPairs[k]; all.nPairs[k] += t.nPairs[k]; all.withW[k] += t.withW[k]; }
    }
    fclose(out);
    printf("ALL: functions %lld bad %lld not-quadratic %lld not-APN %lld | M:", all.total, all.bad, all.notquad, all.notapn);
    for (int m = 0; m < 8; m++) if (all.histM[m]) printf(" %d: %lld", m, all.histM[m]);
    printf(" | with a subspace W of dim 5: %lld, dim 6: %lld | with a pair of dim 4: %lld (%lld pairs), dim 5: %lld, dim 6: %lld | with two complementary: %lld\n",
           all.withW[5], all.withW[6], all.withPairs[4], all.nPairs[4], all.withPairs[5], all.withPairs[6], all.withComp);
    return 0;
}
