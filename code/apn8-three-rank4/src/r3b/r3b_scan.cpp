// r3b_scan.cpp -- every known 8-bit list: the quadratic APN functions with three or more rank-4 components
// (Claude Opus 5.5, 2026-11-26). Search B for three rank-4 components; uses k3b_core.h helpers.
// usage: r3b_scan <out.txt> <file>...   (a file ending in .bin is r3b_extract.py's BGP export, others are lookup
//        tables, one per line, any separators)
// For every function: the 255 component forms (from beta(e_i,e_j) of the table, or from the BGP coefficients) and
// their ranks. A function with n4 >= 3 rank-4 forms is written as a HIT line with its ranks, differential uniformity
// by direct evaluation of the lookup table, the 8 basis forms and the table. For BGP rows the table is built from the
// coefficients and its beta forms are checked against the coefficient forms.
#include "k3b_core.h"
#include <string>
#include <fstream>
#include <mutex>
#include <omp.h>

struct Fn { u8 v[256]; };

static bool parse_lut(const std::string &line, Fn &L) {
  int n = 0, cur = -1;
  for (char ch : line) {
    if (ch >= '0' && ch <= '9') cur = (cur < 0 ? 0 : cur * 10) + (ch - '0');
    else { if (cur >= 0) { if (n >= 256 || cur > 255) return false; L.v[n++] = (u8)cur; } cur = -1; }
  }
  if (cur >= 0) { if (n >= 256 || cur > 255) return false; L.v[n++] = (u8)cur; }
  return n == 256;
}
static int degree(const Fn &L) {
  int deg = 0;
  for (int i = 0; i < 8; i++) {
    u8 f[256]; for (int x = 0; x < 256; x++) f[x] = (u8)(L.v[x] >> i & 1);
    for (int s = 1; s < 256; s <<= 1) for (int x = 0; x < 256; x++) if (x & s) f[x] ^= f[x ^ s];
    for (int m = 0; m < 256; m++) if (f[m]) deg = std::max(deg, (int)__popcnt(m));
  }
  return deg;
}
static int du_of(const Fn &L) {
  int du = 0;
  for (int a = 1; a < 256; a++) {
    int cnt[256] = {0};
    for (int x = 0; x < 256; x++) cnt[L.v[x ^ a] ^ L.v[x]]++;
    for (int b = 0; b < 256; b++) du = std::max(du, cnt[b]);
  }
  return du;
}
// basis forms from a quadratic table: bit k of beta(e_i, e_j) gives form k's (i,j) entry
static void forms_from_lut(const Fn &L, u32 *bf) {
  for (int k = 0; k < 8; k++) bf[k] = 0;
  for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) {
    int beta = L.v[(1 << i) ^ (1 << j)] ^ L.v[1 << i] ^ L.v[1 << j] ^ L.v[0];
    for (int k = 0; k < 8; k++) if (beta >> k & 1) bf[k] |= 1u << P8.idx[i][j];
  }
}
// BGP: bit 28k+m of the little-endian 224-bit word = coefficient of monomial m (lex pair) in coordinate k
static void forms_from_bgp(const u8 *rep, u32 *bf, Fn &L) {
  int mi[28], mj[28], m = 0;
  for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { mi[m] = i; mj[m] = j; m++; }
  u8 coef[28] = {0}; // coefficient byte of each monomial
  for (int k = 0; k < 8; k++) { bf[k] = 0; for (int t = 0; t < 28; t++) { int b = 28 * k + t; if (rep[b >> 3] >> (b & 7) & 1) { bf[k] |= 1u << P8.idx[mi[t]][mj[t]]; coef[t] |= (u8)(1u << k); } } }
  for (int x = 0; x < 256; x++) { u8 y = 0; for (int t = 0; t < 28; t++) if ((x >> mi[t] & 1) && (x >> mj[t] & 1)) y ^= coef[t]; L.v[x] = y; }
}

struct Res { int n4; int hist[9]; };
static Res ranks_of(const u32 *bf) {
  Res r; memset(&r, 0, sizeof r);
  u32 c = 0;
  for (unsigned g = 1; g < 256; g++) { // Gray code over output masks
    int bit = __popcnt((g ^ (g - 1))) - 1; // index of the lowest set bit of g
    c ^= bf[bit];
    int rk = rank_of(to_rows(c)); r.hist[rk]++;
  }
  r.n4 = r.hist[4];
  return r;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: r3b_scan <out> <files>\n"); return 2; }
  FILE *out = fopen(argv[1], "w"); if (!out) { fprintf(stderr, "cannot write %s\n", argv[1]); return 2; }
  std::mutex mu;
  for (int fi = 2; fi < argc; fi++) {
    std::string path = argv[fi];
    bool bin = path.size() > 4 && path.substr(path.size() - 4) == ".bin";
    long long tot = 0, bad = 0, nonquad = 0, hist[256] = {0}, hits = 0, notapn = 0, mismatch = 0, zero = 0;
    std::vector<std::string> lines; std::vector<long long> nums; std::vector<u8> recs; std::vector<u32> ids, cczs;
    auto process = [&]() {
      long long nb = bin ? (long long)ids.size() : (long long)lines.size();
      #pragma omp parallel for schedule(dynamic, 256)
      for (long long j = 0; j < nb; j++) {
        Fn L; u32 bf[8];
        if (bin) {
          forms_from_bgp(&recs[j * 28], bf, L);
          u32 bf2[8]; forms_from_lut(L, bf2);
          if (memcmp(bf, bf2, sizeof bf) != 0) { std::lock_guard<std::mutex> g(mu); mismatch++; }
        } else {
          if (!parse_lut(lines[j], L)) { std::lock_guard<std::mutex> g(mu); bad++; continue; }
          if (degree(L) > 2) { std::lock_guard<std::mutex> g(mu); tot++; nonquad++; continue; }
          forms_from_lut(L, bf);
        }
        bool allz = true; for (int k = 0; k < 8; k++) if (bf[k]) allz = false;
        if (allz) { std::lock_guard<std::mutex> g(mu); tot++; zero++; continue; }
        Res r = ranks_of(bf);
        int du = 0;
        if (r.n4 >= 3) du = du_of(L);
        std::lock_guard<std::mutex> g(mu);
        tot++; hist[r.n4]++;
        if (r.n4 >= 3) {
          hits++; if (du != 2) notapn++;
          fprintf(out, "HIT %s %lld %u n4 %d ranks 0:%d 2:%d 4:%d 6:%d 8:%d du %d forms", path.c_str(), bin ? (long long)ids[j] : nums[j],
                  bin ? cczs[j] : 0u, r.n4, r.hist[0], r.hist[2], r.hist[4], r.hist[6], r.hist[8], du);
          for (int k = 0; k < 8; k++) fprintf(out, " %07x", bf[k]);
          fprintf(out, " lut ");
          for (int x = 0; x < 256; x++) fprintf(out, "%02x", L.v[x]);
          fprintf(out, "\n");
        }
      }
      lines.clear(); nums.clear(); recs.clear(); ids.clear(); cczs.clear();
    };
    if (bin) {
      FILE *f = fopen(path.c_str(), "rb"); if (!f) { fprintf(stderr, "cannot read %s\n", path.c_str()); return 2; }
      u8 rec[36];
      while (fread(rec, 1, 36, f) == 36) {
        u32 id, ccz; memcpy(&id, rec, 4); memcpy(&ccz, rec + 4, 4);
        ids.push_back(id); cczs.push_back(ccz); recs.insert(recs.end(), rec + 8, rec + 36);
        if (ids.size() >= 262144) process();
      }
      process(); fclose(f);
    } else {
      std::ifstream in(path); if (!in) { fprintf(stderr, "cannot read %s\n", path.c_str()); return 2; }
      std::string s; long long lineno = 0;
      while (std::getline(in, s)) { lineno++; if (s.size() < 10) continue; lines.push_back(s); nums.push_back(lineno); if (lines.size() >= 131072) process(); }
      process();
    }
    printf("%s: %lld functions (%lld unparsable, %lld not quadratic, %lld zero), %lld with n4 >= 3 (%lld not APN)%s; by n4:",
           path.c_str(), tot, bad, nonquad, zero, hits, notapn, bin ? (mismatch ? " COEFFICIENT/TABLE MISMATCH" : ", coefficient and table forms agree") : "");
    for (int i = 0; i < 256; i++) if (hist[i]) printf(" %d:%lld", i, hist[i]);
    printf("\n"); fflush(stdout); fflush(out);
  }
  fclose(out);
  printf("DONE\n");
  return 0;
}
