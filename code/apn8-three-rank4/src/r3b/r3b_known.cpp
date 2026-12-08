// r3b_known.cpp -- the known functions with three or four rank-4 components, in search B's coordinates
// (Claude Opus 5.5, 2026-11-26).
// usage: r3b_known <scan-known.txt> <out keys file>
// For every HIT line of r3b_scan (8 basis forms): the rank-4 forms; for each triple of them (one for three, four for
// four) the class of its span S (from the relations of the triple (a,b,c), r3b_config), the transport onto the class
// representative, T as 5 cosets, a from-scratch check of the transported S8 (radicals partition V \ 0, lookup table
// APN), and T's canonical form under Stab(S_rep). Writes one K line per (table, triple):
//   K <class> <canonical T: 5 hex> n4 <n4> src <file> <index> T <transported T: 5 hex>
// and prints the number of distinct classes, per list and overall.
#include "r3b_known.h"
#include "r3b_engine.h"
#include <fstream>
#include <sstream>
#include <string>

static int nd_index[64];

// relations of a triple: equalities and ranks of sums, as in r3b_config; identifies the class (r3b_classes.h)
static int class_of_triple(unsigned ma, unsigned mb, unsigned mc) {
  auto rk = [](unsigned m) { A4 a = a4_from6(m); return rank4(a.r); };
  // canonical profile: sort-invariant description
  int eq = (ma == mb) + (mb == mc) + (ma == mc);
  int r[3] = {rk(ma ^ mb), rk(ma ^ mc), rk(mb ^ mc)}; std::sort(r, r + 3);
  int r3 = rk(ma ^ mb ^ mc);
  // the seven admissible classes' profiles (runs/r3b/config.txt)
  if (eq == 3) return 0;                                          // eee
  if (eq == 1 && r[2] == 4) return 1;                             // eef-adj: a=b, the others rank 4
  if (eq == 1 && r[2] == 2) return 2;                             // eef-dis
  if (eq == 0 && r[0] == 4 && r3 == 2) return 3;                  // star
  if (eq == 0 && r[2] == 2) return 4;                             // 3K2
  if (eq == 0 && r[0] == 2 && r[1] == 4) return 5;                // P4
  if (eq == 0 && r[0] == 2 && r[1] == 2 && r[2] == 4) return 6;   // P3+K2
  return -1;                                                      // includes the triangle (a+b+c = 0)
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: r3b_known <scan> <out>\n"); return 2; }
  auto gl4 = r3_gl4();
  std::vector<Space *> sp(7, nullptr); std::vector<Canon *> cn(7, nullptr);
  auto space = [&](int ci) { if (!sp[ci]) { sp[ci] = new Space; sp[ci]->build(R3_CLASSES[ci].ma, R3_CLASSES[ci].mb, R3_CLASSES[ci].mc); cn[ci] = new Canon(*sp[ci]); } return sp[ci]; };
  std::ifstream in(argv[1]); FILE *out = fopen(argv[2], "w");
  std::string line; int nt = 0, bad = 0;
  std::map<std::pair<int, TKey>, std::vector<std::string>> classes3; // n4 = 3: (class, key) -> tables
  std::map<std::string, std::set<std::string>> four;                 // n4 = 4: table -> its four (class,key) strings
  std::map<std::string, int> src_count;
  while (std::getline(in, line)) {
    if (line.rfind("HIT ", 0) != 0) continue;
    std::istringstream is(line); std::string tag, file, tok; long long idx; unsigned ccz; int n4 = 0;
    is >> tag >> file >> idx >> ccz >> tok >> n4;
    while (is >> tok && tok != "forms") {}
    u32 bf[8]; for (int i = 0; i < 8; i++) { is >> tok; bf[i] = (u32)strtoul(tok.c_str(), 0, 16); }
    nt++;
    // rank-4 forms
    std::vector<u32> r4; u32 c = 0;
    for (unsigned g = 1; g < 256; g++) { int bit = (int)__popcnt(g ^ (g - 1)) - 1; c ^= bf[bit]; if (rank_of(to_rows(c)) == 4) r4.push_back(c); }
    if ((int)r4.size() != n4) { printf("MISMATCH rank-4 count %s %lld\n", file.c_str(), idx); bad++; continue; }
    std::string fname = file.substr(file.find_last_of("\\/") + 1);
    src_count[fname]++;
    std::vector<std::array<int, 3>> triples;
    if (n4 == 3) triples.push_back({0, 1, 2});
    else for (int x = 0; x < 4; x++) { std::array<int, 3> t; int k = 0; for (int y = 0; y < 4; y++) if (y != x) t[k++] = y; triples.push_back(t); }
    for (auto &tr : triples) {
      u32 F[3] = {r4[tr[0]], r4[tr[1]], r4[tr[2]]};
      // read the triple after moving the radicals to X, Y, Z
      u8 k1[8]; rad_basis(F[0], k1); PS r2, r3; radical_set(to_rows(F[1]), r2); radical_set(to_rows(F[2]), r3);
      Lin m; bool okm = true;
      for (int i = 0; i < 4; i++) { int f = 0; u8 q = 0; for (int v = 1; v < 256; v++) if (r2.has(v) && r3.has(k1[i] ^ v)) { q = (u8)v; f++; } if (f != 1) okm = false; m.c[i] = k1[i]; m.c[4 + i] = q; }
      if (!okm || !invertible(m)) { printf("RADICALS not pairwise complementary: %s %lld\n", fname.c_str(), idx); bad++; continue; }
      Rows G1 = pullback(to_rows(F[0]), m), G2 = pullback(to_rows(F[1]), m), G3 = pullback(to_rows(F[2]), m);
      A4 qa, qb, qc;
      for (int r = 0; r < 4; r++) { qa.r[r] = (u8)(G1.r[4 + r] >> 4); qb.r[r] = (u8)(G2.r[r] & 15); qc.r[r] = (u8)(G3.r[r] & 15); }
      int ci = class_of_triple(a4code(qa), a4code(qb), a4code(qc));
      if (ci < 0) { printf("TRIPLE of no admissible class: %s %lld\n", fname.c_str(), idx); bad++; continue; }
      Space &S = *space(ci);
      u32 tb[5]; Lin h;
      if (!transport(S, bf, F[0], F[1], F[2], gl4, tb, h)) { printf("TRANSPORT failed: %s %lld class %d\n", fname.c_str(), idx, ci); bad++; continue; }
      int ranks[9], n4b; bool apn; bool part = check_s8(S, tb, ranks, n4b, apn);
      if (!part || !apn || n4b != n4) { printf("CHECK failed after transport: %s %lld\n", fname.c_str(), idx); bad++; continue; }
      TKey key = cn[ci]->canon(tb);
      fprintf(out, "K %d %07x %07x %07x %07x %07x n4 %d src %s %lld T %07x %07x %07x %07x %07x\n", ci, key[0], key[1], key[2], key[3], key[4], n4,
              fname.c_str(), idx, tb[0], tb[1], tb[2], tb[3], tb[4]);
      char buf[128]; sprintf(buf, "%d:%07x%07x%07x%07x%07x", ci, key[0], key[1], key[2], key[3], key[4]);
      if (n4 == 3) classes3[{ci, key}].push_back(fname + ":" + std::to_string(idx));
      else four[fname + ":" + std::to_string(idx)].insert(buf);
    }
  }
  fclose(out);
  printf("tables read %d, failures %d\n", nt, bad);
  for (auto &kv : src_count) printf("  %s: %d tables\n", kv.first.c_str(), kv.second);
  // three rank-4: distinct classes, per class of S, and which lists hold each
  std::map<int, int> per_class; std::map<std::string, int> per_lists;
  for (auto &kv : classes3) {
    per_class[kv.first.first]++;
    std::set<std::string> lists; for (auto &s : kv.second) lists.insert(s.substr(0, s.find(':')));
    std::string ls; for (auto &l : lists) ls += l + " ";
    per_lists[ls]++;
  }
  printf("three rank-4 components: %zu EA classes (distinct canonical forms)\n", classes3.size());
  for (auto &kv : per_class) printf("  class of S %d (%s): %d\n", kv.first, R3_CLASSES[kv.first].name, kv.second);
  for (auto &kv : per_lists) printf("  held by [ %s]: %d\n", kv.first.c_str(), kv.second);
  // four rank-4: classes = distinct sets of four keys
  std::map<std::set<std::string>, std::vector<std::string>> fc;
  for (auto &kv : four) fc[kv.second].push_back(kv.first);
  printf("four rank-4 components: %zu tables, %zu EA classes (distinct sets of four (class, canonical T))\n", four.size(), fc.size());
  std::map<std::string, int> fl;
  for (auto &kv : fc) { std::set<std::string> lists; for (auto &s : kv.second) lists.insert(s.substr(0, s.find(':'))); std::string ls; for (auto &l : lists) ls += l + " "; fl[ls]++; }
  for (auto &kv : fl) printf("  held by [ %s]: %d\n", kv.first.c_str(), kv.second);
  std::map<int, int> fourcls; for (auto &kv : fc) for (auto &s : kv.first) fourcls[s[0] - '0']++;
  printf("  their triples by class of S:"); for (auto &kv : fourcls) printf(" %d:%d", kv.first, kv.second); printf("\n");
  return bad ? 1 : 0;
}
