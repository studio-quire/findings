// r3b_engine.h -- search B's engine below the first level (Claude Opus 5.5, 2026-11-26).
//
// Setting (r3-check.md sections 1 and 4). S8 = S + T with T a 5-dim subspace of U = Alt(8)/S. For a point p, psi_p
// maps U onto Q_p (dim 5 if p is covered by S, 4 if not), and S8 is APN iff psi_p is injective on T at every covered
// p and dim(T n ker psi_p) = 1 at every uncovered p. At a node T_k (dim k), a point is "closed" if it is covered, or
// uncovered with T_k n ker psi_p = 1-dim; for a closed point, T/T_k maps bijectively onto Q_p / psi_p(T_k), so each
// nonzero class of that quotient (an "item") is hit by exactly one class of T/T_k. A class x of U/T_k is compatible
// with T_k iff psi_p(x) is outside M_p = psi_p(T_k) at every closed p (then T_k + <x> keeps every condition).
//
// The engine, below a first-level coset t1:
//   level 1: all compatible classes L1 of U/<t1>; items counted at every closed point; branch on the smallest item
//            (point P1, class h1): children u. A second point P2 (the closed point other than P1 whose smallest item
//            is smallest) is set up with coordinates: its 15 items are cosets of one 20-dim subspace, z-coordinates,
//            one bitmap per item.
//   level 2: node <t1,u>. The items at P2 are the 7 pairs {w, w+c} (c = class of u at P2); the compatible classes in a
//            pair are x in item w with x+u in item w+c (a bitmap AND, shifted by u's coordinates) and passing the
//            points u closes. Any empty pair: the node dies. Branch on the smallest pair: children v.
//   level 3: node <t1,u,v>. The 6 other pairs match up into 3 (pair class a with a + class of v); each must keep a
//            compatible class x with x + v in its partner. First a test without the points v closes (a superset: if
//            it is empty so is the exact list), then the exact lists; branch on the smallest: children w.
//   level 4: node T_4 = <t1,u,v,w>: the last vector y solves a linear system, one equation per closed point
//            (omega_p(psi_p(y)) = 1, omega_p the functional of Q_p vanishing on psi_p(T_4)); every solution is checked
//            from scratch (radicals partition V \ 0, lookup table APN by direct evaluation).
// Every solution containing t1 is reached: at each level the branch is over all compatible classes hitting one item,
// and each solution has exactly one class of T/T_k there.
#pragma once
#include "r3b_space.h"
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
  long long d2 = 0, d3s = 0, d3 = 0, d4 = 0;    // deaths: level 2, level 3 by the superset test, level 3 exact, level 4
  long long sols = 0, bad = 0;                  // solutions checked APN; inconsistencies (must stay 0)
  long long l1 = 0;                             // |L1|
  void add(const Counts &o) { n1 += o.n1; n2 += o.n2; n3 += o.n3; n4 += o.n4; d2 += o.d2; d3s += o.d3s; d3 += o.d3; d4 += o.d4; sols += o.sols; bad += o.bad; l1 += o.l1; }
};
struct Found { u32 tb[5]; int n4, ranks[9]; };

// small open-addressing set of u32 (keys nonzero), for level-2 lists
struct HSet {
  std::vector<u32> t; u32 mask = 0;
  void init(size_t n) { size_t c = 16; while (c < 2 * n + 8) c <<= 1; if (t.size() < c) t.resize(c); mask = (u32)c - 1; std::fill(t.begin(), t.begin() + c, 0u); }
  static inline u32 h(u32 x) { return (x * 0x9E3779B1u) >> 7; }
  void insert(u32 x) { u32 i = h(x) & mask; while (t[i] && t[i] != x) i = (i + 1) & mask; t[i] = x; }
  bool has(u32 x) const { u32 i = h(x) & mask; while (t[i]) { if (t[i] == x) return true; i = (i + 1) & mask; } return false; }
};

// check an S8 from scratch: radicals of the 255 nonzero forms partition V \ 0; the lookup table is APN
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
  // lookup table: F(x) = sum_{i<j} x_i x_j beta_ij, bit k of beta_ij = form k at (i,j)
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

struct Engine {
  const Space &S;
  bool ref = false;          // reference mode: every list by a full scan with direct compatibility checks
  // equation rows: rowtab[pos][omega] = 25-bit coefficient vector of y -> omega . psi_pos(y)
  std::vector<std::array<u32, 32>> rowtab;
  // level 1
  u32 t1 = 0; int pi1 = 0; alignas(32) u8 ps1[256];
  std::vector<u64> l1bits; std::vector<u32> L1; std::vector<u8> L1cls2; // class at P2 of each L1 element
  int closed1[256]; u8 red1[256][32];  // class rep at level 1 (reduction by psi_p(t1) for covered/open points)
  int P1 = -1, P2 = -1; u8 h1 = 0;
  // P2 coordinates
  u8 c2pext = 0;            // mask of the 4 non-pivot bits of the level-1 class rep at P2
  u32 alpha[16]; u32 kap[20]; u32 Pimask = 0; u32 kzlo[1024], kzhi[1024];
  std::vector<u64> B[16];   // item bitmaps over z (2^20 bits)
  std::vector<u32> Z[16];   // item members' z, increasing
  // scratch
  std::vector<u32> list2[16]; HSet hs2[16];
  std::vector<u32> list3[3];
  std::vector<Found> found;
  Counts cnt;

  Engine(const Space &s) : S(s) {
    rowtab.resize(256);
    for (int p = 0; p < 255; p++) for (unsigned w = 0; w < 32; w++) {
      u32 r = 0; for (int j = 0; j < 25; j++) if (par8(S.psib[j][p] & w)) r |= 1u << j; rowtab[p][w] = r;
    }
    for (int w = 0; w < 16; w++) { B[w].assign(1u << 14, 0); }
    l1bits.assign((1u << 25) / 64, 0);
  }
  inline bool inL1(u32 x) const { return l1bits[x >> 6] >> (x & 63) & 1; }
  inline u32 canon1(u32 x) const { return (x >> pi1 & 1) ? x ^ t1 : x; }
  inline unsigned cls2(u32 x) const { return _pext_u32(red1[P2][S.psi1(x, P2)], c2pext); } // linear U -> F_2^4
  inline u32 kz(u32 z) const { return kzlo[z & 1023] ^ kzhi[z >> 10]; }

  // ---------------------------------------------------------------- level 1
  bool level1(u32 t) {
    t1 = t; unsigned long p; _BitScanReverse(&p, t1); pi1 = (int)p;
    S.psi(t1, ps1);
    for (int q = 0; q < 255; q++) {
      closed1[q] = q < S.ncov || ps1[q] == 0;
      QSub m; if (ps1[q]) m.add(ps1[q]);
      for (unsigned v = 0; v < 32; v++) red1[q][v] = m.reduce((u8)v);
    }
    // L1
    for (u32 x : L1) l1bits[x >> 6] &= ~(1ull << (x & 63));
    L1.clear();
    std::vector<int> cpts; for (int q = S.ncov; q < 255; q++) if (closed1[q]) cpts.push_back(q);
    std::vector<int> allc; for (int q = 0; q < 255; q++) if (closed1[q]) allc.push_back(q);
    static thread_local std::vector<std::array<int, 32>> icnt; icnt.assign(256, {});
    alignas(32) u8 ps[256];
    for (u32 x : S.valid) {
      if (x >> pi1 & 1) continue;
      if (!S.is_valid(x ^ t1)) continue;
      S.psi(x, ps);
      bool ok = true; for (int q : cpts) if (!ps[q]) { ok = false; break; }
      if (!ok) continue;
      L1.push_back(x); l1bits[x >> 6] |= 1ull << (x & 63);
      for (int q : allc) icnt[q][red1[q][ps[q]]]++;
    }
    cnt.n1++; cnt.l1 += (long long)L1.size();
    // smallest item, and the second point
    long long best = 1LL << 60; P1 = -1; h1 = 0;
    long long pbest[256];
    for (int q : allc) {
      pbest[q] = 1LL << 60;
      for (unsigned v = 1; v < 32; v++) if (red1[q][v] == v && (int)v < (1 << S.qdim[q])) {
        long long c = icnt[q][v]; pbest[q] = std::min(pbest[q], c);
        if (c < best) { best = c; P1 = q; h1 = (u8)v; }
      }
    }
    if (best == 0) return false; // an item with no candidate: no solution contains t1
    P2 = -1; long long b2 = 1LL << 60;
    for (int q : allc) if (q != P1 && pbest[q] < b2) { b2 = pbest[q]; P2 = q; }
    // P2's coordinates: class rep at level 1 is red1[P2][.]; the non-pivot bits index the 16 classes
    {
      u8 piv = 0; if (ps1[P2]) { unsigned long pp; _BitScanReverse(&pp, ps1[P2]); piv = (u8)(1u << pp); }
      u8 full = (u8)((1u << S.qdim[P2]) - 1); c2pext = (u8)(full & ~piv);
      if (__popcnt(c2pext) != 4) { fprintf(stderr, "engine: P2 index width %d\n", __popcnt(c2pext)); exit(1); }
    }
    // linear algebra on the basis e_j: cls2(e_j) (4 bits) and bit pi1 -> find alpha_e (class e, pi1 clear), kappa
    {
      // rows: for each j, a 30-bit vector [cls2(e_j) (4) | bit pi1 (1)] and the combination (25 bits)
      struct R { u32 key; u32 comb; };
      std::vector<R> rows; for (int j = 0; j < 25; j++) { u32 e = 1u << j; u32 key = cls2(e) | ((e >> pi1 & 1) << 4); rows.push_back({key, e}); }
      // eliminate on the 5 key bits
      std::vector<R> piv5; std::vector<R> kern;
      for (auto r : rows) {
        for (auto &pv : piv5) { unsigned long b; _BitScanReverse(&b, pv.key); if (r.key >> b & 1) { r.key ^= pv.key; r.comb ^= pv.comb; } }
        if (r.key) { unsigned long b; _BitScanReverse(&b, r.key); for (auto &pv : piv5) if (pv.key >> b & 1) { pv.key ^= r.key; pv.comb ^= r.comb; } piv5.push_back(r); }
        else kern.push_back(r);
      }
      if (piv5.size() != 5 || kern.size() != 20) { fprintf(stderr, "engine: P2 setup ranks %zu %zu\n", piv5.size(), kern.size()); exit(1); }
      // alpha_e: combination with key = e (class e, pi1 bit 0)
      for (int e = 0; e < 4; e++) {
        u32 comb = 0; for (auto &pv : piv5) { unsigned long b; _BitScanReverse(&b, pv.key); if ((int)b == e) comb = pv.comb; }
        // piv5 rows are reduced, each with a single key bit
        alpha[1u << e] = comb;
      }
      alpha[0] = 0; for (int w = 1; w < 16; w++) { int lb = w & -w; alpha[w] = alpha[w ^ lb] ^ alpha[lb]; }
      for (int w = 0; w < 16; w++) if (cls2(alpha[w]) != (unsigned)w || (alpha[w] >> pi1 & 1)) { fprintf(stderr, "engine: alpha check failed\n"); exit(1); }
      // kappa: kernel in reduced echelon form on highest bits
      Sub ks; for (auto &r : kern) ks.add(r.comb);
      if (ks.k != 20) { fprintf(stderr, "engine: kappa rank %d\n", ks.k); exit(1); }
      std::vector<std::pair<int, u32>> kv; for (int i = 0; i < 20; i++) kv.push_back({ks.piv[i], ks.b[i]});
      std::sort(kv.begin(), kv.end());
      Pimask = 0; for (int i = 0; i < 20; i++) { kap[i] = kv[i].second; Pimask |= 1u << kv[i].first; }
      for (u32 z = 0; z < 1024; z++) { u32 a = 0, b = 0; for (int i = 0; i < 10; i++) if (z >> i & 1) { a ^= kap[i]; b ^= kap[10 + i]; } kzlo[z] = a; kzhi[z] = b; }
      for (int i = 0; i < 20; i++) if (_pext_u32(kap[i], Pimask) != (1u << i) || cls2(kap[i]) || (kap[i] >> pi1 & 1)) {
        fprintf(stderr, "engine: kappa check failed at %d: kap %07x pext %05x cls2 %u pi1bit %u Pimask %07x\n", i, kap[i], _pext_u32(kap[i], Pimask), cls2(kap[i]), kap[i] >> pi1 & 1, Pimask); exit(1); }
    }
    // item bitmaps at P2
    for (int w = 0; w < 16; w++) { for (u32 z : Z[w]) B[w][z >> 6] &= ~(1ull << (z & 63)); Z[w].clear(); }
    L1cls2.resize(L1.size());
    for (size_t i = 0; i < L1.size(); i++) {
      u32 x = L1[i]; unsigned w = cls2(x); L1cls2[i] = (u8)w;
      if (!w) { fprintf(stderr, "engine: L1 element in class 0 at P2\n"); cnt.bad++; continue; }
      u32 z = _pext_u32(x ^ alpha[w], Pimask);
      if ((alpha[w] ^ kz(z)) != x) { fprintf(stderr, "engine: z coordinates failed\n"); exit(1); }
      B[w][z >> 6] |= 1ull << (z & 63); Z[w].push_back(z);
    }
    for (int w = 1; w < 16; w++) std::sort(Z[w].begin(), Z[w].end());
    return true;
  }

  // ---------------------------------------------------------------- the search below t1
  struct Kid { u32 u; u32 zu; u8 c; };
  std::vector<u64> Pm[16];                  // B[w] with bit j moved to j ^ lo (one lo group at a time)
  void run(u32 t) {
    if (!level1(t)) return;
    alignas(32) u8 ps[256];
    std::vector<Kid> kids;
    for (u32 x : L1) {
      S.psi(x, ps); if (red1[P1][ps[P1]] != h1) continue;
      unsigned c = cls2(x); kids.push_back({x, _pext_u32(x ^ alpha[c], Pimask), (u8)c});
    }
    if (ref) { for (auto &k : kids) level2(k.u, k.c, k.zu); return; }
    std::stable_sort(kids.begin(), kids.end(), [](const Kid &a, const Kid &b) { return (a.zu & 63) < (b.zu & 63); });
    if (Pm[1].empty()) for (int w = 0; w < 16; w++) Pm[w].assign(1u << 14, 0);
    size_t i = 0;
    while (i < kids.size()) {
      unsigned lo = kids[i].zu & 63; size_t j = i; while (j < kids.size() && (kids[j].zu & 63) == lo) j++;
      for (int w = 1; w < 16; w++) xperm_all(B[w].data(), Pm[w].data(), lo);
      for (size_t k = i; k < j; k++) level2(kids[k].u, kids[k].c, kids[k].zu);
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

  // level-2 state
  u32 u_ = 0, t1r = 0; int piu = 0; unsigned c_ = 0;
  std::vector<int> ucl; // points closed by u (uncovered, open at T_1): forbidden values {0, psi(t1)}
  inline u32 canon2(u32 y) const { if (y >> pi1 & 1) y ^= t1r; if (y >> piu & 1) y ^= u_; return y; }
  bool comp_direct(const u32 *basis, int k, u32 x) const { // reference: x compatible with span(basis[0..k-1])
    alignas(32) u8 pb[5][256], px[256];
    for (int i = 0; i < k; i++) S.psi(basis[i], pb[i]);
    S.psi(x, px);
    for (int q = 0; q < 255; q++) {
      QSub m; for (int i = 0; i < k; i++) m.add(pb[i][q]);
      bool closed = q < S.ncov || m.k < k;
      if (q >= S.ncov && m.k < k - 1) return false; // closed twice already: the node itself is bad
      if (closed && m.reduce(px[q]) == 0) return false;
    }
    return true;
  }
  // packed closure test at the points u closes: nibble i of word i/16 = psi at ucl[i]
  int cw_n = 0; u64 cwa[16][8]; u64 hl[8][1024], hh[8][1024]; u64 t1p[8], used[8];
  void closure_setup() {
    int m = (int)ucl.size(); cw_n = (m + 15) / 16; if (cw_n > 8) { fprintf(stderr, "engine: %d points closed by u\n", m); exit(1); }
    for (int wd = 0; wd < cw_n; wd++) { t1p[wd] = 0; used[wd] = 0; }
    for (int i = 0; i < m; i++) { t1p[i / 16] |= (u64)ps1[ucl[i]] << (4 * (i % 16)); used[i / 16] |= 0x1ull << (4 * (i % 16)); }
    u64 kb[20][8];
    for (int b = 0; b < 20; b++) { for (int wd = 0; wd < cw_n; wd++) kb[b][wd] = 0; for (int i = 0; i < m; i++) kb[b][i / 16] |= (u64)S.psi1(kap[b], ucl[i]) << (4 * (i % 16)); }
    for (int w = 1; w < 16; w++) { for (int wd = 0; wd < cw_n; wd++) cwa[w][wd] = 0; for (int i = 0; i < m; i++) cwa[w][i / 16] |= (u64)S.psi1(alpha[w], ucl[i]) << (4 * (i % 16)); }
    for (int wd = 0; wd < cw_n; wd++) {
      hl[wd][0] = hh[wd][0] = 0;
      for (u32 z = 1; z < 1024; z++) { unsigned long b; _BitScanForward(&b, z); hl[wd][z] = hl[wd][z & (z - 1)] ^ kb[b][wd]; hh[wd][z] = hh[wd][z & (z - 1)] ^ kb[10 + b][wd]; }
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

  void level2(u32 u, unsigned c, u32 zu) {
    cnt.n2++;
    u_ = u; unsigned long p; _BitScanReverse(&p, u); piu = (int)p;
    t1r = (t1 >> piu & 1) ? t1 ^ u : t1;
    c_ = c;
    alignas(32) u8 psu[256]; S.psi(u, psu);
    ucl.clear();
    for (int q = S.ncov; q < 255; q++) if (!closed1[q] && (psu[q] == 0 || psu[q] == ps1[q])) ucl.push_back(q);
    if (!ref) closure_setup();
    // the 7 pairs at P2: representative class w < w ^ c_
    int pw[7], np = 0;
    for (unsigned w = 1; w < 16; w++) if (w != c_ && w < (w ^ c_)) pw[np++] = (int)w;
    size_t minsz = SIZE_MAX; int minp = -1;
    u32 hi = zu >> 6;
    for (int i = 0; i < np; i++) {
      unsigned w = pw[i], w2 = w ^ c_;
      list2[i].clear();
      if (!ref) {
        // members z of item w with z ^ zu in item w2 (AND of B[w] with the shifted Pm[w2]), then the points u closes
        const u64 *A = B[w].data(), *Q = Pm[w2].data(); u32 hb = hi & ~3u, hm = hi & 3u;
        for (u32 k = 0; k < (1u << 14); k += 4) {
          __m256i a = _mm256_load_si256((const __m256i *)(A + k));
          __m256i b = _mm256_load_si256((const __m256i *)(Q + (k ^ hb)));
          switch (hm) { case 1: b = _mm256_permute4x64_epi64(b, 0xB1); break; case 2: b = _mm256_permute4x64_epi64(b, 0x4E); break; case 3: b = _mm256_permute4x64_epi64(b, 0x1B); break; default: break; }
          __m256i r = _mm256_and_si256(a, b);
          if (_mm256_testz_si256(r, r)) continue;
          alignas(32) u64 rw[4]; _mm256_store_si256((__m256i *)rw, r);
          for (int l = 0; l < 4; l++) {
            u64 bits = rw[l];
            while (bits) {
              unsigned long tz; _BitScanForward64(&tz, bits); bits &= bits - 1;
              u32 z = ((k + l) << 6) | (u32)tz;
              if (!closure_ok(w, z)) continue;
              list2[i].push_back(canon2(alpha[w] ^ kz(z)));
            }
          }
        }
      } else {
        u32 bs[2] = {t1, u};
        for (size_t k = 0; k < L1.size(); k++) if (L1cls2[k] == w) { u32 x = L1[k]; if (comp_direct(bs, 2, x)) list2[i].push_back(canon2(x)); }
      }
      if (list2[i].empty()) { cnt.d2++; return; }
      if (list2[i].size() < minsz) { minsz = list2[i].size(); minp = i; }
    }
    // level 3: children v in pair minp; the other pairs match by class: wbar + vbar
    unsigned wb = pw[minp];
    int mate[7]; for (int i = 0; i < np; i++) mate[i] = -1;
    for (int i = 0; i < np; i++) if (i != minp) { unsigned t = pw[i] ^ wb; for (int j = 0; j < np; j++) if (pw[j] == (int)t || pw[j] == (int)(t ^ c_)) mate[i] = j; }
    int ma[3], mb[3], nm = 0;
    for (int i = 0; i < np; i++) if (i != minp && mate[i] > i) { ma[nm] = i; mb[nm] = mate[i]; nm++; }
    if (nm != 3) { fprintf(stderr, "engine: pair matching %d\n", nm); cnt.bad++; return; }
    for (int a = 0; a < 3; a++) for (int b = a + 1; b < 3; b++) {
      size_t sa = std::min(list2[ma[a]].size(), list2[mb[a]].size()), sb = std::min(list2[ma[b]].size(), list2[mb[b]].size());
      if (sb < sa) { std::swap(ma[a], ma[b]); std::swap(mb[a], mb[b]); }
    }
    for (int a = 0; a < 3; a++) if (list2[ma[a]].size() > list2[mb[a]].size()) std::swap(ma[a], mb[a]);
    for (int a = 0; a < 3; a++) { hs2[mb[a]].init(list2[mb[a]].size()); for (u32 x : list2[mb[a]]) hs2[mb[a]].insert(x); }
    if (!ref) {
      // 16-bit projection of canonical classes (bits off the pivots pi1, piu), a bitmap per probed list
      pmask = 0; for (int b = 0, n = 0; b < 25 && n < 16; b++) if (b != pi1 && b != piu) { pmask |= 1u << b; n++; }
      for (int a = 0; a < 3; a++) {
        memset(pbm[a], 0, sizeof pbm[a]); for (u32 x : list2[mb[a]]) { u32 pp = _pext_u32(x, pmask); pbm[a][pp >> 6] |= 1ull << (pp & 63); }
        pj[a].resize(list2[ma[a]].size()); for (size_t k = 0; k < list2[ma[a]].size(); k++) pj[a][k] = (u16)_pext_u32(list2[ma[a]][k], pmask);
      }
    }
    std::vector<u32> kids = list2[minp];
    for (u32 v : kids) level3(v, ma, mb);
  }
  u32 pmask = 0; u64 pbm[3][1024]; std::vector<u16> pj[3];

  void level3(u32 v, const int *ma, const int *mb) {
    cnt.n3++;
    if (!ref) {
      // superset test: each matching keeps some x with x + v in the partner (x, v canonical, so x ^ v is too)
      u32 pv = _pext_u32(v, pmask);
      for (int a = 0; a < 3; a++) {
        const std::vector<u32> &La = list2[ma[a]]; const u16 *P = pj[a].data(); const u64 *bm = pbm[a]; const HSet &H = hs2[mb[a]];
        bool any = false;
        for (size_t k = 0; k < La.size(); k++) { u32 q = P[k] ^ pv; if ((bm[q >> 6] >> (q & 63) & 1) && H.has(La[k] ^ v)) { any = true; break; } }
        if (!any) { cnt.d3s++; return; }
      }
    }
    // exact lists: also the points v closes (open at T_2: open at T_1 and not closed by u)
    alignas(32) u8 psu[256], psv[256]; S.psi(u_, psu); S.psi(v, psv);
    std::vector<int> vcl; std::vector<QSub> vm;
    for (int q = S.ncov; q < 255; q++) {
      if (closed1[q]) continue;
      if (psu[q] == 0 || psu[q] == ps1[q]) continue; // closed by u
      QSub m; m.add(ps1[q]); m.add(psu[q]);
      if (m.reduce(psv[q]) == 0) { vcl.push_back(q); vm.push_back(m); }
    }
    size_t minsz = SIZE_MAX; int mi = -1;
    u32 bs[3] = {t1, u_, v};
    for (int a = 0; a < 3; a++) {
      list3[a].clear();
      if (!ref) {
        const HSet &H = hs2[mb[a]];
        for (u32 x : list2[ma[a]]) {
          if (!H.has(x ^ v)) continue;
          bool ok = true; for (size_t i = 0; i < vcl.size(); i++) if (vm[i].reduce(S.psi1(x, vcl[i])) == 0) { ok = false; break; }
          if (ok) list3[a].push_back(x);
        }
      } else {
        for (u32 x : list2[ma[a]]) if (comp_direct(bs, 3, x)) list3[a].push_back(x);
      }
      if (list3[a].empty()) { cnt.d3++; return; }
      if (list3[a].size() < minsz) { minsz = list3[a].size(); mi = a; }
    }
    std::vector<u32> kids = list3[mi];
    for (u32 w : kids) level4(v, w);
  }

  void level4(u32 v, u32 w) {
    cnt.n4++;
    u32 bs[4] = {t1, u_, v, w};
    alignas(32) u8 pb[4][256]; for (int i = 0; i < 4; i++) S.psi(bs[i], pb[i]);
    // equations
    u32 rr[26]; int rk = 0; int rpiv[26]; // rows of 26 bits: 25 coefficients, bit 25 = rhs
    bool incons = false;
    for (int q = 0; q < 255 && !incons; q++) {
      QSub m; for (int i = 0; i < 4; i++) m.add(pb[i][q]);
      int qd = S.qdim[q];
      if (q < S.ncov) { if (m.k != 4) { cnt.bad++; fprintf(stderr, "engine: covered point not injective at level 4\n"); return; } }
      else { if (m.k < 3) { cnt.bad++; fprintf(stderr, "engine: uncovered point closed twice at level 4\n"); return; } if (m.k == 4) continue; }
      // omega: nonzero functional on Q (qd bits) vanishing on m
      unsigned om = 0;
      for (unsigned c = 1; c < (1u << qd); c++) { bool z = true; for (int i = 0; i < m.k; i++) if (par8(c & m.b[i])) { z = false; break; } if (z) { om = c; break; } }
      u32 row = rowtab[q][om] | (1u << 25);
      for (int i = 0; i < rk; i++) if (row >> rpiv[i] & 1) row ^= rr[i];
      if (!(row & ((1u << 25) - 1))) { if (row >> 25) incons = true; continue; }
      unsigned long pp; _BitScanReverse(&pp, row & ((1u << 25) - 1));
      for (int i = 0; i < rk; i++) if (rr[i] >> pp & 1) rr[i] ^= row;
      rr[rk] = row; rpiv[rk] = (int)pp; rk++;
    }
    if (incons) { cnt.d4++; return; }
    // particular solution: free variables 0
    u32 y0 = 0; for (int i = 0; i < rk; i++) if (rr[i] >> 25) y0 |= 1u << rpiv[i];
    // null space basis
    u32 pivm = 0; for (int i = 0; i < rk; i++) pivm |= 1u << rpiv[i];
    std::vector<u32> nb;
    for (int f = 0; f < 25; f++) if (!(pivm >> f & 1)) { u32 vv = 1u << f; for (int i = 0; i < rk; i++) if (rr[i] >> f & 1) vv |= 1u << rpiv[i]; nb.push_back(vv); }
    // T_4 lies in the null space; enumerate solutions modulo T_4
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
  }
};
