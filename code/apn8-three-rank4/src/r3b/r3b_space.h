// r3b_space.h -- the coset space U = Alt(8)/S of one configuration S, the maps psi_a, valid cosets, and the action of
// Stab(S) on cosets (Claude Opus 5.5, 2026-11-26). Search B for three rank-4 components.
//
// A coset is a 25-bit index: the bits of a form code (28-bit, k3b_core.h) at the 25 positions that are not pivots of
// S's echelon basis. spread(t) is the form with those bits and zeros at the pivots; reduce(code) is the inverse.
// For a point a: phi_a(F) = F(a, .) (a functional, a byte), Q_a = a^perp / phi_a(S), psi_a(t) = class of
// phi_a(spread(t)) in Q_a, as coordinates against a basis of a^perp that starts with a basis of phi_a(S).
// covered a (in the radical of a nonzero form of S): dim phi_a(S) = 2, Q_a has dim 5; uncovered: dim 3, Q_a dim 4.
// Points are kept in a fixed order: the covered ones first (ncov of them), then the uncovered ones. A coset's psi
// vector has one byte per point in that order (256 bytes, the last unused).
#pragma once
#include "r3b_conf.h"
#include <immintrin.h>
#include <map>
#include <set>

struct Space {
  SConf K;
  u32 ech[3]; int piv[3];
  int free_pos[25];
  int npt = 255, ncov = 0;
  u8 pts[256];          // point in each position
  int pos_of[256];      // position of each point (-1 for 0)
  int qdim[256];        // dim Q_a by position
  u8 coord[256][256];   // coord[pos][w]: coordinates of functional w in the basis of position pos
  int rS[256];          // dim phi_a(S) by position
  alignas(32) u8 psib[25][256];       // psi of the basis cosets e_j
  alignas(32) u8 tlo[1 << 13][256];   // psi of t & 0x1fff
  alignas(32) u8 thi[1 << 12][256];   // psi of (t >> 13) << 13
  std::vector<Lin> stab;              // Stab(S), pullback action
  std::vector<u64> validbits;         // bitmap over 2^25 cosets
  std::vector<u32> valid;             // valid cosets in increasing order

  u32 spread(u32 t) const { u32 c = 0; for (int j = 0; j < 25; j++) if (t >> j & 1) c |= 1u << free_pos[j]; return c; }
  u32 reduce(u32 code) const {
    for (int i = 0; i < 3; i++) if (code >> piv[i] & 1) code ^= ech[i];
    u32 t = 0; for (int j = 0; j < 25; j++) if (code >> free_pos[j] & 1) t |= 1u << j;
    return t;
  }
  bool is_valid(u32 t) const { return validbits[t >> 6] >> (t & 63) & 1; }
  inline void psi(u32 t, u8 *out) const {
    const __m256i *a = (const __m256i *)tlo[t & 0x1fff], *b = (const __m256i *)thi[t >> 13];
    __m256i *o = (__m256i *)out;
    for (int k = 0; k < 8; k++) _mm256_store_si256(o + k, _mm256_xor_si256(_mm256_load_si256(a + k), _mm256_load_si256(b + k)));
  }
  inline u8 psi1(u32 t, int pos) const { return tlo[t & 0x1fff][pos] ^ thi[t >> 13][pos]; }
  // slow reference: psi at one position straight from the form
  u8 psi_direct(u32 t, int pos) const { return (u8)(coord[pos][fvec(to_rows(spread(t)), pts[pos])] >> rS[pos]); }

  // the action of h in Stab(S) on cosets: t -> reduce(code of h*spread(t)), linear; images of the basis
  struct Act { u32 img[25]; };
  Act make_act(const Lin &h) const { Act A; for (int j = 0; j < 25; j++) A.img[j] = reduce(pullback_code(spread(1u << j), h)); return A; }
  static inline u32 act(const Act &A, u32 t) { u32 r = 0; while (t) { unsigned long j; _BitScanForward(&j, t); r ^= A.img[j]; t &= t - 1; } return r; }

  void build(unsigned ma, unsigned mb, unsigned mc, bool want_stab = true) {
    K = make_sconf(ma, mb, mc);
    // echelon basis of S on pivot = highest bit
    u32 v[3] = {K.cA, K.cB, K.cC};
    for (int i = 0; i < 3; i++) {
      for (int k = 0; k < i; k++) if (v[i] >> piv[k] & 1) v[i] ^= ech[k];
      if (!v[i]) { fprintf(stderr, "Space: S not 3-dim\n"); exit(1); }
      unsigned long p; _BitScanReverse(&p, v[i]); piv[i] = (int)p; ech[i] = v[i];
      for (int k = 0; k < i; k++) if (ech[k] >> piv[i] & 1) ech[k] ^= ech[i];
    }
    int nfr = 0; for (int b = 0; b < 28; b++) { bool isp = false; for (int i = 0; i < 3; i++) if (piv[i] == b) isp = true; if (!isp) free_pos[nfr++] = b; }
    if (nfr != 25) { fprintf(stderr, "Space: %d free positions\n", nfr); exit(1); }
    // points: covered first
    Rows Sf[7]; u32 sc[7] = {K.cA, K.cB, K.cC, K.cA ^ K.cB, K.cA ^ K.cC, K.cB ^ K.cC, K.cD};
    for (int i = 0; i < 7; i++) Sf[i] = to_rows(sc[i]);
    std::vector<int> cov, unc;
    for (int a = 1; a < 256; a++) {
      // dim phi_a(S)
      u8 f[3] = {fvec(Sf[0], a), fvec(Sf[1], a), fvec(Sf[2], a)};
      std::vector<u8> e(f, f + 3); int r = 0;
      for (int col = 7; col >= 0; col--) { int p = -1; for (int i = r; i < 3; i++) if (e[i] >> col & 1) { p = i; break; } if (p < 0) continue; std::swap(e[p], e[r]); for (int i = 0; i < 3; i++) if (i != r && (e[i] >> col & 1)) e[i] ^= e[r]; r++; }
      if (r == 2) cov.push_back(a); else if (r == 3) unc.push_back(a); else { fprintf(stderr, "Space: point %d in two radicals of S\n", a); exit(1); }
    }
    ncov = (int)cov.size(); int n = 0;
    for (int a : cov) pts[n++] = (u8)a;
    for (int a : unc) pts[n++] = (u8)a;
    pts[255] = 0;
    for (int i = 0; i < 256; i++) pos_of[i] = -1;
    for (int i = 0; i < 255; i++) pos_of[pts[i]] = i;
    // coordinates for each point
    for (int pos = 0; pos < 255; pos++) {
      int a = pts[pos];
      std::vector<u8> B;
      auto try_add = [&](u8 w) {
        std::vector<u8> e = B; e.push_back(w); int r = 0;
        for (int col = 7; col >= 0; col--) { int p = -1; for (size_t i = r; i < e.size(); i++) if (e[i] >> col & 1) { p = (int)i; break; } if (p < 0) continue; std::swap(e[p], e[r]); for (size_t i = 0; i < e.size(); i++) if ((int)i != r && (e[i] >> col & 1)) e[i] ^= e[r]; r++; }
        if (r == (int)e.size()) { B.push_back(w); return true; } return false;
      };
      for (int i = 0; i < 3; i++) try_add(fvec(Sf[i], a));
      rS[pos] = (int)B.size();
      for (int w = 1; w < 256 && B.size() < 7; w++) if (!par8(w & a)) try_add((u8)w);
      for (int w = 1; w < 256; w++) if (par8(w & a)) { B.push_back((u8)w); break; }
      if (B.size() != 8) { fprintf(stderr, "Space: basis failed\n"); exit(1); }
      for (unsigned m = 0; m < 256; m++) { u8 w = 0; for (int k = 0; k < 8; k++) if (m >> k & 1) w ^= B[k]; coord[pos][w] = (u8)m; }
      qdim[pos] = 7 - rS[pos];
    }
    // psi of basis cosets (functional of a form vanishing at a lies in a^perp: top coordinate 0)
    for (int j = 0; j < 25; j++) {
      Rows R = to_rows(spread(1u << j));
      for (int pos = 0; pos < 255; pos++) {
        u8 c = coord[pos][fvec(R, pts[pos])];
        if (c >> 7) { fprintf(stderr, "Space: functional outside a^perp\n"); exit(1); }
        psib[j][pos] = (u8)(c >> rS[pos]);
      }
      psib[j][255] = 0;
    }
    for (u32 t = 0; t < (1u << 13); t++) { memset(tlo[t], 0, 256); for (int j = 0; j < 13; j++) if (t >> j & 1) for (int p = 0; p < 256; p++) tlo[t][p] ^= psib[j][p]; }
    for (u32 t = 0; t < (1u << 12); t++) { memset(thi[t], 0, 256); for (int j = 0; j < 12; j++) if (t >> j & 1) for (int p = 0; p < 256; p++) thi[t][p] ^= psib[13 + j][p]; }
    // valid cosets: psi nonzero at every covered position
    validbits.assign((1u << 25) / 64, 0); valid.clear();
    alignas(32) u8 ps[256];
    for (u32 t = 1; t < (1u << 25); t++) {
      psi(t, ps);
      bool ok = true; for (int p = 0; p < ncov; p++) if (!ps[p]) { ok = false; break; }
      if (ok) { validbits[t >> 6] |= 1ull << (t & 63); valid.push_back(t); }
    }
    if (want_stab) { auto gl4 = r3_gl4(); stab = stab_S(K, gl4); }
  }
};

// reference: is a coset valid by radicals? every one of the 8 forms of t + S has a radical avoiding the covered points
static inline bool valid_by_radicals(const Space &Sp, u32 t) {
  u32 f0 = Sp.spread(t);
  u32 sc[8] = {0, Sp.K.cA, Sp.K.cB, Sp.K.cC, Sp.K.cA ^ Sp.K.cB, Sp.K.cA ^ Sp.K.cC, Sp.K.cB ^ Sp.K.cC, Sp.K.cD};
  for (int i = 0; i < 8; i++) {
    PS rs; radical_set(to_rows(f0 ^ sc[i]), rs);
    for (int p = 0; p < Sp.ncov; p++) if (rs.has(Sp.pts[p])) return false;
  }
  return true;
}
// reference: uncovered points in the radicals of the coset's forms
static inline int cover_by_radicals(const Space &Sp, u32 t) {
  u32 f0 = Sp.spread(t);
  u32 sc[8] = {0, Sp.K.cA, Sp.K.cB, Sp.K.cC, Sp.K.cA ^ Sp.K.cB, Sp.K.cA ^ Sp.K.cC, Sp.K.cB ^ Sp.K.cC, Sp.K.cD};
  PS all; all.clear();
  for (int i = 0; i < 8; i++) { PS rs; radical_set(to_rows(f0 ^ sc[i]), rs); all.orwith(rs); }
  int c = 0; for (int p = Sp.ncov; p < 255; p++) if (all.has(Sp.pts[p])) c++;
  return c;
}

// restriction of a form to X (R=0), Y (R=1) or Z (R=2), as a 6-bit code of a 4x4 alternating form (basis e_i of X,
// e_i of Y, e_i + e_{4+i} of Z)
static inline unsigned restrict_R(u32 code, int R) {
  Rows F = to_rows(code); A4 r;
  for (int i = 0; i < 4; i++) {
    u8 row = 0;
    for (int j = 0; j < 4; j++) {
      unsigned u, v;
      if (R == 0) { u = 1u << i; v = 1u << j; }
      else if (R == 1) { u = 16u << i; v = 16u << j; }
      else { u = (1u << i) | (16u << i); v = (1u << j) | (16u << j); }
      if (fval(F, u, v)) row |= (u8)(1u << j);
    }
    r.r[i] = row;
  }
  return a4code(r);
}
// N_R: cosets holding a form that vanishes on R x R. restr is linear: t in N_R iff restr(spread(t)) lies in the
// span of the restrictions of S's forms. Returns a 64-bit mask of that span (bit m = code m in it).
static inline u64 span_restr_S(const Space &S, int R) {
  unsigned g[3] = {restrict_R(S.K.cA, R), restrict_R(S.K.cB, R), restrict_R(S.K.cC, R)};
  u64 m = 0; for (int s = 0; s < 8; s++) { unsigned v = 0; for (int i = 0; i < 3; i++) if (s >> i & 1) v ^= g[i]; m |= 1ull << v; }
  return m;
}
