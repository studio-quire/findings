// k3b_config.cpp -- configuration checks for the dependent-four case (search B, Claude Opus 5.5, 2026-11-24).
// 1. sums of two rank-4 forms with complementary radicals have rank 8 (so "three sum to zero" can't happen)
// 2. with radicals normalised to (X, Y, diag): all (a,b,c) in ND4^3 for which D = A+B+C has rank 4 with radical
//    complementary to X, Y, diag; their number, the identity a^-1+b^-1+c^-1 = 0, rad D = graph(a^-1 b)
// 3. orbits of those triples under diag(g,g), g in GL(4,2): orbit size, stabiliser, Burnside
// 4. Stab(S) in GL(8,2): built, closed under composition, maps S to S, acts on {A,B,C,D} as S_4
// 5. sets of four pairwise complementary 4-spaces: orbits by the invariant N (cf. Kurz Table 9.3, r = 4: 3 point sets)
#include "k3b_config.h"
#include <map>
#include <set>

static int fails = 0;
#define CHECK(cond, ...) do { if (!(cond)) { fails++; printf("FAIL: "); printf(__VA_ARGS__); printf("\n"); } } while (0)

static void a4_rows(const A4 &x, u8 *r) { memcpy(r, x.r, 4); }

int main() {
  // ---- ND4 ----
  std::vector<A4> nd;
  for (unsigned m = 0; m < 64; m++) { A4 x = a4_from6(m); if (rank4(x.r) == 4) nd.push_back(x); }
  printf("nondegenerate alternating 4x4: %zu (expect 28)\n", nd.size());
  CHECK(nd.size() == 28, "ND4 count");
  u8 z[4] = {0, 0, 0, 0};

  // ---- 1. sums of two rank-4 forms with complementary radicals ----
  {
    int bad = 0, tot = 0;
    for (auto &a : nd) for (auto &b : nd) {
      Rows A = block_form(z, z, a.r), B = block_form(b.r, z, z), C = block_form(b.r, b.r, b.r);
      Rows AB, AC, BC;
      for (int i = 0; i < 8; i++) { AB.r[i] = A.r[i] ^ B.r[i]; AC.r[i] = A.r[i] ^ C.r[i]; }
      Rows C2 = block_form(a.r, a.r, a.r);
      for (int i = 0; i < 8; i++) BC.r[i] = B.r[i] ^ C2.r[i];
      tot += 3;
      if (rank_of(AB) != 8) bad++;
      if (rank_of(AC) != 8) bad++;
      if (rank_of(BC) != 8) bad++;
    }
    printf("1. sums of two rank-4 forms with complementary radicals (X,Y), (X,diag), (Y,diag): %d checked, %d not rank 8\n", tot, bad);
    CHECK(bad == 0, "two-sum rank");
  }

  // ---- 2. valid triples ----
  struct Tr { int ia, ib, ic; };
  std::vector<Tr> T;
  int rank4D = 0, rank4D_notcompl = 0;
  for (int ia = 0; ia < 28; ia++) for (int ib = 0; ib < 28; ib++) for (int ic = 0; ic < 28; ic++) {
    Rows A = block_form(z, z, nd[ia].r), B = block_form(nd[ib].r, z, z), C = block_form(nd[ic].r, nd[ic].r, nd[ic].r);
    Rows D; for (int i = 0; i < 8; i++) D.r[i] = A.r[i] ^ B.r[i] ^ C.r[i];
    if (rank_of(D) != 4) continue;
    rank4D++;
    PS rd; radical_set(D, rd);
    bool ok = true;
    for (int x = 1; x < 16; x++) { if (rd.has(x) || rd.has(x << 4) || rd.has(x | (x << 4))) ok = false; }
    if (!ok) { rank4D_notcompl++; continue; }
    T.push_back({ia, ib, ic});
    // identity c^-1 = a^-1 + b^-1 and rad D = graph(a^-1 b)
    u8 ai[4], bi[4], ci[4], N[4];
    inv4(nd[ia].r, ai); inv4(nd[ib].r, bi); inv4(nd[ic].r, ci);
    for (int i = 0; i < 4; i++) CHECK((u8)(ai[i] ^ bi[i]) == ci[i], "inverse identity");
    mul4(ai, nd[ib].r, N); // N = a^-1 b as a row matrix: (N x)_i = row_i . x
    for (int x = 1; x < 16; x++) {
      u8 nx = 0; for (int i = 0; i < 4; i++) if (par8(N[i] & x)) nx |= (u8)(1u << i);
      CHECK(rd.has(x | (nx << 4)), "rad D graph");
    }
    // N^2 + N + I = 0
    u8 N2[4]; mul4(N, N, N2);
    for (int i = 0; i < 4; i++) CHECK((u8)(N2[i] ^ N[i] ^ (1u << i)) == 0, "N order 3");
  }
  printf("2. triples (a,b,c) in ND4^3: D rank 4 for %d, of which %d have rad D meeting X, Y or diag; valid %zu (expect 336)\n",
         rank4D, rank4D_notcompl, T.size());
  CHECK(T.size() == 336 && rank4D_notcompl == 0, "valid triple count");
  // the inverse pairs (alpha, beta) = (a^-1, b^-1): all pairs of ND4 with sum in ND4?
  {
    int cnt = 0;
    for (auto &x : nd) for (auto &y : nd) { u8 s[4]; for (int i = 0; i < 4; i++) s[i] = x.r[i] ^ y.r[i]; if (rank4(s) == 4) cnt++; }
    printf("   ordered pairs (alpha,beta) of ND4 with alpha+beta in ND4: %d (expect 336)\n", cnt);
    CHECK(cnt == 336, "alpha beta pairs");
  }

  // ---- 3. orbits under diag(g,g) ----
  auto gl4 = gl4_all();
  printf("|GL(4,2)| = %zu\n", gl4.size());
  CHECK(gl4.size() == 20160, "GL4");
  std::map<std::array<u8, 12>, int> tindex;
  auto key = [&](const u8 *a, const u8 *b, const u8 *c) { std::array<u8, 12> k; memcpy(&k[0], a, 4); memcpy(&k[4], b, 4); memcpy(&k[8], c, 4); return k; };
  for (size_t t = 0; t < T.size(); t++) tindex[key(nd[T[t].ia].r, nd[T[t].ib].r, nd[T[t].ic].r)] = (int)t;
  {
    // action: pullback by diag(g,g) on the 8-dim forms, read the blocks back
    long long fixsum = 0; std::set<int> orbit0; int stab0 = 0;
    for (auto &g : gl4) {
      Lin h = diag_gg(g);
      for (size_t t = 0; t < T.size(); t++) {
        Rows A = block_form(z, z, nd[T[t].ia].r), B = block_form(nd[T[t].ib].r, z, z);
        Rows C = block_form(nd[T[t].ic].r, nd[T[t].ic].r, nd[T[t].ic].r);
        Rows hA = pullback(A, h), hB = pullback(B, h), hC = pullback(C, h);
        u8 a2[4], b2[4], c2[4];
        for (int i = 0; i < 4; i++) { a2[i] = hA.r[4 + i] >> 4; b2[i] = hB.r[i] & 15; c2[i] = hC.r[i] & 15; }
        // block structure preserved?
        Rows A2 = block_form(z, z, a2), B2 = block_form(b2, z, z), C2 = block_form(c2, c2, c2);
        CHECK(memcmp(A2.r, hA.r, 8) == 0 && memcmp(B2.r, hB.r, 8) == 0 && memcmp(C2.r, hC.r, 8) == 0, "block shape");
        auto it = tindex.find(key(a2, b2, c2));
        CHECK(it != tindex.end(), "image valid");
        if (it == tindex.end()) continue;
        if (it->second == (int)t) fixsum++;
        if (t == 0) { orbit0.insert(it->second); if (it->second == 0) stab0++; }
      }
    }
    printf("3. orbit of triple 0 under diag(g,g): %zu, stabiliser %d (expect 336, 60); Burnside orbits = %lld/20160 = %.4f\n",
           orbit0.size(), stab0, fixsum, fixsum / 20160.0);
    CHECK(orbit0.size() == 336 && stab0 == 60 && fixsum == 20160, "orbit/stab/burnside");
  }

  // ---- 4. Stab(S) ----
  Config K; make_config(K);
  {
    // the configuration in the header is one of the valid triples
    auto it = tindex.find(key(K.a, K.b, K.c));
    CHECK(it != tindex.end(), "config is valid");
    printf("4. config: A %07x B %07x C %07x D %07x; ranks %d %d %d %d\n", K.cA, K.cB, K.cC, K.cD,
           rank_of(K.A), rank_of(K.B), rank_of(K.C), rank_of(K.D));
    u32 S[8] = {0, K.cA, K.cB, K.cA ^ K.cB, K.cC, K.cA ^ K.cC, K.cB ^ K.cC, K.cD};
    for (int i = 1; i < 8; i++) printf("   S element %d: rank %d\n", i, rank_of(to_rows(S[i])));
    make_stab(K);
    printf("   |Stab(S)| found: %zu (expect 1440)\n", K.stab.size());
    CHECK(K.stab.size() == 1440, "stab size");
    std::set<std::array<u8, 8>> G;
    for (auto &h : K.stab) { std::array<u8, 8> k; memcpy(&k[0], h.c, 8); G.insert(k); CHECK(invertible(h), "inv"); }
    CHECK(G.size() == K.stab.size(), "distinct");
    std::set<u32> Sset(S, S + 8);
    std::map<std::vector<int>, int> perms;
    for (auto &h : K.stab) {
      for (int i = 0; i < 8; i++) CHECK(Sset.count(pullback_code(S[i], h)), "maps S to S");
      std::vector<int> p; u32 four[4] = {K.cA, K.cB, K.cC, K.cD};
      for (int i = 0; i < 4; i++) { u32 im = pullback_code(four[i], h); int j = -1; for (int t = 0; t < 4; t++) if (four[t] == im) j = t; p.push_back(j); }
      perms[p]++;
    }
    printf("   permutations of (A,B,C,D) realised: %zu, each by %d..%d elements (expect 24, 60)\n", perms.size(),
           std::min_element(perms.begin(), perms.end(), [](auto &x, auto &y) { return x.second < y.second; })->second,
           std::max_element(perms.begin(), perms.end(), [](auto &x, auto &y) { return x.second < y.second; })->second);
    // closure
    long long notin = 0;
    for (auto &g : K.stab) for (auto &h : K.stab) { Lin c = compose(g, h); std::array<u8, 8> k; memcpy(&k[0], c.c, 8); if (!G.count(k)) notin++; }
    printf("   closure: %lld products outside (expect 0)\n", notin);
    CHECK(notin == 0, "closure");
    // brute force: every element of GL(8,2) of the form diag(g,g) or swap-type that fixes S is in the list? (sanity on a slice)
    // orbits of Stab(S) on the 255 points
    std::vector<int> seen(256, 0); std::vector<int> orbs;
    for (int p = 1; p < 256; p++) if (!seen[p]) {
      std::set<int> o; for (auto &h : K.stab) o.insert(apply(inverse(h), p));
      for (int q : o) seen[q] = 1; orbs.push_back((int)o.size());
    }
    printf("   Stab(S) orbits on nonzero points: sizes");
    for (int s : orbs) printf(" %d", s); printf("\n");
  }

  // ---- 5. four pairwise complementary 4-spaces ----
  {
    // ordered quadruples (X, Y, diag, graph N): N in GL(4,2) with N+I invertible; invariant = conjugacy class of N.
    // Classes of such N are determined by (char poly, min poly) since char polys have no linear factor.
    auto charmin = [&](const std::array<u8, 4> &g) {
      // matrix as columns g[i]; compute powers acting on vectors: min poly via Krylov on all vectors is overkill;
      // here: min poly = smallest monic p with p(N) = 0, degree <= 4, test all 2^d polys by degree
      u8 col[4]; for (int i = 0; i < 4; i++) col[i] = g[i];
      auto app = [&](const u8 *c, u8 v) { u8 w = 0; for (int i = 0; i < 4; i++) if (v >> i & 1) w ^= c[i]; return w; };
      // powers N^k as column lists
      u8 pw[5][4];
      for (int i = 0; i < 4; i++) pw[0][i] = (u8)(1u << i);
      for (int k = 1; k <= 4; k++) for (int i = 0; i < 4; i++) pw[k][i] = app(col, pw[k - 1][i]);
      for (int d = 1; d <= 4; d++) for (unsigned low = 0; low < (1u << d); low++) {
        // p(x) = x^d + sum_{k<d} low_k x^k
        bool zero = true;
        for (int i = 0; i < 4 && zero; i++) { u8 v = pw[d][i]; for (int k = 0; k < d; k++) if (low >> k & 1) v ^= pw[k][i]; if (v) zero = false; }
        if (zero) return (int)((1u << d) | low);
      }
      return -1;
    };
    std::map<int, int> classes; int count = 0;
    std::vector<std::array<u8, 4>> good;
    for (auto &g : gl4) {
      u8 v[4]; for (int i = 0; i < 4; i++) v[i] = (u8)(g[i] ^ (1u << i));
      if (rank4(v) != 4) continue;
      count++; classes[charmin(g)]++; good.push_back(g);
    }
    printf("5. N in GL(4,2) with N+I invertible: %d (expect 5824); by min poly:", count);
    for (auto &kv : classes) printf(" 0x%x:%d", kv.first, kv.second); printf("\n");
    CHECK(count == 5824, "N count");
    // all 24 orderings of (X, Y, diag, graph N): compute the invariant of each reordering
    // a 4-space is given by a basis; general machinery: (U1,U2,U3,U4) -> phi3, phi4 : U1 -> U2, N' = phi3^-1 phi4
    auto subspace_pts = [&](const std::vector<u8> &basis) { std::vector<u8> pts; for (unsigned m = 1; m < 16; m++) { u8 v = 0; for (int t = 0; t < 4; t++) if (m >> t & 1) v ^= basis[t]; pts.push_back(v); } return pts; };
    auto inv_of = [&](const std::vector<u8> U[4]) {
      // V = U1 + U2; for u in U1 basis, phi3(u) = the w in U2 with u+w in U3; same for U4
      auto P2 = subspace_pts(U[1]), P3 = subspace_pts(U[2]), P4 = subspace_pts(U[3]);
      std::set<u8> S2(P2.begin(), P2.end()), S3(P3.begin(), P3.end()), S4(P4.begin(), P4.end());
      auto phi = [&](const std::set<u8> &St, u8 u) { for (u8 w : S2) if (St.count(u ^ w)) return w; return (u8)0; };
      // N' = phi3^-1 phi4 on U1: for basis u_i of U1, phi4(u_i) in U2, then phi3^-1 of it in U1
      std::map<u8, u8> phi3inv; for (unsigned m = 1; m < 16; m++) { u8 u = 0; for (int t = 0; t < 4; t++) if (m >> t & 1) u ^= U[0][t]; phi3inv[phi(S3, u)] = u; }
      // matrix of N' in basis U[0]: column i = coordinates of phi3inv(phi4(u_i))
      std::array<u8, 4> col;
      for (int i = 0; i < 4; i++) {
        u8 im = phi3inv[phi(S4, U[0][i])];
        // coordinates in basis U[0]
        u8 c = 0; for (unsigned m = 1; m < 16; m++) { u8 u = 0; for (int t = 0; t < 4; t++) if (m >> t & 1) u ^= U[0][t]; if (u == im) c = (u8)m; }
        col[i] = c;
      }
      return charmin(col);
    };
    std::map<std::vector<int>, int> unordered; // sorted multiset of invariants over 24 orderings -> count of N
    std::map<std::vector<int>, std::array<u8, 4>> rep;
    for (auto &g : good) {
      std::vector<u8> U[4];
      for (int i = 0; i < 4; i++) { U[0].push_back((u8)(1u << i)); U[1].push_back((u8)(1u << (4 + i))); U[2].push_back((u8)((1u << i) | (1u << (4 + i)))); U[3].push_back((u8)((1u << i) | (g[i] << 4))); }
      std::vector<int> invs; int perm[4] = {0, 1, 2, 3};
      do { std::vector<u8> W[4]; for (int i = 0; i < 4; i++) W[i] = U[perm[i]]; invs.push_back(inv_of(W)); } while (std::next_permutation(perm, perm + 4));
      std::sort(invs.begin(), invs.end());
      std::vector<int> uniq(invs); uniq.erase(std::unique(uniq.begin(), uniq.end()), uniq.end());
      unordered[uniq]++; rep[uniq] = g;
    }
    printf("   unordered classes (sets of min polys over the 24 orderings): %zu (Kurz Table 9.3, r=4: 3 point sets)\n", unordered.size());
    CHECK(unordered.size() == 3, "three classes");
    for (auto &kv : unordered) {
      printf("   class {"); for (int x : kv.first) printf(" 0x%x", x); printf(" }: %d of the 5824 N", kv.second);
      // point-set invariant: lines and 3-spaces inside the union of the four solids
      auto g = rep[kv.first];
      std::vector<int> in(256, 0);
      for (int x = 1; x < 16; x++) { in[x] = 1; in[x << 4] = 1; in[x | (x << 4)] = 1; u8 nx = 0; for (int i = 0; i < 4; i++) if (x >> i & 1) nx ^= g[i]; in[x | (nx << 4)] = 1; }
      long long lines = 0;
      for (int p = 1; p < 256; p++) for (int q = p + 1; q < 256; q++) if (in[p] && in[q] && in[p ^ q]) lines++;
      lines /= 3;
      // planes (3-dim) inside the union
      long long planes = 0;
      for (int p = 1; p < 256; p++) if (in[p]) for (int q = p + 1; q < 256; q++) if (in[q] && in[p ^ q]) for (int r = q + 1; r < 256; r++)
        if (in[r] && in[r ^ p] && in[r ^ q] && in[r ^ p ^ q]) planes++;
      planes /= 28; // each plane is counted once per unordered independent triple {p<q<r}: 7*6*4/6 = 28
      // secant profile: for each point outside the union, the number of lines through it with both other points inside
      // with the dimension of the span of the union points on those lines
      std::map<int, int> prof;
      for (int p = 1; p < 256; p++) if (!in[p]) {
        int s = 0; u8 basis[8]; int dim = 0;
        for (int q = 1; q < 256; q++) if (q != p && in[q] && in[q ^ p]) {
          s++; u8 v = (u8)q;
          for (int t = 0; t < dim; t++) if ((v ^ basis[t]) < v) v ^= basis[t];
          if (v) { basis[dim++] = v; std::sort(basis, basis + dim, [](u8 x, u8 y) { return x > y; }); }
        }
        prof[(s / 2) * 10 + dim]++;
      }
      printf("; lines in union %lld, planes in union %lld; outside points by secant lines through them:", lines, planes);
      for (auto &pv : prof) printf(" %d:%d", pv.first, pv.second);
      printf("\n");
    }
    // our configuration's class
    u8 ai[4], N[4]; inv4(K.a, ai); mul4(ai, K.b, N);
    std::array<u8, 4> ncol; for (int i = 0; i < 4; i++) { u8 c = 0; for (int r = 0; r < 4; r++) if (N[r] >> i & 1) c |= (u8)(1u << r); ncol[i] = c; }
    printf("   our radicals: N = a^-1 b has min poly 0x%x (x^2+x+1 = 0x7)\n", charmin(ncol));
    CHECK(charmin(ncol) == 7, "our N");
    // how many valid triples share our N (ordered radicals fixed)?
    int same = 0;
    for (auto &t : T) { u8 ai2[4], N2[4]; inv4(nd[t.ia].r, ai2); mul4(ai2, nd[t.ib].r, N2); if (memcmp(N2, N, 4) == 0) same++; }
    printf("   valid triples with the same N (ordered radicals fixed): %d (expect 336/112 = 3)\n", same);
    CHECK(same == 3, "three per N");
  }
  printf("%s (%d failures)\n", fails ? "FAILED" : "ALL CHECKS PASSED", fails);
  return fails ? 1 : 0;
}
