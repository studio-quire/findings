// k3b_known.cpp -- the known functions with rank-4 components (search B, Claude Opus 5.5, 2026-11-24).
// For each lookup table: quadratic? APN by direct evaluation? rank distribution of components; the rank-4 components,
// whether their forms are linearly independent, whether their radicals are pairwise complementary; an EA invariant.
// usage: k3b_known <lut file> [out file]
#include "k3b_known.h"

static int rank_of_bytes(std::vector<u8> v) {
  int r = 0;
  for (int col = 7; col >= 0; col--) {
    int piv = -1; for (size_t i = r; i < v.size(); i++) if (v[i] >> col & 1) { piv = (int)i; break; }
    if (piv < 0) continue; std::swap(v[piv], v[r]);
    for (size_t i = 0; i < v.size(); i++) if ((int)i != r && (v[i] >> col & 1)) v[i] ^= v[r];
    r++;
  }
  return r;
}

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: k3b_known <lut file> [out]\n"); return 2; }
  std::ifstream in(argv[1]); std::string line; int idx = 0;
  FILE *out = argc > 2 ? fopen(argv[2], "w") : stdout;
  std::map<int, int> by4; std::map<std::string, std::vector<int>> inv4; int nonapn = 0, nonquad = 0, bad = 0;
  int dep4 = 0, noncompl = 0;
  while (std::getline(in, line)) {
    Lut L; if (!parse_lut(line, L)) { if (line.size() > 2) bad++; continue; }
    idx++;
    bool q = is_quadratic(L); int du = diff_uniformity(L);
    if (!q) { nonquad++; fprintf(out, "%d notquadratic du=%d\n", idx, du); continue; }
    if (du != 2) { nonapn++; fprintf(out, "%d notAPN du=%d\n", idx, du); continue; }
    int hist[9] = {0}; std::vector<u8> b4; std::vector<u32> f4;
    for (unsigned b = 1; b < 256; b++) { u32 f = component_form(L, b); int r = rank_of(to_rows(f)); hist[r]++; if (r == 4) { b4.push_back((u8)b); f4.push_back(f); } }
    int n4 = (int)b4.size(); by4[n4]++;
    int rk = rank_of_bytes(b4);
    bool compl_ok = true;
    for (int i = 0; i < n4; i++) for (int j = i + 1; j < n4; j++) { PS r1, r2; radical_set(to_rows(f4[i]), r1); radical_set(to_rows(f4[j]), r2); if (r1.meets(r2)) compl_ok = false; }
    if (!compl_ok) noncompl++;
    u8 pi[256]; bool od = ortho_derivative(L, pi);
    std::string inv = od ? od_invariant(pi) : "odfail";
    fprintf(out, "%d ranks 8:%d 6:%d 4:%d 2:%d rank4-b-span %d compl %d inv %s\n", idx, hist[8], hist[6], hist[4], hist[2], rk, compl_ok, inv.c_str());
    if (n4 == 4) { inv4[inv].push_back(idx); if (rk < 4) dep4++; }
  }
  fprintf(out, "summary: %d tables (%d unparsable lines), %d not quadratic, %d not APN\n", idx, bad, nonquad, nonapn);
  for (auto &kv : by4) fprintf(out, "  quadratic APN with %d rank-4 components: %d tables\n", kv.first, kv.second);
  fprintf(out, "  with four rank-4: %zu distinct invariants; dependent rank-4 forms in %d tables; non-complementary radicals in %d tables\n", inv4.size(), dep4, noncompl);
  for (auto &kv : inv4) { fprintf(out, "  class:"); for (int i : kv.second) fprintf(out, " %d", i); fprintf(out, "\n"); }
  if (out != stdout) fclose(out);
  return 0;
}
