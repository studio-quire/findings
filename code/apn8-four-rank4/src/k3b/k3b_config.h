// k3b_config.h -- the dependent-four configuration S and its stabiliser (Claude Opus 5.5, 2026-11-24).
// Normal form (derived in k3-check.md, checked by k3b_config.cpp):
//   V = X + Y (X low nibble, Y high nibble), radicals R_A = X, R_B = Y, R_C = diagonal {(x,x)}.
//   A = [[0,0],[0,a]], B = [[b,0],[0,0]], C = [[c,c],[c,c]], D = A+B+C, with a^-1 + b^-1 + c^-1 = 0.
//   Here a^-1 = alpha = {01,23}, b^-1 = beta = {01,02,13}, c^-1 = alpha+beta.
#pragma once
#include "k3b_core.h"

struct Config {
  u8 a[4], b[4], c[4];
  Rows A, B, C, D;
  u32 cA, cB, cC, cD;
  std::vector<Lin> stab; // all of Stab(S) in GL(8,2), pullback action
};

static inline void make_config(Config &K) {
  A4 alpha = a4_from6(0x01 | 0x20);        // 01, 23
  A4 beta = a4_from6(0x01 | 0x02 | 0x10);  // 01, 02, 13
  A4 gam; for (int i = 0; i < 4; i++) gam.r[i] = alpha.r[i] ^ beta.r[i];
  if (!inv4(alpha.r, K.a) || !inv4(beta.r, K.b) || !inv4(gam.r, K.c)) { fprintf(stderr, "config: singular\n"); exit(1); }
  u8 z[4] = {0, 0, 0, 0};
  K.A = block_form(z, z, K.a);
  K.B = block_form(K.b, z, z);
  K.C = block_form(K.c, K.c, K.c);
  for (int i = 0; i < 8; i++) K.D.r[i] = K.A.r[i] ^ K.B.r[i] ^ K.C.r[i];
  K.cA = to_code(K.A); K.cB = to_code(K.B); K.cC = to_code(K.C); K.cD = to_code(K.D);
}

// all invertible 4x4 matrices, as 4 column nibbles (g.c[i] = g(e_i))
static inline std::vector<std::array<u8, 4>> gl4_all() {
  std::vector<std::array<u8, 4>> out;
  for (unsigned m = 0; m < 65536; m++) {
    std::array<u8, 4> g; for (int i = 0; i < 4; i++) g[i] = (u8)(m >> (4 * i) & 15);
    u8 v[4] = {g[0], g[1], g[2], g[3]};
    if (rank4(v) == 4) out.push_back(g);
  }
  return out;
}
static inline Lin diag_gg(const std::array<u8, 4> &g) {
  Lin h; for (int i = 0; i < 4; i++) { h.c[i] = g[i]; h.c[4 + i] = (u8)(g[i] << 4); } return h;
}

// a basis-free description of a 4-space: its 16 points as a sorted list; we only need bases here
// find h with h*A = P, h*B = Q, h*C = R for forms P, Q, R (each rank 4, pairwise complementary radicals)
// returns all such h (empty if none)
static inline std::vector<Lin> maps_onto(const Config &K, const Rows &P, const Rows &Q, const Rows &R,
                                         const std::vector<std::array<u8, 4>> &gl4) {
  std::vector<Lin> out;
  u8 kp[8], kq[8], kr[8];
  if (kernel_basis(P, kp) != 4 || kernel_basis(Q, kq) != 4 || kernel_basis(R, kr) != 4) return out;
  // radical of R is the graph of phi: rad P -> rad Q. For each basis vector p of rad P, find q in rad Q with p+q in rad R.
  PS radQ, radR; radical_set(Q, radQ); radical_set(R, radR);
  Lin m; // columns p_1..p_4, q_1..q_4: m maps e_i -> p_i, e_{4+i} -> q_i, so m^-1 = h0 sends (radP, radQ, radR) to (X, Y, diag)
  for (int i = 0; i < 4; i++) {
    u8 p = kp[i], q = 0; int found = 0;
    for (int v = 1; v < 256; v++) if (radQ.has(v) && radR.has(p ^ v)) { q = (u8)v; found++; }
    if (found != 1) return out;
    m.c[i] = p; m.c[4 + i] = q;
  }
  if (!invertible(m)) return out;
  Rows Pm = pullback(P, m), Qm = pullback(Q, m), Rm = pullback(R, m);
  Lin h0 = inverse(m);
  for (auto &g : gl4) {
    Lin k = diag_gg(g);
    Rows kA = pullback(K.A, k), kB = pullback(K.B, k), kC = pullback(K.C, k);
    if (memcmp(kA.r, Pm.r, 8) == 0 && memcmp(kB.r, Qm.r, 8) == 0 && memcmp(kC.r, Rm.r, 8) == 0)
      out.push_back(compose(k, h0)); // h = k o h0 ; h* = h0* o k*
  }
  return out;
}

static inline void make_stab(Config &K) {
  auto gl4 = gl4_all();
  const Rows *F[4] = {&K.A, &K.B, &K.C, &K.D};
  K.stab.clear();
  for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) for (int k = 0; k < 4; k++) {
    if (i == j || j == k || i == k) continue;
    auto hs = maps_onto(K, *F[i], *F[j], *F[k], gl4);
    for (auto &h : hs) K.stab.push_back(h);
  }
}
