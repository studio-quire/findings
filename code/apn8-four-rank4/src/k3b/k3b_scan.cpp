// k3b_scan.cpp -- every known 8-bit list: rank-4 components, dependence, classes (Claude Opus 5.5, 2026-11-24).
// usage: k3b_scan <reference: k3b_known output> <lut file>...
// For each table: algebraic degree (Moebius); if quadratic, the ranks of all 255 component forms; for tables with four
// or more rank-4 components, whether those forms are dependent, APN by direct evaluation, and the EA invariant of
// k3b_known.h, compared with the reference invariants (the 26 seed tables with four).
#include "k3b_known.h"
#include <omp.h>
#include <mutex>

static int degree(const Lut &L) {
  int deg = 0;
  for (int i = 0; i < 8; i++) {
    u8 f[256]; for (int x = 0; x < 256; x++) f[x] = (u8)(L.v[x] >> i & 1);
    for (int s = 1; s < 256; s <<= 1) for (int x = 0; x < 256; x++) if (x & s) f[x] ^= f[x ^ s];
    for (int m = 0; m < 256; m++) if (f[m]) deg = std::max(deg, (int)__popcnt(m));
  }
  return deg;
}
static int rank_bytes(std::vector<u8> v) {
  int r = 0;
  for (int col = 7; col >= 0; col--) { int p = -1; for (size_t i = r; i < v.size(); i++) if (v[i] >> col & 1) { p = (int)i; break; } if (p < 0) continue; std::swap(v[p], v[r]); for (size_t i = 0; i < v.size(); i++) if ((int)i != r && (v[i] >> col & 1)) v[i] ^= v[r]; r++; }
  return r;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: k3b_scan <reference> <lut files>\n"); return 2; }
  std::map<std::string, std::string> ref; // invariant -> seed line
  { std::ifstream in(argv[1]); std::string s; while (std::getline(in, s)) { size_t p = s.find(" inv "); if (p == std::string::npos || s.find(" 4:4 ") == std::string::npos) continue; ref[s.substr(p + 5)] = s.substr(0, s.find(' ')); } }
  printf("reference invariants (four rank-4): %zu\n", ref.size());
  for (int fi = 2; fi < argc; fi++) {
    std::ifstream in(argv[fi]); std::string s; long long lineno = 0;
    long long tot = 0, bad = 0, nonquad = 0, hist[256] = {0}, dep = 0, notapn4 = 0;
    std::map<std::string, long long> inv4; std::mutex mu;
    std::vector<std::string> batch; std::vector<long long> nums;
    auto process = [&]() {
      #pragma omp parallel for schedule(dynamic, 64)
      for (long long j = 0; j < (long long)batch.size(); j++) {
        Lut L; if (!parse_lut(batch[j], L)) { std::lock_guard<std::mutex> g(mu); if (batch[j].size() > 2) bad++; continue; }
        int d = degree(L);
        if (d > 2) { std::lock_guard<std::mutex> g(mu); tot++; nonquad++; continue; }
        u32 bf[8]; for (int i = 0; i < 8; i++) bf[i] = component_form(L, 1u << i);
        int n4 = 0; std::vector<u8> b4;
        for (unsigned b = 1; b < 256; b++) { u32 c = 0; for (int i = 0; i < 8; i++) if (b >> i & 1) c ^= bf[i]; if (rank_of(to_rows(c)) == 4) { n4++; b4.push_back((u8)b); } }
        std::string inv; bool isdep = false, apn = true;
        if (n4 >= 4) {
          isdep = rank_bytes(b4) < (int)std::min<size_t>(b4.size(), 8);
          apn = diff_uniformity(L) == 2;
          u8 pi[256]; inv = ortho_derivative(L, pi) ? od_invariant(pi) : "odfail";
        }
        std::lock_guard<std::mutex> g(mu);
        tot++; hist[n4]++;
        if (n4 >= 4) { if (isdep) { dep++; printf("DEPENDENT rank-4 forms: %s line %lld (%d rank-4)\n", argv[fi], nums[j], n4); } if (!apn) notapn4++; inv4[inv]++; }
      }
      batch.clear(); nums.clear();
    };
    while (std::getline(in, s)) { lineno++; if (s.size() < 10) continue; batch.push_back(s); nums.push_back(lineno); if (batch.size() >= 65536) process(); }
    process();
    printf("%s: %lld tables (%lld unparsable), %lld not quadratic; quadratic by number of rank-4 components:", argv[fi], tot, bad, nonquad);
    for (int i = 0; i < 256; i++) if (hist[i]) printf(" %d:%lld", i, hist[i]);
    long long ge4 = 0; for (int i = 4; i < 256; i++) ge4 += hist[i];
    printf("\n  four or more: %lld tables, %zu invariants, dependent %lld, not APN %lld\n", ge4, inv4.size(), dep, notapn4);
    for (auto &kv : inv4) { auto it = ref.find(kv.first); printf("  class x%lld: %s\n", kv.second, it == ref.end() ? "NOT AMONG THE 26 SEED CLASSES" : ("seed table " + it->second).c_str()); }
    fflush(stdout);
  }
  return 0;
}
