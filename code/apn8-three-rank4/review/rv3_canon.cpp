// rv3_canon: the reviewer's own checks of the r = 3 classification's outputs (apn/review-r3-classify.md).
// Written from scratch by Claude Fable 5.2, 2026-12-06; shares no code with search A (r3a/r3k) or search B (r3b_*).
//
// Input (a text file made by rv3_prep.py): one S8 per line,
//   <group> <tag> <mode> <z> <f1> ... <f8>
// forms as 28-bit hex codes (bit k = the k-th pair i<j in lexicographic order, the value F(e_i, e_j)).
//   group  lines of one group share S = span(f1, f2, f3), three rank-4 forms (A's orbits, B's classes); "K" = tables
//   mode   L  = first level "z is a lightest coset of T" under all of Stab(S)             (A, orbit 0.0.0)
//          0/1/2 = first level N_R, R = the radical of f1 / f2 / f3, under Stab(S, R)     (A's other orbits)
//          M  = "z has the largest key (weight, least coset index of its orbit) in T" under Stab(S)  (B, max key;
//               lines whose z is not of largest key are B's documented extras above the bound and are left out)
//          P<hex point> = "z is the coset with that uncovered point in a radical" under the point's stabiliser (B)
//          I<hex point>:<v> = "z is the coset with psi_point = v", psi in B's coordinates, under the item's
//               stabiliser (B's item first levels)
//          -  = no first-level check (tables)
//   z      a form of the first-level coset (ignored for mode -)
// For every S8: its 255 radicals must partition the 255 points (APN), with 3 or 4 rank-4 forms.
// Per group: Stab(S) computed here (all g permuting the three radicals with g*S = S), the classes of the S8s under
// it, and for the modes with a first level the closure check: with Sigma = Stab(S) . {the S8s of the lines}, the
// lines must be exactly the pairs (task coset z, T') with T' in Sigma, z in first(T'), z a task representative: every
// Stab(S,R)-orbit of such pairs must hold lines, as many as |orbit of the pair| / |orbit of z|.
// For every class: a canonical form under all of GL(8,2) (min over every ordered triple of rank-4 radicals moved to
// X, Y, Z and over diag(h, h), h in GL(4,2)), so classes of different groups and the tables can be compared.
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

// reduced echelon basis (pivot = highest bit), rows sorted decreasing; n = number of rows found
static B8 rref(const u32* v, int cnt, int* dim = nullptr) {
    u32 b[8]; int piv[8]; int k = 0;
    for (int i = 0; i < cnt; i++) {
        u32 x = v[i]; for (int j = 0; j < k; j++) if (x >> piv[j] & 1) x ^= b[j];
        if (!x) continue;
        if (k == 8) { puts("rref: more than 8 dimensions"); exit(1); }
        unsigned long p; _BitScanReverse(&p, x);
        for (int j = 0; j < k; j++) if (b[j] >> p & 1) b[j] ^= x;
        b[k] = x; piv[k] = (int)p; k++;
    }
    B8 o; o.fill(0); for (int i = 0; i < k; i++) o[i] = b[i];
    sort(o.begin(), o.end(), [](u32 a, u32 c) { return a > c; });
    if (dim) *dim = k;
    return o;
}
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
    GL4act.resize(GL4diag.size());
    for (size_t i = 0; i < GL4diag.size(); i++) GL4act[i] = makeAct(GL4diag[i]);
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

struct S8 { string group, tag, mode; u32 z; u32 f[8]; B8 basis; int n4; vector<u32> r4; };

// APN by radicals: each nonzero point in exactly one radical of the 255 nonzero forms; fills n4 and the rank-4 forms
static bool checkS8(S8& s) {
    int hit[256] = {0}; s.r4.clear(); int dim = 0; s.basis = rref(s.f, 8, &dim); if (dim != 8) return false;
    for (unsigned m = 1; m < 256; m++) {
        u32 c = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) c ^= s.f[i];
        u8 kb[8]; int d = kernel(c, kb);
        if (d == 4) s.r4.push_back(c);
        for (unsigned q = 1; q < (1u << d); q++) { u8 v = 0; for (int i = 0; i < d; i++) if (q >> i & 1) v ^= kb[i]; hit[v]++; }
    }
    for (int a = 1; a < 256; a++) if (hit[a] != 1) return false;
    s.n4 = (int)s.r4.size();
    return true;
}
// canonical form under GL(8,2) of an S8 with three or four rank-4 forms
static B8 globalCanon(const S8& s) {
    vector<Rad> R(s.r4.size()); for (size_t i = 0; i < s.r4.size(); i++) radOf(s.r4[i], R[i]);
    B8 best; best.fill(0xFFFFFFFFu); int n = (int)R.size();
    for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) for (int c = 0; c < n; c++) {
        if (a == b || a == c || b == c) continue;
        Lin P = adapted(R[a], R[b], R[c]);
        u32 g[8]; for (int i = 0; i < 8; i++) g[i] = pull(s.basis[i], P);
        B8 loc; loc.fill(0xFFFFFFFFu);
        #pragma omp parallel
        {
            B8 mine; mine.fill(0xFFFFFFFFu);
            #pragma omp for schedule(static)
            for (int h = 0; h < (int)GL4act.size(); h++) { u32 im[8]; for (int i = 0; i < 8; i++) im[i] = act(GL4act[h], g[i]); B8 k = rref(im, 8); if (k < mine) mine = k; }
            #pragma omp critical(gc)
            { if (mine < loc) loc = mine; }
        }
        if (loc < best) best = loc;
    }
    return best;
}

struct Group {
    string name, mode; u32 S[3]; u32 sech[3]; int spiv[3];
    vector<Lin> G; vector<Act> GA; vector<int> GR; // GR: indices into G of the elements fixing R
    Rad R[3];
    int pt = -1, itemV = -1, rS = 0; u8 Bv[8]; u8 coord[256]; u32 freeMask = 0;
    static int rankBytes(vector<u8> e) { int r = 0; for (int col = 7; col >= 0; col--) { int p = -1; for (size_t i = r; i < e.size(); i++) if (e[i] >> col & 1) { p = (int)i; break; } if (p < 0) continue; swap(e[p], e[r]); for (size_t i = 0; i < e.size(); i++) if ((int)i != r && (e[i] >> col & 1)) e[i] ^= e[r]; r++; } return r; }
    // coordinates of functionals at the point pt as search B takes them (r3b_space.h): a basis starting with the
    // S-forms' functionals F(pt, .), then functionals vanishing at pt in increasing order, then one that does not
    void buildCoord() {
        vector<u8> b; auto tryAdd = [&](u8 w) { vector<u8> e = b; e.push_back(w); if (rankBytes(e) == (int)e.size()) { b.push_back(w); return true; } return false; };
        for (int i = 0; i < 3; i++) tryAdd(fvec(toRows(S[i]), pt));
        rS = (int)b.size();
        for (int w = 1; w < 256 && b.size() < 7; w++) if (!par(w & pt)) tryAdd((u8)w);
        for (int w = 1; w < 256; w++) if (par(w & pt)) { b.push_back((u8)w); break; }
        if (b.size() != 8) { puts("buildCoord"); exit(1); }
        for (int i = 0; i < 8; i++) Bv[i] = b[i];
        for (unsigned m = 0; m < 256; m++) { u8 w = 0; for (int k = 0; k < 8; k++) if (m >> k & 1) w ^= Bv[k]; coord[w] = (u8)m; }
    }
    int psiV(u32 c) const { u8 m = coord[fvec(toRows(c), pt)]; if (m >> 7) { puts("psiV: functional outside pt's perp"); exit(1); } return m >> rS; }
    u32 label(u32 t) const { u32 best = 0xFFFFFFFFu; for (auto& A : GA) best = min(best, _pext_u32(redS(act(A, t)), freeMask)); return best; }
    u32 redS(u32 c) const { for (int i = 0; i < 3; i++) if (c >> spiv[i] & 1) c ^= sech[i]; return c; }
    bool inS(u32 c) const { return redS(c) == 0; }
    void build(const u32* s3) {
        memcpy(S, s3, sizeof S); int k = 0;
        for (int i = 0; i < 3; i++) { u32 x = S[i]; for (int j = 0; j < k; j++) if (x >> spiv[j] & 1) x ^= sech[j]; if (!x) { puts("S not 3-dim"); exit(1); } unsigned long p; _BitScanReverse(&p, x); for (int j = 0; j < k; j++) if (sech[j] >> p & 1) sech[j] ^= x; sech[k] = x; spiv[k] = (int)p; k++; }
        for (int i = 0; i < 3; i++) radOf(S[i], R[i]);
        Lin P0 = adapted(R[0], R[1], R[2]), P0inv; inverse(P0, P0inv);
        int perm[3] = {0, 1, 2};
        do {
            Lin Ps = adapted(R[perm[0]], R[perm[1]], R[perm[2]]);
            vector<Lin> loc;
            for (size_t h = 0; h < GL4diag.size(); h++) {
                Lin g = compose(Ps, compose(GL4diag[h], P0inv));
                bool ok = true; for (int i = 0; i < 3 && ok; i++) if (!inS(pull(S[i], g))) ok = false;
                if (ok) loc.push_back(g);
            }
            for (auto& g : loc) G.push_back(g);
        } while (next_permutation(perm, perm + 3));
        for (auto& g : G) GA.push_back(makeAct(g));
        // closed under composition (a sample of products) and holds the identity
        set<array<u8, 8>> have; for (auto& g : G) { array<u8, 8> a; memcpy(a.data(), g.c, 8); have.insert(a); }
        if (have.size() != G.size()) { puts("Stab(S): repeated elements"); exit(1); }
        for (size_t i = 0; i < G.size(); i += max<size_t>(1, G.size() / 64)) for (size_t j = 0; j < G.size(); j += max<size_t>(1, G.size() / 64)) { Lin p = compose(G[i], G[j]); array<u8, 8> a; memcpy(a.data(), p.c, 8); if (!have.count(a)) { puts("Stab(S) not closed"); exit(1); } }
        GR.clear();
        freeMask = (1u << 28) - 1; for (int i = 0; i < 3; i++) freeMask &= ~(1u << spiv[i]);
        if (mode == "L" || mode == "-" || mode == "M") { for (size_t i = 0; i < G.size(); i++) GR.push_back((int)i); }
        else if (mode[0] == 'P' || mode[0] == 'I') {
            pt = (int)strtol(mode.c_str() + 1, nullptr, 16); buildCoord();
            if (mode[0] == 'I') { itemV = atoi(strchr(mode.c_str(), ':') + 1); if (rS != 2) { puts("item at an uncovered point"); exit(1); } }
            else if (rS != 3) { puts("point mode at a covered point"); exit(1); }
            for (size_t i = 0; i < G.size(); i++) {
                if (lapply(G[i], pt) != pt) continue;
                if (mode[0] == 'I') { u8 wv = 0; for (int k = 0; k < 5; k++) if (itemV >> k & 1) wv ^= Bv[rS + k]; u8 wg = 0; for (int j = 0; j < 8; j++) if (par(wv & G[i].c[j])) wg |= (u8)(1 << j); if (coord[wg] >> 7 || (coord[wg] >> rS) != itemV) continue; }
                GR.push_back((int)i);
            }
        }
        else { const Rad& r = R[atoi(mode.c_str())]; for (size_t i = 0; i < G.size(); i++) { bool ok = true; for (int q = 0; q < 4; q++) if (!r.in[lapply(G[i], r.kb[q])]) ok = false; if (ok) GR.push_back((int)i); } }
    }
    B8 canonS(const B8& b) const {
        B8 best; best.fill(0xFFFFFFFFu);
        for (auto& A : GA) { u32 im[8]; for (int i = 0; i < 8; i++) im[i] = act(A, b[i]); B8 k = rref(im, 8); if (k < best) best = k; }
        return best;
    }
    // the 31 nonzero cosets of an S8 containing S, each by its reduced form
    vector<u32> cosets(const B8& b) const {
        set<u32> s; for (unsigned m = 1; m < 256; m++) { u32 c = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) c ^= b[i]; c = redS(c); if (c) s.insert(c); }
        if (s.size() != 31) { puts("cosets: S8 does not hold S"); exit(1); }
        return vector<u32>(s.begin(), s.end());
    }
    int weight(u32 t) const { // points in the radicals of the 8 forms of t + S
        int w = 0; for (unsigned m = 0; m < 8; m++) { u32 c = t; for (int i = 0; i < 3; i++) if (m >> i & 1) c ^= S[i]; u8 kb[8]; int d = kernel(c, kb); w += (1 << d) - 1; }
        return w;
    }
    bool inNR(u32 t) const { // some form of t + S vanishes on R x R
        const Rad& r = R[atoi(mode.c_str())];
        auto rho = [&](u32 c) { Rows F = toRows(c); int v = 0, o = 0; for (int a = 0; a < 4; a++) for (int b = a + 1; b < 4; b++) v |= par(fvec(F, r.kb[a]) & r.kb[b]) << o++; return v; };
        int rt = rho(t);
        for (unsigned m = 0; m < 8; m++) { int v = 0; for (int i = 0; i < 3; i++) if (m >> i & 1) v ^= rho(S[i]); if (v == rt) return true; }
        return false;
    }
    vector<u32> first(const B8& b) const {
        vector<u32> cs = cosets(b), out;
        if (mode == "L") { int mn = 1000; vector<int> w; for (u32 t : cs) { w.push_back(weight(t)); mn = min(mn, w.back()); } for (size_t i = 0; i < cs.size(); i++) if (w[i] == mn) out.push_back(cs[i]); }
        else if (mode == "M") { vector<pair<int, u32>> k; for (u32 t : cs) k.push_back({weight(t), label(t)}); auto mx = *max_element(k.begin(), k.end()); for (size_t i = 0; i < cs.size(); i++) if (k[i] == mx) out.push_back(cs[i]); }
        else if (mode[0] == 'P') { for (u32 t : cs) { bool has = false; for (unsigned m = 0; m < 8 && !has; m++) { u32 c = t; for (int i = 0; i < 3; i++) if (m >> i & 1) c ^= S[i]; if (fvec(toRows(c), pt) == 0) has = true; } if (has) out.push_back(t); } }
        else if (mode[0] == 'I') { for (u32 t : cs) if (psiV(t) == itemV) out.push_back(t); }
        else for (u32 t : cs) if (inNR(t)) out.push_back(t);
        return out;
    }
};
typedef array<u32, 9> Pair; // (z reduced, basis)
struct PairInfo { Pair canon; long long orbPair, orbZ; };
static PairInfo canonPair(const Group& g, u32 z, const B8& b) {
    set<Pair> ps; set<u32> zs;
    for (int gi : g.GR) { const Act& A = g.GA[gi]; u32 im[8]; for (int i = 0; i < 8; i++) im[i] = act(A, b[i]); B8 k = rref(im, 8); Pair p; p[0] = g.redS(act(A, z)); for (int i = 0; i < 8; i++) p[i + 1] = k[i]; ps.insert(p); zs.insert(p[0]); }
    PairInfo o; o.canon = *ps.begin(); o.orbPair = (long long)ps.size(); o.orbZ = (long long)zs.size();
    return o;
}

int main(int argc, char** argv) {
    if (argc < 3) { puts("rv3_canon <input> <output>"); return 1; }
    initPairs(); initGL4();
    vector<S8> all;
    { FILE* f = fopen(argv[1], "r"); if (!f) { puts("no input"); return 1; } char line[1024];
      while (fgets(line, sizeof line, f)) { char g[64], t[128], m[16]; S8 s; unsigned z;
          if (sscanf(line, "%63s %127s %15s %x %x %x %x %x %x %x %x %x", g, t, m, &z, &s.f[0], &s.f[1], &s.f[2], &s.f[3], &s.f[4], &s.f[5], &s.f[6], &s.f[7]) != 12) { printf("bad line: %s", line); return 1; }
          s.group = g; s.tag = t; s.mode = m; s.z = z; all.push_back(s); }
      fclose(f); }
    FILE* out = fopen(argv[2], "w"); if (!out) { puts("no output"); return 1; }
    printf("%zu S8s read\n", all.size()); fflush(stdout);
    long long notapn = 0;
    #pragma omp parallel for schedule(dynamic, 64) reduction(+:notapn)
    for (int i = 0; i < (int)all.size(); i++) { if (!checkS8(all[i]) || (all[i].n4 != 3 && all[i].n4 != 4)) { notapn++; all[i].n4 = -1; } }
    printf("not APN or not 3/4 rank-4 forms: %lld\n", notapn); fprintf(out, "NOTAPN %lld\n", notapn);
    if (notapn) { for (auto& s : all) if (s.n4 < 0) fprintf(out, "BAD %s %s\n", s.group.c_str(), s.tag.c_str()); fclose(out); return 2; }
    map<string, vector<int>> groups; vector<string> order;
    for (int i = 0; i < (int)all.size(); i++) { if (!groups.count(all[i].group)) order.push_back(all[i].group); groups[all[i].group].push_back(i); }
    long long problems = 0;
    for (auto& gname : order) {
        vector<int>& idx = groups[gname];
        if (gname == "K") { // tables: global canonical forms only
            vector<B8> keys(idx.size());
            for (size_t q = 0; q < idx.size(); q++) keys[q] = globalCanon(all[idx[q]]);
            for (size_t q = 0; q < idx.size(); q++) { const S8& s = all[idx[q]]; fprintf(out, "K %s n4 %d key", s.tag.c_str(), s.n4); for (u32 x : keys[q]) fprintf(out, " %07x", x); fprintf(out, "\n"); }
            printf("K: %zu tables\n", idx.size()); fflush(stdout); fflush(out);
            continue;
        }
        Group g; g.name = gname; g.mode = all[idx[0]].mode;
        for (int i : idx) { if (all[i].mode != g.mode || all[i].f[0] != all[idx[0]].f[0] || all[i].f[1] != all[idx[0]].f[1] || all[i].f[2] != all[idx[0]].f[2]) { printf("group %s: lines differ in S or mode\n", gname.c_str()); return 1; } }
        { u8 kb[8]; for (int i = 0; i < 3; i++) if (kernel(all[idx[0]].f[i], kb) != 4) { printf("group %s: f1..f3 not of rank 4\n", gname.c_str()); return 1; } }
        g.build(all[idx[0]].f);
        // classes under Stab(S)
        vector<B8> cs(idx.size());
        #pragma omp parallel for schedule(dynamic, 8)
        for (int q = 0; q < (int)idx.size(); q++) cs[q] = g.canonS(all[idx[q]].basis);
        map<B8, vector<int>> classes; for (size_t q = 0; q < idx.size(); q++) classes[cs[q]].push_back(idx[q]);
        set<B8> distinct; for (int i : idx) distinct.insert(all[i].basis);
        int c3 = 0, c4 = 0; for (auto& kv : classes) (all[kv.second[0]].n4 == 3 ? c3 : c4)++;
        printf("group %s mode %s: |Stab(S)| %zu, |first-level group| %zu, lines %zu, distinct S8 %zu, classes under Stab(S): %d three, %d four\n", gname.c_str(), g.mode.c_str(), g.G.size(), g.GR.size(), idx.size(), distinct.size(), c3, c4); fflush(stdout);
        fprintf(out, "G %s mode %s stab %zu sub %zu lines %zu distinct %zu classes3 %d classes4 %d\n", gname.c_str(), g.mode.c_str(), g.G.size(), g.GR.size(), idx.size(), distinct.size(), c3, c4);
        for (auto& kv : classes) {
            const S8& s = all[kv.second[0]]; B8 key = globalCanon(s);
            fprintf(out, "C %s n4 %d lines %zu first %s key", gname.c_str(), s.n4, kv.second.size(), s.tag.c_str()); for (u32 x : key) fprintf(out, " %07x", x); fprintf(out, "\n");
        }
        fflush(out);
        if (g.mode == "-") continue;
        // closure check
        map<Pair, long long> CL; map<Pair, long long> CE; long long badz = 0, above = 0;
        { vector<PairInfo> pi(idx.size()); vector<char> okz(idx.size());
          #pragma omp parallel for schedule(dynamic, 8)
          for (int q = 0; q < (int)idx.size(); q++) { const S8& s = all[idx[q]]; u32 z = g.redS(s.z); vector<u32> fs = g.first(s.basis); okz[q] = find(fs.begin(), fs.end(), z) != fs.end(); pi[q] = canonPair(g, z, s.basis); }
          set<Pair> seen;
          for (size_t q = 0; q < idx.size(); q++) { if (!okz[q]) { if (g.mode == "M") { above++; continue; } badz++; } CL[pi[q].canon]++; Pair p; p[0] = g.redS(all[idx[q]].z); for (int i = 0; i < 8; i++) p[i + 1] = all[idx[q]].basis[i]; if (!seen.insert(p).second) { badz++; } } }
        // expected: class representatives, moved by all of Stab(S) when the first-level group is smaller
        vector<B8> reps; for (auto& kv : classes) reps.push_back(all[kv.second[0]].basis);
        vector<int> movers; if (g.GR.size() == g.G.size()) { for (size_t i = 0; i < g.G.size(); i++) { bool id = true; for (int q = 0; q < 8; q++) if (g.G[i].c[q] != (1 << q)) id = false; if (id) movers.push_back((int)i); } } else for (size_t i = 0; i < g.G.size(); i++) movers.push_back((int)i);
        if (movers.empty()) { puts("no identity in Stab(S)"); return 1; }
        vector<pair<u32, B8>> work;
        for (auto& b : reps) for (int m : movers) { u32 im[8]; for (int i = 0; i < 8; i++) im[i] = act(g.GA[m], b[i]); B8 t = rref(im, 8); for (u32 z : g.first(t)) work.push_back({z, t}); }
        { vector<PairInfo> pi(work.size());
          #pragma omp parallel for schedule(dynamic, 8)
          for (int q = 0; q < (int)work.size(); q++) pi[q] = canonPair(g, work[q].first, work[q].second);
          for (auto& p : pi) { if (p.orbPair % p.orbZ) { puts("orbit sizes"); return 1; } CE[p.canon] = p.orbPair / p.orbZ; } }
        long long missing = 0, extra = 0, wrongCount = 0, expLines = 0;
        for (auto& kv : CE) { expLines += kv.second; auto it = CL.find(kv.first); if (it == CL.end()) missing++; else if (it->second != kv.second) wrongCount++; }
        for (auto& kv : CL) if (!CE.count(kv.first)) extra++;
        printf("  closure: expected pair orbits %zu (lines %lld), found pair orbits %zu (lines %zu); missing %lld, unexpected %lld, wrong multiplicity %lld, lines with z outside first(T) or repeated %lld; max-key lines above the bound (left out) %lld\n", CE.size(), expLines, CL.size(), idx.size() - (size_t)above, missing, extra, wrongCount, badz, above); fflush(stdout);
        fprintf(out, "CLOSURE %s above_bound %lld expected_orbits %zu expected_lines %lld found_orbits %zu lines %zu missing %lld unexpected %lld wrongcount %lld badz %lld\n", gname.c_str(), above, CE.size(), expLines, CL.size(), idx.size() - (size_t)above, missing, extra, wrongCount, badz);
        problems += missing + extra + wrongCount + badz; fflush(out);
    }
    fprintf(out, "PROBLEMS %lld\n", problems); fclose(out);
    printf("problems %lld\n", problems);
    return problems ? 2 : 0;
}
