// m5a: search A for M <= 4 (apn/m5.md, "Search A"): no quadratic APN function on F_2^8 has a 5-dimensional space
// of non-bent components, i.e. no DDR 5-space (degenerate forms, pairwise disjoint radicals) lies in an APN form
// space. Forms are 28-bit pair codes (bit k = the pair (PI[k], PJ[k]), i < j in lexicographic order), as in m5_count.
//   m5a selftest                  decider control on x^3, group action and stabiliser checks
//   m5a pencils <out>             pencil types: extensions of a rank-6 and a rank-4 form by type, N_2 per type,
//                                 a representative of each type and its stabiliser by backtracking (|GL|/|Stab|
//                                 must equal N_2 of the type: then the type is one orbit)
//   m5a cover3 <pencils> <out>    DDR 3-space representatives: for each pencil representative P its DDR extensions,
//                                 union-find under generators of Stab(P), kept if P's type is the least of the
//                                 3-space's seven pencils; with each kept one's stabiliser (orbit masses sum to N_3)
//   m5a cover5 <b3> <out>         every DDR 5-space over each 3-space representative, each decided; resumable by rep
//   m5a decide <file>             the decider on lines of five hex forms in m5_count's layout (bit 8i+j = (i,j))
// The decider (my own code, from the A6 criterion of Fable's consult, apn/m5-consult.md): W + <f> keeps disjoint
// radicals iff f(x, .) is nonzero on K_x = {y : b(x, y) = 0 for b in W} at each radical point x of W; an APN space
// over W is W + T, T a 3-dim subspace of Alt/W inside A6 u {0}, and an 8-dim space with disjoint radicals is APN.
// Rowen (Claude Opus 5.5), 2026-12-13.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <random>
#include <chrono>
#include <unordered_set>
#include <immintrin.h>
#include <intrin.h>
#include <omp.h>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32; typedef uint8_t u8;
typedef array<u8, 8> Gm;                   // a group element: the images of e_0..e_7

static int PI[28], PJ[28], PIDX[8][8];
static u64 ROWT[4][128];
static vector<u64> DEG;                    // bit x: the form with code x is degenerate (2^28 bits)

static void init(bool deg) {
  int n = 0; u64 bit[28];
  for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { PI[n] = i; PJ[n] = j; PIDX[i][j] = PIDX[j][i] = n; bit[n] = (1ULL << (8 * i + j)) | (1ULL << (8 * j + i)); n++; }
  for (int t = 0; t < 4; t++) for (int v = 0; v < 128; v++) { u64 m = 0; for (int b = 0; b < 7; b++) if (v >> b & 1) m ^= bit[7 * t + b]; ROWT[t][v] = m; }
  if (deg) {
    DEG.assign(1u << 22, 0);
#pragma omp parallel for schedule(static)
    for (int w = 0; w < (1 << 22); w++) {
      u64 m = 0;
      for (int b = 0; b < 64; b++) {
        u32 x = ((u32)w << 6) | b; if (!x) continue;
        u64 M = ROWT[0][x & 127] ^ ROWT[1][(x >> 7) & 127] ^ ROWT[2][(x >> 14) & 127] ^ ROWT[3][(x >> 21) & 127];
        u8 r[8]; for (int i = 0; i < 8; i++) r[i] = (u8)(M >> (8 * i));
        int rank = 0; for (int c = 0; c < 8; c++) { int p = -1; for (int q = rank; q < 8; q++) if (r[q] >> c & 1) { p = q; break; } if (p < 0) continue; swap(r[p], r[rank]); for (int q = 0; q < 8; q++) if (q != rank && (r[q] >> c & 1)) r[q] ^= r[rank]; rank++; }
        if (rank < 8) m |= 1ULL << b;
      }
      DEG[w] = m;
    }
  }
}
static inline u64 rows(u32 x) { return ROWT[0][x & 127] ^ ROWT[1][(x >> 7) & 127] ^ ROWT[2][(x >> 14) & 127] ^ ROWT[3][(x >> 21) & 127]; }
static inline bool isdeg(u32 x) { return DEG[x >> 6] >> (x & 63) & 1; }
static u32 code64(u64 M) { u32 c = 0; for (int k = 0; k < 28; k++) if (M >> (8 * PI[k] + PJ[k]) & 1) c |= 1u << k; return c; }
static inline int par8(u32 v) { return __popcnt(v) & 1; }

// kernel {x : r_i . x = 0 for all rows} of eight row bytes (any matrix), basis in nb; returns its dimension
static inline int kern(const u8* rin, u8* nb) {
  u8 r[8]; memcpy(r, rin, 8);
  int pc[8], rank = 0;
  for (int c = 0; c < 8; c++) {
    int p = -1; for (int q = rank; q < 8; q++) if (r[q] >> c & 1) { p = q; break; }
    if (p < 0) continue;
    swap(r[p], r[rank]);
    for (int q = 0; q < 8; q++) if (q != rank && (r[q] >> c & 1)) r[q] ^= r[rank];
    pc[rank++] = c;
  }
  u8 piv = 0; for (int k = 0; k < rank; k++) piv |= (u8)(1 << pc[k]);
  int d = 0;
  for (int f = 0; f < 8; f++) if (!(piv >> f & 1)) { u8 x = (u8)(1 << f); for (int k = 0; k < rank; k++) if (r[k] >> f & 1) x |= (u8)(1 << pc[k]); nb[d++] = x; }
  return d;
}
static inline int radical(u32 f, u8* nb) { u64 M = rows(f); u8 r[8]; for (int i = 0; i < 8; i++) r[i] = (u8)(M >> (8 * i)); return kern(r, nb); }
static inline u8 covec(u64 M, u8 x) { u8 v = 0; for (int k = 0; k < 8; k++) if (x >> k & 1) v ^= (u8)(M >> (8 * k)); return v; }   // b(., x)
static inline int bxy(u64 M, u8 x, u8 y) { return par8(x & covec(M, y)); }
static inline u32 wedge(u8 x, u8 y) { u32 w = 0; for (int k = 0; k < 28; k++) if ((((x >> PI[k]) & (y >> PJ[k])) ^ ((x >> PJ[k]) & (y >> PI[k]))) & 1) w |= 1u << k; return w; }
static int rank8(const u8* v, int n) { u8 b[8] = {0}; int r = 0; for (int i = 0; i < n; i++) { u8 x = v[i]; for (int k = 7; k >= 0; k--) if (x >> k & 1) { if (b[k]) x ^= b[k]; else { b[k] = x; r++; break; } } } return r; }

struct M256 { u64 w[4]; };
static inline void spanmask(const u8* nb, int d, M256& m) { m.w[0] = m.w[1] = m.w[2] = m.w[3] = 0; for (u32 c = 1; c < (1u << d); c++) { u8 x = 0; for (int i = 0; i < d; i++) if (c >> i & 1) x ^= nb[i]; m.w[x >> 6] |= 1ULL << (x & 63); } }
static inline bool meets(const M256& a, const M256& b) { return (a.w[0] & b.w[0]) | (a.w[1] & b.w[1]) | (a.w[2] & b.w[2]) | (a.w[3] & b.w[3]); }
static inline void orin(M256& a, const M256& b) { for (int i = 0; i < 4; i++) a.w[i] |= b.w[i]; }

// the action f^g (x, y) = f(g x, g y)
static inline u8 gapply(const Gm& g, u8 v) { u8 r = 0; for (int k = 0; k < 8; k++) if (v >> k & 1) r ^= g[k]; return r; }
static u32 act(u32 f, const Gm& g) { u64 M = rows(f); u32 c = 0; for (int k = 0; k < 28; k++) if (bxy(M, g[PI[k]], g[PJ[k]])) c |= 1u << k; return c; }
static Gm compose(const Gm& g, const Gm& h) { Gm r; for (int j = 0; j < 8; j++) r[j] = gapply(g, h[j]); return r; }   // (gh)(v) = g(h(v)); f^(gh) = (f^g)^h
static u64 gkey(const Gm& g) { u64 k = 0; for (int j = 0; j < 8; j++) k |= (u64)g[j] << (8 * j); return k; }

// echelon basis (by leading bit) of a list of forms; returns its dimension
struct Ech {
  u32 b[28]; u32 piv = 0; int n = 0;
  bool add(u32 f) { f = red(f); if (!f) return false; int lb = 31 - (int)__lzcnt(f); b[lb] = f; piv |= 1u << lb; for (int k = 0; k < 28; k++) if (k != lb && (piv >> k & 1) && (b[k] >> lb & 1)) b[k] ^= f; n++; return true; }
  u32 red(u32 f) const { for (int k = 27; k >= 0; k--) if ((f >> k & 1) && (piv >> k & 1)) f ^= b[k]; return f; }
};

// all g with S_i^g = T_i (i < k): backtracking over the images of e_0..e_7
static void isoms(const u32* S, const u32* T, int k, vector<Gm>& out, size_t cap) {
  u64 MS[8]; for (int i = 0; i < k; i++) MS[i] = rows(S[i]);
  u8 tt[8][8]; memset(tt, 0, sizeof tt);       // tt[l][m]: bit i = T_i(e_l, e_m)
  for (int i = 0; i < k; i++) for (int q = 0; q < 28; q++) if (T[i] >> q & 1) { tt[PI[q]][PJ[q]] |= (u8)(1 << i); tt[PJ[q]][PI[q]] |= (u8)(1 << i); }
  Gm g; M256 span[9]; span[0] = {{1, 0, 0, 0}};   // points of the span of the images (with 0)
  u8 cv[8][8];                                   // cv[l][i] = S_i(., g e_l)
  int x[9]; int m = 0; x[0] = 0;
  while (m >= 0) {
    if (m == 8) { out.push_back(g); if (out.size() >= cap) return; m--; continue; }
    int c = ++x[m];
    if (c > 255) { m--; continue; }
    if (span[m].w[c >> 6] >> (c & 63) & 1) continue;
    bool ok = true;
    for (int l = 0; l < m && ok; l++) { u8 want = tt[l][m]; for (int i = 0; i < k; i++) if (par8(c & cv[l][i]) != (want >> i & 1)) { ok = false; break; } }
    if (!ok) continue;
    g[m] = (u8)c; for (int i = 0; i < k; i++) cv[m][i] = covec(MS[i], (u8)c);
    M256 ns = span[m]; for (int p = 0; p < 256; p++) if (span[m].w[p >> 6] >> (p & 63) & 1) { int q = p ^ c; ns.w[q >> 6] |= 1ULL << (q & 63); }
    span[m + 1] = ns; m++; x[m] = 0;
  }
}
// the stabiliser of the subspace spanned by the k forms S (all ordered bases of it as targets)
static vector<Gm> stabiliser(const u32* S, int k) {
  vector<u32> el; for (u32 c = 1; c < (1u << k); c++) { u32 f = 0; for (int i = 0; i < k; i++) if (c >> i & 1) f ^= S[i]; el.push_back(f); }
  vector<Gm> out; u32 T[8];
  // every ordered basis of span(S): choose T_0..T_{k-1} independent among el
  vector<int> idx(k, -1); int lvl = 0;
  while (lvl >= 0) {
    if (lvl == k) { isoms(S, T, k, out, (size_t)1 << 40); lvl--; continue; }
    idx[lvl]++;
    if (idx[lvl] >= (int)el.size()) { idx[lvl] = -1; lvl--; continue; }
    T[lvl] = el[idx[lvl]];
    Ech E; bool ind = true; for (int i = 0; i <= lvl; i++) if (!E.add(T[i])) { ind = false; break; }
    if (ind) lvl++;
  }
  return out;
}
static const long double GLORDER = 5348063769211699200.0L;   // |GL(8,2)| = 2^28 * 1*3*7*15*31*63*127*255
static const u64 GL8 = 5348063769211699200ULL;

// pencil type: 0 = (466, span 6), 1 = (466, 8), 2 = (666, 5), 3 = (666, 6); -1 anything else
static int ptype(u32 a, u32 b) {
  u32 f[3] = {a, b, a ^ b}; u8 v[24]; int nv = 0, r4 = 0;
  for (int i = 0; i < 3; i++) { u8 nb[8]; int d = radical(f[i], nb); if (d == 4) r4++; else if (d != 2) return -1; for (int j = 0; j < d; j++) v[nv++] = nb[j]; }
  int dim = rank8(v, nv);
  if (r4 == 1 && dim == 6) return 0; if (r4 == 1 && dim == 8) return 1; if (r4 == 0 && dim == 5) return 2; if (r4 == 0 && dim == 6) return 3;
  return -1;
}
static const char* TNAME[4] = {"(466,6)", "(466,8)", "(666,5)", "(666,6)"};

// a subspace with its radicals: DDR test of extensions by a coset
struct Space {
  vector<u32> span{0}; Ech E; M256 used{{0, 0, 0, 0}};
  void add(u32 f) { E.add(f); size_t n = span.size(); for (size_t i = 0; i < n; i++) span.push_back(span[i] ^ f); for (size_t i = n; i < 2 * n; i++) { u8 nb[8]; int d = radical(span[i], nb); M256 m; spanmask(nb, d, m); orin(used, m); } }
  bool ok(u32 f, M256* cm = nullptr) const {          // B + <f> DDR? (f a coset representative); cm: the coset's radical points
    for (u32 b : span) if (!isdeg(f ^ b)) return false;
    M256 loc = used, mine{{0, 0, 0, 0}};
    for (u32 b : span) { u8 nb[8]; int d = radical(f ^ b, nb); M256 m; spanmask(nb, d, m); if (meets(m, loc)) return false; orin(loc, m); orin(mine, m); }
    if (cm) *cm = mine;
    return true;
  }
};

// ---------------------------------------------------------------- the decider
struct Dec { int nrad = 0, nA = 0, planes = 0, solids = 0, res = 0; u32 T[3] = {0, 0, 0}; };
// res: 0 no APN space over W; 1 an APN space W + T found; -1 W not a 5-dim space with disjoint radicals;
// -2 A6 too large to search (no decision). solids > 0 with res 0: 3-dim subspaces in A6 u {0}, none APN.
// keep (optional): restrict A6 to these indices plus a sample (the x^3 control, where A6 is large)
static Dec decide(const u32* W, const vector<u32>* keep = nullptr) {
  Dec D;
  Ech E; for (int i = 0; i < 5; i++) if (!E.add(W[i])) { D.res = -1; return D; }
  int comp[23], nc = 0; for (int k = 0; k < 28; k++) if (!(E.piv >> k & 1)) comp[nc++] = k;
  u64 MW[5]; for (int i = 0; i < 5; i++) MW[i] = rows(W[i]);
  static thread_local int owner[256];
  memset(owner, 0, sizeof owner);
  for (u32 c = 1; c < 32; c++) {
    u32 f = 0; for (int i = 0; i < 5; i++) if (c >> i & 1) f ^= W[i];
    u8 nb[8]; int d = radical(f, nb);
    for (u32 s = 1; s < (1u << d); s++) { u8 x = 0; for (int i = 0; i < d; i++) if (s >> i & 1) x ^= nb[i]; if (owner[x]) { D.res = -1; return D; } owner[x] = (int)c; }
  }
  u8 rx[256], ry[256][3]; int nr = 0;
  for (int x = 1; x < 256; x++) if (owner[x]) {
    u8 v[8] = {0}; for (int i = 0; i < 5; i++) v[i] = covec(MW[i], (u8)x);
    u8 kb[8]; int d = kern(v, kb);
    if (d != 4) { D.res = -1; return D; }
    u8 sp[4] = {(u8)x, 0, 0, 0}; int ns = 1;
    for (int j = 0; j < 4 && ns < 4; j++) { sp[ns] = kb[j]; if (rank8(sp, ns + 1) == ns + 1) ns++; }
    if (ns != 4) { D.res = -1; return D; }
    if (nr >= 128) { D.res = -1; return D; }
    rx[nr] = (u8)x; ry[nr][0] = sp[1]; ry[nr][1] = sp[2]; ry[nr][2] = sp[3]; nr++;
  }
  D.nrad = nr;
  u64 sig[23][6]; memset(sig, 0, sizeof sig);
  for (int t = 0; t < nr; t++) for (int i = 0; i < 3; i++) {
    u32 w = wedge(rx[t], ry[t][i]);
    for (int c = 0; c < 23; c++) if (w >> comp[c] & 1) sig[c][2 * i + (t >> 6)] |= 1ULL << (t & 63);
  }
  u64 f0 = nr >= 64 ? ~0ULL : ((1ULL << nr) - 1), f1 = nr > 64 ? (nr >= 128 ? ~0ULL : ((1ULL << (nr - 64)) - 1)) : 0;
  vector<u32> A;
  u64 a0 = 0, a1 = 0, a2 = 0, a3 = 0, a4 = 0, a5 = 0;
  for (u32 i = 1; i < (1u << 23); i++) {
    unsigned long z; _BitScanForward(&z, i); const u64* s = sig[z];
    a0 ^= s[0]; a1 ^= s[1]; a2 ^= s[2]; a3 ^= s[3]; a4 ^= s[4]; a5 ^= s[5];
    if ((a0 | a2 | a4) == f0 && (a1 | a3 | a5) == f1) A.push_back(i ^ (i >> 1));
  }
  D.nA = (int)A.size();
  if (keep) {                                  // control: the given members (if in A6) plus a thinned sample
    sort(A.begin(), A.end()); vector<u32> B;
    for (u32 k : *keep) if (binary_search(A.begin(), A.end(), k)) B.push_back(k);
    for (size_t i = 0; i < A.size(); i += A.size() / 3000 + 1) B.push_back(A[i]);
    sort(B.begin(), B.end()); B.erase(unique(B.begin(), B.end()), B.end()); A = B;
  }
  if (A.size() > 60000) { D.res = -2; return D; }
  sort(A.begin(), A.end());
  static thread_local vector<u64> bm;
  if (bm.empty()) bm.assign(1u << 17, 0);
  for (u32 a : A) bm[a >> 6] |= 1ULL << (a & 63);
  auto in = [&](u32 a) { return (bm[a >> 6] >> (a & 63)) & 1; };
  auto form = [&](u32 idx) { u32 f = 0; for (int c = 0; c < 23; c++) if (idx >> c & 1) f |= 1u << comp[c]; return f; };
  vector<pair<u32, u32>> pl;
  for (size_t i = 0; i < A.size(); i++) for (size_t j = i + 1; j < A.size(); j++) { u32 s = A[i] ^ A[j]; if (s > A[j] && in(s)) pl.push_back({A[i], A[j]}); }
  D.planes = (int)pl.size();
  for (auto& p : pl) for (u32 c : A) {
    if (D.res == 1) break;
    u32 a = p.first, b = p.second;
    if (c == a || c == b || c == (a ^ b)) continue;
    if (!(in(c ^ a) && in(c ^ b) && in(c ^ a ^ b))) continue;
    D.solids++;                                // each solid is met 28 times (7 planes x 4); each meeting is tested
    // W + T: an APN space iff its nonzero forms have disjoint radicals
    u32 S8[8] = {W[0], W[1], W[2], W[3], W[4], form(a), form(b), form(c)};
    static thread_local u8 cov[256]; memset(cov, 0, sizeof cov); bool dr = true;
    for (u32 m = 1; m < 256 && dr; m++) { u32 f = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) f ^= S8[i]; u8 nb[8]; int d = radical(f, nb); for (u32 s = 1; s < (1u << d) && dr; s++) { u8 x = 0; for (int i = 0; i < d; i++) if (s >> i & 1) x ^= nb[i]; if (cov[x]) dr = false; cov[x] = 1; } }
    if (dr) { D.res = 1; D.T[0] = S8[5]; D.T[1] = S8[6]; D.T[2] = S8[7]; break; }
  }
  for (u32 a : A) bm[a >> 6] = 0;
  return D;
}

// ---------------------------------------------------------------- x^3 control
static u8 gmul(u8 a, u8 b) { u8 r = 0; while (b) { if (b & 1) r ^= a; b >>= 1; a = (u8)((a << 1) ^ ((a & 0x80) ? 0x1B : 0)); } return r; }
static void gold(u32* S8) {     // the eight coordinate forms of x^3 on GF(2^8) (x^8 + x^4 + x^3 + x + 1)
  auto F = [](u8 x) { return gmul(gmul(x, x), x); };
  for (int j = 0; j < 8; j++) { u32 c = 0; for (int k = 0; k < 28; k++) { u8 a = (u8)(1 << PI[k]), b = (u8)(1 << PJ[k]); u8 v = F(a ^ b) ^ F(a) ^ F(b) ^ F(0); if (v >> j & 1) c |= 1u << k; } S8[j] = c; }
}
static bool apnspace(const u32* S8) {
  u8 cov[256] = {0};
  for (u32 m = 1; m < 256; m++) { u32 f = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) f ^= S8[i]; u8 nb[8]; int d = radical(f, nb); for (u32 s = 1; s < (1u << d); s++) { u8 x = 0; for (int i = 0; i < d; i++) if (s >> i & 1) x ^= nb[i]; if (cov[x]) return false; cov[x] = 1; } }
  for (int x = 1; x < 256; x++) if (!cov[x]) return false;
  return true;
}
static int control() {           // returns 0 when the decider finds the planted extension
  u32 S8[8]; gold(S8);
  if (!apnspace(S8)) { printf("control: x^3 forms not APN?\n"); return 1; }
  u32 W[5] = {S8[0], S8[1], S8[2], S8[3], S8[4]};
  Ech E; for (int i = 0; i < 5; i++) E.add(W[i]);
  int comp[23], nc = 0; for (int k = 0; k < 28; k++) if (!(E.piv >> k & 1)) comp[nc++] = k;
  vector<u32> keep;
  for (u32 m = 1; m < 8; m++) { u32 f = 0; for (int q = 0; q < 3; q++) if (m >> q & 1) f ^= S8[5 + q]; f = E.red(f); u32 idx = 0; for (int c = 0; c < 23; c++) if (f >> comp[c] & 1) idx |= 1u << c; keep.push_back(idx); }
  Dec D = decide(W, &keep);
  printf("control x^3: radical points %d, |A6| %d, planes %d, solids %d, res %d (want res 1)\n", D.nrad, D.nA, D.planes, D.solids, D.res);
  return D.res == 1 ? 0 : 1;
}

static bool hexforms(const char* line, u32* W, int n) {   // the last n hex words after the last '|' (or the line)
  const char* p = strrchr(line, '|'); p = p ? p + 1 : line;
  int got = 0; char* e;
  while (got < n) { while (*p == ' ' || *p == '\t') p++; if (!isxdigit((unsigned char)*p)) break; u64 v = strtoull(p, &e, 16); W[got++] = code64(v); p = e; }
  return got == n;
}

// ---------------------------------------------------------------- commands
static vector<Gm> generators(const vector<Gm>& G) {      // a generating set, checked by closure = |G|
  vector<Gm> gens; unordered_set<u64> clo; Gm id; for (int j = 0; j < 8; j++) id[j] = (u8)(1 << j); clo.insert(gkey(id));
  vector<Gm> elems{id};
  for (const Gm& g : G) {
    if (clo.count(gkey(g))) continue;
    gens.push_back(g);
    // closure of <gens>: BFS from the current elements
    vector<Gm> frontier = elems;
    while (!frontier.empty()) {
      vector<Gm> nxt;
      for (const Gm& e : frontier) for (const Gm& h : gens) { Gm p = compose(e, h); if (clo.insert(gkey(p)).second) { elems.push_back(p); nxt.push_back(p); } }
      frontier.swap(nxt);
    }
    if (elems.size() == G.size()) break;
  }
  if (elems.size() != G.size()) { fprintf(stderr, "generators: closure %zu != %zu\n", elems.size(), G.size()); exit(2); }
  return gens;
}
static int planes7(u32 a, u32 b, u32 f, int* types) {    // the pencil types of the seven planes of <a, b, f>
  u32 e[7] = {a, b, a ^ b, f, a ^ f, b ^ f, a ^ b ^ f}; int n = 0; vector<array<u32, 3>> seen;
  for (int i = 0; i < 7; i++) for (int j = i + 1; j < 7; j++) {
    array<u32, 3> t = {e[i], e[j], e[i] ^ e[j]}; sort(t.begin(), t.end());
    if (find(seen.begin(), seen.end(), t) != seen.end()) continue;
    seen.push_back(t); types[n++] = ptype(e[i], e[j]);
  }
  return n;
}

static int cmd_selftest() {
  mt19937_64 rng(12345);
  auto rg = [&]() { Gm g; for (;;) { for (int j = 0; j < 8; j++) g[j] = (u8)(rng() & 255); if (rank8(g.data(), 8) == 8) return g; } };
  for (int t = 0; t < 200; t++) { u32 f = (u32)(rng() & ((1u << 28) - 1)); Gm g = rg(), h = rg(); if (act(act(f, g), h) != act(f, compose(g, h))) { printf("action: composition FAILS\n"); return 1; } }
  printf("action: (f^g)^h = f^(gh) on 200 random triples\n");
  // isoms: a random DDR pencil moved by a random g must be found, with g among the maps
  int found = 0;
  for (int t = 0; t < 20; t++) {
    Space S; u32 a; do { a = (u32)(rng() & ((1u << 28) - 1)); } while (!a || !isdeg(a)); S.add(a);
    u32 b; do { b = S.E.red((u32)(rng() & ((1u << 28) - 1))); } while (!b || !S.ok(b));
    Gm g = rg(); u32 Sx[2] = {a, b}, T[2] = {act(a, g), act(b, g)};
    vector<Gm> out; isoms(Sx, T, 2, out, (size_t)1 << 40);
    bool has = false; for (auto& h : out) if (gkey(h) == gkey(g)) has = true;
    bool allok = true; for (auto& h : out) if (act(a, h) != T[0] || act(b, h) != T[1]) allok = false;
    found += has && allok;
  }
  printf("isoms: %d of 20 random moved pencils found with the moving map, every map checked\n", found);
  int c = control();
  return (found == 20 && c == 0) ? 0 : 1;
}

static int cmd_pencils(const char* outp) {
  const u64 N16 = 149920960ULL, N14 = 5622036ULL;
  u32 rep[2] = {(1u << PIDX[0][1]) | (1u << PIDX[2][3]) | (1u << PIDX[4][5]), (1u << PIDX[0][1]) | (1u << PIDX[2][3])};
  long long cnt[2][5]; u32 first[2][5];
  for (int r = 0; r < 2; r++) {
    Space S; S.add(rep[r]); u32 np = ~S.E.piv & ((1u << 28) - 1);
    int nt = omp_get_max_threads(); vector<array<long long, 5>> tc(nt); vector<array<u32, 5>> tf(nt);
    for (int t = 0; t < nt; t++) for (int k = 0; k < 5; k++) { tc[t][k] = 0; tf[t][k] = 0xFFFFFFFFu; }
#pragma omp parallel for schedule(dynamic, 65536)
    for (long long c = 1; c < (1LL << 27); c++) {
      u32 f = _pdep_u32((u32)c, np);
      if (!S.ok(f)) continue;
      int t = ptype(rep[r], f); int ti = t < 0 ? 4 : t, th = omp_get_thread_num();
      tc[th][ti]++; if (f < tf[th][ti]) tf[th][ti] = f;
    }
    for (int k = 0; k < 5; k++) { cnt[r][k] = 0; first[r][k] = 0xFFFFFFFFu; for (int t = 0; t < nt; t++) { cnt[r][k] += tc[t][k]; first[r][k] = min(first[r][k], tf[t][k]); } }
    printf("rank %d start: ext %lld by type", r ? 4 : 6, cnt[r][0] + cnt[r][1] + cnt[r][2] + cnt[r][3] + cnt[r][4]);
    for (int k = 0; k < 5; k++) printf(" %lld", cnt[r][k]); printf("  (the last: no type)\n"); fflush(stdout);
  }
  FILE* fo = fopen(outp, "w"); int bad = 0;
  u64 tot = 0;
  for (int k = 0; k < 4; k++) {
    u64 n2x3 = N16 * (u64)cnt[0][k] + N14 * (u64)cnt[1][k];
    if (n2x3 % 3) { printf("type %d: N_2 not an integer\n", k); bad++; }
    u64 n2 = n2x3 / 3; tot += n2;
    int r = cnt[0][k] ? 0 : 1; u32 a = rep[r], b = first[r][k];
    u32 P[2] = {a, b}; vector<Gm> st = stabiliser(P, 2);
    int okm = 1; for (auto& g : st) { u32 x = act(a, g), y = act(b, g); auto inP = [&](u32 z) { return z == a || z == b || z == (a ^ b); }; if (!inP(x) || !inP(y)) okm = 0; }
    u64 orb = GL8 / st.size(); bool div = GL8 % st.size() == 0;
    bool same = div && orb == n2;
    printf("type %d %s: N_2 %llu, rep (%07x, %07x) from the rank-%d start, |Stab| %zu, |GL|/|Stab| %llu %s%s\n", k, TNAME[k], (unsigned long long)n2, a, b, r ? 4 : 6, st.size(), (unsigned long long)orb, same ? "= N_2: one orbit" : "MISMATCH", okm ? "" : " (a stabiliser element FAILS)");
    if (!same || !okm) bad++;
    vector<Gm> gens = generators(st);
    fprintf(fo, "PENCIL %d %07x %07x %zu %llu %lld %lld\n", k, a, b, st.size(), (unsigned long long)n2, cnt[0][k], cnt[1][k]);
    for (auto& g : gens) fprintf(fo, "GEN %d %016llx\n", k, (unsigned long long)gkey(g));
  }
  u64 want = (N16 * 42018816ULL + N14 * 31252480ULL) / 3;
  printf("N_2: sum over types %llu, from the census %llu %s; extensions of no type: %lld + %lld\n", (unsigned long long)tot, (unsigned long long)want, tot == want ? "(equal)" : "MISMATCH", cnt[0][4], cnt[1][4]);
  if (tot != want || cnt[0][4] || cnt[1][4]) bad++;
  fprintf(fo, "# %s\n", bad ? "CHECKS FAILED" : "all checks passed");
  fclose(fo);
  return bad ? 1 : 0;
}

struct PRep { int t; u32 a, b; size_t stab; vector<Gm> gens; };
static vector<PRep> readpencils(const char* p) {
  vector<PRep> v; FILE* f = fopen(p, "r"); char line[512];
  if (!f) { fprintf(stderr, "no %s\n", p); exit(1); }
  while (fgets(line, sizeof line, f)) {
    int t; unsigned a, b; size_t st; unsigned long long key;
    if (sscanf(line, "PENCIL %d %x %x %zu", &t, &a, &b, &st) == 4) v.push_back({t, a, b, st, {}});
    else if (sscanf(line, "GEN %d %llx", &t, &key) == 2) { Gm g; for (int j = 0; j < 8; j++) g[j] = (u8)(key >> (8 * j)); for (auto& r : v) if (r.t == t) r.gens.push_back(g); }
    else if (strstr(line, "CHECKS FAILED")) { fprintf(stderr, "%s: its checks failed\n", p); exit(1); }
  }
  fclose(f); return v;
}

static int cmd_cover3(const char* pin, const char* outp) {
  vector<PRep> P = readpencils(pin);
  FILE* fo = fopen(outp, "w");
  vector<array<u32, 4>> kept;                       // type, a, b, f
  for (auto& pr : P) {
    auto t0 = chrono::steady_clock::now();
    Space S; S.add(pr.a); S.add(pr.b); u32 np = ~S.E.piv & ((1u << 28) - 1);
    int nt = omp_get_max_threads(); vector<vector<u32>> tl(nt);
#pragma omp parallel for schedule(dynamic, 65536)
    for (long long c = 1; c < (1LL << 26); c++) { u32 f = _pdep_u32((u32)c, np); if (S.ok(f)) tl[omp_get_thread_num()].push_back(f); }
    vector<u32> L; for (auto& v : tl) L.insert(L.end(), v.begin(), v.end()); sort(L.begin(), L.end());
    size_t n = L.size(); vector<int> par(n); for (size_t i = 0; i < n; i++) par[i] = (int)i;
    auto find = [&](int x) { while (par[x] != x) { par[x] = par[par[x]]; x = par[x]; } return x; };
    long long missing = 0;
    for (auto& g : pr.gens) {
      vector<int> tg(n);
#pragma omp parallel for schedule(static)
      for (long long i = 0; i < (long long)n; i++) { u32 f2 = S.E.red(act(L[i], g)); auto it = lower_bound(L.begin(), L.end(), f2); tg[i] = (it != L.end() && *it == f2) ? (int)(it - L.begin()) : -1; }
      for (size_t i = 0; i < n; i++) { if (tg[i] < 0) { missing++; continue; } int x = find((int)i), y = find(tg[i]); if (x != y) par[max(x, y)] = min(x, y); }
    }
    if (missing) { printf("type %d: %lld images not in the list: STOP\n", pr.t, missing); return 1; }
    vector<int> rep(n, -1), sz(n, 0); long long ncls = 0, nkeep = 0;
    for (size_t i = 0; i < n; i++) { int r = find((int)i); sz[r]++; if (rep[r] < 0) { rep[r] = (int)i; ncls++; } }
    for (size_t i = 0; i < n; i++) if (find((int)i) == (int)i) {
      u32 f = L[rep[i]]; int ty[7]; int np7 = planes7(pr.a, pr.b, f, ty);
      int mn = 9; for (int q = 0; q < np7; q++) { if (ty[q] < 0) { printf("a plane of no type: STOP\n"); return 1; } mn = min(mn, ty[q]); }
      if (np7 != 7) { printf("planes %d: STOP\n", np7); return 1; }
      if (mn == pr.t) { kept.push_back({(u32)pr.t, pr.a, pr.b, f}); nkeep++; fprintf(fo, "B3 %d %07x %07x %07x %d\n", pr.t, pr.a, pr.b, f, sz[i]); }
    }
    fprintf(fo, "L %d %zu\n", pr.t, n); fflush(fo);
    printf("type %d %s: %zu DDR 3-spaces over the rep, %lld classes under %zu generators, %lld kept (least type), %.0f s\n", pr.t, TNAME[pr.t], n, ncls, pr.gens.size(), nkeep, chrono::duration<double>(chrono::steady_clock::now() - t0).count());
    fflush(stdout);
  }
  // stabilisers of the kept representatives, for the orbit-mass check (exact sum in apn/m5a_mass.py): an orbit
  // O of 3-spaces is kept once per Aut(B)-orbit on B's pencils of the least type (B in O), so each kept class
  // weighs |GL| / |Aut(B)| / m with m that number, and the weights must sum to N_3 exactly
  vector<size_t> st(kept.size()); vector<int> mm(kept.size());
#pragma omp parallel for schedule(dynamic, 1)
  for (long long i = 0; i < (long long)kept.size(); i++) {
    u32 B[3] = {kept[i][1], kept[i][2], kept[i][3]}; vector<Gm> G = stabiliser(B, 3); st[i] = G.size();
    u32 e[7] = {B[0], B[1], B[0] ^ B[1], B[2], B[0] ^ B[2], B[1] ^ B[2], B[0] ^ B[1] ^ B[2]};
    vector<array<u32, 3>> pls;
    for (int x = 0; x < 7; x++) for (int y = x + 1; y < 7; y++) { array<u32, 3> t = {e[x], e[y], e[x] ^ e[y]}; sort(t.begin(), t.end()); if (find(pls.begin(), pls.end(), t) == pls.end() && ptype(e[x], e[y]) == (int)kept[i][0]) pls.push_back(t); }
    vector<int> pp(pls.size()); for (size_t q = 0; q < pls.size(); q++) pp[q] = (int)q;
    auto fd = [&](int x) { while (pp[x] != x) x = pp[x]; return x; };
    for (auto& g : G) for (size_t q = 0; q < pls.size(); q++) {
      array<u32, 3> t = {act(pls[q][0], g), act(pls[q][1], g), act(pls[q][2], g)}; sort(t.begin(), t.end());
      size_t r = find(pls.begin(), pls.end(), t) - pls.begin(); if (r == pls.size()) { mm[i] = -1; break; }
      int x = fd((int)q), y = fd((int)r); if (x != y) pp[max(x, y)] = min(x, y);
    }
    if (mm[i] == 0) { int m = 0; for (size_t q = 0; q < pls.size(); q++) m += fd((int)q) == (int)q; mm[i] = m; }
  }
  for (size_t i = 0; i < kept.size(); i++) fprintf(fo, "STAB %zu %zu %d\n", i, st[i], mm[i]);
  fprintf(fo, "# done\n"); fclose(fo);
  printf("%zu representatives, stabilisers written\n", kept.size());
  return 0;
}

static inline u64 smix(u64 x) { x += 0x9E3779B97F4A7C15ULL; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL; x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL; return x ^ (x >> 31); }

// ---------------------------------------------------------------- acceptance by a GL-invariant
// A 5-space found over the representative B_3 is decided only if B_3's invariant is the least among the invariants
// of its 155 three-dimensional subspaces (a fixed total order). Sound for any GL-invariant: in any DDR 5-space a
// least 3-subspace is equivalent to some kept representative (the cover is complete, m5a_mass.py), and the image
// of the 5-space over that representative is found there and accepted. The invariant: the sorted pencil types of
// the 3-space's seven planes (each type one GL-orbit, step 1) and the dimension of the span of its seven radicals.
static vector<u32> PL5, SO5;                       // planes / 3-subspaces of F_2^5 as masks (bit c-1 = element c)
static vector<array<int, 7>> SOPL;                 // the seven planes of each 3-subspace (indices into PL5)
static void init5() {
  for (u32 x = 1; x < 32; x++) for (u32 y = x + 1; y < 32; y++) { u32 z = x ^ y; if (z < y) continue; PL5.push_back((1u << (x - 1)) | (1u << (y - 1)) | (1u << (z - 1))); }
  for (u32 x = 1; x < 32; x++) for (u32 y = 1; y < 32; y++) for (u32 z = 1; z < 32; z++) {
    u32 m = 0; for (u32 c = 1; c < 8; c++) { u32 e = ((c & 1) ? x : 0) ^ ((c & 2) ? y : 0) ^ ((c & 4) ? z : 0); if (!e) { m = 0; break; } m |= 1u << (e - 1); }
    if (m && __popcnt(m) == 7 && find(SO5.begin(), SO5.end(), m) == SO5.end()) SO5.push_back(m);
  }
  for (u32 m : SO5) { array<int, 7> a; int n = 0; for (size_t p = 0; p < PL5.size(); p++) if ((PL5[p] & m) == PL5[p]) a[n++] = (int)p; if (n != 7) { fprintf(stderr, "init5\n"); exit(2); } SOPL.push_back(a); }
  if (PL5.size() != 155 || SO5.size() != 155) { fprintf(stderr, "init5: %zu planes, %zu solids\n", PL5.size(), SO5.size()); exit(2); }
}
// the invariant of every 3-subspace of the 5-space W (basis W[0..4]); returns the index of span(W0, W1, W2)
static int invs5(const u32* W, u32* key) {
  u8 rb[32][8]; int rd[32];
  for (u32 c = 1; c < 32; c++) { u32 f = 0; for (int i = 0; i < 5; i++) if (c >> i & 1) f ^= W[i]; rd[c] = radical(f, rb[c]); }
  int pt[155];
  for (size_t p = 0; p < 155; p++) {
    u8 v[24]; int nv = 0, r4 = 0, bad = 0;
    for (u32 c = 1; c < 32; c++) if (PL5[p] >> (c - 1) & 1) { if (rd[c] == 4) r4++; else if (rd[c] != 2) bad = 1; for (int j = 0; j < rd[c]; j++) v[nv++] = rb[c][j]; }
    int dim = rank8(v, nv);
    pt[p] = bad ? 9 : (r4 == 1 && dim == 6) ? 0 : (r4 == 1 && dim == 8) ? 1 : (r4 == 0 && dim == 5) ? 2 : (r4 == 0 && dim == 6) ? 3 : 9;
  }
  int me = -1;
  for (size_t s = 0; s < 155; s++) {
    int t[7]; for (int q = 0; q < 7; q++) t[q] = pt[SOPL[s][q]]; sort(t, t + 7);
    u8 v[32]; int nv = 0; for (u32 c = 1; c < 32; c++) if (SO5[s] >> (c - 1) & 1) for (int j = 0; j < rd[c] && nv < 32; j++) v[nv++] = rb[c][j];
    u32 k = 0; for (int q = 0; q < 7; q++) k = k * 10 + (u32)t[q];
    key[s] = k * 16 + (u32)rank8(v, nv);
    if (SO5[s] == 0x7Fu) me = (int)s;               // elements 1..7: span(W0, W1, W2)
  }
  return me;
}

static int cmd_cover5(const char* bin, const char* outp, int only, bool accept) {
  vector<array<u32, 4>> R; { FILE* f = fopen(bin, "r"); char line[256]; while (f && fgets(line, sizeof line, f)) { int t; unsigned a, b, c; if (sscanf(line, "B3 %d %x %x %x", &t, &a, &b, &c) == 4) R.push_back({(u32)t, a, b, c}); } if (f) fclose(f); }
  vector<char> done(R.size(), 0); { FILE* f = fopen(outp, "r"); char line[512]; while (f && fgets(line, sizeof line, f)) { int i; size_t ln = strlen(line); bool whole = ln > 0 && line[ln - 1] == '\n' && strstr(line, " sec "); if (whole && sscanf(line, "REP %d", &i) == 1 && i >= 0 && i < (int)R.size()) done[i] = 1; } if (f) fclose(f); }   // a line cut short (power failure mid-write) is not a finished representative
  if (control()) { printf("decider control FAILED\n"); return 1; }
  FILE* fo = fopen(outp, "a"); fprintf(fo, "# start: %zu reps, %d done, decider control passed, %s\n", R.size(), (int)count(done.begin(), done.end(), 1), accept ? "acceptance by the least 3-subspace invariant" : "every 5-space decided"); fflush(fo);
#pragma omp parallel for schedule(dynamic, 1)
  for (long long ri = 0; ri < (long long)R.size(); ri++) {
    if (done[ri] || (only >= 0 && ri != only)) continue;
    auto t0 = chrono::steady_clock::now();
    u32 a = R[ri][1], b = R[ri][2], c3 = R[ri][3];
    Space S; S.add(a); S.add(b); S.add(c3); u32 np = ~S.E.piv & ((1u << 28) - 1);
    vector<u32> Lc; vector<M256> Lm;
    for (u32 c = 1; c < (1u << 25); c++) { M256 cm; if (S.ok(_pdep_u32(c, np), &cm)) { Lc.push_back(c); Lm.push_back(cm); } }
    static thread_local vector<u64> mem; if (mem.empty()) mem.assign(1u << 19, 0);
    for (u32 c : Lc) mem[c >> 6] |= 1ULL << (c & 63);
    long long n5 = 0, nacc = 0, unsat = 0, solidsno = 0, apn = 0, big = 0, inval = 0, notddr = 0, badme = 0; u64 h = 0;
    vector<string> notes;
    size_t n = Lc.size();
    for (size_t i = 0; i < n; i++) for (size_t j = i + 1; j < n; j++) {
      u32 s = Lc[i] ^ Lc[j];
      if (s <= Lc[j] || !(mem[s >> 6] >> (s & 63) & 1)) continue;
      size_t k = lower_bound(Lc.begin(), Lc.end(), s) - Lc.begin();
      if (meets(Lm[i], Lm[j]) || meets(Lm[i], Lm[k]) || meets(Lm[j], Lm[k])) continue;
      u32 W[5] = {a, b, c3, _pdep_u32(Lc[i], np), _pdep_u32(Lc[j], np)};
      n5++; h ^= smix(((u64)Lc[i] << 25) | Lc[j]);
      { u8 cov[256] = {0}; bool ok = true; for (u32 m = 1; m < 32 && ok; m++) { u32 f = 0; for (int q = 0; q < 5; q++) if (m >> q & 1) f ^= W[q]; u8 nb[8]; int d = radical(f, nb); if (!d) ok = false; for (u32 t = 1; t < (1u << d) && ok; t++) { u8 x = 0; for (int q = 0; q < d; q++) if (t >> q & 1) x ^= nb[q]; if (cov[x]) ok = false; cov[x] = 1; } } if (!ok) notddr++; }
      if (accept) {
        u32 key[155]; int me = invs5(W, key);
        if (me < 0) { badme++; continue; }
        u32 mn = key[0]; for (int q = 1; q < 155; q++) mn = min(mn, key[q]);
        if (key[me] != mn) continue;
      }
      nacc++;
      Dec D = decide(W);
      if (D.res == 0 && !D.solids) unsat++;
      else {
        char buf[256];
        if (D.res == 0) solidsno++; else if (D.res == 1) apn++; else if (D.res == -2) big++; else inval++;
        snprintf(buf, sizeof buf, "NOTE %lld res %d solids %d A6 %d W %07x %07x %07x %07x %07x T %07x %07x %07x", ri, D.res, D.solids, D.nA, W[0], W[1], W[2], W[3], W[4], D.T[0], D.T[1], D.T[2]);
        notes.push_back(buf);
      }
    }
    for (u32 c : Lc) mem[c >> 6] = 0;
    double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
#pragma omp critical
    {
      for (auto& s : notes) fprintf(fo, "%s\n", s.c_str());
      fprintf(fo, "REP %lld type %u L %zu n5 %lld decided %lld unsat %lld solids_not_apn %lld APN %lld big %lld invalid %lld notddr %lld badme %lld hash %016llx sec %.0f\n", ri, R[ri][0], n, n5, nacc, unsat, solidsno, apn, big, inval, notddr, badme, (unsigned long long)h, sec);
      fflush(fo);
    }
  }
  fclose(fo);
  return 0;
}

// as isoms, in a target basis of radical points: if e_m lies in the radical of a combination T_c, its image must
// lie in the radical of S_c. Returns maps g with S_i^g = T_i in the original coordinates, each checked.
static void isoms_rad(const u32* S, const u32* T, int k, vector<Gm>& out, size_t cap) {
  int nc = 1 << k; u32 Sc[32], Tc[32];
  for (int c = 1; c < nc; c++) { Sc[c] = 0; Tc[c] = 0; for (int i = 0; i < k; i++) if (c >> i & 1) { Sc[c] ^= S[i]; Tc[c] ^= T[i]; } }
  Gm P; int np = 0;
  for (int c = 1; c < nc && np < 8; c++) { u8 nb[8]; int d = radical(Tc[c], nb); for (int j = 0; j < d && np < 8; j++) { P[np] = nb[j]; if (rank8(P.data(), np + 1) == np + 1) np++; } }
  for (int j = 0; j < 8 && np < 8; j++) { P[np] = (u8)(1 << j); if (rank8(P.data(), np + 1) == np + 1) np++; }
  u32 Tp[8]; for (int i = 0; i < k; i++) Tp[i] = act(T[i], P);
  M256 allow[8];
  for (int m = 0; m < 8; m++) {
    allow[m] = {{~0ULL, ~0ULL, ~0ULL, ~0ULL}}; allow[m].w[0] &= ~1ULL;
    for (int c = 1; c < nc; c++) {
      u32 tpc = 0; for (int i = 0; i < k; i++) if (c >> i & 1) tpc ^= Tp[i];
      u64 Mt = rows(tpc); if (covec(Mt, (u8)(1 << m))) continue;            // e_m not in rad(T'_c)
      u8 nb[8]; int d = radical(Sc[c], nb); M256 r; spanmask(nb, d, r); for (int q = 0; q < 4; q++) allow[m].w[q] &= r.w[q];
    }
  }
  // Pinv: coordinates of e_j in the basis P
  u8 Pinv[8]; { u8 a[8], inv[8]; for (int i = 0; i < 8; i++) { a[i] = 0; for (int j = 0; j < 8; j++) if (P[j] >> i & 1) a[i] |= (u8)(1 << j); inv[i] = (u8)(1 << i); }
    for (int c = 0; c < 8; c++) { int pr = -1; for (int r = c; r < 8; r++) if (a[r] >> c & 1) { pr = r; break; } swap(a[pr], a[c]); swap(inv[pr], inv[c]); for (int r = 0; r < 8; r++) if (r != c && (a[r] >> c & 1)) { a[r] ^= a[c]; inv[r] ^= inv[c]; } }
    // a was the matrix with rows i = coordinate i of the P_j; its inverse's columns give e_j in P-coordinates
    for (int j = 0; j < 8; j++) { u8 v = 0; for (int i = 0; i < 8; i++) if (inv[i] >> j & 1) v |= (u8)(1 << i); Pinv[j] = v; } }
  u64 MS[8]; for (int i = 0; i < k; i++) MS[i] = rows(S[i]);
  u8 tt[8][8]; memset(tt, 0, sizeof tt);
  for (int i = 0; i < k; i++) for (int q = 0; q < 28; q++) if (Tp[i] >> q & 1) { tt[PI[q]][PJ[q]] |= (u8)(1 << i); tt[PJ[q]][PI[q]] |= (u8)(1 << i); }
  Gm h; M256 span[9]; span[0] = {{1, 0, 0, 0}}; u8 cv[8][8]; int x[9]; int m = 0; x[0] = 0;
  while (m >= 0) {
    if (m == 8) {
      Gm g; for (int j = 0; j < 8; j++) g[j] = gapply(h, Pinv[j]);
      bool good = true; for (int i = 0; i < k; i++) if (act(S[i], g) != T[i]) good = false;
      if (!good) { fprintf(stderr, "isoms_rad: a map fails its check\n"); exit(3); }
      out.push_back(g); if (out.size() >= cap) return; m--; continue;
    }
    int c = ++x[m];
    if (c > 255) { m--; continue; }
    if (!(allow[m].w[c >> 6] >> (c & 63) & 1) || (span[m].w[c >> 6] >> (c & 63) & 1)) continue;
    bool ok = true;
    for (int l = 0; l < m && ok; l++) { u8 want = tt[l][m]; for (int i = 0; i < k; i++) if (par8(c & cv[l][i]) != (want >> i & 1)) { ok = false; break; } }
    if (!ok) continue;
    h[m] = (u8)c; for (int i = 0; i < k; i++) cv[m][i] = covec(MS[i], (u8)c);
    M256 ns = span[m]; for (int p = 0; p < 256; p++) if (span[m].w[p >> 6] >> (p & 63) & 1) { int q = p ^ c; ns.w[q >> 6] |= 1ULL << (q & 63); }
    span[m + 1] = ns; m++; x[m] = 0;
  }
}

// the invariant of a 3-space by itself (the same quantities as invs5, computed apart)
static u32 inv3(const u32* B) {
  u32 e[8]; for (u32 c = 1; c < 8; c++) { e[c] = 0; for (int i = 0; i < 3; i++) if (c >> i & 1) e[c] ^= B[i]; }
  int t[7], n = 0; vector<array<u32, 3>> seen; u8 v[32]; int nv = 0;
  for (u32 c = 1; c < 8; c++) { u8 nb[8]; int d = radical(e[c], nb); for (int j = 0; j < d && nv < 32; j++) v[nv++] = nb[j]; }
  for (u32 x = 1; x < 8; x++) for (u32 y = x + 1; y < 8; y++) { array<u32, 3> tr = {e[x], e[y], e[x] ^ e[y]}; sort(tr.begin(), tr.end()); if (find(seen.begin(), seen.end(), tr) != seen.end()) continue; seen.push_back(tr); int ty = ptype(e[x], e[y]); t[n++] = ty < 0 ? 9 : ty; }
  sort(t, t + 7); u32 k = 0; for (int q = 0; q < 7; q++) k = k * 10 + (u32)t[q];
  return k * 16 + (u32)rank8(v, nv);
}
// end-to-end check of the cover and the acceptance on random DDR 5-spaces (m5_count chains output)
static int cmd_e2e(const char* bin, const char* chains) {
  vector<array<u32, 4>> R; { FILE* f = fopen(bin, "r"); char line[256]; while (f && fgets(line, sizeof line, f)) { int t; unsigned a, b, c; if (sscanf(line, "B3 %d %x %x %x", &t, &a, &b, &c) == 4) R.push_back({(u32)t, a, b, c}); } if (f) fclose(f); }
  vector<u32> rk(R.size()); for (size_t i = 0; i < R.size(); i++) { u32 B[3] = {R[i][1], R[i][2], R[i][3]}; rk[i] = inv3(B); }
  FILE* f = fopen(chains, "r"); char line[1024]; int n = 0, okc = 0, noiso = 0, notacc = 0, mism = 0;
  while (f && fgets(line, sizeof line, f)) {
    u32 W[5]; if (!hexforms(line, W, 5)) continue;
    n++;
    u32 key[155]; invs5(W, key); u32 mn = key[0]; int sm = 0; for (int q = 1; q < 155; q++) if (key[q] < mn) { mn = key[q]; sm = q; }
    u32 Bp[3]; int nb = 0; Ech Eb;
    for (u32 c = 1; c < 32 && nb < 3; c++) if (SO5[sm] >> (c - 1) & 1) { u32 fv = 0; for (int i = 0; i < 5; i++) if (c >> i & 1) fv ^= W[i]; if (Eb.add(fv)) Bp[nb++] = fv; }
    if (inv3(Bp) != mn) { mism++; printf("sample %d: inv3 %u != invs5 %u\n", n, inv3(Bp), mn); continue; }
    int found = -1; Gm g{};
    for (size_t r = 0; r < R.size() && found < 0; r++) {
      if (rk[r] != mn) continue;
      u32 Sr[3] = {R[r][1], R[r][2], R[r][3]};
      vector<u32> el; for (u32 c = 1; c < 8; c++) { u32 fv = 0; for (int i = 0; i < 3; i++) if (c >> i & 1) fv ^= Sr[i]; el.push_back(fv); }
      for (int x = 0; x < 7 && found < 0; x++) for (int y = 0; y < 7 && found < 0; y++) for (int z = 0; z < 7 && found < 0; z++) {
        u32 T[3] = {el[x], el[y], el[z]}; Ech E; if (!E.add(T[0]) || !E.add(T[1]) || !E.add(T[2])) continue;
        vector<Gm> out; isoms_rad(Bp, T, 3, out, 1); if (!out.empty()) { found = (int)r; g = out[0]; }
      }
    }
    if (found < 0) { noiso++; printf("sample %d: no kept representative is isomorphic to its least 3-subspace (key %u)\n", n, mn); continue; }
    u32 Sr[3] = {R[found][1], R[found][2], R[found][3]}; Ech E; for (int i = 0; i < 3; i++) E.add(Sr[i]);
    u32 ext[2]; int ne = 0; for (int i = 0; i < 5 && ne < 2; i++) { u32 w = E.red(act(W[i], g)); if (w && E.add(w)) ext[ne++] = w; }
    u32 W2[5] = {Sr[0], Sr[1], Sr[2], ext[0], ext[1]};
    u32 k2[155]; int me = invs5(W2, k2); u32 m2 = k2[0]; for (int q = 1; q < 155; q++) m2 = min(m2, k2[q]);
    bool acc = me >= 0 && k2[me] == m2 && m2 == mn;
    if (acc) okc++; else { notacc++; printf("sample %d: moved over rep %d but not accepted (me %d, key %u, min %u)\n", n, found, me, me >= 0 ? k2[me] : 0, m2); }
  }
  printf("e2e: %d samples, %d covered and accepted, %d without an isomorphic representative, %d not accepted, %d invariant mismatches\n", n, okc, noiso, notacc, mism);
  return (okc == n) ? 0 : 1;
}

// stabilisers of the 3-space representatives again, by isoms_rad (a second computation of cover3's STAB lines)
static int cmd_stabs(const char* bin, const char* outp) {
  vector<array<u32, 4>> R; { FILE* f = fopen(bin, "r"); char line[256]; while (f && fgets(line, sizeof line, f)) { int t; unsigned a, b, c; if (sscanf(line, "B3 %d %x %x %x", &t, &a, &b, &c) == 4) R.push_back({(u32)t, a, b, c}); } if (f) fclose(f); }
  vector<size_t> st(R.size()); vector<int> mm(R.size(), 0);
#pragma omp parallel for schedule(dynamic, 1)
  for (long long i = 0; i < (long long)R.size(); i++) {
    u32 B[3] = {R[i][1], R[i][2], R[i][3]};
    u32 e[7] = {B[0], B[1], B[0] ^ B[1], B[2], B[0] ^ B[2], B[1] ^ B[2], B[0] ^ B[1] ^ B[2]};
    vector<Gm> G;
    for (int x = 0; x < 7; x++) for (int y = 0; y < 7; y++) for (int z = 0; z < 7; z++) {
      u32 T[3] = {e[x], e[y], e[z]}; Ech E; if (!E.add(T[0]) || !E.add(T[1]) || !E.add(T[2])) continue;
      isoms_rad(B, T, 3, G, (size_t)1 << 40);
    }
    st[i] = G.size();
    vector<array<u32, 3>> pls;
    for (int x = 0; x < 7; x++) for (int y = x + 1; y < 7; y++) { array<u32, 3> t = {e[x], e[y], e[x] ^ e[y]}; sort(t.begin(), t.end()); if (find(pls.begin(), pls.end(), t) == pls.end() && ptype(e[x], e[y]) == (int)R[i][0]) pls.push_back(t); }
    vector<int> pp(pls.size()); for (size_t q = 0; q < pls.size(); q++) pp[q] = (int)q;
    auto fd = [&](int v) { while (pp[v] != v) v = pp[v]; return v; };
    for (auto& g : G) for (size_t q = 0; q < pls.size(); q++) {
      array<u32, 3> t = {act(pls[q][0], g), act(pls[q][1], g), act(pls[q][2], g)}; sort(t.begin(), t.end());
      size_t r = find(pls.begin(), pls.end(), t) - pls.begin(); if (r == pls.size()) { mm[i] = -1; break; }
      int a = fd((int)q), b = fd((int)r); if (a != b) pp[max(a, b)] = min(a, b);
    }
    if (mm[i] == 0) { int m = 0; for (size_t q = 0; q < pls.size(); q++) m += fd((int)q) == (int)q; mm[i] = m; }
  }
  FILE* fo = fopen(outp, "w");
  for (size_t i = 0; i < R.size(); i++) fprintf(fo, "STAB %zu %zu %d\n", i, st[i], mm[i]);
  fclose(fo); printf("%zu stabilisers by isoms_rad\n", R.size());
  return 0;
}

// one representative per orbit: kept representatives with equal invariant and stabiliser order are tested for
// isomorphism (isoms_rad); the distinct ones are written with their stabiliser orders and m = 1, so m5a_mass.py
// must again give N_3 exactly
static int cmd_dedupe3(const char* bin, const char* sin, const char* outp) {
  vector<array<u32, 4>> R; vector<int> sz; { FILE* f = fopen(bin, "r"); char line[256]; while (f && fgets(line, sizeof line, f)) { int t, z; unsigned a, b, c; if (sscanf(line, "B3 %d %x %x %x %d", &t, &a, &b, &c, &z) == 5) { R.push_back({(u32)t, a, b, c}); sz.push_back(z); } } if (f) fclose(f); }
  vector<size_t> st(R.size(), 0); { FILE* f = fopen(sin, "r"); char line[256]; while (f && fgets(line, sizeof line, f)) { size_t i, s2; int m; if (sscanf(line, "STAB %zu %zu %d", &i, &s2, &m) == 3 && i < R.size()) st[i] = s2; } if (f) fclose(f); }
  vector<u32> key(R.size()); for (size_t i = 0; i < R.size(); i++) { u32 B[3] = {R[i][1], R[i][2], R[i][3]}; key[i] = inv3(B); }
  vector<int> rep(R.size(), -1);
#pragma omp parallel for schedule(dynamic, 1)
  for (long long i = 0; i < (long long)R.size(); i++) {           // the first earlier representative isomorphic to i
    u32 B[3] = {R[i][1], R[i][2], R[i][3]};
    for (long long j = 0; j < i && rep[i] < 0; j++) {
      if (key[j] != key[i] || st[j] != st[i]) continue;
      u32 e[7] = {R[j][1], R[j][2], R[j][1] ^ R[j][2], R[j][3], R[j][1] ^ R[j][3], R[j][2] ^ R[j][3], R[j][1] ^ R[j][2] ^ R[j][3]};
      bool iso = false;
      for (int x = 0; x < 7 && !iso; x++) for (int y = 0; y < 7 && !iso; y++) for (int z = 0; z < 7 && !iso; z++) {
        u32 T[3] = {e[x], e[y], e[z]}; Ech E; if (!E.add(T[0]) || !E.add(T[1]) || !E.add(T[2])) continue;
        vector<Gm> out; isoms_rad(B, T, 3, out, 1); iso = !out.empty();
      }
      if (iso) rep[i] = (int)j;
    }
  }
  FILE* fo = fopen(outp, "w"); size_t n = 0;
  for (size_t i = 0; i < R.size(); i++) if (rep[i] < 0) fprintf(fo, "B3 %u %07x %07x %07x %d\n", R[i][0], R[i][1], R[i][2], R[i][3], sz[i]);
  { FILE* f = fopen(bin, "r"); char line[256]; while (f && fgets(line, sizeof line, f)) if (!strncmp(line, "L ", 2)) fputs(line, fo); if (f) fclose(f); }
  for (size_t i = 0; i < R.size(); i++) if (rep[i] < 0) fprintf(fo, "STAB %zu %zu 1\n", n++, st[i]);
  fclose(fo); printf("%zu distinct of %zu\n", n, R.size());
  return 0;
}

static int cmd_decide(const char* p) {
  FILE* f = fopen(p, "r"); char line[1024]; int n = 0, notun = 0;
  if (!f) return 1;
  while (fgets(line, sizeof line, f)) {
    u32 W[5]; if (!hexforms(line, W, 5)) continue;
    char id[64] = ""; sscanf(line, "%63s", id);
    auto t0 = chrono::steady_clock::now(); Dec D = decide(W);
    printf("%s radpts %d A6 %d planes %d solids %d res %d %.1f ms\n", id, D.nrad, D.nA, D.planes, D.solids, D.res, chrono::duration<double, milli>(chrono::steady_clock::now() - t0).count());
    n++; if (D.res != 0 || D.solids) notun++;
  }
  printf("# %d spaces, %d not plain UNSAT\n", n, notun);
  return 0;
}

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "m5a selftest | pencils <out> | cover3 <pencils> <out> | cover5[a] <b3> <out> [rep] | decide <file>\n"); return 1; }
  string c = argv[1];
  init(c != "decide");
  if (c == "selftest") return cmd_selftest();
  if (c == "pencils" && argc >= 3) return cmd_pencils(argv[2]);
  if (c == "cover3" && argc >= 4) return cmd_cover3(argv[2], argv[3]);
  init5();
  if (c == "cover5" && argc >= 4) return cmd_cover5(argv[2], argv[3], argc >= 5 ? atoi(argv[4]) : -1, false);
  if (c == "cover5a" && argc >= 4) return cmd_cover5(argv[2], argv[3], argc >= 5 ? atoi(argv[4]) : -1, true);
  if (c == "decide" && argc >= 3) return cmd_decide(argv[2]);
  if (c == "e2e" && argc >= 4) return cmd_e2e(argv[2], argv[3]);
  if (c == "stabs" && argc >= 4) return cmd_stabs(argv[2], argv[3]);
  if (c == "dedupe3" && argc >= 5) return cmd_dedupe3(argv[2], argv[3], argv[4]);
  fprintf(stderr, "bad command\n"); return 1;
}
