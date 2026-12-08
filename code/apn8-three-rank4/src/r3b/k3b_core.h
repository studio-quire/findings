// k3b_core.h -- shared helpers for search B of the dependent-four case (Claude Opus 5.5, 2026-11-24).
// Alternating forms on V = F_2^8. A vector is a byte (bit i = coordinate i). A form is kept two ways:
//   rows: r[i] = byte whose bit j is F(e_i, e_j)   (r[i] bit i is 0)
//   code: 28-bit word, bit pidx(i,j) (i<j) = F(e_i, e_j)
// A linear map h is kept by its columns: h[i] = h(e_i). Pullback (h*F)(u,v) = F(hu, hv); rad(h*F) = h^-1 rad F.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <array>
#include <algorithm>
#include <intrin.h>

typedef uint8_t u8;
typedef uint32_t u32;
typedef uint64_t u64;

struct Pidx {
  int idx[8][8];
  int pi[28], pj[28];
  Pidx() {
    int k = 0;
    for (int i = 0; i < 8; i++)
      for (int j = i + 1; j < 8; j++) { idx[i][j] = idx[j][i] = k; pi[k] = i; pj[k] = j; k++; }
    for (int i = 0; i < 8; i++) idx[i][i] = -1;
  }
};
static const Pidx P8;

struct Rows { u8 r[8]; };

static inline int par8(unsigned x) { x ^= x >> 4; x ^= x >> 2; x ^= x >> 1; return x & 1; }

static inline Rows to_rows(u32 code) {
  Rows R; memset(R.r, 0, 8);
  for (int k = 0; k < 28; k++)
    if (code >> k & 1) { int i = P8.pi[k], j = P8.pj[k]; R.r[i] |= (u8)(1u << j); R.r[j] |= (u8)(1u << i); }
  return R;
}
static inline u32 to_code(const Rows &R) {
  u32 c = 0;
  for (int k = 0; k < 28; k++) if (R.r[P8.pi[k]] >> P8.pj[k] & 1) c |= 1u << k;
  return c;
}
// F(u, .) as a byte
static inline u8 fvec(const Rows &R, unsigned u) {
  u8 w = 0;
  for (int i = 0; i < 8; i++) if (u >> i & 1) w ^= R.r[i];
  return w;
}
static inline int fval(const Rows &R, unsigned u, unsigned v) { return par8(fvec(R, u) & v); }

// kernel basis of the form; returns dimension, basis in kb[]
static inline int kernel_basis(const Rows &R, u8 *kb) {
  u8 vec[8], comb[8];
  for (int i = 0; i < 8; i++) { vec[i] = R.r[i]; comb[i] = (u8)(1u << i); }
  int rank = 0;
  for (int col = 0; col < 8; col++) {
    int piv = -1;
    for (int i = rank; i < 8; i++) if (vec[i] >> col & 1) { piv = i; break; }
    if (piv < 0) continue;
    std::swap(vec[piv], vec[rank]); std::swap(comb[piv], comb[rank]);
    for (int i = 0; i < 8; i++) if (i != rank && (vec[i] >> col & 1)) { vec[i] ^= vec[rank]; comb[i] ^= comb[rank]; }
    rank++;
  }
  int d = 0;
  for (int i = rank; i < 8; i++) kb[d++] = comb[i];
  return d;
}
static inline int rank_of(const Rows &R) { u8 kb[8]; return 8 - kernel_basis(R, kb); }

// 256-bit point set
struct PS {
  u64 w[4];
  void clear() { w[0] = w[1] = w[2] = w[3] = 0; }
  void set(int p) { w[p >> 6] |= 1ull << (p & 63); }
  bool has(int p) const { return w[p >> 6] >> (p & 63) & 1; }
  bool meets(const PS &o) const { return (w[0] & o.w[0]) | (w[1] & o.w[1]) | (w[2] & o.w[2]) | (w[3] & o.w[3]); }
  void orwith(const PS &o) { w[0] |= o.w[0]; w[1] |= o.w[1]; w[2] |= o.w[2]; w[3] |= o.w[3]; }
  int count() const { return (int)(__popcnt64(w[0]) + __popcnt64(w[1]) + __popcnt64(w[2]) + __popcnt64(w[3])); }
};

// radical points (nonzero) of a form, as a point set; returns kernel dimension
static inline int radical_set(const Rows &R, PS &out) {
  u8 kb[8]; int d = kernel_basis(R, kb);
  out.clear();
  for (unsigned m = 1; m < (1u << d); m++) {
    u8 v = 0;
    for (int t = 0; t < d; t++) if (m >> t & 1) v ^= kb[t];
    out.set(v);
  }
  return d;
}

// linear maps
struct Lin { u8 c[8]; };
static inline u8 apply(const Lin &h, unsigned u) { u8 w = 0; for (int i = 0; i < 8; i++) if (u >> i & 1) w ^= h.c[i]; return w; }
static inline Lin compose(const Lin &g, const Lin &h) { Lin r; for (int i = 0; i < 8; i++) r.c[i] = apply(g, h.c[i]); return r; } // g o h
static inline bool invertible(const Lin &h) {
  u8 v[8]; memcpy(v, h.c, 8); int rank = 0;
  for (int col = 0; col < 8; col++) {
    int piv = -1; for (int i = rank; i < 8; i++) if (v[i] >> col & 1) { piv = i; break; }
    if (piv < 0) continue; std::swap(v[piv], v[rank]);
    for (int i = 0; i < 8; i++) if (i != rank && (v[i] >> col & 1)) v[i] ^= v[rank];
    rank++;
  }
  return rank == 8;
}
static inline Lin inverse(const Lin &h) {
  // h columns; build table of h(u) for all u, invert by lookup
  u8 img[256]; for (unsigned u = 0; u < 256; u++) img[u] = apply(h, u);
  u8 pre[256]; for (unsigned u = 0; u < 256; u++) pre[img[u]] = (u8)u;
  Lin r; for (int i = 0; i < 8; i++) r.c[i] = pre[1u << i]; return r;
}
static inline Rows pullback(const Rows &R, const Lin &h) {
  Rows out;
  u8 w[8]; for (int i = 0; i < 8; i++) w[i] = fvec(R, h.c[i]);
  for (int i = 0; i < 8; i++) { u8 row = 0; for (int j = 0; j < 8; j++) if (par8(w[i] & h.c[j])) row |= (u8)(1u << j); out.r[i] = row; }
  return out;
}
static inline u32 pullback_code(u32 code, const Lin &h) { return to_code(pullback(to_rows(code), h)); }

// 4x4 alternating matrices as 4 row nibbles
struct A4 { u8 r[4]; };
static inline A4 a4_from6(unsigned m) { // bits: 01,02,03,12,13,23
  static const int I[6] = {0,0,0,1,1,2}, J[6] = {1,2,3,2,3,3};
  A4 a; memset(a.r, 0, 4);
  for (int k = 0; k < 6; k++) if (m >> k & 1) { a.r[I[k]] |= (u8)(1u << J[k]); a.r[J[k]] |= (u8)(1u << I[k]); }
  return a;
}
static inline bool a4_eq(const A4 &a, const A4 &b) { return memcmp(a.r, b.r, 4) == 0; }
static inline int rank4(const u8 *rows) {
  u8 v[4]; memcpy(v, rows, 4); int rank = 0;
  for (int col = 0; col < 4; col++) {
    int piv = -1; for (int i = rank; i < 4; i++) if (v[i] >> col & 1) { piv = i; break; }
    if (piv < 0) continue; std::swap(v[piv], v[rank]);
    for (int i = 0; i < 4; i++) if (i != rank && (v[i] >> col & 1)) v[i] ^= v[rank];
    rank++;
  }
  return rank;
}
// inverse of an invertible 4x4 matrix given by rows (row i = nibble, bit j = entry (i,j))
static inline bool inv4(const u8 *rows, u8 *out) {
  u8 v[4], e[4]; for (int i = 0; i < 4; i++) { v[i] = rows[i]; e[i] = (u8)(1u << i); }
  for (int col = 0; col < 4; col++) {
    int piv = -1; for (int i = col; i < 4; i++) if (v[i] >> col & 1) { piv = i; break; }
    if (piv < 0) return false;
    std::swap(v[piv], v[col]); std::swap(e[piv], e[col]);
    for (int i = 0; i < 4; i++) if (i != col && (v[i] >> col & 1)) { v[i] ^= v[col]; e[i] ^= e[col]; }
  }
  for (int i = 0; i < 4; i++) out[i] = e[i];
  return true;
}
// product of 4x4 matrices given by rows: (XY) row i = XOR_{k in X row i} Y row k
static inline void mul4(const u8 *X, const u8 *Y, u8 *out) {
  for (int i = 0; i < 4; i++) { u8 r = 0; for (int k = 0; k < 4; k++) if (X[i] >> k & 1) r ^= Y[k]; out[i] = r; }
}

// block forms on V = X + Y, X = low nibble coordinates 0..3, Y = high nibble 4..7
// [[P, M],[M^T, Q]] with P, Q alternating, M arbitrary: F((x,y),(x',y')) = P(x,x') + x^T M y' + y^T M^T x' + Q(y,y')
static inline Rows block_form(const u8 *P, const u8 *M, const u8 *Q) {
  Rows R;
  for (int i = 0; i < 4; i++) R.r[i] = (u8)(P[i] | (M[i] << 4));
  for (int i = 0; i < 4; i++) {
    u8 mt = 0; for (int j = 0; j < 4; j++) if (M[j] >> i & 1) mt |= (u8)(1u << j);
    R.r[4 + i] = (u8)(mt | (Q[i] << 4));
  }
  return R;
}
