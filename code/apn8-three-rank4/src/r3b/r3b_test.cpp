// r3b_test.cpp -- engine checks and timings on sample first-level nodes (Claude Opus 5.5, 2026-11-26).
// usage: r3b_test <class> <item|unc|maxkey> <point hex> <v> <samples> <seed> [ref] [max2 N] [cover C] [idx i]
// Runs the engine on random first-level nodes of the given kind (maxkey: orbit labels; "cover C" restricts the
// sample to nodes of that cover, "idx i" takes node i); with "ref" also in reference mode (every list by a full scan
// with direct compatibility checks) and compares every count. "max2 N" stops each node after N level-2 children (in
// both modes), to keep reference runs short. Also checks L1 against direct compatibility on random cosets.
#include "r3b_engine.h"
#include "r3b_classes.h"
#include "r3b_first.h"
#include <random>
#include <windows.h>
static double cpu_s() { FILETIME c, e, k, u; GetProcessTimes(GetCurrentProcess(), &c, &e, &k, &u); ULARGE_INTEGER a, b; a.LowPart = k.dwLowDateTime; a.HighPart = k.dwHighDateTime; b.LowPart = u.dwLowDateTime; b.HighPart = u.dwHighDateTime; return (a.QuadPart + b.QuadPart) * 1e-7; }

static std::string fmt(const Counts &a, const Counts &b) {
  char buf[256];
  sprintf(buf, "l1 %lld n2 %lld n3 %lld n4 %lld | d1 %lld d2 %lld d3 %lld d4 %lld | sols %lld bad %lld", a.l1 - b.l1, a.n2 - b.n2, a.n3 - b.n3, a.n4 - b.n4,
          a.d1 - b.d1, a.d2 - b.d2, a.d3 - b.d3, a.d4 - b.d4, a.sols - b.sols, a.bad - b.bad);
  return buf;
}

int main(int argc, char **argv) {
  setvbuf(stdout, NULL, _IONBF, 0);
  int ci = atoi(argv[1]); std::string kind = argv[2]; int pt = (int)strtol(argv[3], 0, 16); int v = atoi(argv[4]);
  int ns = atoi(argv[5]); int seed = atoi(argv[6]); bool doref = false; int max2 = -1, cov = -1, idx = -1;
  for (int i = 7; i < argc; i++) {
    std::string a = argv[i];
    if (a == "ref") doref = true;
    else if (a == "max2" && i + 1 < argc) max2 = atoi(argv[++i]);
    else if (a == "cover" && i + 1 < argc) cov = atoi(argv[++i]);
    else if (a == "idx" && i + 1 < argc) idx = atoi(argv[++i]);
  }
  const SClassRep &cr = R3_CLASSES[ci];
  Space *Sp = new Space; Sp->build(cr.ma, cr.mb, cr.mc, kind == "maxkey"); Space &S = *Sp;
  std::vector<u32> nodes; Keys *K = nullptr;
  if (kind == "maxkey") {
    K = new Keys(S); if (!K->build()) { printf("keys failed\n"); return 1; }
    for (size_t j = 0; j < K->nodes.size(); j++) { u32 t = K->nodes[j]; if (cov < 0 || (int)(K->key(t) >> 32) == cov) nodes.push_back(t); }
    if (idx >= 0) nodes = {K->nodes[idx]};
  } else {
    // the orbit representatives of the first level (item / unc / rad), as the search uses them
    S.stab = stab_S(S.K, r3_gl4());
    FirstLevel F; F.kind = kind; F.pt = pt; F.v = v;
    if (!build_first(S, F, true)) { printf("first level failed\n"); return 1; }
    nodes = F.reps;
    if (idx >= 0) nodes = {F.reps[idx]};
  }
  printf("class %d %s: %zu candidate nodes\n", ci, kind.c_str(), nodes.size());
  std::mt19937_64 rng(seed);
  Engine *E = new Engine(S), *R = doref ? new Engine(S) : nullptr;
  E->K = K; E->max2 = max2; E->prof = true; if (R) { R->ref = true; R->K = K; R->max2 = max2; }
  int mism = 0;
  for (int s = 0; s < ns && !nodes.empty(); s++) {
    u32 t1 = idx >= 0 ? nodes[0] : nodes[rng() % nodes.size()];
    Counts c0 = E->cnt; u64 ts0[8]; memcpy(ts0, E->tsc, sizeof ts0);
    auto q0 = std::chrono::steady_clock::now(); double cp0 = cpu_s();
    E->found.clear(); E->run(t1);
    double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - q0).count(), cpu = cpu_s() - cp0;
    alignas(32) u8 ps[256]; S.psi(t1, ps); int cv = 0; for (int q = S.ncov; q < 255; q++) if (!ps[q]) cv++;
    printf("t1 %07x cover %2d P1 %02x: %s | %.2f s wall %.2f s cpu | Gcyc l2 %.2f l3 %.2f l4 %.2f\n", t1, cv, E->P1 >= 0 ? S.pts[E->P1] : 0, fmt(E->cnt, c0).c_str(), dt, cpu,
           (E->tsc[2] - ts0[2]) / 1e9, (E->tsc[3] - ts0[3]) / 1e9, (E->tsc[4] - ts0[4]) / 1e9);
    printf("   level 2 parts Gcyc: setup %.2f estimates %.2f lists %.2f bitsets %.2f\n", (E->tsc[5] - ts0[5]) / 1e9, (E->tsc[6] - ts0[6]) / 1e9, (E->tsc[7] - ts0[7]) / 1e9, (E->tsc[1] - ts0[1]) / 1e9);
    for (auto &F : E->found) printf("  SOL %07x %07x %07x %07x %07x n4 %d\n", F.tb[0], F.tb[1], F.tb[2], F.tb[3], F.tb[4], F.n4);
    if (R) {
      Counts r0 = R->cnt; auto w0 = std::chrono::steady_clock::now(); R->found.clear(); R->run(t1);
      double rt = std::chrono::duration<double>(std::chrono::steady_clock::now() - w0).count();
      std::string a = fmt(E->cnt, c0), b = fmt(R->cnt, r0);
      bool same = a == b;
      printf("   ref:%s %s | %.2f s\n", same ? " SAME" : " MISMATCH", b.c_str(), rt);
      if (!same) mism++;
    }
  }
  // L1 against direct compatibility on random cosets, for the last node
  if (!nodes.empty()) {
    int bad = 0, tested = 0, bad2 = 0;
    for (int r = 0; r < 20000; r++) {
      u32 x = (u32)(rng() & ((1u << 25) - 1)); x = E->canon1(x); if (!x || x == E->t1) continue;
      u32 bs[1] = {E->t1}; bool d = E->comp_direct(bs, 1, x) && S.is_valid(x) && S.is_valid(x ^ E->t1);
      if (K) d = d && E->key_ok(x) && E->key_ok(x ^ E->t1);
      tested++; if (d != E->inL1(x)) bad++;
    }
    for (int r = 0; r < 2000 && !E->L1.empty(); r++) { u32 x = E->L1[rng() % E->L1.size()]; u32 bs[1] = {E->t1}; if (!E->comp_direct(bs, 1, x)) bad2++; }
    printf("L1 vs direct: %d of %d random cosets disagree; %d of 2000 L1 members incompatible\n", bad, tested, bad2);
  }
  if (doref) printf("reference comparison: %d mismatches\n", mism);
  return 0;
}
