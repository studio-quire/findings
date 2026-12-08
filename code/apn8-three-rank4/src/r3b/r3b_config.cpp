// r3b_config.cpp -- classify the 3-dim spaces S spanned by three rank-4 forms with pairwise complementary radicals,
// up to GL(8,2) (Claude Opus 5.5, 2026-11-26). Output: runs/r3b/config.txt (by redirection).
// Normal form in r3b_conf.h. Checks:
//  1. the S_3 part of H acts on (a,b,c) by permuting entries (computed by pullback and re-reading the forms);
//  2. orbits of H on Nd^3 (Nd = the 28 nondegenerate 4x4 alternating forms) by union-find over generators, then for
//     each orbit the stabiliser by brute force over all 120960 elements of H, |orbit| * |stab| = 120960;
//  3. for each orbit: ranks of the seven forms of S, the radical of D = A+B+C, the relations among a, b, c;
//  4. Stab(S) in GL(8,2) computed from 8x8 pullbacks (stab_S) has the same order as the triple's stabiliser in H,
//     and its orbits on points;
//  5. rank D = 4 exactly when a + b + c = 0 (the dependent-four case, excluded here).
#include "r3b_conf.h"
#include <map>
#include <string>
#include <set>

static int nd_list[28], nd_index[64];

static int find(std::vector<int> &p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }

// read the triple (a,b,c) of a space spanned by three rank-4 forms with radicals X, Y, Z
static bool read_triple(u32 f1, u32 f2, u32 f3, unsigned &ma, unsigned &mb, unsigned &mc) {
  u32 fs[3] = {f1, f2, f3}; int got = 0;
  for (int i = 0; i < 3; i++) {
    Rows R = to_rows(fs[i]); u8 kb[8]; int d = kernel_basis(R, kb);
    if (d != 4) return false;
    PS rs; radical_set(R, rs);
    bool inX = true, inY = true, inZ = true;
    for (int v = 1; v < 256; v++) if (rs.has(v)) { if (!is_X(v)) inX = false; if (!is_Y(v)) inY = false; if (!is_Z(v)) inZ = false; }
    A4 q;
    if (inX) { for (int r = 0; r < 4; r++) q.r[r] = (u8)(R.r[4 + r] >> 4); ma = a4code(q); got |= 1; }
    else if (inY) { for (int r = 0; r < 4; r++) q.r[r] = (u8)(R.r[r] & 15); mb = a4code(q); got |= 2; }
    else if (inZ) { for (int r = 0; r < 4; r++) q.r[r] = (u8)(R.r[r] & 15); mc = a4code(q); got |= 4; }
    else return false;
  }
  return got == 7;
}

int main() {
  int n = 0; for (int m = 0; m < 64; m++) { nd_index[m] = -1; if (a4nondeg(m)) { nd_index[m] = n; nd_list[n++] = m; } }
  printf("nondegenerate 4x4 alternating forms: %d (expect 28)\n", n);
  auto gl4 = r3_gl4();
  printf("|GL(4,2)| = %zu (expect 20160)\n", gl4.size());
  // act[g][i] = index of g*nd_list[i]
  std::vector<std::array<u8, 28>> act(gl4.size());
  for (size_t g = 0; g < gl4.size(); g++) for (int i = 0; i < 28; i++) {
    unsigned m = a4pull(nd_list[i], gl4[g]); if (nd_index[m] < 0) { printf("FAIL: congruence left Nd\n"); return 1; }
    act[g][i] = (u8)nd_index[m];
  }
  // check 1: the S_3 part, by pullback of the 8x8 forms
  {
    const int perm_expect[6][3] = {{0,1,2},{1,0,2},{2,1,0},{0,2,1},{-1,-1,-1},{-1,-1,-1}};
    int bad = 0;
    for (int k = 0; k < 6; k++) {
      Lin s = s3_map(k); if (!invertible(s)) { printf("FAIL: s3_map %d singular\n", k); return 1; }
      // every triple: the pulled-back forms re-read as (a',b',c') must be one fixed permutation of (a,b,c)
      int seen_perm[3] = {-1, -1, -1}; bool consistent = true;
      { // the permutation, read off a triple with distinct entries
        unsigned t[3] = {(unsigned)nd_list[0], (unsigned)nd_list[1], (unsigned)nd_list[2]};
        SConf K = make_sconf(t[0], t[1], t[2]);
        unsigned out[3] = {0, 0, 0};
        if (!read_triple(pullback_code(K.cA, s), pullback_code(K.cB, s), pullback_code(K.cC, s), out[0], out[1], out[2])) consistent = false;
        for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) if (out[j] == t[i]) seen_perm[j] = i;
      }
      for (int i0 = 0; i0 < 28 && consistent; i0++) for (int j0 = 0; j0 < 28 && consistent; j0++) for (int k0 = 0; k0 < 28; k0++) {
        unsigned t[3] = {(unsigned)nd_list[i0], (unsigned)nd_list[j0], (unsigned)nd_list[k0]};
        SConf K = make_sconf(t[0], t[1], t[2]);
        u32 pa = pullback_code(K.cA, s), pb = pullback_code(K.cB, s), pc = pullback_code(K.cC, s);
        unsigned na = 0, nb = 0, nc = 0; if (!read_triple(pa, pb, pc, na, nb, nc)) { consistent = false; break; }
        unsigned out[3] = {na, nb, nc};
        if (seen_perm[0] < 0 && t[0] != t[1] && t[1] != t[2] && t[0] != t[2])
          for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) if (out[j] == t[i]) seen_perm[j] = i;
        if (seen_perm[0] >= 0) for (int j = 0; j < 3; j++) if (out[j] != t[seen_perm[j]]) consistent = false;
      }
      printf("S_3 element %d: (a,b,c) -> entries (%d,%d,%d) of the old triple%s\n", k, seen_perm[0], seen_perm[1], seen_perm[2],
             consistent ? "" : "  INCONSISTENT");
      if (!consistent) bad++;
      if (k < 4) for (int j = 0; j < 3; j++) if (seen_perm[j] != perm_expect[k][j]) { printf("  (differs from the derivation)\n"); bad++; break; }
    }
    if (bad) { printf("FAIL: S_3 action check\n"); return 1; }
  }
  // the six permutations of entries, as index maps
  const int P6[6][3] = {{0,1,2},{1,0,2},{2,1,0},{0,2,1},{1,2,0},{2,0,1}};
  // check 2: orbits by union-find over generators: all of GL(4,2) restricted to 40 random elements plus transpositions,
  // then verified by stabilisers over the whole group.
  const int NT = 28 * 28 * 28;
  std::vector<int> par(NT); for (int i = 0; i < NT; i++) par[i] = i;
  auto tidx = [](int i, int j, int k) { return (i * 28 + j) * 28 + k; };
  std::vector<int> gens; for (int r = 0; r < 40; r++) gens.push_back(rand() % (int)gl4.size());
  for (int i = 0; i < 28; i++) for (int j = 0; j < 28; j++) for (int k = 0; k < 28; k++) {
    int x = tidx(i, j, k);
    for (int g : gens) { int y = tidx(act[g][i], act[g][j], act[g][k]); int rx = find(par, x), ry = find(par, y); if (rx != ry) par[rx] = ry; }
    int e[3] = {i, j, k};
    for (int p = 1; p < 3; p++) { int y = tidx(e[P6[p][0]], e[P6[p][1]], e[P6[p][2]]); int rx = find(par, x), ry = find(par, y); if (rx != ry) par[rx] = ry; }
  }
  std::map<int, std::vector<int>> orbits;
  for (int x = 0; x < NT; x++) orbits[find(par, x)].push_back(x);
  printf("orbits of H on Nd^3: %zu\n", orbits.size());
  int tot = 0, ok_all = 1, cls = 0;
  std::vector<int> adm_reps;
  for (auto &kv : orbits) {
    int rep = *std::min_element(kv.second.begin(), kv.second.end());
    int i = rep / 784, j = rep / 28 % 28, k = rep % 28;
    long long st = 0;
    for (size_t g = 0; g < gl4.size(); g++) {
      int e[3] = {act[g][i], act[g][j], act[g][k]};
      for (int p = 0; p < 6; p++) if (e[P6[p][0]] == i && e[P6[p][1]] == j && e[P6[p][2]] == k) st++;
    }
    long long osz = (long long)kv.second.size();
    bool ok = osz * st == 120960; if (!ok) ok_all = 0;
    tot += (int)osz;
    unsigned ma = nd_list[i], mb = nd_list[j], mc = nd_list[k];
    SConf K = make_sconf(ma, mb, mc);
    auto rk6 = [](unsigned m) { A4 a = a4_from6(m); return rank4(a.r); };
    int rD = rank_of(K.D);
    PS rD_set; radical_set(K.D, rD_set);
    int meets = 0; for (int v = 1; v < 256; v++) if (rD_set.has(v) && (is_X(v) || is_Y(v) || is_Z(v))) meets++;
    int rAB = rank_of(to_rows(K.cA ^ K.cB)), rAC = rank_of(to_rows(K.cA ^ K.cC)), rBC = rank_of(to_rows(K.cB ^ K.cC));
    bool admissible = rD != 4 && meets == 0;
    printf("orbit rep (a,b,c) = (%02x,%02x,%02x): size %lld, stab %lld %s | a=b %d b=c %d a=c %d | rank a+b %d a+c %d b+c %d a+b+c %d"
           " | rank A,B,C %d,%d,%d A+B,A+C,B+C %d,%d,%d D %d, rad D meets XYZ in %d | %s\n",
           ma, mb, mc, osz, st, ok ? "ok" : "MISMATCH", ma == mb, mb == mc, ma == mc, rk6(ma ^ mb), rk6(ma ^ mc), rk6(mb ^ mc),
           rk6(ma ^ mb ^ mc), rank_of(K.A), rank_of(K.B), rank_of(K.C), rAB, rAC, rBC, rD, meets,
           rD == 4 ? "dependent four (excluded)" : (meets ? "D's radical meets a rank-4 radical: impossible" : "ADMISSIBLE"));
    if (admissible) adm_reps.push_back(rep);
    cls++;
  }
  printf("total triples %d (expect %d); all orbit-stabiliser checks %s\n", tot, NT, ok_all ? "ok" : "FAILED");
  // check 5
  {
    int bad = 0, cnt4 = 0;
    for (int i = 0; i < 28; i++) for (int j = 0; j < 28; j++) for (int k = 0; k < 28; k++) {
      SConf K = make_sconf(nd_list[i], nd_list[j], nd_list[k]);
      bool r4 = rank_of(K.D) == 4, zero = (nd_list[i] ^ nd_list[j] ^ nd_list[k]) == 0;
      if (r4) cnt4++;
      if (r4 != zero) bad++;
    }
    printf("rank D = 4 for %d triples; 'rank D = 4 iff a+b+c = 0' fails on %d\n", cnt4, bad);
  }
  // check 4: Stab(S) from 8x8 pullbacks, and its orbits on points
  printf("admissible classes: %zu\n", adm_reps.size());
  for (int rep : adm_reps) {
    int i = rep / 784, j = rep / 28 % 28, k = rep % 28;
    SConf K = make_sconf(nd_list[i], nd_list[j], nd_list[k]);
    auto st = stab_S(K, gl4);
    // closure check: compose two random elements, still in the list
    std::set<std::array<u8, 8>> sset; for (auto &h : st) { std::array<u8, 8> c; memcpy(c.data(), h.c, 8); sset.insert(c); }
    int closed = 1;
    for (int r = 0; r < 200 && !st.empty(); r++) {
      Lin h = compose(st[rand() % st.size()], st[rand() % st.size()]);
      std::array<u8, 8> c; memcpy(c.data(), h.c, 8); if (!sset.count(c)) closed = 0;
    }
    // orbits on points
    std::vector<int> seen(256, 0); std::map<std::string, int> osz;
    std::vector<std::string> parts;
    for (int v = 1; v < 256; v++) if (!seen[v]) {
      std::set<int> orb; for (auto &h : st) orb.insert(apply(h, v));
      for (int w : orb) seen[w] = 1;
      const char *kind = is_X(v) ? "X" : is_Y(v) ? "Y" : is_Z(v) ? "Z" : "u";
      char buf[32]; sprintf(buf, "%s%zu", kind, orb.size()); parts.push_back(buf);
    }
    std::sort(parts.begin(), parts.end());
    printf("class (%02x,%02x,%02x): |Stab(S)| from 8x8 pullbacks = %zu, %s under composition; orbits on points:",
           nd_list[i], nd_list[j], nd_list[k], st.size(), closed ? "closed" : "NOT CLOSED");
    for (auto &p : parts) printf(" %s", p.c_str());
    printf("\n");
  }
  return 0;
}
