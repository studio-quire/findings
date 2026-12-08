// r3b_conf.h -- search B for three rank-4 components: the configurations S and their stabilisers
// (Claude Opus 5.5, 2026-11-26). Uses k3b_core.h (an earlier checker's helpers: forms as rows, radicals, pullback).
//
// Normal form (r3-check.md section 2). V = X + Y, X = low nibble, Y = high nibble, Z = {(x,x)}.
// A form on V is (P, M, Q) as in block_form: F((x,y),(x',y')) = P(x,x') + x^T M y' + y^T M^T x' + Q(y,y').
//   A = (0, 0, a)  radical X
//   B = (b, 0, 0)  radical Y
//   C = (c, c, c)  radical Z   (C(u, v) = c(x+y, x'+y'))
// with a, b, c nondegenerate alternating forms on F_2^4. The group preserving {X, Y, Z} is H = {diag(g,g)} x S_3,
// acting on (a, b, c) by simultaneous congruence g^T . g and by permuting the three entries.
#pragma once
#include "k3b_core.h"

// 4x4 alternating forms by a 6-bit code (bits 01,02,03,12,13,23), via a4_from6 of k3b_core.h
static inline int a4val(const A4 &a, unsigned u, unsigned v) {
  u8 w = 0; for (int i = 0; i < 4; i++) if (u >> i & 1) w ^= a.r[i];
  return par8(w & v);
}
static inline unsigned a4code(const A4 &a) {
  static const int I[6] = {0,0,0,1,1,2}, J[6] = {1,2,3,2,3,3};
  unsigned m = 0; for (int k = 0; k < 6; k++) if (a.r[I[k]] >> J[k] & 1) m |= 1u << k;
  return m;
}
static inline bool a4nondeg(unsigned m) { // Pfaffian a01 a23 + a02 a13 + a03 a12
  int a01 = m & 1, a02 = m >> 1 & 1, a03 = m >> 2 & 1, a12 = m >> 3 & 1, a13 = m >> 4 & 1, a23 = m >> 5 & 1;
  return ((a01 & a23) ^ (a02 & a13) ^ (a03 & a12)) != 0;
}
typedef std::array<u8, 4> G4; // columns g(e_i)
static inline std::vector<G4> r3_gl4() {
  std::vector<G4> out;
  for (unsigned m = 0; m < 65536; m++) {
    G4 g; for (int i = 0; i < 4; i++) g[i] = (u8)(m >> (4 * i) & 15);
    u8 v[4] = {g[0], g[1], g[2], g[3]};
    if (rank4(v) == 4) out.push_back(g);
  }
  return out;
}
// congruence pullback: (g*a)(e_i, e_j) = a(g e_i, g e_j)
static inline unsigned a4pull(unsigned m, const G4 &g) {
  A4 a = a4_from6(m);
  static const int I[6] = {0,0,0,1,1,2}, J[6] = {1,2,3,2,3,3};
  unsigned o = 0; for (int k = 0; k < 6; k++) if (a4val(a, g[I[k]], g[J[k]])) o |= 1u << k;
  return o;
}

struct SConf {
  unsigned ma, mb, mc;    // 6-bit codes of a, b, c
  Rows A, B, C, D;        // D = A + B + C
  u32 cA, cB, cC, cD;
};
static inline SConf make_sconf(unsigned ma, unsigned mb, unsigned mc) {
  SConf K; K.ma = ma; K.mb = mb; K.mc = mc;
  A4 a = a4_from6(ma), b = a4_from6(mb), c = a4_from6(mc);
  u8 z[4] = {0, 0, 0, 0};
  K.A = block_form(z, z, a.r); K.B = block_form(b.r, z, z); K.C = block_form(c.r, c.r, c.r);
  for (int i = 0; i < 8; i++) K.D.r[i] = K.A.r[i] ^ K.B.r[i] ^ K.C.r[i];
  K.cA = to_code(K.A); K.cB = to_code(K.B); K.cC = to_code(K.C); K.cD = to_code(K.D);
  return K;
}

// the six elements of S_3 as maps of V: they permute X, Y, Z
//   s0 = id; s1: (x,y)->(y,x) swaps X,Y; s2: (x,y)->(x,x+y) swaps X,Z; s3: (x,y)->(x+y,y) swaps Y,Z; s4, s5 = 3-cycles
static inline Lin s3_map(int k) {
  Lin h;
  for (int i = 0; i < 8; i++) {
    unsigned v = 1u << i, x = v & 15, y = v >> 4, nx = x, ny = y;
    switch (k) {
      case 0: break;
      case 1: nx = y; ny = x; break;
      case 2: nx = x; ny = x ^ y; break;
      case 3: nx = x ^ y; ny = y; break;
      case 4: nx = y; ny = x ^ y; break;   // (x,y) -> (y, x+y)
      case 5: nx = x ^ y; ny = x; break;   // (x,y) -> (x+y, x)
    }
    h.c[i] = (u8)(nx | (ny << 4));
  }
  return h;
}
static inline Lin diag_g(const G4 &g) { Lin h; for (int i = 0; i < 4; i++) { h.c[i] = g[i]; h.c[4 + i] = (u8)(g[i] << 4); } return h; }

static inline bool is_X(unsigned v) { return v && !(v >> 4); }
static inline bool is_Y(unsigned v) { return v && !(v & 15); }
static inline bool is_Z(unsigned v) { return v && ((v & 15) == (v >> 4)); }

// span of S as 7 sorted codes
static inline std::array<u32, 7> s_span(u32 a, u32 b, u32 c) {
  std::array<u32, 7> s = {a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c};
  std::sort(s.begin(), s.end()); return s;
}

// Stab(S) in GL(8,2) by brute force over H = diag(g,g) x S_3 (every element of Stab(S) permutes the three rank-4 forms,
// hence their radicals X, Y, Z, hence lies in H). Pullback action.
static inline std::vector<Lin> stab_S(const SConf &K, const std::vector<G4> &gl4) {
  std::vector<Lin> out;
  auto target = s_span(K.cA, K.cB, K.cC);
  for (int k = 0; k < 6; k++) {
    Lin s = s3_map(k);
    for (auto &g : gl4) {
      Lin h = compose(diag_g(g), s); // h = diag(g) o s
      u32 a = pullback_code(K.cA, h), b = pullback_code(K.cB, h), c = pullback_code(K.cC, h);
      if (s_span(a, b, c) == target) out.push_back(h);
    }
  }
  return out;
}

// The seven classes of S (r3-check.md section 2), by representative (a, b, c) codes; filled by r3b_config.cpp and
// copied here. Index 0 is the most symmetric class (a = b = c).
struct SClassRep { const char *name; unsigned ma, mb, mc; int stab; };
