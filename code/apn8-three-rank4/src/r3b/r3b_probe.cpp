// r3b_probe.cpp -- measure the search tree below sample first-level nodes, with full candidate lists at every level
// (Claude Opus 5.5, 2026-11-26). For engine design only; nothing here is part of the result.
// usage: r3b_probe <class> <kind: item|unc|rad> <pos or R> <v> <samples> <seed>
#include "r3b_space.h"
#include "r3b_classes.h"
#include <random>
#include <chrono>

struct Sub { // T_k in reduced echelon form (pivot = highest bit)
  int k = 0; u32 b[5]; int piv[5];
  u32 canon(u32 x) const { for (int i = 0; i < k; i++) if (x >> piv[i] & 1) x ^= b[i]; return x; }
  void add(u32 x) { x = canon(x); unsigned long p; _BitScanReverse(&p, x); for (int i = 0; i < k; i++) if (b[i] >> p & 1) b[i] ^= x; b[k] = x; piv[k] = (int)p; k++; }
};
// a subspace of Q (dim <= 5) as a 32-bit membership mask, and reduction of a vector modulo it
static inline u32 mask_add(u32 m, unsigned v) { // m | (m xor v)
  u32 r = m; for (unsigned q = 0; q < 32; q++) if (m >> q & 1) r |= 1u << (q ^ v); return r;
}
static inline unsigned cls(u32 m, unsigned q) { // smallest element of the coset q + M
  unsigned best = q; for (unsigned s = 0; s < 32; s++) if (m >> s & 1) best = std::min(best, q ^ s); return best;
}

struct Level {
  Sub T; std::vector<u32> L; std::vector<u64> bits; // classes of U/T compatible with T
  u32 M[256]; bool closed[256];
};

static Space *SP;
static void build_child(const Level &par, u32 u, Level &ch, bool first) {
  const Space &S = *SP;
  ch.T = par.T; ch.T.add(u);
  for (int p = 0; p < 255; p++) {
    unsigned q = S.psi1(u, p);
    if (first) { ch.M[p] = 1u | (1u << q); ch.closed[p] = p < S.ncov || q == 0; if (p >= S.ncov && q == 0) ch.M[p] = 1u; }
    else {
      if (par.closed[p]) { ch.M[p] = mask_add(par.M[p], q); ch.closed[p] = true; }
      else if (par.M[p] >> q & 1) { ch.M[p] = par.M[p]; ch.closed[p] = true; } // newly closed: image does not grow
      else { ch.M[p] = mask_add(par.M[p], q); ch.closed[p] = false; }
    }
  }
  ch.L.clear(); ch.bits.assign((1u << 25) / 64, 0);
  alignas(32) u8 ps[256];
  if (first) {
    for (u32 x : S.valid) {
      if (ch.T.canon(x) != x) continue;
      if (!S.is_valid(x ^ u)) continue;
      S.psi(x, ps); bool ok = true;
      for (int p = S.ncov; p < 255; p++) if (ch.closed[p] && (ch.M[p] >> ps[p] & 1)) { ok = false; break; }
      if (ok) { ch.L.push_back(x); ch.bits[x >> 6] |= 1ull << (x & 63); }
    }
  } else {
    for (u32 x : par.L) {
      u32 y = par.T.canon(x ^ u);
      if (!(par.bits[y >> 6] >> (y & 63) & 1)) continue;
      u32 c = ch.T.canon(x); if (c != x && c != par.T.canon(x)) {}
      // keep one representative per class of U/T_child: the canonical one
      if (ch.T.canon(x) != x) continue;
      S.psi(x, ps); bool ok = true;
      for (int p = 0; p < 255; p++) if (ch.closed[p] && (ch.M[p] >> ps[p] & 1)) { ok = false; break; }
      if (ok) { ch.L.push_back(x); ch.bits[x >> 6] |= 1ull << (x & 63); }
    }
  }
}
// item counts: for closed points, classes of Q_p / M_p other than M_p itself
static void items(const Level &lv, std::vector<std::pair<int, int>> &out_sorted, int &minpos, int &minval, int &mincount) {
  const Space &S = *SP;
  std::map<int, int> cnt; alignas(32) u8 ps[256];
  for (u32 x : lv.L) { S.psi(x, ps); for (int p = 0; p < 255; p++) if (lv.closed[p]) cnt[p * 32 + cls(lv.M[p], ps[p])]++; }
  // items with zero candidates
  int zero = 0;
  for (int p = 0; p < 255; p++) if (lv.closed[p]) { int qd = S.qdim[p]; for (unsigned q = 1; q < (1u << qd); q++) if (cls(lv.M[p], q) == q && !(lv.M[p] >> q & 1)) if (!cnt.count(p * 32 + (int)q)) zero++; }
  mincount = 1 << 30; minpos = -1; minval = -1;
  for (auto &kv : cnt) if (kv.second < mincount) { mincount = kv.second; minpos = kv.first / 32; minval = kv.first % 32; }
  if (zero) { mincount = 0; }
  out_sorted.clear(); for (auto &kv : cnt) out_sorted.push_back({kv.second, kv.first});
  std::sort(out_sorted.begin(), out_sorted.end());
}

int main(int argc, char **argv) {
  int ci = atoi(argv[1]); std::string kind = argv[2]; int a1 = atoi(argv[3]); int a2 = atoi(argv[4]); int ns = atoi(argv[5]); int seed = atoi(argv[6]);
  const SClassRep &cr = R3_CLASSES[ci];
  SP = new Space; SP->build(cr.ma, cr.mb, cr.mc, false); Space &S = *SP;
  std::vector<u32> first;
  alignas(32) u8 ps[256];
  unsigned rb[25]; u64 rspan = 0;
  if (kind == "rad") { for (int j = 0; j < 25; j++) rb[j] = restrict_R(S.spread(1u << j), a1); rspan = span_restr_S(S, a1); }
  for (u32 t : S.valid) {
    S.psi(t, ps);
    if (kind == "rad") { unsigned r = 0; for (int j = 0; j < 25; j++) if (t >> j & 1) r ^= rb[j]; if (rspan >> r & 1) first.push_back(t); }
    if (kind == "item" && ps[S.pos_of[a1]] == a2) first.push_back(t);
    if (kind == "unc" && ps[S.pos_of[a1]] == 0) first.push_back(t);
  }
  printf("class %d: first-level candidates (%s) %zu\n", ci, kind.c_str(), first.size());
  std::mt19937_64 rng(seed);
  Level root; root.T.k = 0; for (int p = 0; p < 255; p++) { root.M[p] = 1; root.closed[p] = p < S.ncov; }
  Level L1, L2, L3;
  for (int s = 0; s < ns; s++) {
    u32 t1 = first[rng() % first.size()];
    auto t0 = std::chrono::steady_clock::now();
    build_child(root, t1, L1, true);
    std::vector<std::pair<int, int>> it; int mp, mv, mc; items(L1, it, mp, mv, mc);
    S.psi(t1, ps); int cov = 0; for (int p = S.ncov; p < 255; p++) if (!ps[p]) cov++;
    double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    printf("t1 %07x cover %d: |L1| %zu, items %zu, smallest:", t1, cov, L1.L.size(), it.size());
    for (int i = 0; i < 8 && i < (int)it.size(); i++) printf(" %d", it[i].first); printf(" (%.2fs)\n", dt);
    // children of the smallest item
    std::vector<u32> kids; for (u32 x : L1.L) { S.psi(x, ps); if (cls(L1.M[mp], ps[mp]) == (unsigned)mv) kids.push_back(x); }
    // sample level-2 children
    long long l3tot = 0, l3alive = 0, l4tot = 0; double t2sum = 0; int n2 = 0;
    std::vector<int> l2sizes, l2mins;
    for (int r = 0; r < 12 && !kids.empty(); r++) {
      u32 u = kids[rng() % kids.size()];
      auto q0 = std::chrono::steady_clock::now();
      build_child(L1, u, L2, false);
      std::vector<std::pair<int, int>> it2; int mp2, mv2, mc2; items(L2, it2, mp2, mv2, mc2);
      t2sum += std::chrono::duration<double>(std::chrono::steady_clock::now() - q0).count(); n2++;
      l2sizes.push_back((int)L2.L.size()); l2mins.push_back(mc2);
      if (r < 3) { printf("   u %07x: |L2| %zu, smallest items:", u, L2.L.size()); for (int i = 0; i < 8 && i < (int)it2.size(); i++) printf(" %d", it2[i].first); printf("%s\n", mc2 == 0 ? " (an item is empty)" : ""); }
      if (mc2 == 0) continue;
      std::vector<u32> kids2; for (u32 x : L2.L) { S.psi(x, ps); if (cls(L2.M[mp2], ps[mp2]) == (unsigned)mv2) kids2.push_back(x); }
      for (u32 v : kids2) {
        build_child(L2, v, L3, false);
        std::vector<std::pair<int, int>> it3; int mp3, mv3, mc3; items(L3, it3, mp3, mv3, mc3);
        l3tot++; if (mc3 > 0) { l3alive++; l4tot += mc3; }
      }
    }
    printf("   level 2 sample: %d nodes, |L2| median %d, min item median %d; %.3f s per level-2 node (full lists)\n", n2,
           l2sizes.empty() ? 0 : (std::sort(l2sizes.begin(), l2sizes.end()), l2sizes[l2sizes.size() / 2]),
           l2mins.empty() ? 0 : (std::sort(l2mins.begin(), l2mins.end()), l2mins[l2mins.size() / 2]), n2 ? t2sum / n2 : 0);
    printf("   level 3 under them: %lld nodes, %lld with every item nonempty, level-4 children %lld; level-2 children of t1: %zu\n",
           l3tot, l3alive, l4tot, kids.size());
  }
  return 0;
}
