// r3b_engine.h -- search B's engine below the first level (Claude Opus 5.5, 2026-11-26). r3-check.md section 4.
//
// Setting. S8 = S + T with T a 5-dim subspace of U = Alt(8)/S. For a point p, psi_p maps U onto Q_p (dim 5 if p is
// covered by S, 4 if not); S8 is APN iff psi_p is injective on T at every covered p and dim(T n ker psi_p) = 1 at
// every uncovered p. At a node T_k a point is closed if it is covered, or uncovered with T_k n ker psi_p of dim 1.
// A class x of U/T_k is compatible with T_k iff psi_p(x) lies outside M_p = psi_p(T_k) at every closed p; then
// T_k + <x> again satisfies every condition so far. For a closed p, T/T_k maps bijectively onto Q_p / M_p, so each
// nonzero class of Q_p / M_p (an item) is hit by exactly one class of T/T_k.
//
// The search below a first-level coset t1 (semantics; the fast and the reference implementations follow it exactly):
//  level 1  L1 = compatible classes of U/<t1> (with a key bound: both members of the class have key <= bound).
//           Items are counted at every closed point; if one is empty the node dies; otherwise branch on the smallest
//           item, at point P1 with class h1 (ties: lowest position, then lowest class). Children: its members u.
//  level 2  node <t1,u>. At P1 the 14 other level-1 classes pair up as {w, w+h1}: 7 items. pre(w) = number of x in
//           class w of L1 with x+u in L1 (compatibility with <t1,u> except at the points u closes), counted over the
//           x whose coordinate z in class w has z >> 8 = 0 mod 8 (an estimate, used only to choose; 1/8 of the
//           space). Branch pair b = smallest pre (ties: lowest w). The 6 other pairs match up into 3 by
//           class a <-> a + class(b); matching m0 = the one whose smaller pre is smallest; in it, side A = smaller pre,
//           A' = the other (ties: lowest w). Exact lists (compatible with <t1,u>) of b and A; if one is empty the node
//           dies. Children: the members v of b's exact list.
//  level 3  node <t1,u,v>. The classes of matching m0 that are compatible with <t1,u,v>: x in A's exact list with
//           x+v in A''s exact list, passing the points v closes. If none, the node dies; children: those x.
//  level 4  node T_4 = <t1,u,v,w>. The last vector y solves the linear system omega_p(psi_p(y)) = 1, one equation per
//           closed point (omega_p the nonzero functional of Q_p vanishing on psi_p(T_4)); every solution is checked
//           from scratch (radicals partition V \ 0, the lookup table is APN by direct evaluation).
// Completeness: at levels 1, 2 and 3 the branch runs over every compatible class hitting one item, and a solution
// containing the node has exactly one class of T/T_k there; at level 4 the system is equivalent to the conditions.
#pragma once
#include "r3b_space.h"
#include "r3b_keys.h"
#include <chrono>
typedef uint16_t u16;

struct Sub { // subspace of U in reduced echelon form, pivot = highest bit (up to 25 vectors)
  int k = 0; u32 b[25]; int piv[25];
  u32 canon(u32 x) const { for (int i = 0; i < k; i++) if (x >> piv[i] & 1) x ^= b[i]; return x; }
  bool add(u32 x) {
    x = canon(x); if (!x) return false;
    unsigned long p; _BitScanReverse(&p, x);
    for (int i = 0; i < k; i++) if (b[i] >> p & 1) b[i] ^= x;
    b[k] = x; piv[k] = (int)p; k++; return true;
  }
};
struct QSub { // subspace of Q_p (<= 5 bits)
  int k = 0; u8 b[5]; u8 piv[5];
  u8 reduce(u8 q) const { for (int i = 0; i < k; i++) if (q >> piv[i] & 1) q ^= b[i]; return q; }
  bool add(u8 q) {
    q = reduce(q); if (!q) return false;
    unsigned long p; _BitScanReverse(&p, q);
    for (int i = 0; i < k; i++) if (b[i] >> p & 1) b[i] ^= q;
    b[k] = q; piv[k] = (u8)p; k++; return true;
  }
};

struct Counts {
  long long n1 = 0, n2 = 0, n3 = 0, n4 = 0;     // nodes entered at levels 1..4
  long long d1 = 0, d2 = 0, d3 = 0, d4 = 0;     // nodes that died at levels 1..4
  long long sols = 0, bad = 0;                  // solutions (checked APN); inconsistencies (must stay 0)
  long long l1 = 0;                             // sum of |L1|
};
struct Found { u32 tb[5]; int n4, ranks[9]; };

struct HSet { // open addressing, keys nonzero
  std::vector<u32> t; u32 mask = 0;
  void init(size_t n) { size_t c = 16; while (c < 2 * n + 8) c <<= 1; if (t.size() < c) t.resize(c); mask = (u32)c - 1; std::fill(t.begin(), t.begin() + c, 0u); }
  static inline u32 h(u32 x) { return (x * 0x9E3779B1u) >> 7; }
  void insert(u32 x) { u32 i = h(x) & mask; while (t[i] && t[i] != x) i = (i + 1) & mask; t[i] = x; }
  bool has(u32 x) const { u32 i = h(x) & mask; while (t[i]) { if (t[i] == x) return true; i = (i + 1) & mask; } return false; }
};

// an S8 from scratch: the radicals of its 255 nonzero forms partition V \ 0; its lookup table is APN
static inline bool check_s8(const Space &S, const u32 *tb, int *ranks, int &n4, bool &apn_lut) {
  u32 bf[8] = {S.K.cA, S.K.cB, S.K.cC, S.spread(tb[0]), S.spread(tb[1]), S.spread(tb[2]), S.spread(tb[3]), S.spread(tb[4])};
  int hit[256] = {0}; for (int i = 0; i < 9; i++) ranks[i] = 0;
  u32 c = 0; bool part = true;
  for (unsigned g = 1; g < 256; g++) {
    int bit = (int)__popcnt(g ^ (g - 1)) - 1; c ^= bf[bit];
    PS rs; int d = radical_set(to_rows(c), rs); ranks[8 - d]++;
    for (int a = 1; a < 256; a++) if (rs.has(a)) hit[a]++;
  }
  for (int a = 1; a < 256; a++) if (hit[a] != 1) part = false;
  n4 = ranks[4];
  u8 L[256];
  for (int x = 0; x < 256; x++) {
    u8 y = 0;
    for (int i = 0; i < 8; i++) if (x >> i & 1) for (int j = i + 1; j < 8; j++) if (x >> j & 1) {
      u8 beta = 0; for (int k = 0; k < 8; k++) if (bf[k] >> P8.idx[i][j] & 1) beta |= (u8)(1u << k);
      y ^= beta;
    }
    L[x] = y;
  }
  int du = 0;
  for (int a = 1; a < 256; a++) { int cnt[256] = {0}; for (int x = 0; x < 256; x++) cnt[L[x ^ a] ^ L[x]]++; for (int b = 0; b < 256; b++) du = std::max(du, cnt[b]); }
  apn_lut = du == 2;
  return part;
}

// 256-bit masks of positions in psi vectors
struct M256 { u64 w[4]; };
static inline M256 m_and(const M256 &a, const M256 &b) { M256 r; for (int i = 0; i < 4; i++) r.w[i] = a.w[i] & b.w[i]; return r; }
static inline bool m_any(const M256 &a) { return (a.w[0] | a.w[1] | a.w[2] | a.w[3]) != 0; }
// positions where v equals one of the k given vectors
static inline M256 eq_any(const u8 *v, const u8 *const *vals, int k) {
  M256 r; r.w[0] = r.w[1] = r.w[2] = r.w[3] = 0;
  for (int c = 0; c < 8; c++) {
    __m256i x = _mm256_load_si256((const __m256i *)(v + 32 * c)), acc = _mm256_setzero_si256();
    for (int i = 0; i < k; i++) acc = _mm256_or_si256(acc, _mm256_cmpeq_epi8(x, _mm256_load_si256((const __m256i *)(vals[i] + 32 * c))));
    u64 m = (u32)_mm256_movemask_epi8(acc);
    r.w[c >> 1] |= (c & 1) ? m << 32 : m;
  }
  return r;
}

struct Engine {
  const Space &S;
  const Keys *K = nullptr;   // max-key first level: L1 restricted to key <= key(t1)
  bool ref = false;          // reference mode: direct compatibility checks everywhere
  int max2 = -1;             // tests only: stop after this many level-2 children of each node
  std::vector<u32> focus;    // tests only: if set, level-2 children restricted to these (canonical mod t1)
  std::vector<std::array<u32, 32>> rowtab; // rowtab[pos][omega] = coefficients of y -> omega . psi_pos(y)
  M256 covm, uncm;           // covered / uncovered positions
  alignas(32) u8 zero256[256];
  // level 1
  u32 t1 = 0; int pi1 = 0; u64 kb = 0; alignas(32) u8 ps1[256];
  M256 t1cl, open1;          // uncovered points closed by t1; uncovered points open at T_1
  std::vector<u32> L1;
  u8 red1[256][32];          // class rep at level 1
  int P1 = -1; u8 h1 = 0; unsigned h1i = 0;
  u8 cpext = 0; u32 alpha[16]; u32 kap[20]; u32 Pimask = 0; u32 kzlo[1024], kzhi[1024];
  alignas(32) u8 psk[20][256]; alignas(32) u8 psa[16][256];
  std::vector<u8> hpl, hph;   // psi of kappa(z) for the low / high 10 bits of z
  // psi of alpha_w + kappa(z)
  inline void psi_z(unsigned w, u32 z, u8 *out) const {
    const u8 *a = psa[w], *l = &hpl[(size_t)(z & 1023) * 256], *h = &hph[(size_t)(z >> 10) * 256];
    for (int c = 0; c < 8; c++) _mm256_store_si256((__m256i *)(out + 32 * c), _mm256_xor_si256(_mm256_load_si256((const __m256i *)(a + 32 * c)),
        _mm256_xor_si256(_mm256_loadu_si256((const __m256i *)(l + 32 * c)), _mm256_loadu_si256((const __m256i *)(h + 32 * c)))));
  }
  std::vector<u64> B[16]; std::vector<u32> Z[16]; std::vector<u64> Pm[16];
  std::vector<u64> l1bits;   // tests: L1 membership
  std::vector<Found> found;
  Counts cnt;
  u64 tsc[8] = {0}; bool prof = false;   // cycle counters by level (tests only)
  inline u64 TSC() const { return prof ? __rdtsc() : 0; }

  Engine(const Space &s) : S(s) {
    rowtab.resize(256);
    for (int p = 0; p < 255; p++) for (unsigned w = 0; w < 32; w++) { u32 r = 0; for (int j = 0; j < 25; j++) if (par8(S.psib[j][p] & w)) r |= 1u << j; rowtab[p][w] = r; }
    for (int w = 0; w < 16; w++) { B[w].assign(1u << 14, 0); Pm[w].assign(1u << 14, 0); }
    l1bits.assign((1u << 25) / 64, 0);
    memset(&covm, 0, sizeof covm); memset(&uncm, 0, sizeof uncm);
    for (int q = 0; q < 255; q++) { if (q < S.ncov) covm.w[q >> 6] |= 1ull << (q & 63); else uncm.w[q >> 6] |= 1ull << (q & 63); }
    memset(zero256, 0, 256);
  }
  inline u32 canon1(u32 x) const { return (x >> pi1 & 1) ? x ^ t1 : x; }
  inline unsigned cls(u32 x) const { return _pext_u32(red1[P1][S.psi1(x, P1)], cpext); } // linear U -> F_2^4
  inline u32 kz(u32 z) const { return kzlo[z & 1023] ^ kzhi[z >> 10]; }
  inline bool inL1(u32 x) const { return l1bits[x >> 6] >> (x & 63) & 1; }
  bool key_ok(u32 x) const { return !K || (S.is_valid(x) && K->key(x) <= kb); }

  // reference: x compatible with span(basis[0..k-1]), by the definition at every point
  bool comp_direct(const u32 *basis, int k, u32 x) const {
    alignas(32) u8 pb[5][256], px[256];
    for (int i = 0; i < k; i++) S.psi(basis[i], pb[i]);
    S.psi(x, px);
    for (int q = 0; q < 255; q++) {
      QSub m; for (int i = 0; i < k; i++) m.add(pb[i][q]);
      bool closed = q < S.ncov || m.k < k;
      if (q >= S.ncov && m.k < k - 1) return false;
      if (closed && m.reduce(px[q]) == 0) return false;
    }
    return true;
  }

  // ---------------------------------------------------------------- level 1
  bool level1(u32 t) {
    t1 = t; unsigned long p; _BitScanReverse(&p, t1); pi1 = (int)p;
    kb = K ? K->key(t1) : 0;
    S.psi(t1, ps1);
    for (int q = 0; q < 255; q++) { QSub m; if (ps1[q]) m.add(ps1[q]); for (unsigned v = 0; v < 32; v++) red1[q][v] = m.reduce((u8)v); }
    { const u8 *z[1] = {zero256}; t1cl = m_and(eq_any(ps1, z, 1), uncm); for (int i = 0; i < 4; i++) open1.w[i] = uncm.w[i] & ~t1cl.w[i]; }
    std::vector<int> allc; for (int q = 0; q < 255; q++) if (q < S.ncov || (t1cl.w[q >> 6] >> (q & 63) & 1)) allc.push_back(q);
    for (u32 x : L1) l1bits[x >> 6] &= ~(1ull << (x & 63));
    L1.clear();
    static thread_local std::vector<std::array<int, 32>> icnt; icnt.assign(256, {});
    alignas(32) u8 ps[256], py[256];
    u32 c1 = K ? (u32)(kb >> 32) : 0;
    auto consider = [&](u32 x) {
      if (x >> pi1 & 1) return;
      if (!ref) {
        S.psi(x, ps);
        for (int c = 0; c < 8; c++) _mm256_store_si256((__m256i *)(py + 32 * c), _mm256_xor_si256(_mm256_load_si256((const __m256i *)(ps + 32 * c)), _mm256_load_si256((const __m256i *)(ps1 + 32 * c))));
        const u8 *z[1] = {zero256};
        M256 zy = eq_any(py, z, 1), zx = eq_any(ps, z, 1);
        if (m_any(m_and(zy, covm)) || m_any(m_and(zx, t1cl))) return; // x+t1 invalid, or the class meets ker psi_p at a t1-closed p
        if (K) {
          M256 cu = m_and(zy, uncm); u32 cv = (u32)(__popcnt64(cu.w[0]) + __popcnt64(cu.w[1]) + __popcnt64(cu.w[2]) + __popcnt64(cu.w[3]));
          if (cv > c1) return;
          if (cv == c1 && K->key(x ^ t1) > kb) return;
        }
      } else {
        if (!S.is_valid(x ^ t1)) return;
        u32 b1[1] = {t1}; if (!comp_direct(b1, 1, x)) return;
        if (K && (!key_ok(x) || !key_ok(x ^ t1))) return;
        S.psi(x, ps);
      }
      L1.push_back(x); l1bits[x >> 6] |= 1ull << (x & 63);
      for (int q : allc) icnt[q][red1[q][ps[q]]]++;
    };
    if (K && !ref) { size_t n = K->prefix(kb); for (size_t i = 0; i < n; i++) consider(K->order[i]); }
    else for (u32 x : S.valid) consider(x);
    std::sort(L1.begin(), L1.end());
    cnt.n1++; cnt.l1 += (long long)L1.size();
    long long best = 1LL << 60; P1 = -1; h1 = 0;
    for (int q : allc) for (unsigned v = 1; v < (1u << S.qdim[q]); v++) if (red1[q][v] == v) { long long c = icnt[q][v]; if (c < best) { best = c; P1 = q; h1 = (u8)v; } }
    if (best == 0) { cnt.d1++; return false; }
    // coordinates at P1: class index = the 4 non-pivot bits of the level-1 class rep
    u8 piv = 0; if (ps1[P1]) { unsigned long pp; _BitScanReverse(&pp, ps1[P1]); piv = (u8)(1u << pp); }
    cpext = (u8)(((1u << S.qdim[P1]) - 1) & ~piv);
    if (__popcnt(cpext) != 4) { fprintf(stderr, "engine: class index width %d\n", __popcnt(cpext)); exit(1); }
    h1i = _pext_u32(h1, cpext);
    struct R { u32 key; u32 comb; };
    std::vector<R> piv5, kern;
    for (int j = 0; j < 25; j++) {
      u32 e = 1u << j; R r{cls(e) | ((e >> pi1 & 1) << 4), e};
      for (auto &pv : piv5) { unsigned long b; _BitScanReverse(&b, pv.key); if (r.key >> b & 1) { r.key ^= pv.key; r.comb ^= pv.comb; } }
      if (r.key) { unsigned long b; _BitScanReverse(&b, r.key); for (auto &pv : piv5) if (pv.key >> b & 1) { pv.key ^= r.key; pv.comb ^= r.comb; } piv5.push_back(r); }
      else kern.push_back(r);
    }
    if (piv5.size() != 5 || kern.size() != 20) { fprintf(stderr, "engine: coordinate ranks %zu %zu\n", piv5.size(), kern.size()); exit(1); }
    for (int e = 0; e < 4; e++) { u32 comb = 0; for (auto &pv : piv5) if (pv.key == (1u << e)) comb = pv.comb; alpha[1u << e] = comb; }
    alpha[0] = 0; for (int w = 1; w < 16; w++) { int lb = w & -w; alpha[w] = alpha[w ^ lb] ^ alpha[lb]; }
    for (int w = 0; w < 16; w++) if (cls(alpha[w]) != (unsigned)w || (alpha[w] >> pi1 & 1)) { fprintf(stderr, "engine: alpha check failed\n"); exit(1); }
    Sub ks; for (auto &r : kern) ks.add(r.comb);
    std::vector<std::pair<int, u32>> kv; for (int i = 0; i < 20; i++) kv.push_back({ks.piv[i], ks.b[i]});
    std::sort(kv.begin(), kv.end());
    Pimask = 0; for (int i = 0; i < 20; i++) { kap[i] = kv[i].second; Pimask |= 1u << kv[i].first; }
    for (u32 z = 0; z < 1024; z++) { u32 a = 0, b = 0; for (int i = 0; i < 10; i++) if (z >> i & 1) { a ^= kap[i]; b ^= kap[10 + i]; } kzlo[z] = a; kzhi[z] = b; }
    for (int i = 0; i < 20; i++) if (_pext_u32(kap[i], Pimask) != (1u << i) || cls(kap[i]) || (kap[i] >> pi1 & 1)) { fprintf(stderr, "engine: kappa check failed\n"); exit(1); }
    for (int i = 0; i < 20; i++) S.psi(kap[i], psk[i]);
    for (int w = 0; w < 16; w++) S.psi(alpha[w], psa[w]);
    if (!ref) {
      if (hpl.empty()) { hpl.resize((size_t)1024 * 256); hph.resize((size_t)1024 * 256); }
      memset(&hpl[0], 0, 256); memset(&hph[0], 0, 256);
      for (u32 z = 1; z < 1024; z++) {
        unsigned long b; _BitScanForward(&b, z);
        const u8 *pl = &hpl[(size_t)(z & (z - 1)) * 256], *ph = &hph[(size_t)(z & (z - 1)) * 256];
        u8 *ol = &hpl[(size_t)z * 256], *oh = &hph[(size_t)z * 256];
        for (int c = 0; c < 8; c++) {
          _mm256_storeu_si256((__m256i *)(ol + 32 * c), _mm256_xor_si256(_mm256_loadu_si256((const __m256i *)(pl + 32 * c)), _mm256_load_si256((const __m256i *)(psk[b] + 32 * c))));
          _mm256_storeu_si256((__m256i *)(oh + 32 * c), _mm256_xor_si256(_mm256_loadu_si256((const __m256i *)(ph + 32 * c)), _mm256_load_si256((const __m256i *)(psk[10 + b] + 32 * c))));
        }
      }
    }
    for (int w = 0; w < 16; w++) { for (u32 z : Z[w]) B[w][z >> 6] &= ~(1ull << (z & 63)); Z[w].clear(); }
    for (u32 x : L1) {
      unsigned w = cls(x); if (!w) { fprintf(stderr, "engine: L1 element of class 0 at P1\n"); cnt.bad++; continue; }
      u32 z = _pext_u32(x ^ alpha[w], Pimask);
      if ((alpha[w] ^ kz(z)) != x) { fprintf(stderr, "engine: z coordinates failed\n"); exit(1); }
      B[w][z >> 6] |= 1ull << (z & 63); Z[w].push_back(z);
    }
    for (int w = 1; w < 16; w++) std::sort(Z[w].begin(), Z[w].end());
    return true;
  }

  // ---------------------------------------------------------------- the search below t1
  struct Kid { u32 u; u32 zu; };
  void run(u32 t) {
    if (!level1(t)) return;
    std::vector<Kid> kids;
    for (u32 z : Z[h1i]) kids.push_back({alpha[h1i] ^ kz(z), z});
    std::sort(kids.begin(), kids.end(), [](const Kid &a, const Kid &b) { return a.u < b.u; });
    if (!focus.empty()) { std::vector<Kid> f; for (auto &k : kids) for (u32 x : focus) if (k.u == x) f.push_back(k); kids = f; }
    if (max2 >= 0 && (int)kids.size() > max2) kids.resize(max2);
    if (ref) { for (auto &k : kids) level2(k.u, k.zu); return; }
    std::stable_sort(kids.begin(), kids.end(), [](const Kid &a, const Kid &b) { return (a.zu & 63) < (b.zu & 63); });
    size_t i = 0;
    while (i < kids.size()) {
      unsigned lo = kids[i].zu & 63; size_t j = i; while (j < kids.size() && (kids[j].zu & 63) == lo) j++;
      for (int w = 1; w < 16; w++) if (w != (int)h1i) xperm_all(B[w].data(), Pm[w].data(), lo);
      for (size_t k = i; k < j; k++) level2(kids[k].u, kids[k].zu);
      i = j;
    }
  }
  static inline __m256i xp256(__m256i v, unsigned lo) {
    if (lo & 1) { __m256i m = _mm256_set1_epi64x(0x5555555555555555LL); v = _mm256_or_si256(_mm256_slli_epi64(_mm256_and_si256(v, m), 1), _mm256_and_si256(_mm256_srli_epi64(v, 1), m)); }
    if (lo & 2) { __m256i m = _mm256_set1_epi64x(0x3333333333333333LL); v = _mm256_or_si256(_mm256_slli_epi64(_mm256_and_si256(v, m), 2), _mm256_and_si256(_mm256_srli_epi64(v, 2), m)); }
    if (lo & 4) { __m256i m = _mm256_set1_epi64x(0x0F0F0F0F0F0F0F0FLL); v = _mm256_or_si256(_mm256_slli_epi64(_mm256_and_si256(v, m), 4), _mm256_and_si256(_mm256_srli_epi64(v, 4), m)); }
    if (lo & 8) { __m256i m = _mm256_set1_epi64x(0x00FF00FF00FF00FFLL); v = _mm256_or_si256(_mm256_slli_epi64(_mm256_and_si256(v, m), 8), _mm256_and_si256(_mm256_srli_epi64(v, 8), m)); }
    if (lo & 16) { __m256i m = _mm256_set1_epi64x(0x0000FFFF0000FFFFLL); v = _mm256_or_si256(_mm256_slli_epi64(_mm256_and_si256(v, m), 16), _mm256_and_si256(_mm256_srli_epi64(v, 16), m)); }
    if (lo & 32) { v = _mm256_or_si256(_mm256_slli_epi64(v, 32), _mm256_srli_epi64(v, 32)); }
    return v;
  }
  static void xperm_all(const u64 *src, u64 *dst, unsigned lo) {
    for (int k = 0; k < (1 << 14); k += 4) _mm256_store_si256((__m256i *)(dst + k), xp256(_mm256_load_si256((const __m256i *)(src + k)), lo));
  }

  // ---------------------------------------------------------------- level 2
  u32 u_ = 0, t1r = 0; int piu = 0; u32 zu_ = 0;
  alignas(32) u8 psu[256], pt1u[256];
  M256 ucl, open2;
  inline u32 canon2(u32 y) const { if (y >> pi1 & 1) y ^= t1r; if (y >> piu & 1) y ^= u_; return y; }
  // packed u-closure: nibble i of word i/16 = psi at the i-th point u closes; forbidden values 0 and psi(t1)
  int cw_n = 0; u64 cwa[16][8]; u64 hl[8][1024], hh[8][1024]; u64 t1p[8], used[8];
  void closure_setup(const std::vector<int> &pts) {
    int m = (int)pts.size(); cw_n = (m + 15) / 16; if (cw_n > 8) { fprintf(stderr, "engine: %d points closed by u\n", m); exit(1); }
    for (int wd = 0; wd < cw_n; wd++) { t1p[wd] = 0; used[wd] = 0; }
    for (int i = 0; i < m; i++) { t1p[i / 16] |= (u64)ps1[pts[i]] << (4 * (i % 16)); used[i / 16] |= 0x1ull << (4 * (i % 16)); }
    u64 kbv[20][8];
    for (int b = 0; b < 20; b++) { for (int wd = 0; wd < cw_n; wd++) kbv[b][wd] = 0; for (int i = 0; i < m; i++) kbv[b][i / 16] |= (u64)psk[b][pts[i]] << (4 * (i % 16)); }
    for (int w = 1; w < 16; w++) { for (int wd = 0; wd < cw_n; wd++) cwa[w][wd] = 0; for (int i = 0; i < m; i++) cwa[w][i / 16] |= (u64)psa[w][pts[i]] << (4 * (i % 16)); }
    for (int wd = 0; wd < cw_n; wd++) {
      hl[wd][0] = hh[wd][0] = 0;
      for (u32 z = 1; z < 1024; z++) { unsigned long b; _BitScanForward(&b, z); hl[wd][z] = hl[wd][z & (z - 1)] ^ kbv[b][wd]; hh[wd][z] = hh[wd][z & (z - 1)] ^ kbv[10 + b][wd]; }
    }
  }
  static inline u64 zero_nibbles(u64 y) { u64 t = y | (y >> 1); t |= t >> 2; return ~t & 0x1111111111111111ull; }
  inline bool closure_ok(unsigned w, u32 z) const {
    for (int wd = 0; wd < cw_n; wd++) {
      u64 v = cwa[w][wd] ^ hl[wd][z & 1023] ^ hh[wd][z >> 10];
      if ((zero_nibbles(v) | zero_nibbles(v ^ t1p[wd])) & used[wd]) return false;
    }
    return true;
  }
  // members of class w (P1, level 1) whose partner x + u is in class w ^ h1i: an AND of B[w] with Pm[w ^ h1i] (B
  // permuted by zu's low 6 bits, the word index by its high bits)
  template <class F> void pair_scan(unsigned w, F f, u32 step = 4) const {
    const u64 *A = B[w].data(), *Q = Pm[w ^ h1i].data(); u32 hi = zu_ >> 6, hb = hi & ~3u, hm = hi & 3u;
    for (u32 k = 0; k < (1u << 14); k += step) {
      __m256i a = _mm256_load_si256((const __m256i *)(A + k)), b = _mm256_load_si256((const __m256i *)(Q + (k ^ hb)));
      switch (hm) { case 1: b = _mm256_permute4x64_epi64(b, 0xB1); break; case 2: b = _mm256_permute4x64_epi64(b, 0x4E); break; case 3: b = _mm256_permute4x64_epi64(b, 0x1B); break; default: break; }
      __m256i r = _mm256_and_si256(a, b);
      if (_mm256_testz_si256(r, r)) continue;
      alignas(32) u64 rw[4]; _mm256_store_si256((__m256i *)rw, r);
      f(k, rw);
    }
  }
  long long pair_count(unsigned w) const {
    long long n = 0;
    pair_scan(w, [&](u32, const u64 *rw) { n += (long long)(__popcnt64(rw[0]) + __popcnt64(rw[1]) + __popcnt64(rw[2]) + __popcnt64(rw[3])); }, 32);
    return n;
  }
  void pair_list(unsigned w, std::vector<u32> &out, std::vector<u32> *zs = nullptr) const {
    out.clear(); if (zs) zs->clear();
    pair_scan(w, [&](u32 k, const u64 *rw) {
      for (int l = 0; l < 4; l++) for (u64 bits = rw[l]; bits; bits &= bits - 1) {
        unsigned long tz; _BitScanForward64(&tz, bits); u32 z = ((k + l) << 6) | (u32)tz;
        if (closure_ok(w, z)) { out.push_back(canon2(alpha[w] ^ kz(z))); if (zs) zs->push_back(z); }
      }
    });
  }
  // reference versions
  long long pair_count_ref(unsigned w) const {
    long long n = 0; u32 b1[1] = {t1};
    for (u32 x : L1) if (cls(x) == w) {
      u32 z = _pext_u32(x ^ alpha[w], Pimask); if ((z >> 8) % 8) continue;
      u32 y = canon1(x ^ u_); if (S.is_valid(y) && S.is_valid(y ^ t1) && comp_direct(b1, 1, y) && key_ok(y) && key_ok(y ^ t1)) n++;
    }
    return n;
  }
  void pair_list_ref(unsigned w, std::vector<u32> &out) const {
    out.clear(); u32 b2[2] = {t1, u_};
    for (u32 x : L1) if (cls(x) == w) { u32 y = canon1(x ^ u_); if (key_ok(y) && key_ok(y ^ t1) && comp_direct(b2, 2, x)) out.push_back(canon2(x)); }
    std::sort(out.begin(), out.end());
  }

  std::vector<u32> Vl, Al, Alz; unsigned wB = 0;
  int nwA = 0; std::vector<u64> tbA; std::vector<u64> accA;
  // is the class r (canonical mod <t1,u>) in the exact list of the pair {wB, wB ^ h1}?
  inline bool in_pairB(u32 r) const {
    unsigned c = cls(r); u32 y;
    if (c == wB) y = r; else if (c == (wB ^ h1i)) y = r ^ u_; else return false;
    u32 z = _pext_u32(y ^ alpha[wB], Pimask);
    if (!(B[wB][z >> 6] >> (z & 63) & 1)) return false;
    u32 z2 = z ^ zu_; if (!(B[wB ^ h1i][z2 >> 6] >> (z2 & 63) & 1)) return false;
    return closure_ok(wB, z);
  }
  void level2(u32 u, u32 zu) {
    cnt.n2++;
    u64 c0 = TSC();
    u_ = u; zu_ = zu; unsigned long p; _BitScanReverse(&p, u); piu = (int)p;
    t1r = (t1 >> piu & 1) ? t1 ^ u : t1;
    S.psi(u, psu);
    for (int c = 0; c < 8; c++) _mm256_store_si256((__m256i *)(pt1u + 32 * c), _mm256_xor_si256(_mm256_load_si256((const __m256i *)(ps1 + 32 * c)), _mm256_load_si256((const __m256i *)(psu + 32 * c))));
    { const u8 *z[2] = {zero256, ps1}; ucl = m_and(eq_any(psu, z, 2), open1); for (int i = 0; i < 4; i++) open2.w[i] = open1.w[i] & ~ucl.w[i]; }
    std::vector<int> upts; for (int i = 0; i < 4; i++) for (u64 b = ucl.w[i]; b; b &= b - 1) { unsigned long tz; _BitScanForward64(&tz, b); upts.push_back(64 * i + (int)tz); }
    if (!ref) closure_setup(upts);
    u64 c1 = TSC(); tsc[5] += c1 - c0;
    unsigned pw[7]; int np = 0; for (unsigned w = 1; w < 16; w++) if (w != h1i && w < (w ^ h1i)) pw[np++] = w;
    long long pre[7];
    for (int i = 0; i < np; i++) pre[i] = ref ? pair_count_ref(pw[i]) : pair_count(pw[i]);
    u64 c2t = TSC(); tsc[6] += c2t - c1;
    int bi = 0; for (int i = 1; i < np; i++) if (pre[i] < pre[bi]) bi = i;
    int mate[7]; for (int i = 0; i < np; i++) { mate[i] = -1; if (i == bi) continue; unsigned t = pw[i] ^ pw[bi]; for (int j = 0; j < np; j++) if (pw[j] == t || pw[j] == (t ^ h1i)) mate[i] = j; }
    int m0a = -1, m0b = -1; long long m0v = 1LL << 60;
    for (int i = 0; i < np; i++) if (i != bi && mate[i] > i) { long long v = std::min(pre[i], pre[mate[i]]); if (v < m0v) { m0v = v; m0a = i; m0b = mate[i]; } }
    if (m0a < 0) { fprintf(stderr, "engine: no matching\n"); cnt.bad++; return; }
    if (pre[m0b] < pre[m0a] || (pre[m0b] == pre[m0a] && pw[m0b] < pw[m0a])) std::swap(m0a, m0b);
    if (ref) { pair_list_ref(pw[bi], Vl); pair_list_ref(pw[m0a], Al); }
    else { pair_list(pw[bi], Vl); pair_list(pw[m0a], Al, &Alz); }
    u64 c3 = TSC(); tsc[7] += c3 - c2t;
    if (Vl.empty() || Al.empty()) { cnt.d2++; tsc[2] += TSC() - c0; return; }
    wB = pw[m0b];
    u64 c4 = TSC();
    if (!ref) {
      // for each open point p (open at T_2), the members x of A whose class mod T_2 would close p
      // (psi_p(x) in psi_p(<t1,u>)): a bitset over A's indices; v's closure test becomes disjointness
      nwA = (int)((Al.size() + 63) / 64);
      tbA.assign((size_t)256 * nwA, 0);
      const u8 *mv[4] = {zero256, ps1, psu, pt1u}; alignas(32) u8 px[256];
      unsigned wa = pw[m0a];
      for (size_t i = 0; i < Al.size(); i++) {
        psi_z(wa, Alz[i], px); // a member of the class (closing points are the same for every member)
        M256 c2 = m_and(eq_any(px, mv, 4), open2);
        for (int wq = 0; wq < 4; wq++) for (u64 b = c2.w[wq]; b; b &= b - 1) { unsigned long tz; _BitScanForward64(&tz, b); tbA[(size_t)(64 * wq + tz) * nwA + (i >> 6)] |= 1ull << (i & 63); }
      }
    }
    tsc[1] += TSC() - c4;
    tsc[2] += TSC() - c0;
    std::vector<u32> kids = Vl;
    for (u32 v : kids) level3(v);
  }

  // ---------------------------------------------------------------- level 3
  std::vector<u32> W3;
  void level3(u32 v) {
    cnt.n3++;
    u64 c0 = TSC();
    W3.clear();
    if (!ref) {
      alignas(32) u8 psv[256];
      S.psi(v, psv);
      const u8 *mv[4] = {zero256, ps1, psu, pt1u};
      M256 vcl = m_and(eq_any(psv, mv, 4), open2);   // the points v closes, with M_p = psi_p(<t1,u>)
      // candidates: members of A whose class closes none of them (disjoint cover sets), then x + v in A'
      accA.assign(nwA, 0);
      for (int wq = 0; wq < 4; wq++) for (u64 b = vcl.w[wq]; b; b &= b - 1) {
        unsigned long tz; _BitScanForward64(&tz, b); const u64 *row = &tbA[(size_t)(64 * wq + tz) * nwA];
        for (int i = 0; i < nwA; i++) accA[i] |= row[i];
      }
      size_t n = Al.size();
      for (int i = 0; i < nwA; i++) {
        u64 free_ = ~accA[i]; if (i == nwA - 1 && (n & 63)) free_ &= (1ull << (n & 63)) - 1;
        for (; free_; free_ &= free_ - 1) {
          unsigned long tz; _BitScanForward64(&tz, free_); size_t k = 64 * (size_t)i + tz;
          u32 x = Al[k]; if (in_pairB(x ^ v)) W3.push_back(x);
        }
      }
    } else {
      u32 b3[3] = {t1, u_, v};
      for (u32 x : Al) {
        u32 y = x ^ v; // the other half of the class x + T_3: its four members must meet the key bound too
        if (K && (!key_ok(y) || !key_ok(y ^ t1) || !key_ok(y ^ u_) || !key_ok(y ^ u_ ^ t1))) continue;
        if (comp_direct(b3, 3, x)) W3.push_back(x);
      }
    }
    tsc[3] += TSC() - c0;
    if (W3.empty()) { cnt.d3++; return; }
    std::vector<u32> kids = W3;
    for (u32 w : kids) level4(v, w);
  }

  // ---------------------------------------------------------------- level 4
  void level4(u32 v, u32 w) {
    cnt.n4++;
    u64 c0 = TSC();
    u32 bs[4] = {t1, u_, v, w};
    alignas(32) u8 pb[4][256]; for (int i = 0; i < 4; i++) S.psi(bs[i], pb[i]);
    u32 rr[26]; int rk = 0; int rpiv[26];
    bool incons = false;
    for (int q = 0; q < 255 && !incons; q++) {
      QSub m; for (int i = 0; i < 4; i++) m.add(pb[i][q]);
      int qd = S.qdim[q];
      if (q < S.ncov) { if (m.k != 4) { cnt.bad++; fprintf(stderr, "engine: covered point not injective at level 4\n"); tsc[4] += TSC() - c0; return; } }
      else { if (m.k < 3) { cnt.bad++; fprintf(stderr, "engine: uncovered point closed twice at level 4\n"); tsc[4] += TSC() - c0; return; } if (m.k == 4) continue; }
      unsigned om = 0;
      for (unsigned c = 1; c < (1u << qd); c++) { bool z = true; for (int i = 0; i < m.k; i++) if (par8(c & m.b[i])) { z = false; break; } if (z) { om = c; break; } }
      u32 row = rowtab[q][om] | (1u << 25);
      for (int i = 0; i < rk; i++) if (row >> rpiv[i] & 1) row ^= rr[i];
      if (!(row & ((1u << 25) - 1))) { if (row >> 25) incons = true; continue; }
      unsigned long pp; _BitScanReverse(&pp, row & ((1u << 25) - 1));
      for (int i = 0; i < rk; i++) if (rr[i] >> pp & 1) rr[i] ^= row;
      rr[rk] = row; rpiv[rk] = (int)pp; rk++;
    }
    if (incons) { cnt.d4++; tsc[4] += TSC() - c0; return; }
    u32 y0 = 0; for (int i = 0; i < rk; i++) if (rr[i] >> 25) y0 |= 1u << rpiv[i];
    u32 pivm = 0; for (int i = 0; i < rk; i++) pivm |= 1u << rpiv[i];
    std::vector<u32> nb;
    for (int f = 0; f < 25; f++) if (!(pivm >> f & 1)) { u32 vv = 1u << f; for (int i = 0; i < rk; i++) if (rr[i] >> f & 1) vv |= 1u << rpiv[i]; nb.push_back(vv); }
    for (int i = 0; i < 4; i++) for (int r = 0; r < rk; r++) if (__popcnt(rr[r] & bs[i] & ((1u << 25) - 1)) & 1) { cnt.bad++; fprintf(stderr, "engine: T_4 outside the null space\n"); return; }
    Sub t4; for (int i = 0; i < 4; i++) t4.add(bs[i]);
    if (t4.k != 4) { cnt.bad++; fprintf(stderr, "engine: T_4 not 4-dim\n"); return; }
    Sub ext = t4; std::vector<u32> comp; for (u32 vv : nb) if (ext.add(vv)) comp.push_back(vv);
    for (unsigned m = 0; m < (1u << comp.size()); m++) {
      u32 y = y0; for (size_t i = 0; i < comp.size(); i++) if (m >> i & 1) y ^= comp[i];
      Found F; for (int i = 0; i < 4; i++) F.tb[i] = bs[i]; F.tb[4] = y;
      bool apn = false; bool part = check_s8(S, F.tb, F.ranks, F.n4, apn);
      if (!part || !apn) { cnt.bad++; fprintf(stderr, "engine: solution fails the check (partition %d, lut %d)\n", part, apn); continue; }
      cnt.sols++; found.push_back(F);
    }
    tsc[4] += TSC() - c0;
  }
};
