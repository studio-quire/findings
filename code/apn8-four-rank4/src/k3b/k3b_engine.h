// k3b_engine.h -- search B engine (Claude Opus 5.5, 2026-11-24).
//
// Base S (s0 forms). U = Alt(8)/S, dim nf = 28 - s0; a coset is an nf-bit index (bits at the free positions of the
// 28-bit form code, after S is reduced to echelon form on its pivot positions).
// For a point a != 0: phi_a(F) = F(a, .) (a functional, in a^perp). Q_a = a^perp / phi_a(S), dim d_a = 7 - dim phi_a(S).
// psi_a : U -> Q_a, psi_a(t) = class of t(a, .). A point is covered by S iff dim phi_a(S) = s0 - 1.
// S8 = S + T (T lifting a subspace Tb of U, dim 8 - s0) is APN iff for every covered a, psi_a is injective on Tb,
// and for every uncovered a, dim(Tb n ker psi_a) <= 1 (it is >= 1 by dimension once Tb is complete).
// No radicals are used here; k3b_verify checks solutions (and the valid-coset count) by radicals and by the LUT.
//
// Search: Tb is grown one vector at a time. At each node every covered point a has the subspace M_a = psi_a(Tb_k)
// (as a 32-bit membership mask); the classes of Q_a outside it ("items") must each be hit by exactly one new vector.
// We branch on the item (a, v) with the fewest compatible candidates: the new vector t has psi_a(t) = v. Uncovered
// points only prune (a point already covered by Tb_k must not be covered again; an open one must keep a candidate).
#pragma once
#include "k3b_core.h"
#include <set>
#include <map>
#include <immintrin.h>

static inline u32 xorperm(u32 m, unsigned v) {
  if (v & 1) m = ((m & 0x55555555u) << 1) | ((m >> 1) & 0x55555555u);
  if (v & 2) m = ((m & 0x33333333u) << 2) | ((m >> 2) & 0x33333333u);
  if (v & 4) m = ((m & 0x0F0F0F0Fu) << 4) | ((m >> 4) & 0x0F0F0F0Fu);
  if (v & 8) m = ((m & 0x00FF00FFu) << 8) | ((m >> 8) & 0x00FF00FFu);
  if (v & 16) m = (m << 16) | (m >> 16);
  return m;
}

struct Engine {
  int s0 = 0, nf = 0, target = 0;
  u32 base[4];
  u32 ech[4]; int pivpos[4];
  int free_pos[28];
  int cov[256], dq[256];
  alignas(32) u8 psirow[28][256];
  std::vector<int> covered, uncovered;
  // valid cosets
  std::vector<u32> vind;
  std::vector<u8> vpsi;     // 256 bytes per valid coset
  std::vector<u64> validbits;
  bool ok = true;

  u32 spread(u32 t) const { u32 c = 0; for (int j = 0; j < nf; j++) if (t >> j & 1) c |= 1u << free_pos[j]; return c; }
  u32 reduce(u32 code) const {
    for (int i = 0; i < s0; i++) if (code >> pivpos[i] & 1) code ^= ech[i];
    u32 t = 0; for (int j = 0; j < nf; j++) if (code >> free_pos[j] & 1) t |= 1u << j;
    return t;
  }
  bool is_valid(u32 t) const { return validbits[t >> 6] >> (t & 63) & 1; }

  // projection a^perp -> Q_a for one point; returns dim phi_a(S)
  int build_proj(int a, u8 *proj_rows /*[8]: proj of unit functional e_i*/) {
    // functionals of base forms at a
    std::vector<u8> phi;
    for (int i = 0; i < s0; i++) phi.push_back(fvec(to_rows(base[i]), a));
    // echelon of phi
    std::vector<u8> B; // basis being built: phi part, then complement in a^perp, then z
    auto indep_add = [&](std::vector<u8> &bs, u8 v) {
      // test independence by elimination on a copy
      std::vector<u8> e = bs; e.push_back(v);
      int r = 0; for (int col = 7; col >= 0; col--) { int p = -1; for (size_t i = r; i < e.size(); i++) if (e[i] >> col & 1) { p = (int)i; break; } if (p < 0) continue; std::swap(e[p], e[r]); for (size_t i = 0; i < e.size(); i++) if ((int)i != r && (e[i] >> col & 1)) e[i] ^= e[r]; r++; }
      if (r == (int)e.size()) { bs.push_back(v); return true; }
      return false;
    };
    for (u8 v : phi) indep_add(B, v);
    int r = (int)B.size();
    for (int c = 1; c < 256 && (int)B.size() < 7; c++) if (!par8(c & a)) indep_add(B, (u8)c);
    if (B.size() != 7) { fprintf(stderr, "build_proj: a^perp basis failed at %d\n", a); exit(1); }
    for (int c = 1; c < 256; c++) if (par8(c & a)) { B.push_back((u8)c); break; }
    // inverse: coordinates of w in basis B. Build matrix with columns B[k]; solve by table of all combinations.
    u8 coord[256]; // coord[w] = bitmask of basis indices
    for (unsigned m = 0; m < 256; m++) { u8 w = 0; for (int k = 0; k < 8; k++) if (m >> k & 1) w ^= B[k]; coord[w] = (u8)m; }
    for (int i = 0; i < 8; i++) { u8 cm = coord[1u << i]; proj_rows[i] = (u8)((cm >> r) & ((1u << (7 - r)) - 1)); }
    return r;
  }
  u8 proj_apply(const u8 *pr, u8 w) const { u8 o = 0; for (int i = 0; i < 8; i++) if (w >> i & 1) o ^= pr[i]; return o; }

  void psi_direct(u32 t, u8 *out) const { // slow reference
    memset(out, 0, 256);
    for (int j = 0; j < nf; j++) if (t >> j & 1) for (int a = 0; a < 256; a++) out[a] ^= psirow[j][a];
  }

  void init(const u32 *bf, int s0_) {
    s0 = s0_; nf = 28 - s0; target = 8 - s0;
    for (int i = 0; i < s0; i++) base[i] = bf[i];
    // echelon on bit positions
    u32 e[4]; for (int i = 0; i < s0; i++) e[i] = bf[i];
    for (int r = 0; r < s0; r++) {
      int p = -1;
      for (int b = 0; b < 28 && p < 0; b++) for (int i = r; i < s0; i++) if (e[i] >> b & 1) { std::swap(e[i], e[r]); p = b; break; }
      if (p < 0) { fprintf(stderr, "base dependent\n"); exit(1); }
      pivpos[r] = p; for (int i = 0; i < s0; i++) if (i != r && (e[i] >> p & 1)) e[i] ^= e[r];
    }
    for (int i = 0; i < s0; i++) ech[i] = e[i];
    u32 pm = 0; for (int i = 0; i < s0; i++) pm |= 1u << pivpos[i];
    int k = 0; for (int b = 0; b < 28; b++) if (!(pm >> b & 1)) free_pos[k++] = b;
    if (k != nf) { fprintf(stderr, "free count\n"); exit(1); }
    // projections
    memset(psirow, 0, sizeof psirow);
    cov[0] = 0; dq[0] = 0;
    covered.clear(); uncovered.clear();
    for (int a = 1; a < 256; a++) {
      u8 pr[8]; int r = build_proj(a, pr);
      if (r < s0 - 1) { fprintf(stderr, "base invalid: two forms share radical point %d\n", a); ok = false; }
      cov[a] = (r == s0 - 1); dq[a] = 7 - r;
      if (cov[a]) covered.push_back(a); else uncovered.push_back(a);
      for (int j = 0; j < nf; j++) psirow[j][a] = proj_apply(pr, fvec(to_rows(spread(1u << j)), a));
      // sanity: base forms project to 0
      for (int i = 0; i < s0; i++) if (proj_apply(pr, fvec(to_rows(base[i]), a)) != 0) { fprintf(stderr, "proj kills base failed\n"); exit(1); }
    }
  }

  // enumerate all cosets, keep valid ones with their psi vectors (two passes: count, then write in place)
  void build_valid(int nthreads) {
    u64 N = 1ull << nf;
    validbits.assign((N + 63) / 64, 0);
    int chunkbits = nf - 10;
    int nchunks = 1 << 10;
    std::vector<size_t> cnt(nchunks, 0), off(nchunks + 1, 0);
    std::vector<int> covl(covered.begin(), covered.end());
    for (int pass = 0; pass < 2; pass++) {
      if (pass == 1) {
        for (int c = 0; c < nchunks; c++) off[c + 1] = off[c] + cnt[c];
        vind.assign(off[nchunks], 0); vpsi.assign(off[nchunks] * 256, 0);
      }
      #pragma omp parallel for schedule(dynamic, 1) num_threads(nthreads)
      for (int c = 0; c < nchunks; c++) {
        alignas(32) u8 cur[256];
        u32 hi = (u32)c << chunkbits;
        psi_direct(hi, cur);
        u32 g = 0; size_t n = 0;
        for (u64 i = 0; i < (1ull << chunkbits); i++) {
          if (i) { int bit = (int)_tzcnt_u64(i); g ^= 1u << bit;
            const u8 *row = psirow[bit];
            for (int q = 0; q < 256; q += 32) { __m256i x = _mm256_load_si256((const __m256i *)(cur + q)); __m256i y = _mm256_load_si256((const __m256i *)(row + q)); _mm256_store_si256((__m256i *)(cur + q), _mm256_xor_si256(x, y)); }
          }
          u32 t = hi | g;
          if (t == 0) continue;
          bool v = true;
          for (int a : covl) if (cur[a] == 0) { v = false; break; }
          if (!v) continue;
          if (pass == 1) { size_t p = off[c] + n; vind[p] = t; memcpy(&vpsi[p * 256], cur, 256); }
          n++;
        }
        cnt[c] = n;
      }
    }
    // sort each chunk's segment by coset index (chunks are consecutive index ranges, so the whole list ends sorted)
    #pragma omp parallel for schedule(dynamic, 1) num_threads(nthreads)
    for (int c = 0; c < nchunks; c++) {
      size_t b = off[c], n = off[c + 1] - off[c];
      if (n < 2) continue;
      std::vector<size_t> perm(n); for (size_t i = 0; i < n; i++) perm[i] = i;
      std::sort(perm.begin(), perm.end(), [&](size_t x, size_t y) { return vind[b + x] < vind[b + y]; });
      std::vector<u32> ti(n); std::vector<u8> tp(n * 256);
      for (size_t i = 0; i < n; i++) { ti[i] = vind[b + perm[i]]; memcpy(&tp[i * 256], &vpsi[(b + perm[i]) * 256], 256); }
      memcpy(&vind[b], ti.data(), n * 4); memcpy(&vpsi[b * 256], tp.data(), n * 256);
    }
    for (size_t i = 1; i < vind.size(); i++) if (vind[i - 1] >= vind[i]) { fprintf(stderr, "valid list not sorted\n"); exit(1); }
    for (u32 t : vind) validbits[t >> 6] |= 1ull << (t & 63);
  }
  const u8 *psi(size_t pos) const { return &vpsi[pos * 256]; }
};

// ---------------- stabiliser of a base spanned by rank-4 forms with pairwise complementary radicals -------------
// h with h*S = S. Every such h permutes the rank-4 forms of S. Fix three of them F1,F2,F3 (any); for each ordered
// triple (P,Q,R) of distinct rank-4 forms of S, the h with h*F1=P, h*F2=Q, h*F3=R are m_F o diag(g,g) o m_P^-1, where
// m_X maps (X, Y, diag) onto the three radicals and g runs over GL(4,2) matching the normalised forms. Keep those with
// h*S = S.
static inline bool normaliser(const Rows &P, const Rows &Q, const Rows &R, Lin &m) {
  u8 kp[8]; if (kernel_basis(P, kp) != 4) return false;
  PS radQ, radR; if (radical_set(Q, radQ) != 4 || radical_set(R, radR) != 4) return false;
  for (int i = 0; i < 4; i++) {
    u8 p = kp[i], q = 0; int found = 0;
    for (int v = 1; v < 256; v++) if (radQ.has(v) && radR.has(p ^ v)) { q = (u8)v; found++; }
    if (found != 1) return false;
    m.c[i] = p; m.c[4 + i] = q;
  }
  return invertible(m);
}
static inline std::vector<Lin> general_stab(const u32 *bf, int s0) {
  std::vector<Lin> out;
  std::vector<u32> span; for (u32 m = 1; m < (1u << s0); m++) { u32 c = 0; for (int i = 0; i < s0; i++) if (m >> i & 1) c ^= bf[i]; span.push_back(c); }
  std::set<u32> Sset(span.begin(), span.end());
  std::vector<u32> r4; for (u32 c : span) if (rank_of(to_rows(c)) == 4) r4.push_back(c);
  if (r4.size() < 3) { fprintf(stderr, "general_stab: fewer than 3 rank-4 forms\n"); exit(1); }
  std::vector<std::array<u8, 4>> gl4;
  for (unsigned mm = 0; mm < 65536; mm++) { std::array<u8, 4> g; for (int i = 0; i < 4; i++) g[i] = (u8)(mm >> (4 * i) & 15); u8 v[4] = {g[0], g[1], g[2], g[3]}; if (rank4(v) == 4) gl4.push_back(g); }
  Rows F1 = to_rows(r4[0]), F2 = to_rows(r4[1]), F3 = to_rows(r4[2]);
  Lin mF; if (!normaliser(F1, F2, F3, mF)) { fprintf(stderr, "general_stab: radicals not complementary\n"); exit(1); }
  Rows F1n = pullback(F1, mF), F2n = pullback(F2, mF), F3n = pullback(F3, mF);
  for (size_t i = 0; i < r4.size(); i++) for (size_t j = 0; j < r4.size(); j++) for (size_t k = 0; k < r4.size(); k++) {
    if (i == j || j == k || i == k) continue;
    Rows P = to_rows(r4[i]), Q = to_rows(r4[j]), R = to_rows(r4[k]);
    Lin mP; if (!normaliser(P, Q, R, mP)) continue;
    Rows Pn = pullback(P, mP), Qn = pullback(Q, mP), Rn = pullback(R, mP);
    Lin mPi = inverse(mP);
    for (auto &g : gl4) {
      Lin kk; for (int t = 0; t < 4; t++) { kk.c[t] = g[t]; kk.c[4 + t] = (u8)(g[t] << 4); }
      Rows a = pullback(F1n, kk); if (memcmp(a.r, Pn.r, 8)) continue;
      Rows b = pullback(F2n, kk); if (memcmp(b.r, Qn.r, 8)) continue;
      Rows c = pullback(F3n, kk); if (memcmp(c.r, Rn.r, 8)) continue;
      Lin h = compose(mF, compose(kk, mPi));
      bool keep = true; for (u32 s : span) if (!Sset.count(pullback_code(s, h))) { keep = false; break; }
      if (keep) out.push_back(h);
    }
  }
  return out;
}
