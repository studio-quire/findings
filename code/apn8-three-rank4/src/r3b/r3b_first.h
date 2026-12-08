// r3b_first.h -- search B's first levels (Claude Opus 5.5, 2026-11-26). r3-check.md section 4.
//   item (a, v): a covered point a and a nonzero v in Q_a. psi_a is a bijection from T onto Q_a, so every solution T
//                has exactly one element t with psi_a(t) = v. First level: those valid t, up to the stabiliser of the
//                item in Stab(S).
//   unc p:       an uncovered point p. T n ker psi_p is one line, so every T has exactly one element t with
//                psi_p(t) = 0 (the coset holding p in a radical). First level: those valid t, up to Stab(S, p).
//   rad R:       cosets holding a form that vanishes on R x R, R = X, Y, Z (pt = 0, 1, 2), up to
//                Stab(S, R); every T has one when the restriction of S to R is 2-dim.
// g in Stab(S) acts on cosets by pullback; it maps the item (a, v) to (g^-1 a, psi_{g^-1 a}(g t)) for any t with
// psi_a(t) = v, and ker psi_p to ker psi_{g^-1 p}.
#pragma once
#include "r3b_space.h"
#include <random>
#include <unordered_map>

struct FirstLevel {
  std::string kind; int pt = 0; int v = 0;     // item: point, value; unc: point; rad: R
  unsigned rb[25] = {0}; u64 rspan = 0;        // rad: restrictions of the basis cosets, span of S's restrictions
  std::vector<int> gsub;                       // indices into Space::stab of the subgroup fixing the item / point
  std::vector<u32> omega;                      // all first-level cosets
  std::vector<u32> reps; std::vector<u32> osize; // orbit representatives (smallest member), orbit sizes
};

static inline bool in_first(const Space &S, const FirstLevel &F, u32 t) {
  if (F.kind == "rad") { unsigned r = 0; for (int j = 0; j < 25; j++) if (t >> j & 1) r ^= F.rb[j]; return F.rspan >> r & 1; }
  int pos = S.pos_of[F.pt];
  if (F.kind == "item") return S.psi1(t, pos) == F.v;
  return S.psi1(t, pos) == 0;
}

// subgroup and orbits; returns false on a failed check
static inline bool build_first(const Space &S, FirstLevel &F, bool verbose = true) {
  if (F.kind == "rad") { for (int j = 0; j < 25; j++) F.rb[j] = restrict_R(S.spread(1u << j), F.pt); F.rspan = span_restr_S(S, F.pt); }
  int pos = F.kind == "rad" ? -1 : S.pos_of[F.pt];
  F.omega.clear(); for (u32 t : S.valid) if (in_first(S, F, t)) F.omega.push_back(t);
  if (F.omega.empty()) return false;
  std::vector<Space::Act> acts; for (auto &h : S.stab) acts.push_back(S.make_act(h));
  u32 t0 = F.omega[0];
  F.gsub.clear();
  for (size_t g = 0; g < S.stab.size(); g++) {
    Lin hi = inverse(S.stab[g]);
    if (F.kind == "rad") {
      // g maps R to R: its inverse keeps a basis of R inside R
      bool keep = true;
      for (int i = 0; i < 4 && keep; i++) {
        unsigned x = 1u << i, vtx = F.pt == 0 ? x : F.pt == 1 ? (x << 4) : (x | (x << 4));
        unsigned im = apply(hi, vtx);
        bool in = F.pt == 0 ? is_X(im) : F.pt == 1 ? is_Y(im) : is_Z(im);
        if (!in) keep = false;
      }
      if (keep) F.gsub.push_back((int)g);
      continue;
    }
    int np = S.pos_of[apply(hi, F.pt)];
    if (np != pos) continue;
    if (F.kind == "item" && S.psi1(Space::act(acts[g], t0), pos) != F.v) continue;
    F.gsub.push_back((int)g);
  }
  // check: the subgroup maps the first-level set into itself (all of it, on a sample of elements)
  std::mt19937_64 rng(1);
  for (int r = 0; r < 4000; r++) {
    u32 t = F.omega[rng() % F.omega.size()]; int g = F.gsub[rng() % F.gsub.size()];
    u32 im = Space::act(acts[g], t);
    if (!S.is_valid(im) || !in_first(S, F, im)) { if (verbose) printf("first level: subgroup does not preserve the set\n"); return false; }
  }
  // orbits by union-find over all subgroup elements (the subgroups are small)
  std::unordered_map<u32, u32> idx; idx.reserve(F.omega.size() * 2);
  for (size_t i = 0; i < F.omega.size(); i++) idx[F.omega[i]] = (u32)i;
  std::vector<u32> par(F.omega.size()); for (size_t i = 0; i < par.size(); i++) par[i] = (u32)i;
  auto find = [&](u32 x) { while (par[x] != x) { par[x] = par[par[x]]; x = par[x]; } return x; };
  // generators: elements of the subgroup added until they generate it (closure by BFS on group elements)
  std::vector<int> gens;
  {
    std::set<std::array<u8, 8>> gen_closure;
    auto key = [](const Lin &h) { std::array<u8, 8> k; memcpy(k.data(), h.c, 8); return k; };
    std::vector<Lin> elts;
    Lin id; for (int i = 0; i < 8; i++) id.c[i] = (u8)(1u << i);
    gen_closure.insert(key(id)); elts.push_back(id);
    std::vector<int> order = F.gsub; std::shuffle(order.begin(), order.end(), rng);
    for (int g : order) {
      if (gen_closure.count(key(S.stab[g]))) continue;
      gens.push_back(g);
      // closure
      for (size_t i = 0; i < elts.size(); i++) for (int gg : gens) {
        Lin p = compose(elts[i], S.stab[gg]);
        if (!gen_closure.count(key(p))) { gen_closure.insert(key(p)); elts.push_back(p); }
      }
      if (elts.size() == F.gsub.size()) break;
    }
    if (elts.size() != F.gsub.size()) { if (verbose) printf("first level: generators give %zu of %zu\n", elts.size(), F.gsub.size()); return false; }
  }
  for (size_t i = 0; i < F.omega.size(); i++) for (int g : gens) {
    u32 im = Space::act(acts[g], F.omega[i]);
    auto it = idx.find(im); if (it == idx.end()) { if (verbose) printf("first level: image outside the set\n"); return false; }
    u32 a = find((u32)i), b = find(it->second); if (a != b) par[a] = b;
  }
  std::unordered_map<u32, u32> rootmin, rootsz;
  for (size_t i = 0; i < F.omega.size(); i++) { u32 r = find((u32)i); auto it = rootmin.find(r); if (it == rootmin.end() || F.omega[i] < it->second) rootmin[r] = F.omega[i]; rootsz[r]++; }
  F.reps.clear(); F.osize.clear();
  std::vector<std::pair<u32, u32>> ro; for (auto &kv : rootmin) ro.push_back({kv.second, rootsz[kv.first]});
  std::sort(ro.begin(), ro.end());
  long long tot = 0;
  for (auto &p : ro) { F.reps.push_back(p.first); F.osize.push_back(p.second); tot += p.second; if (F.gsub.size() % p.second) { if (verbose) printf("first level: orbit size %u does not divide %zu\n", p.second, F.gsub.size()); return false; } }
  if (tot != (long long)F.omega.size()) return false;
  if (verbose) printf("first level %s pt %02x v %d: %zu cosets, subgroup %zu (%zu generators), %zu orbits\n", F.kind.c_str(), F.pt, F.v, F.omega.size(), F.gsub.size(), gens.size(), F.reps.size());
  return true;
}
