// r3b_plan.h -- search B's first level for each class of S (Claude Opus 5.5, 2026-11-26). r3-check.md section 4.
// maxkey: one node per orbit of valid cosets under Stab(S) (r3b_keys.h), the node searching the solutions all of whose
//         elements have key <= its own. item (pt, v): the element t of T with psi_pt(t) = v (exactly one), up to the
//         item's stabiliser. unc (pt): the element t of T with psi_pt(t) = 0 (exactly one), up to Stab(S, pt).
//         rad (R): cosets holding a form that vanishes on R x R (R = X, Y, Z as 0, 1, 2), up to Stab(S, R); every T
//         has at least one. This is search A's kind of first level (on the radical A presumably uses: the one with the
//         fewest orbits), taken in classes 5 and 6 because no other kind fits the budget there (r3-check.md section 6).
// The items and points are the ones r3b_explore found with the fewest first-level orbits.
#pragma once
#include "r3b_engine.h"
#include "r3b_first.h"

struct Plan { const char *kind; int pt; int v; };
static const Plan R3_PLAN[7] = {
  {"maxkey", 0, 0},     // eee
  {"maxkey", 0, 0},     // eef-adj
  {"item", 0x44, 5},    // eef-dis
  {"unc", 0x48, 0},     // star
  {"item", 0x08, 12},   // 3K2
  {"rad", 2, 0},        // P4: radical Z (an item, {"item", 0x44, 5}, costs about 2.2 times as much)
  {"rad", 0, 0},        // P3+K2: radical X (an item, {"item", 0x15, 24}, costs about 1.9 times as much)
};

// the first level of a class: node list (representatives), orbit sizes, and the engine's key table if any
struct FirstNodes {
  std::string kind; Keys *K = nullptr; FirstLevel F;
  std::vector<u32> nodes, osize;
  bool build(const Space &S, int ci, bool verbose) {
    const Plan &P = R3_PLAN[ci]; kind = P.kind;
    if (kind == "maxkey") {
      K = new Keys(S); if (!K->build(verbose)) return false;
      nodes = K->nodes; osize = K->nodesize; return true;
    }
    F.kind = kind; F.pt = P.pt; F.v = P.v;
    if (!build_first(S, F, verbose)) return false;
    nodes = F.reps; osize = F.osize; return true;
  }
  unsigned cover(const Space &S, u32 t) const { alignas(32) u8 ps[256]; S.psi(t, ps); unsigned c = 0; for (int q = S.ncov; q < 255; q++) if (!ps[q]) c++; return c; }
};
