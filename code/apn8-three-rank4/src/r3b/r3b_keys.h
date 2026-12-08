// r3b_keys.h -- the max-key first level of search B (Claude Opus 5.5, 2026-11-26). r3-check.md section 4.
// key(t) = (cover(t), label(t)) for a valid coset t: cover = number of uncovered points in the radicals of the 8 forms
// of t + S (from psi: psi_p(t) = 0), label = the smallest member of t's orbit under Stab(S). Both are invariant under
// Stab(S), and key(t) = key(t') iff t, t' have the same orbit.
// Every solution T has an element t* of largest key (all elements of largest key share one orbit); some g in Stab(S)
// takes t* to its orbit's label r, and g T then contains r with every element's key <= key(r). So the first level is
// the set of orbit labels r, and the node r searches the T containing r all of whose elements have key <= key(r).
#pragma once
#include "r3b_space.h"
#include <random>

struct Keys {
  const Space &S;
  std::vector<u32> wordrank;     // prefix popcounts of Space::validbits, per 64-bit word
  std::vector<u8> cover;         // by valid index
  std::vector<u32> label;        // by valid index
  std::vector<u32> order;        // valid cosets sorted by key, increasing
  std::vector<u32> nodes;        // orbit labels sorted by key, decreasing (the first-level nodes)
  std::vector<u32> nodesize;     // orbit sizes
  int ngens = 0;
  Keys(const Space &s) : S(s) {}
  inline u32 vidx(u32 t) const { u32 w = t >> 6; return wordrank[w] + (u32)__popcnt64(S.validbits[w] & ((1ull << (t & 63)) - 1)); }
  inline u64 key_of_idx(u32 i, u32 t) const { (void)t; return ((u64)cover[i] << 32) | label[i]; }
  inline u64 key(u32 t) const { u32 i = vidx(t); return ((u64)cover[i] << 32) | label[i]; }

  bool build(bool verbose = true) {
    size_t nw = S.validbits.size(); wordrank.resize(nw + 1); u32 c = 0;
    for (size_t w = 0; w < nw; w++) { wordrank[w] = c; c += (u32)__popcnt64(S.validbits[w]); }
    wordrank[nw] = c;
    if (c != S.valid.size()) return false;
    size_t n = S.valid.size();
    cover.resize(n); alignas(32) u8 ps[256];
    for (size_t i = 0; i < n; i++) { S.psi(S.valid[i], ps); int cv = 0; for (int q = S.ncov; q < 255; q++) if (!ps[q]) cv++; cover[i] = (u8)cv; }
    // generators of Stab(S)
    std::vector<Space::Act> acts; for (auto &h : S.stab) acts.push_back(S.make_act(h));
    std::vector<int> gens;
    {
      std::mt19937_64 rng(7);
      std::set<std::array<u8, 8>> clos; auto kk = [](const Lin &h) { std::array<u8, 8> k; memcpy(k.data(), h.c, 8); return k; };
      std::vector<Lin> elts; Lin id; for (int i = 0; i < 8; i++) id.c[i] = (u8)(1u << i); clos.insert(kk(id)); elts.push_back(id);
      std::vector<int> ord(S.stab.size()); for (size_t i = 0; i < ord.size(); i++) ord[i] = (int)i; std::shuffle(ord.begin(), ord.end(), rng);
      for (int g : ord) {
        if (clos.count(kk(S.stab[g]))) continue;
        gens.push_back(g);
        for (size_t i = 0; i < elts.size(); i++) for (int gg : gens) { Lin p = compose(elts[i], S.stab[gg]); if (!clos.count(kk(p))) { clos.insert(kk(p)); elts.push_back(p); } }
        if (elts.size() == S.stab.size()) break;
      }
      if (elts.size() != S.stab.size()) { if (verbose) printf("keys: generators give %zu of %zu\n", elts.size(), S.stab.size()); return false; }
    }
    ngens = (int)gens.size();
    // orbits by union-find over the generators
    std::vector<u32> par(n); for (size_t i = 0; i < n; i++) par[i] = (u32)i;
    auto find = [&](u32 x) { while (par[x] != x) { par[x] = par[par[x]]; x = par[x]; } return x; };
    for (size_t i = 0; i < n; i++) for (int g : gens) {
      u32 im = Space::act(acts[g], S.valid[i]);
      if (!S.is_valid(im)) { if (verbose) printf("keys: Stab(S) moved a valid coset to an invalid one\n"); return false; }
      u32 a = find((u32)i), b = find(vidx(im)); if (a != b) { if (a < b) par[b] = a; else par[a] = b; }
    }
    // label = smallest member (valid[] is increasing, so the smallest index)
    std::vector<u32> rootmin(n, 0xFFFFFFFFu), rootsz(n, 0);
    for (size_t i = 0; i < n; i++) { u32 r = find((u32)i); if (rootmin[r] == 0xFFFFFFFFu) rootmin[r] = S.valid[i]; rootsz[r]++; }
    label.resize(n);
    for (size_t i = 0; i < n; i++) label[i] = rootmin[find((u32)i)];
    // checks: cover constant on orbits; orbit sizes divide |Stab|
    nodes.clear(); nodesize.clear();
    std::vector<std::pair<u64, u32>> nk;
    for (size_t i = 0; i < n; i++) if (find((u32)i) == i) {
      if (S.stab.size() % rootsz[i]) { if (verbose) printf("keys: orbit size %u does not divide %zu\n", rootsz[i], S.stab.size()); return false; }
      nk.push_back({((u64)cover[i] << 32) | label[i], rootsz[i]});
    }
    for (size_t i = 0; i < n; i++) if (cover[i] != cover[vidx(label[i])]) { if (verbose) printf("keys: cover not constant on an orbit\n"); return false; }
    std::sort(nk.begin(), nk.end(), [](const std::pair<u64, u32> &a, const std::pair<u64, u32> &b) { return a.first > b.first; });
    for (auto &p : nk) { nodes.push_back((u32)(p.first & 0xFFFFFFFFu)); nodesize.push_back(p.second); }
    // valid cosets by key, increasing
    order.resize(n); for (size_t i = 0; i < n; i++) order[i] = (u32)i;
    std::sort(order.begin(), order.end(), [&](u32 a, u32 b) { u64 ka = ((u64)cover[a] << 32) | label[a], kb = ((u64)cover[b] << 32) | label[b]; return ka < kb || (ka == kb && a < b); });
    for (size_t i = 0; i < n; i++) order[i] = S.valid[order[i]];
    if (verbose) printf("keys: %zu valid cosets, %zu orbits under Stab(S) (%d generators)\n", n, nodes.size(), ngens);
    return true;
  }
  // number of valid cosets with key <= k (a prefix of order)
  size_t prefix(u64 k) const {
    size_t lo = 0, hi = order.size();
    while (lo < hi) { size_t mid = (lo + hi) / 2; if (key(order[mid]) <= k) lo = mid + 1; else hi = mid; }
    return lo;
  }
};
