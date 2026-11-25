// k3b_explore.cpp -- sizes for planning search B (Claude Opus 5.5, 2026-11-24): valid cosets of S and their covers.
#include "k3b_config.h"
#include <omp.h>
#include <map>

int main() {
  Config K; make_config(K);
  u32 Sb[3] = {K.cA, K.cB, K.cC};
  // pivots for S: reduce to echelon on bit positions
  u32 e[3] = {Sb[0], Sb[1], Sb[2]}; int piv[3];
  for (int r = 0; r < 3; r++) {
    int p = -1; for (int b = 0; b < 28 && p < 0; b++) for (int i = r; i < 3; i++) if (e[i] >> b & 1) { std::swap(e[i], e[r]); p = b; break; }
    piv[r] = p; for (int i = 0; i < 3; i++) if (i != r && (e[i] >> p & 1)) e[i] ^= e[r];
  }
  u32 pivmask = (1u << piv[0]) | (1u << piv[1]) | (1u << piv[2]);
  int free_pos[25], nf = 0; for (int b = 0; b < 28; b++) if (!(pivmask >> b & 1)) free_pos[nf++] = b;
  u32 Sall[8]; for (int m = 0; m < 8; m++) { u32 s = 0; for (int i = 0; i < 3; i++) if (m >> i & 1) s ^= Sb[i]; Sall[m] = s; }
  PS covered; covered.clear();
  { PS t; radical_set(K.A, t); covered.orwith(t); radical_set(K.B, t); covered.orwith(t); radical_set(K.C, t); covered.orwith(t); radical_set(K.D, t); covered.orwith(t); }
  printf("covered points: %d\n", covered.count());
  long long nvalid = 0; std::map<int, long long> hist; // key: n6*100 + n4
  long long hist_r[3][9] = {};
  #pragma omp parallel
  {
    std::map<int, long long> lh; long long lv = 0;
    #pragma omp for schedule(dynamic, 4096)
    for (long long t = 1; t < (1ll << 25); t++) {
      u32 f = 0; for (int i = 0; i < 25; i++) if (t >> i & 1) f |= 1u << free_pos[i];
      PS acc = covered; bool ok = true; int n6 = 0, n4 = 0;
      for (int m = 0; m < 8 && ok; m++) {
        Rows R = to_rows(f ^ Sall[m]); PS rs; int d = radical_set(R, rs);
        if (d == 0) continue;
        if (d == 2) n6++; else if (d == 4) n4++; else { ok = false; break; }
        if (rs.meets(acc)) { ok = false; break; }
        acc.orwith(rs);
      }
      if (ok) { lv++; lh[n6 * 100 + n4]++; }
    }
    #pragma omp critical
    { nvalid += lv; for (auto &kv : lh) hist[kv.first] += kv.second; }
  }
  printf("valid cosets of S: %lld of %lld\n", nvalid, (1ll << 25) - 1);
  for (auto &kv : hist) printf("  rank6 %d rank4 %d: %lld\n", kv.first / 100, kv.first % 100, kv.second);
  return 0;
}
