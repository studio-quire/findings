// r3b_explore.cpp -- sizes for choosing search B's first level (Claude Opus 5.5, 2026-11-26).
// usage: r3b_explore <class index 0..6>
// For one configuration S: valid cosets (checked against radicals on a sample), cover distribution, Stab(S) checks,
// and three first-level candidates with their sizes: an item (covered point a, value v of psi_a), an uncovered point p
// (cosets holding p in a radical), a radical R (cosets holding a form vanishing on R x R), each with its stabiliser.
#include "r3b_space.h"
#include "r3b_classes.h"
#include <random>

int main(int argc, char **argv) {
  int ci = argc > 1 ? atoi(argv[1]) : 0;
  const SClassRep &cr = R3_CLASSES[ci];
  Space *Sp = new Space; Sp->build(cr.ma, cr.mb, cr.mc);
  Space &S = *Sp;
  printf("class %d %s (a,b,c)=(%02x,%02x,%02x): covered %d, valid cosets %zu, |Stab| %zu\n", ci, cr.name, cr.ma, cr.mb, cr.mc, S.ncov, S.valid.size(), S.stab.size());
  // check validity against radicals on a sample; psi against the direct computation
  std::mt19937_64 rng(12345);
  int bad = 0, nv = 0, bad_psi = 0, bad_cov = 0;
  for (int r = 0; r < 20000; r++) {
    u32 t = (u32)(rng() & ((1u << 25) - 1)); if (!t) continue;
    bool v1 = S.is_valid(t), v2 = valid_by_radicals(S, t); if (v1 != v2) bad++; if (v1) nv++;
    int p = (int)(rng() % 255); if (S.psi1(t, p) != S.psi_direct(t, p)) bad_psi++;
    if (v1) { alignas(32) u8 ps[256]; S.psi(t, ps); int c = 0; for (int q = S.ncov; q < 255; q++) if (!ps[q]) c++; if (c != cover_by_radicals(S, t)) bad_cov++; }
  }
  printf("sample 20000: validity by psi vs radicals disagree %d (valid %d); psi tables vs direct disagree %d; cover by psi vs radicals disagree %d\n", bad, nv, bad_psi, bad_cov);
  // Stab acts on valid cosets
  int bad_act = 0;
  std::vector<Space::Act> acts; for (auto &h : S.stab) acts.push_back(S.make_act(h));
  for (int r = 0; r < 2000; r++) { u32 t = S.valid[rng() % S.valid.size()]; const auto &A = acts[rng() % acts.size()]; if (!S.is_valid(Space::act(A, t))) bad_act++; }
  printf("Stab maps valid to valid: failures %d of 2000\n", bad_act);
  // cover distribution
  std::map<int, long long> cd; alignas(32) u8 ps[256];
  for (u32 t : S.valid) { S.psi(t, ps); int c = 0; for (int q = S.ncov; q < 255; q++) if (!ps[q]) c++; cd[c]++; }
  printf("cover distribution:"); for (auto &kv : cd) printf(" %d:%lld", kv.first, kv.second); printf("\n");
  // items: counts
  std::vector<std::array<long long, 32>> icnt(S.ncov); for (auto &a : icnt) a.fill(0);
  std::vector<long long> ucnt(255, 0);
  for (u32 t : S.valid) { S.psi(t, ps); for (int p = 0; p < S.ncov; p++) icnt[p][ps[p]]++; for (int q = S.ncov; q < 255; q++) if (!ps[q]) ucnt[q]++; }
  // a coset for each (pos, v): solve by brute force over the basis (psi is linear)
  // image of item (pos, v) under h: (pos of h^-1 a, psi there of h*t) for any t with psi_pos(t) = v
  auto item_rep = [&](int pos, int v) -> u32 { for (u32 t : S.valid) if (S.psi1(t, pos) == v) return t; return 0; };
  std::vector<Lin> hinv; for (auto &h : S.stab) hinv.push_back(inverse(h));
  // item orbits
  std::map<long long, int> seen; long long best_sz = -1; int best_pos = -1, best_v = -1; double best_fl = 1e18;
  printf("item orbits (orbit size, |Stab(item)|, candidates per item, first level ~ candidates/|Stab|):\n");
  for (int pos = 0; pos < S.ncov; pos++) for (int v = 1; v < 32; v++) {
    long long key = pos * 32 + v; if (seen.count(key)) continue;
    u32 t = item_rep(pos, v); if (!t) continue;
    std::set<long long> orb;
    for (size_t g = 0; g < S.stab.size(); g++) {
      int np = S.pos_of[apply(hinv[g], S.pts[pos])];
      int nv2 = S.psi1(Space::act(acts[g], t), np);
      orb.insert(np * 32 + nv2);
    }
    for (long long k : orb) seen[k] = 1;
    long long st = (long long)S.stab.size() / (long long)orb.size();
    double fl = (double)icnt[pos][v] / st;
    if (fl < best_fl) { best_fl = fl; best_pos = pos; best_v = v; best_sz = icnt[pos][v]; }
    if (orb.size() <= 24 || fl < 30000) printf("  item (pt %02x, v %2d): orbit %zu, stab %lld, cand %lld, ~%.0f\n", S.pts[pos], v, orb.size(), st, icnt[pos][v], fl);
  }
  printf("best item: pt %02x v %d cand %lld first level ~%.0f\n", S.pts[best_pos], best_v, best_sz, best_fl);
  long long imin = 1LL << 60, imax = 0; for (int p = 0; p < S.ncov; p++) for (int v = 1; v < 32; v++) { imin = std::min(imin, icnt[p][v]); imax = std::max(imax, icnt[p][v]); }
  printf("item candidates: min %lld max %lld mean %.0f\n", imin, imax, (double)S.valid.size() / 31);
  // uncovered points
  printf("uncovered point orbits (size, |Stab(p)|, cosets holding p, ~first level):\n");
  std::vector<int> useen(256, 0); double best_u = 1e18; int bu = -1;
  for (int q = S.ncov; q < 255; q++) if (!useen[q]) {
    std::set<int> orb; for (auto &h : S.stab) orb.insert(S.pos_of[apply(h, S.pts[q])]);
    for (int o : orb) useen[o] = 1;
    long long st = (long long)S.stab.size() / (long long)orb.size();
    double fl = (double)ucnt[q] / st; if (fl < best_u) { best_u = fl; bu = q; }
    printf("  pt %02x: orbit %zu, stab %lld, cand %lld, ~%.0f\n", S.pts[q], orb.size(), st, ucnt[q], fl);
  }
  printf("best uncovered point: %02x ~%.0f\n", bu >= 0 ? S.pts[bu] : 0, best_u);
  // radicals: cosets holding a form vanishing on R x R
  const char *rn[3] = {"X", "Y", "Z"};
  for (int R = 0; R < 3; R++) {
    // restriction of S to R: is it 2-dim?
    std::vector<u8> rv; for (int v = 1; v < 256; v++) if ((R == 0 && is_X(v)) || (R == 1 && is_Y(v)) || (R == 2 && is_Z(v))) rv.push_back((u8)v);
    auto vanish = [&](u32 code) { Rows Rw = to_rows(code); for (u8 x : rv) { u8 f = fvec(Rw, x); for (u8 y : rv) if (par8(f & y)) return false; } return true; };
    u32 sc[8] = {0, S.K.cA, S.K.cB, S.K.cC, S.K.cA ^ S.K.cB, S.K.cA ^ S.K.cC, S.K.cB ^ S.K.cC, S.K.cD};
    int sv = 0; for (int i = 1; i < 8; i++) if (vanish(sc[i])) sv++;
    long long cnt = 0;
    for (u32 t : S.valid) { u32 f = S.spread(t); for (int i = 0; i < 8; i++) if (vanish(f ^ sc[i])) { cnt++; break; } }
    std::set<int> orbR; // orbit of the radical: which of X,Y,Z its images are
    int st = 0; for (auto &h : S.stab) { u8 img = apply(h, rv[0]); bool same = (R == 0 && is_X(img)) || (R == 1 && is_Y(img)) || (R == 2 && is_Z(img)); if (same) st++; }
    printf("radical %s: nonzero forms of S vanishing on it %d (restriction qualifies iff 1), valid cosets with such a form %lld, |Stab(S,R)| %d, ~%.0f\n",
           rn[R], sv, cnt, st, (double)cnt / st);
  }
  return 0;
}
