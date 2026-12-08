// r3b_known.h -- known functions in search B's coordinates (Claude Opus 5.5, 2026-11-26).
// transport(): for an S8 (8 basis form codes) and three of its rank-4 forms, an h in GL(8,2) with h*S8 containing the
// class representative S_rep (r3b_classes.h), and T = h*S8 / S_rep as 5 coset indices.
// canon_T(): the smallest reduced echelon basis of g*T over g in Stab(S_rep). Two S8 with exactly three rank-4 forms
// are EA-equivalent iff their S have the same class and their T the same canonical form (an equivalence maps the
// rank-4 forms to the rank-4 forms, so it maps S to S; after both are moved onto S_rep it lies in Stab(S_rep)).
#pragma once
#include "r3b_space.h"
#include "r3b_classes.h"

typedef std::array<u32, 5> TKey;

static inline TKey rref5(const u32 *v, int n, int *dim = nullptr) {
  u32 b[25]; int k = 0; int piv[25];
  for (int i = 0; i < n; i++) {
    u32 x = v[i]; for (int j = 0; j < k; j++) if (x >> piv[j] & 1) x ^= b[j];
    if (!x) continue; unsigned long p; _BitScanReverse(&p, x);
    for (int j = 0; j < k; j++) if (b[j] >> p & 1) b[j] ^= x;
    b[k] = x; piv[k] = (int)p; k++;
  }
  // sort by pivot, highest first
  for (int i = 0; i < k; i++) for (int j = i + 1; j < k; j++) if (piv[j] > piv[i]) { std::swap(piv[i], piv[j]); std::swap(b[i], b[j]); }
  TKey key; key.fill(0); for (int i = 0; i < k && i < 5; i++) key[i] = b[i];
  if (dim) *dim = k;
  return key;
}

struct Canon {
  const Space &S; std::vector<Space::Act> acts;
  Canon(const Space &s) : S(s) { for (auto &h : S.stab) acts.push_back(S.make_act(h)); }
  TKey canon(const u32 *tb, int *gi = nullptr) const {
    TKey best; best.fill(0xFFFFFFFFu); int bg = -1;
    for (size_t g = 0; g < acts.size(); g++) {
      u32 im[5]; for (int i = 0; i < 5; i++) im[i] = Space::act(acts[g], tb[i]);
      TKey k = rref5(im, 5);
      if (k < best) { best = k; bg = (int)g; }
    }
    if (gi) *gi = bg;
    return best;
  }
};

// radical basis of a form
static inline int rad_basis(u32 code, u8 *kb) { return kernel_basis(to_rows(code), kb); }

// find k in H (diag(g) o s3_map) with k* mapping the triple (F1, F2, F3) (radicals X, Y, Z, any order of roles fixed by
// the radicals) onto S_rep's span. Returns false if none.
static inline bool match_H(const Space &S, u32 F1, u32 F2, u32 F3, const std::vector<G4> &gl4, Lin &kout) {
  auto target = s_span(S.K.cA, S.K.cB, S.K.cC);
  for (int s = 0; s < 6; s++) {
    Lin sm = s3_map(s);
    for (auto &g : gl4) {
      Lin k = compose(diag_g(g), sm);
      u32 a = pullback_code(F1, k), b = pullback_code(F2, k), c = pullback_code(F3, k);
      if (s_span(a, b, c) == target) { kout = k; return true; }
    }
  }
  return false;
}

// transport an S8 onto the class representative through three of its rank-4 forms
static inline bool transport(const Space &S, const u32 *bf8, u32 F1, u32 F2, u32 F3, const std::vector<G4> &gl4, u32 *tb, Lin &hout) {
  u8 k1[8], k2[8], k3[8];
  if (rad_basis(F1, k1) != 4 || rad_basis(F2, k2) != 4 || rad_basis(F3, k3) != 4) return false;
  PS r2, r3; radical_set(to_rows(F2), r2); radical_set(to_rows(F3), r3);
  Lin m;
  for (int i = 0; i < 4; i++) {
    int found = 0; u8 q = 0;
    for (int v = 1; v < 256; v++) if (r2.has(v) && r3.has(k1[i] ^ v)) { q = (u8)v; found++; }
    if (found != 1) return false;
    m.c[i] = k1[i]; m.c[4 + i] = q;
  }
  if (!invertible(m)) return false;
  u32 G1 = pullback_code(F1, m), G2 = pullback_code(F2, m), G3 = pullback_code(F3, m);
  Lin k; if (!match_H(S, G1, G2, G3, gl4, k)) return false;
  Lin h = compose(m, k);
  // h*S8 must contain S_rep's forms: reduce h* of the basis modulo S_rep
  u32 ims[8]; for (int i = 0; i < 8; i++) ims[i] = pullback_code(bf8[i], h);
  // S_rep inside the span of ims: the span's dimension stays 8 when S_rep's forms are added
  {
    u32 all[11]; for (int i = 0; i < 8; i++) all[i] = ims[i]; all[8] = S.K.cA; all[9] = S.K.cB; all[10] = S.K.cC;
    u32 b[28]; int kk = 0; int piv[28];
    for (int i = 0; i < 11; i++) { u32 x = all[i]; for (int j = 0; j < kk; j++) if (x >> piv[j] & 1) x ^= b[j]; if (!x) continue; unsigned long p; _BitScanReverse(&p, x); for (int j = 0; j < kk; j++) if (b[j] >> p & 1) b[j] ^= x; b[kk] = x; piv[kk] = (int)p; kk++; }
    if (kk != 8) return false;
  }
  u32 red[8]; for (int i = 0; i < 8; i++) red[i] = S.reduce(ims[i]);
  int dim = 0; TKey key = rref5(red, 8, &dim);
  if (dim != 5) return false;
  for (int i = 0; i < 5; i++) tb[i] = key[i];
  hout = h;
  return true;
}
