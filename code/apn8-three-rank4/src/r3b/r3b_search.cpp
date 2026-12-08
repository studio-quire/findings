// r3b_search.cpp -- search B for three rank-4 components: the run (Claude Opus 5.5, 2026-11-26).
// usage: r3b_search <class> <slice> <nslices> <threads> <out> [--only i,j,..] [--sample k seed] [--first kind pt v]
//   --sample k seed: k random nodes of the slice (cost estimates); --first: another first level (measurements only)
// Builds the configuration S of the class (r3b_classes.h), its first level (r3b_plan.h: max key, an item or an
// uncovered point), and runs the engine (r3b_engine.h) on every first-level node whose index is = slice mod nslices.
// Resumable: an existing output's R lines mark finished nodes, which are skipped; an output that ends in DONE stops
// at once.
// Output lines:
//   # ...                                      setup
//   R <idx> <t1> cover <c> osize <o> l1 <|L1|> n2 <..> n3 <..> n4 <..> d1 <..> d2 <..> d3 <..> d4 <..> sols <..> bad <..> P1 <pt> cpu <ms> ms <..>
//        (cpu: the thread's CPU time on the node; ms: wall time, which includes the share runner's pauses and caps)
//   SOL <idx> <t1> T <5 hex> n4 <r4> ranks 4:..,6:..,8:.. key <class> <5 hex>
//        every solution, checked from scratch (radicals partition V \ 0, lookup table APN by direct evaluation);
//        key = canonical T under Stab(S) (r3b_known.h)
//   DONE slice <i> of <n> nodes <assigned>
#include "r3b_plan.h"
#include "r3b_known.h"
#include <fstream>
#include <sstream>
#include <mutex>
#include <omp.h>
#include <random>
#include <windows.h>
static double thread_cpu_ms() { FILETIME c, e, k, u; GetThreadTimes(GetCurrentThread(), &c, &e, &k, &u); ULARGE_INTEGER a, b; a.LowPart = k.dwLowDateTime; a.HighPart = k.dwHighDateTime; b.LowPart = u.dwLowDateTime; b.HighPart = u.dwHighDateTime; return (a.QuadPart + b.QuadPart) * 1e-4; }

int main(int argc, char **argv) {
  setvbuf(stdout, NULL, _IONBF, 0);
  if (argc < 6) { fprintf(stderr, "usage: r3b_search <class> <slice> <nslices> <threads> <out> [--only list]\n"); return 2; }
  int ci = atoi(argv[1]); int slice = atoi(argv[2]), nsl = atoi(argv[3]), nth = atoi(argv[4]); std::string outp = argv[5];
  std::set<int> only; int sample = 0; unsigned sseed = 1; std::string fkind; int fpt = 0, fv = 0;
  for (int i = 6; i < argc; i++) {
    std::string a = argv[i];
    if (a == "--only" && i + 1 < argc) { std::stringstream ss(argv[++i]); std::string t; while (std::getline(ss, t, ',')) only.insert(atoi(t.c_str())); }
    else if (a == "--sample" && i + 2 < argc) { sample = atoi(argv[++i]); sseed = (unsigned)atoi(argv[++i]); }
    else if (a == "--first" && i + 3 < argc) { fkind = argv[++i]; fpt = (int)strtol(argv[++i], 0, 16); fv = atoi(argv[++i]); }
  }
  std::set<int> done; bool finished = false;
  { std::ifstream in(outp); std::string l; while (std::getline(in, l)) { if (l.rfind("R ", 0) == 0) done.insert(atoi(l.c_str() + 2)); if (l.rfind("DONE", 0) == 0) finished = true; } }
  if (finished) { printf("%s already DONE\n", outp.c_str()); return 0; }
  bool fresh = done.empty();
  const SClassRep &cr = R3_CLASSES[ci];
  Space *Sp = new Space; Sp->build(cr.ma, cr.mb, cr.mc, true); Space &S = *Sp;
  FirstNodes FN;
  if (fkind.empty()) { if (!FN.build(S, ci, false)) { fprintf(stderr, "first level failed\n"); return 1; } }
  else if (fkind == "maxkey") { FN.kind = fkind; FN.K = new Keys(S); if (!FN.K->build(false)) return 1; FN.nodes = FN.K->nodes; FN.osize = FN.K->nodesize; }
  else { FN.kind = fkind; FN.F.kind = fkind; FN.F.pt = fpt; FN.F.v = fv; if (!build_first(S, FN.F, false)) { fprintf(stderr, "first level failed\n"); return 1; } FN.nodes = FN.F.reps; FN.osize = FN.F.osize; }
  Keys *K = FN.K;
  for (int i = 6; i < argc; i++) if (std::string(argv[i]) == "--covers") {
    // histogram of the first-level nodes by cover (cost estimates), then exit
    std::map<unsigned, long long> h; for (u32 t : FN.nodes) h[FN.cover(S, t)]++;
    printf("covers of %zu nodes:", FN.nodes.size()); for (auto &kv : h) printf(" %u:%lld", kv.first, kv.second); printf("\n");
    return 0;
  }
  Canon C(S);
  FILE *out = fopen(outp.c_str(), "a"); if (!out) { fprintf(stderr, "cannot open %s\n", outp.c_str()); return 2; }
  if (fresh) {
    fprintf(out, "# r3b_search class %d %s (a,b,c)=(%02x,%02x,%02x) covered %d valid %zu |Stab(S)| %zu\n", ci, cr.name, cr.ma, cr.mb, cr.mc, S.ncov, S.valid.size(), S.stab.size());
    if (K) fprintf(out, "# first level: max key (cover, orbit label), %zu nodes (orbits of valid cosets under Stab(S), %d generators)\n", FN.nodes.size(), K->ngens);
    else fprintf(out, "# first level: %s pt %02x v %d: %zu cosets, subgroup %zu, %zu nodes (orbits)\n", FN.kind.c_str(), FN.F.pt, FN.F.v, FN.F.omega.size(), FN.F.gsub.size(), FN.nodes.size());
    fprintf(out, "# slice %d of %d\n", slice, nsl);
    fflush(out);
  }
  std::vector<int> todo;
  for (int j = 0; j < (int)FN.nodes.size(); j++) if (j % nsl == slice && !done.count(j) && (only.empty() || only.count(j))) todo.push_back(j);
  if (sample > 0) { std::mt19937 rg(sseed); std::shuffle(todo.begin(), todo.end(), rg); if ((int)todo.size() > sample) todo.resize(sample); only.insert(todo.begin(), todo.end()); }
  printf("class %d: %zu nodes, slice %d/%d: %zu to do (%zu done before)\n", ci, FN.nodes.size(), slice, nsl, todo.size(), done.size());
  std::mutex mu;
  omp_set_num_threads(nth);
  #pragma omp parallel
  {
    Engine *E = new Engine(S); E->K = K;
    #pragma omp for schedule(dynamic, 1)
    for (int k = 0; k < (int)todo.size(); k++) {
      int j = todo[k]; u32 t1 = FN.nodes[j];
      Counts c0 = E->cnt; E->found.clear();
      auto q0 = std::chrono::steady_clock::now(); double cp0 = thread_cpu_ms();
      E->run(t1);
      double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - q0).count(), cpu = thread_cpu_ms() - cp0;
      const Counts &c = E->cnt;
      std::string sols;
      for (auto &Fd : E->found) {
        TKey key = C.canon(Fd.tb); char buf[256];
        sprintf(buf, "SOL %d %07x T %07x %07x %07x %07x %07x n4 %d ranks 4:%d,6:%d,8:%d key %d %07x %07x %07x %07x %07x\n", j, t1,
                Fd.tb[0], Fd.tb[1], Fd.tb[2], Fd.tb[3], Fd.tb[4], Fd.n4, Fd.ranks[4], Fd.ranks[6], Fd.ranks[8], ci, key[0], key[1], key[2], key[3], key[4]);
        sols += buf;
      }
      std::lock_guard<std::mutex> g(mu);
      fputs(sols.c_str(), out);
      fprintf(out, "R %d %07x cover %u osize %u l1 %lld n2 %lld n3 %lld n4 %lld d1 %lld d2 %lld d3 %lld d4 %lld sols %lld bad %lld P1 %02x cpu %.0f ms %.0f\n",
              j, t1, FN.cover(S, t1), FN.osize[j], c.l1 - c0.l1, c.n2 - c0.n2, c.n3 - c0.n3, c.n4 - c0.n4, c.d1 - c0.d1, c.d2 - c0.d2,
              c.d3 - c0.d3, c.d4 - c0.d4, c.sols - c0.sols, c.bad - c0.bad, E->P1 >= 0 ? S.pts[E->P1] : 0, cpu, ms);
      fflush(out);
    }
  }
  fclose(out);
  std::set<int> have; { std::ifstream in(outp); std::string l; while (std::getline(in, l)) if (l.rfind("R ", 0) == 0) have.insert(atoi(l.c_str() + 2)); }
  int assigned = 0, missing = 0;
  for (int j = 0; j < (int)FN.nodes.size(); j++) if (j % nsl == slice && (only.empty() || only.count(j))) { assigned++; if (!have.count(j)) missing++; }
  if (missing == 0 && only.empty()) {
    FILE *o2 = fopen(outp.c_str(), "a"); fprintf(o2, "DONE slice %d of %d nodes %d\n", slice, nsl, assigned); fclose(o2);
    printf("DONE slice %d of %d: %d nodes\n", slice, nsl, assigned);
  } else printf("slice %d of %d: %d of %d nodes missing\n", slice, nsl, missing, assigned);
  return missing ? 1 : 0;
}
