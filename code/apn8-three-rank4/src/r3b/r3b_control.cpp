// r3b_control.cpp -- positive controls for search B (Claude Opus 5.5, 2026-11-26). r3-check.md section 5.
// usage: r3b_control <class> <known-keys.txt> <out> [threads] [--noreduce k] [--ref max2]
// For every known S8 of the class (K lines of r3b_known: the known function moved onto S_rep, T as 5 cosets), its
// first-level element under the class's plan (r3b_plan.h): for max key the element t* of largest key, for an item
// the element with psi_pt = v, for an uncovered point the element with psi_pt = 0; then the node r it falls in (the
// orbit label, or the representative of its orbit under the item's / point's stabiliser) and some g in that group
// with g t* = r. The engine then runs on the node r exactly as the search does (same code, from the first level
// down) and the control passes iff g T is among the solutions it reports (equal as subspaces).
// --noreduce k: also runs k other members r' = g' r of the node's orbit as nodes (no symmetry reduction), with the
//   controls moved by g'; each must be found again, and the number of solutions must be the same (for max key: of the
//   solutions all of whose elements have key <= the node's; a max-key node also reports some solutions with larger
//   keys among the last vector's 16 elements, which ones depending on its branching, and finds those at their own
//   node).
// --ref max2: also runs the reference implementation on each control node (first max2 level-2 children, both modes)
//   and compares every count.
// --refpath: for each control, runs both implementations on its node restricted to the single level-2 child its
//   solution passes through (the class of g T in the branching item), compares every count, and checks that both
//   find it: every stage of both implementations on a real solution's path.
#include "r3b_plan.h"
#include "r3b_known.h"
#include <fstream>
#include <sstream>
#include <omp.h>
#include <mutex>
#include <unordered_map>

int main(int argc, char **argv) {
  setvbuf(stdout, NULL, _IONBF, 0);
  int ci = atoi(argv[1]); std::string keys = argv[2], outp = argv[3]; int nth = argc > 4 ? atoi(argv[4]) : 1;
  int noreduce = 0, refmax2 = -2; bool refpath = false;
  for (int i = 5; i < argc; i++) { std::string a = argv[i]; if (a == "--noreduce" && i + 1 < argc) noreduce = atoi(argv[++i]); else if (a == "--ref" && i + 1 < argc) refmax2 = atoi(argv[++i]); else if (a == "--refpath") refpath = true; }
  const SClassRep &cr = R3_CLASSES[ci];
  Space *Sp = new Space; Sp->build(cr.ma, cr.mb, cr.mc, true); Space &S = *Sp;
  FirstNodes FN; if (!FN.build(S, ci, true)) { printf("first level failed\n"); return 1; }
  Keys *K = FN.K;
  std::unordered_map<u32, int> nodeidx; for (size_t j = 0; j < FN.nodes.size(); j++) nodeidx[FN.nodes[j]] = (int)j;
  std::vector<Space::Act> acts; for (auto &h : S.stab) acts.push_back(S.make_act(h));
  std::vector<int> group; // indices into Stab(S) of the first level's group
  if (K) { for (size_t g = 0; g < acts.size(); g++) group.push_back((int)g); } else group = FN.F.gsub;
  struct Ctl { std::string src; int n4; u32 tb[5]; int node; TKey moved; };
  std::vector<Ctl> ctl;
  { std::ifstream in(keys); std::string l;
    while (std::getline(in, l)) {
      std::istringstream is(l); std::string tag; int c; is >> tag >> c; if (tag != "K" || c != ci) continue;
      std::string tok; for (int i = 0; i < 5; i++) is >> tok; int n4; is >> tok >> n4; std::string s1, s2, s3; is >> s1 >> s2 >> s3; is >> tok;
      Ctl C; C.src = s2 + ":" + s3; C.n4 = n4; for (int i = 0; i < 5; i++) { is >> tok; C.tb[i] = (u32)strtoul(tok.c_str(), 0, 16); }
      ctl.push_back(C);
    } }
  printf("class %d (%s): %zu controls (known S8 moved onto S_rep), %zu first-level nodes\n", ci, FN.kind.c_str(), ctl.size(), FN.nodes.size());
  std::map<int, std::vector<int>> bynode; int unplaced = 0;
  for (size_t k = 0; k < ctl.size(); k++) {
    Ctl &C = ctl[k]; C.node = -1;
    std::vector<u32> el; for (unsigned m = 1; m < 32; m++) { u32 x = 0; for (int i = 0; i < 5; i++) if (m >> i & 1) x ^= C.tb[i]; el.push_back(x); }
    u32 t = 0; int nt = 0;
    if (K) { u64 bk = 0; for (u32 x : el) { if (!S.is_valid(x)) { nt = -1; break; } u64 kk = K->key(x); if (kk > bk) { bk = kk; t = x; } } if (nt == 0) nt = 1; }
    else { for (u32 x : el) if (in_first(S, FN.F, x)) { if (!nt || x < t) t = x; nt++; } }
    // item and point: exactly one element; radical restriction: at least one (the smallest is used)
    bool okn = FN.kind == "rad" ? nt >= 1 : nt == 1;
    if (!okn) { printf("CONTROL %s: %d first-level elements (expected %s)\n", C.src.c_str(), nt, FN.kind == "rad" ? "at least one" : "exactly one"); unplaced++; continue; }
    int gsel = -1, node = -1;
    for (int g : group) { u32 im = Space::act(acts[g], t); auto it = nodeidx.find(im); if (it != nodeidx.end()) { gsel = g; node = it->second; break; } }
    if (gsel < 0) { printf("CONTROL %s: no group element moves its first-level element to a node\n", C.src.c_str()); unplaced++; continue; }
    u32 im[5]; for (int i = 0; i < 5; i++) im[i] = Space::act(acts[gsel], C.tb[i]);
    C.moved = rref5(im, 5); C.node = node; bynode[node].push_back((int)k);
  }
  printf("controls fall in %zu first-level nodes (%d not placed)\n", bynode.size(), unplaced);
  FILE *out = fopen(outp.c_str(), "w");
  std::vector<int> nodes; for (auto &kv : bynode) nodes.push_back(kv.first);
  std::mutex mu; int passed = 0, failed = 0, nr_pass = 0, nr_fail = 0, ref_same = 0, ref_diff = 0;
  omp_set_num_threads(nth);
  #pragma omp parallel
  {
    Engine *E = new Engine(S); E->K = K;
    Engine *R = nullptr; if (refmax2 > -2 || refpath) { R = new Engine(S); R->K = K; R->ref = true; }
    #pragma omp for schedule(dynamic, 1)
    for (int kk = 0; kk < (int)nodes.size(); kk++) {
      int j = nodes[kk];
      auto delta = [](const Counts &a, const Counts &b) { Counts d = a; d.l1 -= b.l1; d.n1 -= b.n1; d.n2 -= b.n2; d.n3 -= b.n3; d.n4 -= b.n4; d.d1 -= b.d1; d.d2 -= b.d2; d.d3 -= b.d3; d.d4 -= b.d4; d.sols -= b.sols; d.bad -= b.bad; return d; };
      long long canon_last = 0; // solutions of the last run with every element's key <= the node's (all, without keys)
      auto runfind = [&](Engine *X, u32 t1, const std::vector<TKey> &want, std::vector<bool> &got, Counts &dc, double &ms) {
        Counts c0 = X->cnt; X->found.clear(); auto q0 = std::chrono::steady_clock::now();
        X->run(t1); ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - q0).count();
        dc = delta(X->cnt, c0);
        got.assign(want.size(), false); canon_last = 0;
        for (auto &Fd : X->found) {
          TKey k = rref5(Fd.tb, 5); for (size_t i = 0; i < want.size(); i++) if (k == want[i]) got[i] = true;
          bool c = true;
          if (K) { u64 kb = K->key(t1); for (unsigned m = 1; m < 32 && c; m++) { u32 x = 0; for (int b = 0; b < 5; b++) if (m >> b & 1) x ^= Fd.tb[b]; if (!S.is_valid(x) || K->key(x) > kb) c = false; } }
          if (c) canon_last++;
        }
      };
      std::vector<TKey> want; for (int k : bynode[j]) want.push_back(ctl[k].moved);
      std::vector<bool> got; Counts dc; double ms;
      E->max2 = -1; runfind(E, FN.nodes[j], want, got, dc, ms); long long canon_node = canon_last;
      std::string lines; char buf[512];
      sprintf(buf, "N %d %07x cover %u l1 %lld n2 %lld n3 %lld n4 %lld d2 %lld d3 %lld d4 %lld sols %lld bad %lld P1 %02x ms %.0f\n", j, FN.nodes[j], FN.cover(S, FN.nodes[j]),
              dc.l1, dc.n2, dc.n3, dc.n4, dc.d2, dc.d3, dc.d4, dc.sols, dc.bad, E->P1 >= 0 ? S.pts[E->P1] : 0, ms);
      lines += buf;
      int lp = 0, lf = 0;
      for (size_t i = 0; i < want.size(); i++) { const Ctl &C = ctl[bynode[j][i]]; sprintf(buf, "  %s %s n4 %d\n", got[i] ? "FOUND" : "MISSED", C.src.c_str(), C.n4); lines += buf; if (got[i]) lp++; else lf++; }
      int np = 0, nf = 0;
      if (noreduce > 0) {
        u32 r = FN.nodes[j]; int done_m = 0; std::set<u32> seen;
        for (int g : group) {
          if (done_m >= noreduce) break;
          u32 im = Space::act(acts[g], r); if (im == r || seen.count(im)) continue; seen.insert(im);
          std::vector<TKey> w2; for (auto &T : want) { u32 x[5]; for (int i = 0; i < 5; i++) x[i] = Space::act(acts[g], T[i]); w2.push_back(rref5(x, 5)); }
          std::vector<bool> g2; Counts d2; double ms2; runfind(E, im, w2, g2, d2, ms2);
          int ok = 0; for (bool b : g2) if (b) ok++;
          sprintf(buf, "  NOREDUCE member %07x: %d of %zu found, sols %lld (node %lld), within the key bound %lld (node %lld)\n", im, ok, w2.size(), d2.sols, dc.sols, canon_last, canon_node); lines += buf;
          if (ok == (int)w2.size() && canon_last == canon_node) np++; else nf++;
          done_m++;
        }
      }
      int rs = 0, rd = 0;
      if (R && refpath) {
        // the level-2 child of each control: its element (mod t1) in the branching item h1 at P1 of this node
        // (level 1 again: the no-reduction runs above left another node's P1 and h1 in E)
        E->level1(FN.nodes[j]);
        for (size_t i = 0; i < want.size(); i++) {
          u32 uu = 0; int nu = 0; alignas(32) u8 py[256];
          for (unsigned m = 1; m < 32; m++) {
            u32 y = 0; for (int b = 0; b < 5; b++) if (m >> b & 1) y ^= want[i][b];
            S.psi(y, py); if (E->red1[E->P1][py[E->P1]] == E->h1) { uu = E->canon1(y); nu++; }
          }
          // a 4-dim T/<t1> hits the item once: two members y, y + t1 of one class
          if (nu != 2) { sprintf(buf, "  REFPATH %s: %d members in the branching item (expected 2)\n", ctl[bynode[j][i]].src.c_str(), nu); lines += buf; rd++; continue; }
          std::vector<TKey> w1 = {want[i]}; std::vector<bool> ga, gb; Counts da, db; double m1, m2;
          E->focus = {uu}; R->focus = {uu};
          runfind(E, FN.nodes[j], w1, ga, da, m1); runfind(R, FN.nodes[j], w1, gb, db, m2);
          E->focus.clear(); R->focus.clear();
          bool same = da.l1 == db.l1 && da.n2 == db.n2 && da.n3 == db.n3 && da.n4 == db.n4 && da.d2 == db.d2 && da.d3 == db.d3 && da.d4 == db.d4 && da.sols == db.sols && ga[0] && gb[0];
          sprintf(buf, "  REFPATH %s child %07x: fast n3 %lld n4 %lld d3 %lld d4 %lld sols %lld found %d | ref n3 %lld n4 %lld d3 %lld d4 %lld sols %lld found %d | %s\n",
                  ctl[bynode[j][i]].src.c_str(), uu, da.n3, da.n4, da.d3, da.d4, da.sols, (int)ga[0], db.n3, db.n4, db.d3, db.d4, db.sols, (int)gb[0], same ? "SAME" : "MISMATCH");
          lines += buf; if (same) rs++; else rd++;
        }
      }
      if (R && refmax2 > -2) {
        E->max2 = refmax2; R->max2 = refmax2;
        std::vector<bool> ga, gb; Counts da, db; double m1, m2;
        runfind(E, FN.nodes[j], want, ga, da, m1); runfind(R, FN.nodes[j], want, gb, db, m2);
        bool same = da.l1 == db.l1 && da.n2 == db.n2 && da.n3 == db.n3 && da.n4 == db.n4 && da.d1 == db.d1 && da.d2 == db.d2 && da.d3 == db.d3 && da.d4 == db.d4 && da.sols == db.sols && ga == gb;
        sprintf(buf, "  REF max2 %d: fast n2 %lld n3 %lld n4 %lld d3 %lld d4 %lld sols %lld | ref n2 %lld n3 %lld n4 %lld d3 %lld d4 %lld sols %lld | %s\n", refmax2,
                da.n2, da.n3, da.n4, da.d3, da.d4, da.sols, db.n2, db.n3, db.n4, db.d3, db.d4, db.sols, same ? "SAME" : "MISMATCH");
        lines += buf; if (same) rs++; else rd++;
        E->max2 = -1;
      }
      std::lock_guard<std::mutex> lk(mu);
      fputs(lines.c_str(), out); fflush(out);
      passed += lp; failed += lf; nr_pass += np; nr_fail += nf; ref_same += rs; ref_diff += rd;
      printf("node %d (cover %u): %d found, %d missed, %.0f ms\n", j, FN.cover(S, FN.nodes[j]), lp, lf, ms);
    }
  }
  fprintf(out, "SUMMARY class %d: controls found %d missed %d unplaced %d; no-reduction members passing %d failing %d; reference same %d different %d\n",
          ci, passed, failed, unplaced, nr_pass, nr_fail, ref_same, ref_diff);
  fclose(out);
  printf("SUMMARY class %d: controls found %d missed %d unplaced %d; no-reduction members passing %d failing %d; reference same %d different %d\n",
         ci, passed, failed, unplaced, nr_pass, nr_fail, ref_same, ref_diff);
  return failed || unplaced || nr_fail || ref_diff ? 1 : 0;
}
