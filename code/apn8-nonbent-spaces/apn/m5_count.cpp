// M5 feasibility (Bellini 2026/3106, Sec. 8: is M <= 4 for every quadratic APN function on F_2^8?).
// A space of non-bent components of an APN function is a "DDR space": a subspace of Alt(8, F_2) whose nonzero forms
// are all degenerate, with pairwise disjoint radicals. This program estimates how many DDR k-spaces there are
// (k = 1..5) by Knuth's estimator over random chains B_0 = 0 < B_1 < ... < B_5, each step a uniformly random DDR
// extension (exact counts by scanning every coset of B_k), and writes each chain's B_5 as five hex forms for
// runs/consult/fable1/core.exe (bit 8i+j = entry (i,j)), which decides whether it lies in an APN space.
//   m5_count chains <n> <seed> <out>      one line per chain: ext_0..ext_4, rank profile of B_5, B_5's forms
//   m5_count deg                          counts degenerate nonzero forms by rank (checks ext_0)
// N_k = mean(prod_{j<k} ext_j) / prod_{j=1..k} (2^j - 1): every flag of a DDR space is a chain.
// Rowen (Claude Opus 5.5), 2026-12-13.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <random>
#include <immintrin.h>
#include <intrin.h>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32; typedef uint8_t u8;

static u64 ROWT[4][128];   // 28-bit pair code -> symmetric rows (byte i = row i), 7 bits per table

static void init() {
  u64 bit[28]; int n = 0;
  for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { bit[n++] = (1ULL << (8 * i + j)) | (1ULL << (8 * j + i)); }
  for (int t = 0; t < 4; t++) for (int v = 0; v < 128; v++) { u64 m = 0; for (int b = 0; b < 7; b++) if (v >> b & 1) m ^= bit[7 * t + b]; ROWT[t][v] = m; }
}
static inline u64 rows(u32 x) { return ROWT[0][x & 127] ^ ROWT[1][(x >> 7) & 127] ^ ROWT[2][(x >> 14) & 127] ^ ROWT[3][(x >> 21) & 127]; }

// null space of the symmetric matrix M (rows as bytes): returns its dimension, basis vectors in nb
static inline int nullsp(u64 M, u8* nb) {
  u8 r[8]; for (int i = 0; i < 8; i++) r[i] = (u8)(M >> (8 * i));
  int pc[8], rank = 0;
  for (int c = 0; c < 8; c++) {
    int p = -1; for (int q = rank; q < 8; q++) if (r[q] >> c & 1) { p = q; break; }
    if (p < 0) continue;
    u8 t = r[p]; r[p] = r[rank]; r[rank] = t;
    for (int q = 0; q < 8; q++) if (q != rank && (r[q] >> c & 1)) r[q] ^= r[rank];
    pc[rank++] = c;
  }
  u8 piv = 0; for (int k = 0; k < rank; k++) piv |= (u8)(1 << pc[k]);
  int d = 0;
  for (int f = 0; f < 8; f++) if (!(piv >> f & 1)) { u8 x = (u8)(1 << f); for (int k = 0; k < rank; k++) if (r[k] >> f & 1) x |= (u8)(1 << pc[k]); nb[d++] = x; }
  return d;
}
static vector<u64> DEG;   // bit x: the form with pair code x is degenerate (2^28 bits, 32 MB)
static inline bool isdeg(u32 x) { return DEG[x >> 6] >> (x & 63) & 1; }
struct M256 { u64 w[4]; };
static inline void radmask(const u8* nb, int d, M256& m) {
  m.w[0] = m.w[1] = m.w[2] = m.w[3] = 0;
  for (u32 c = 1; c < (1u << d); c++) { u8 x = 0; for (int i = 0; i < d; i++) if (c >> i & 1) x ^= nb[i]; m.w[x >> 6] |= 1ULL << (x & 63); }
}
static inline bool meets(const M256& a, const M256& b) { return (a.w[0] & b.w[0]) | (a.w[1] & b.w[1]) | (a.w[2] & b.w[2]) | (a.w[3] & b.w[3]); }
static inline void orin(M256& a, const M256& b) { for (int i = 0; i < 4; i++) a.w[i] |= b.w[i]; }

struct Space {
  int k = 0; u32 ech[28]; u32 piv = 0;   // echelon basis by leading bit
  vector<u32> span{0};                   // all 2^k elements
  M256 used{{0, 0, 0, 0}};               // radical points of the nonzero forms
  void add(u32 f) {                      // f must be a valid DDR extension
    for (int b = 27; b >= 0; b--) if ((f >> b & 1) && (piv >> b & 1)) f ^= ech[b];
    int lb = 31 - (int)__lzcnt(f); ech[lb] = f; piv |= 1u << lb;
    for (int b = 0; b < 28; b++) if (b != lb && (piv >> b & 1) && (ech[b] >> lb & 1)) ech[b] ^= f;
    size_t n = span.size(); for (size_t i = 0; i < n; i++) span.push_back(span[i] ^ f);
    for (size_t i = n; i < 2 * n; i++) { u8 nb[8]; int d = nullsp(rows(span[i]), nb); M256 m; radmask(nb, d, m); orin(used, m); }
    k++;
  }
  // does B + <f> stay DDR? (f a coset representative, nonzero)
  bool ok(u32 f) const {
    for (u32 b : span) if (!isdeg(f ^ b)) return false;
    M256 loc = used;
    for (u32 b : span) { u8 nb[8]; int d = nullsp(rows(f ^ b), nb); M256 m; radmask(nb, d, m); if (meets(m, loc)) return false; orin(loc, m); }
    return true;
  }
};

static int rankof(u32 x) { u8 nb[8]; return 8 - nullsp(rows(x), nb); }

int main(int argc, char** argv) {
  init();
  if (argc >= 2 && !strcmp(argv[1], "deg")) {
    long long c2 = 0, c4 = 0, c6 = 0, c8 = 0;
#pragma omp parallel for reduction(+:c2,c4,c6,c8) schedule(static)
    for (long long x = 1; x < (1LL << 28); x++) { int r = rankof((u32)x); c2 += r == 2; c4 += r == 4; c6 += r == 6; c8 += r == 8; }
    printf("rank 2: %lld\nrank 4: %lld\nrank 6: %lld\nrank 8: %lld\n", c2, c4, c6, c8);
    printf("degenerate nonzero: %lld\n", c2 + c4 + c6);
    return 0;
  }
  if (argc < 5 || strcmp(argv[1], "chains")) { fprintf(stderr, "usage: m5_count chains <n> <seed> <out> | deg\n"); return 1; }
  int n = atoi(argv[2]); u64 seed = strtoull(argv[3], 0, 10); FILE* out = fopen(argv[4], "w");
  const long long EXT0 = 155553791;   // degenerate nonzero forms (m5_count deg)
  DEG.assign(1u << 22, 0);
#pragma omp parallel for schedule(static)
  for (int w = 0; w < (1 << 22); w++) { u64 m = 0; for (int b = 0; b < 64; b++) { u32 x = ((u32)w << 6) | b; if (x && rankof(x) < 8) m |= 1ULL << b; } DEG[w] = m; }
  // ext_1 depends only on the rank of b1 (GL(8,2) is transitive on forms of one rank): scan once per rank
  int P[8][8]; { int c = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) P[i][j] = c++; }
  long long EXT1[9] = {0};
  for (int r = 2; r <= 6; r += 2) {
    u32 rep = 0; for (int t = 0; t < r / 2; t++) rep |= 1u << P[2 * t][2 * t + 1];
    Space T; T.add(rep); u32 np = ~T.piv & ((1u << 28) - 1); long long cnt = 0;
#pragma omp parallel for reduction(+:cnt) schedule(static)
    for (long long c = 1; c < (1LL << 27); c++) cnt += T.ok(_pdep_u32((u32)c, np));
    EXT1[r] = cnt; fprintf(stderr, "ext_1 for rank %d: %lld\n", r, cnt);
  }
#pragma omp parallel for schedule(dynamic, 1)
  for (int ch = 0; ch < n; ch++) {
    mt19937_64 rng(seed * 1000003ULL + ch);
    Space S; long long ext[5]; ext[0] = EXT0;
    u32 b1; do { b1 = (u32)(rng() & ((1u << 28) - 1)); } while (!b1 || !isdeg(b1));
    S.add(b1);
    ext[1] = EXT1[rankof(b1)];
    { u32 np = ~S.piv & ((1u << 28) - 1), f; do { f = _pdep_u32((u32)(rng() & ((1u << 27) - 1)), np); } while (!f || !S.ok(f)); S.add(f); }   // uniform by rejection
    for (int k = 2; k <= 4; k++) {
      u32 np = ~S.piv & ((1u << 28) - 1); long long reps = 1LL << (28 - k), cnt = 0; u32 pick = 0;
      for (long long c = 1; c < reps; c++) {
        u32 f = _pdep_u32((u32)c, np);
        if (S.ok(f)) { cnt++; if (rng() % (u64)cnt == 0) pick = f; }   // reservoir: uniform among the valid
      }
      ext[k] = cnt;
      if (!cnt) { for (int j = k + 1; j <= 4; j++) ext[j] = 0; break; }
      S.add(pick);
    }
    int prof[9] = {0}; u64 fr[5] = {0};
    if (S.k == 5) { for (size_t i = 1; i < S.span.size(); i++) prof[rankof(S.span[i])]++; for (int i = 0; i < 5; i++) { int lb = -1, seen = 0; for (int b = 27; b >= 0; b--) if (S.piv >> b & 1) { if (seen == i) { lb = b; break; } seen++; } fr[i] = rows(S.ech[lb]); } }
#pragma omp critical
    {
      fprintf(out, "%d %lld %lld %lld %lld %lld | r6 %d r4 %d r2 %d |", ch, ext[0], ext[1], ext[2], ext[3], ext[4], prof[6], prof[4], prof[2]);
      if (S.k == 5) for (int i = 0; i < 5; i++) fprintf(out, " %016llx", (unsigned long long)fr[i]);
      fprintf(out, "\n"); fflush(out);
    }
  }
  fclose(out);
  return 0;
}
