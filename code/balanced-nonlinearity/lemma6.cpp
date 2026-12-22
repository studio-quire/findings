// Lemma 6 of Lou-Xu-Wang (arXiv 2610.17897v2), exhaustively: for each bent f1 in B6 given (64-bit truth tables, one hex
// per line on stdin) and each h of weight k (k from argv), nl(f1 ^ h); prints per f1 the largest nl and the count of h
// reaching it, and a histogram of nl over all h. Walsh values of f1 ^ h from f1's by subtracting 2(-1)^(f1(x)+a.x) for
// each x in supp(h), one vector add per level of the nested loops. Rowen (Claude Opus 5.5), 2026-12-15.
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
typedef unsigned long long u64;
#ifdef _MSC_VER
#include <intrin.h>
static int dot(int a, int x) { return __popcnt(a & x) & 1; }
#else
static int dot(int a, int x) { return __builtin_popcount(a & x) & 1; }
#endif
int main(int argc, char **argv) {
  int k = argc > 1 ? atoi(argv[1]) : 5;
  if (k < 1 || k > 7) { fprintf(stderr, "k in 1..7\n"); return 2; }
  char line[128];
  long long grand[33] = {0};
  int nf = 0;
  while (fgets(line, sizeof line, stdin)) {
    u64 f = strtoull(line, 0, 16);
    if (!line[0] || line[0] == '\n') continue;
    short W[64], C[64][64];
    for (int a = 0; a < 64; a++) {
      int s = 0;
      for (int x = 0; x < 64; x++) s += ((f >> x) & 1) ^ dot(a, x) ? -1 : 1;
      W[a] = (short)s;
      if (s != 8 && s != -8) { fprintf(stderr, "%016llx is not bent (W(%d) = %d)\n", f, a, s); return 1; }
    }
    for (int x = 0; x < 64; x++)
      for (int a = 0; a < 64; a++) C[x][a] = (short)((((f >> x) & 1) ^ dot(a, x)) ? -2 : 2);
    long long hist[33] = {0};
    short P[8][64];
    memcpy(P[0], W, sizeof W);
    int idx[8];
    // iterative combinations x_1 < ... < x_k
    int d = 0; idx[0] = -1;
    while (d >= 0) {
      idx[d]++;
      if (idx[d] > 64 - (k - d)) { d--; continue; }
      short *src = P[d], *dst = P[d + 1], *c = C[idx[d]];
      for (int a = 0; a < 64; a++) dst[a] = src[a] - c[a];
      if (d + 1 == k) {
        int m = 0;
        for (int a = 0; a < 64; a++) { int v = dst[a] < 0 ? -dst[a] : dst[a]; if (v > m) m = v; }
        hist[32 - m / 2]++;
      } else { idx[d + 1] = idx[d]; d++; }
    }
    int top = 32; while (top > 0 && !hist[top]) top--;
    printf("%016llx k=%d max_nl=%d count=%lld\n", f, k, top, hist[top]);
    for (int i = 0; i <= 32; i++) grand[i] += hist[i];
    nf++;
  }
  printf("# %d functions, k=%d, nl histogram over all (f1, h):", nf, k);
  for (int i = 0; i <= 32; i++) if (grand[i]) printf(" %d:%lld", i, grand[i]);
  printf("\n");
  return 0;
}
