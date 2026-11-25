// rv_r4: independent checks for the review of the r = 4 classification (apn/review-r4-classify.md).
// Claude Fable 5.2, 2026-11-24. Shares no code with fivecheck_*; it takes from them only conventions that are needed
// to read their files: configs.txt's T (row i of T = nibble i), the vector byte (low nibble x1, high x2), the order
// of the 28 forms on a solid (the 64 alternating 4x4 matrices in bit order (01)(02)(03)(12)(13)(23), nondegenerate
// ones kept), a form as 8 row bytes in a u64, and the tuple index ((d0*28+d1)*28+d2)*28+d3.
//
//   rv_r4 tuples <cfg> <out>   Gamma by its own construction; every tuple of 28^4: admissible? (all radicals of the
//                              span pairwise disjoint, radicals by plain evaluation), dimension of the span; orbits
//                              of Gamma; one line per orbit: representative, admissible, dim, orbit size
//   rv_r4 canon <cfg> <file>   each line's last 8 hex tokens as an S8: APN by plain evaluation, rank counts, the four
//                              rank-4 radicals, and the least reduced basis over all maps onto the class's solids
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <map>
#include <set>
#include <bitset>
using namespace std;
typedef uint64_t u64; typedef uint8_t u8;
typedef bitset<256> PS;

static inline int par8(unsigned x) { x ^= x >> 4; x ^= x >> 2; x ^= x >> 1; return x & 1; }
static inline u8 rowOf(u64 f, int i) { return (u8)(f >> (8 * i)); }
static u8 applyF(u64 f, int a) { u8 r = 0; for (int i = 0; i < 8; i++) if (a >> i & 1) r ^= rowOf(f, i); return r; }
static PS radicalSet(u64 f) {
    u8 lo[16], hi[16];
    for (int x = 0; x < 16; x++) { lo[x] = applyF(f, x); hi[x] = applyF(f, x << 4); }
    PS s; for (int v = 1; v < 256; v++) if ((lo[v & 15] ^ hi[v >> 4]) == 0) s.set(v);
    return s;
}
// 8x8 matrices over F_2 as columns: g(e_i) = col[i]
struct Mat { u8 col[8]; };
static u8 mulv(const Mat& g, int v) { u8 r = 0; for (int i = 0; i < 8; i++) if (v >> i & 1) r ^= g.col[i]; return r; }
static bool inverse(const Mat& g, Mat& out) {
    // Gauss-Jordan on [g | I], working with columns as vectors
    u8 a[8], b[8];
    for (int i = 0; i < 8; i++) { a[i] = g.col[i]; b[i] = (u8)(1 << i); }
    for (int bit = 0; bit < 8; bit++) {
        int p = -1; for (int i = bit; i < 8; i++) if (a[i] >> bit & 1) { p = i; break; }
        if (p < 0) return false;
        swap(a[p], a[bit]); swap(b[p], b[bit]);
        for (int i = 0; i < 8; i++) if (i != bit && (a[i] >> bit & 1)) { a[i] ^= a[bit]; b[i] ^= b[bit]; }
    }
    // now sum over the set bits of b[i] of g's columns = e_i, so g^-1 e_i = b[i]
    for (int i = 0; i < 8; i++) out.col[i] = b[i];
    return true;
}
// (g.F)(u, v) = F(g^-1 u, g^-1 v)
static u64 act(const Mat& ginv, u64 f) {
    u64 out = 0;
    for (int p = 0; p < 8; p++) {
        u8 r = applyF(f, ginv.col[p]), o = 0;
        for (int q = 0; q < 8; q++) o |= (u8)(par8(r & ginv.col[q]) << q);
        out |= (u64)o << (8 * p);
    }
    return out;
}
static int rank64(vector<u64> v) {
    int r = 0;
    for (int bit = 63; bit >= 0; bit--) {
        int p = -1; for (size_t i = r; i < v.size(); i++) if (v[i] >> bit & 1) { p = (int)i; break; }
        if (p < 0) continue;
        swap(v[p], v[r]);
        for (size_t i = 0; i < v.size(); i++) if ((int)i != r && (v[i] >> bit & 1)) v[i] ^= v[r];
        r++;
    }
    return r;
}
// reduced echelon basis, highest-bit pivots, as a sorted list: one per subspace
static vector<u64> reduced(vector<u64> v) {
    int r = 0;
    for (int bit = 63; bit >= 0; bit--) {
        int p = -1; for (size_t i = r; i < v.size(); i++) if (v[i] >> bit & 1) { p = (int)i; break; }
        if (p < 0) continue;
        swap(v[p], v[r]);
        for (size_t i = 0; i < v.size(); i++) if ((int)i != r && (v[i] >> bit & 1)) v[i] ^= v[r];
        r++;
    }
    v.resize(r); sort(v.begin(), v.end());
    return v;
}

static int T4[3]; static long long cfgGamma[3];
static int tmul(int T, int x) { int r = 0; for (int i = 0; i < 4; i++) r |= par8((T >> (4 * i)) & 15 & x) << i; return r; }
static PS R[4]; static u64 forms[4][28];
static vector<int> gl4; // invertible 4x4, row i = nibble i

static void setup(int cfg) {
    FILE* f = fopen("runs/check5/configs.txt", "r"); if (!f) { puts("no configs.txt"); exit(1); }
    int rr, n = 0; unsigned t, u; long long a, g;
    while (fscanf(f, "%d %x %x %lld %lld", &rr, &t, &u, &a, &g) == 5) if (rr == 4 && n < 3) { T4[n] = (int)t; cfgGamma[n] = g; n++; }
    fclose(f);
    if (n != 3) { puts("expected three r = 4 classes"); exit(1); }
    int T = T4[cfg];
    auto L = [&](int i, int v) { int x1 = v & 15, x2 = v >> 4; return i == 0 ? x2 : i == 1 ? x1 : i == 2 ? (x1 ^ x2) : (tmul(T, x1) ^ x2); };
    for (int i = 0; i < 4; i++) { R[i].reset(); for (int v = 1; v < 256; v++) if (L(i, v) == 0) R[i].set(v); if (R[i].count() != 15) { puts("solid size"); exit(1); } }
    for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) if ((R[i] & R[j]).any()) { puts("solids meet"); exit(1); }
    for (int i = 0; i < 4; i++) {
        int nd = 0;
        for (int m = 0; m < 64; m++) {
            int a4[4] = {0, 0, 0, 0}, bit = 0;
            for (int p = 0; p < 4; p++) for (int q = p + 1; q < 4; q++) { if (m >> bit & 1) { a4[p] |= 1 << q; a4[q] |= 1 << p; } bit++; }
            bool nondeg = true;
            for (int x = 1; x < 16 && nondeg; x++) { int y = 0; for (int p = 0; p < 4; p++) if (x >> p & 1) y ^= a4[p]; if (!y) nondeg = false; }
            if (!nondeg) continue;
            u64 F = 0;
            for (int p = 0; p < 8; p++) for (int q = 0; q < 8; q++) {
                int lp = L(i, 1 << p), lq = L(i, 1 << q), y = 0;
                for (int k = 0; k < 4; k++) if (lp >> k & 1) y ^= a4[k];
                if (par8(y & lq)) F |= 1ull << (8 * p + q);
            }
            if (radicalSet(F) != R[i]) { puts("form's radical is not its solid"); exit(1); }
            forms[i][nd++] = F;
        }
        if (nd != 28) { puts("not 28 forms"); exit(1); }
    }
    for (int a = 0; a < 65536; a++) {
        bool inv = true;
        for (int x = 1; x < 16 && inv; x++) if (tmul(a, x) == 0) inv = false;
        if (inv) gl4.push_back(a);
    }
    if (gl4.size() != 20160) { puts("GL(4,2) size"); exit(1); }
}

// all linear g with g(W[k]) = R[pi(k)] for some permutation pi; W[0] + W[1] = V assumed (complementary)
struct GEl { Mat g, ginv; int pi[4]; };
static vector<GEl> mapsOnto(const PS W[4]) {
    vector<GEl> out;
    // basis w_k of W[0]; partner p_k in W[1] with w_k + p_k in W[2]
    int w[4], pk[4], nb = 0; PS span; span.set(0);
    for (int v = 1; v < 256 && nb < 4; v++) if (W[0][v] && !span[v]) { w[nb++] = v; PS s2 = span; for (int x = 0; x < 256; x++) if (span[x]) s2.set(x ^ v); span = s2; }
    if (nb != 4) { puts("W0 basis"); exit(1); }
    for (int k = 0; k < 4; k++) { int c = 0; for (int v = 1; v < 256; v++) if (W[1][v] && W[2][v ^ w[k]]) { pk[k] = v; c++; } if (c != 1) { puts("partner not unique"); exit(1); } }
    Mat src; for (int k = 0; k < 4; k++) { src.col[k] = (u8)w[k]; src.col[4 + k] = (u8)pk[k]; }
    Mat srcInv; if (!inverse(src, srcInv)) { puts("source basis singular"); exit(1); }
    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) for (int l = 0; l < 4; l++) {
        if (i == j || i == l || j == l) continue;
        int m = 6 - i - j - l;
        // decomposition of a vector of V along R_j + R_l: the R_j part
        int partJ[256]; int cnt = 0;
        for (int u = 0; u < 256; u++) if (u == 0 || R[j][u]) for (int x = 0; x < 256; x++) if (x == 0 || R[l][x]) { partJ[u ^ x] = u; cnt++; }
        if (cnt != 256) { puts("decomposition"); exit(1); }
        int bi[4], n2 = 0; PS sp; sp.set(0);
        for (int v = 1; v < 256 && n2 < 4; v++) if (R[i][v] && !sp[v]) { bi[n2++] = v; PS s2 = sp; for (int x = 0; x < 256; x++) if (sp[x]) s2.set(x ^ v); sp = s2; }
        for (int a : gl4) {
            Mat img;
            for (int k = 0; k < 4; k++) {
                int c = 0; for (int q = 0; q < 4; q++) if (tmul(a, 1 << k) >> q & 1) c ^= bi[q];
                img.col[k] = (u8)c; img.col[4 + k] = (u8)partJ[c];
            }
            // g = img * src^-1
            Mat g; for (int q = 0; q < 8; q++) g.col[q] = mulv(img, srcInv.col[q]);
            bool ok = true;
            for (int v = 1; v < 256 && ok; v++) if (W[3][v] && !R[m][mulv(g, v)]) ok = false;
            if (!ok) continue;
            for (int v = 1; v < 256; v++) if ((W[0][v] && !R[i][mulv(g, v)]) || (W[1][v] && !R[j][mulv(g, v)]) || (W[2][v] && !R[l][mulv(g, v)])) { puts("map misses a solid"); exit(1); }
            GEl e; e.g = g; if (!inverse(g, e.ginv)) { puts("g singular"); exit(1); }
            e.pi[0] = i; e.pi[1] = j; e.pi[2] = l; e.pi[3] = m;
            out.push_back(e);
        }
    }
    return out;
}

int main(int argc, char** argv) {
    if (argc < 4) { puts("rv_r4 tuples <cfg> <out> | canon <cfg> <file>"); return 1; }
    string mode = argv[1]; int cfg = atoi(argv[2]);
    setup(cfg);
    vector<GEl> G = mapsOnto(R);
    printf("cfg %d T %04x |Gamma| %zu (configs.txt %lld)\n", cfg, T4[cfg], G.size(), cfgGamma[cfg]);
    {   // the three classes exhaust the sets of four solids: T with T, T + 1 invertible number 24 * 20160 * sum 1/|Gamma|
        int omega = 0; for (int a : gl4) { bool ok = true; for (int x = 1; x < 16 && ok; x++) if (tmul(a, x) == x) ok = false; omega += ok; }
        double s = 0; for (int c = 0; c < 3; c++) s += 24.0 * 20160 / cfgGamma[c];
        printf("T with T, T+1 invertible: %d; 24*20160*sum(1/|Gamma|) over configs.txt = %.1f\n", omega, s);
    }
    if (mode == "tuples") {
        // the group closes and each element permutes the solids
        set<u64> seenG; auto pack = [](const Mat& g) { u64 r = 0; for (int i = 0; i < 8; i++) r |= (u64)g.col[i] << (8 * i); return r; };
        for (auto& e : G) seenG.insert(pack(e.g));
        if (seenG.size() != G.size()) { puts("repeated group element"); return 1; }
        for (size_t a = 0; a < G.size(); a += 7) for (size_t b = 0; b < G.size(); b += 5) { Mat c; for (int i = 0; i < 8; i++) c.col[i] = mulv(G[a].g, G[b].g.col[i]); if (!seenG.count(pack(c))) { puts("not closed"); return 1; } }
        size_t gN = G.size();
        map<u64, pair<int, int>> id;
        for (int i = 0; i < 4; i++) for (int d = 0; d < 28; d++) id[forms[i][d]] = {i, d};
        if (id.size() != 112) { puts("forms not distinct"); return 1; }
        vector<array<u8, 2>> tab(gN * 4 * 28);
        for (size_t g = 0; g < gN; g++) for (int i = 0; i < 4; i++) for (int d = 0; d < 28; d++) {
            auto it = id.find(act(G[g].ginv, forms[i][d]));
            if (it == id.end() || it->second.first != G[g].pi[i]) { puts("image of a form is not a form of the image solid"); return 1; }
            tab[(g * 4 + i) * 28 + d] = {(u8)it->second.first, (u8)it->second.second};
        }
        const int total = 28 * 28 * 28 * 28;
        // per tuple: admissible and dimension, from radicals by plain evaluation
        vector<u8> adm(total), dim(total);
        vector<PS> rad2; // radicals of sums of two forms, cached by (i, d, j, d2)
        long long nAdm = 0, nDim[5] = {0, 0, 0, 0, 0}, nAdmDim[5] = {0, 0, 0, 0, 0};
        #pragma omp parallel for schedule(dynamic, 64) reduction(+ : nAdm)
        for (int t = 0; t < total; t++) {
            int d[4]; { int x = t; for (int i = 3; i >= 0; i--) { d[i] = x % 28; x /= 28; } }
            u64 B[4]; for (int i = 0; i < 4; i++) B[i] = forms[i][d[i]];
            vector<u64> v(B, B + 4); int k = rank64(v);
            set<u64> el;
            for (int m = 1; m < 16; m++) { u64 x = 0; for (int i = 0; i < 4; i++) if (m >> i & 1) x ^= B[i]; el.insert(x); }
            el.erase(0); // a dependent tuple: the zero sum is not an element to test
            bool ok = true;
            PS seen;
            for (u64 x : el) { if (!ok) break; PS r = radicalSet(x); if ((r & seen).any()) ok = false; seen |= r; }
            adm[t] = ok; dim[t] = (u8)k; nAdm += ok;
        }
        for (int t = 0; t < total; t++) { nDim[dim[t]]++; if (adm[t]) nAdmDim[dim[t]]++; }
        printf("tuples %d: admissible %lld; by dimension of the span 2:%lld 3:%lld 4:%lld; admissible by dimension 3:%lld 4:%lld\n", total, nAdm, nDim[2], nDim[3], nDim[4], nAdmDim[3], nAdmDim[4]);
        vector<u8> seen(total, 0);
        FILE* o = fopen(argv[3], "w"); long long orbits = 0, sum = 0, bad = 0;
        for (int t = 0; t < total; t++) {
            if (seen[t]) continue;
            int d[4]; { int x = t; for (int i = 3; i >= 0; i--) { d[i] = x % 28; x /= 28; } }
            long long sz = 0;
            for (size_t g = 0; g < gN; g++) {
                int nd[4];
                for (int i = 0; i < 4; i++) { auto& e2 = tab[(g * 4 + i) * 28 + d[i]]; nd[e2[0]] = e2[1]; }
                int u = ((nd[0] * 28 + nd[1]) * 28 + nd[2]) * 28 + nd[3];
                if (!seen[u]) { seen[u] = 1; sz++; if (adm[u] != adm[t] || dim[u] != dim[t]) bad++; }
            }
            if (!seen[t] || gN % sz) { puts("orbit trouble"); return 1; }
            fprintf(o, "%lld %d %d %d %d adm %d dim %d size %lld\n", orbits, d[0], d[1], d[2], d[3], adm[t], dim[t], sz);
            orbits++; sum += sz;
        }
        fclose(o);
        printf("orbits %lld, sizes sum %lld, tuples whose flags differ from their representative's %lld\n", orbits, sum, bad);
        return 0;
    }
    if (mode == "canon") {
        FILE* f = fopen(argv[3], "r"); if (!f) { puts("no file"); return 1; }
        char line[8192]; int ln = 0; map<vector<u64>, int> cls;
        while (fgets(line, sizeof line, f)) {
            vector<string> tok; for (char* p = strtok(line, " \r\n"); p; p = strtok(nullptr, " \r\n")) tok.push_back(p);
            if (tok.size() < 8) continue;
            bool hex = true; for (size_t i = tok.size() - 8; i < tok.size(); i++) if (tok[i].size() != 16) hex = false;
            if (!hex) continue;
            vector<u64> b; for (size_t i = tok.size() - 8; i < tok.size(); i++) b.push_back(strtoull(tok[i].c_str(), nullptr, 16));
            ln++;
            int cover[256] = {0}, cnt[9] = {0}; vector<PS> W; bool inj = true;
            for (int m = 1; m < 256; m++) {
                u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= b[i];
                if (!x) inj = false;
                for (int i = 0; i < 8; i++) if (rowOf(x, i) >> i & 1) inj = false;                       // alternating
                for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) if ((rowOf(x, i) >> j & 1) != (rowOf(x, j) >> i & 1)) inj = false; // symmetric
                PS r = radicalSet(x); int n = (int)r.count(); int dm = 0; while ((1 << dm) - 1 < n) dm++;
                cnt[dm]++; for (int v = 1; v < 256; v++) if (r[v]) cover[v]++;
                if (dm == 4) W.push_back(r);
            }
            bool apn = inj; for (int v = 1; v < 256; v++) if (cover[v] != 1) apn = false;
            printf("line %d %s rad0 %d rad2 %d rad4 %d rad6 %d", ln, apn ? "APN" : "notAPN", cnt[0], cnt[2], cnt[4], cnt[6]);
            if (W.size() != 4) { puts(" : not four rank-4 forms"); continue; }
            PS Wa[4] = {W[0], W[1], W[2], W[3]};
            vector<GEl> maps = mapsOnto(Wa);
            if (maps.empty()) { puts(" : not this class of solids"); continue; }
            vector<u64> best;
            for (auto& e : maps) { vector<u64> im; for (u64 x : b) im.push_back(act(e.ginv, x)); im = reduced(im); if (best.empty() || im < best) best = im; }
            auto it = cls.find(best); int c;
            if (it == cls.end()) { c = (int)cls.size(); cls[best] = c; } else c = it->second;
            printf(" maps %zu class %d id", maps.size(), c);
            for (u64 x : best) printf(" %016llx", (unsigned long long)x);
            puts("");
        }
        printf("%d lines, %zu classes\n", ln, cls.size());
        return 0;
    }
    return 1;
}
