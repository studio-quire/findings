// r3b_verify.cpp -- check a solution of search B from scratch (Claude Opus 5.5, 2026-11-26).
// usage: r3b_verify <class> <t0> <t1> <t2> <t3> <t4>      (hex cosets, e.g. the T of a SOL line)
// Prints the 8 basis forms (S's three, then spread(t_i)), the lookup table of F(x) = sum_{i<j} x_i x_j beta_ij, its
// differential uniformity by direct evaluation, the rank distribution of its 255 nonzero components, and whether the
// radicals of the nonzero components partition V \ 0.
#include "r3b_space.h"
#include "r3b_classes.h"

int main(int argc, char **argv) {
  if (argc < 7) { fprintf(stderr, "usage: r3b_verify <class> <5 hex cosets>\n"); return 2; }
  int ci = atoi(argv[1]);
  const SClassRep &cr = R3_CLASSES[ci];
  Space *Sp = new Space; Sp->build(cr.ma, cr.mb, cr.mc, false); Space &S = *Sp;
  u32 tb[5]; for (int i = 0; i < 5; i++) tb[i] = (u32)strtoul(argv[2 + i], 0, 16);
  u32 bf[8] = {S.K.cA, S.K.cB, S.K.cC, S.spread(tb[0]), S.spread(tb[1]), S.spread(tb[2]), S.spread(tb[3]), S.spread(tb[4])};
  printf("class %d %s; basis forms (28-bit codes, bit idx(i,j) = F(e_i,e_j)):", ci, cr.name);
  for (int k = 0; k < 8; k++) printf(" %07x", bf[k]); printf("\n");
  u8 L[256];
  for (int x = 0; x < 256; x++) {
    u8 y = 0;
    for (int i = 0; i < 8; i++) if (x >> i & 1) for (int j = i + 1; j < 8; j++) if (x >> j & 1) {
      u8 beta = 0; for (int k = 0; k < 8; k++) if (bf[k] >> P8.idx[i][j] & 1) beta |= (u8)(1u << k);
      y ^= beta;
    }
    L[x] = y;
  }
  printf("lookup table:"); for (int x = 0; x < 256; x++) printf("%s%d", x ? "," : " ", L[x]); printf("\n");
  int du = 0;
  for (int a = 1; a < 256; a++) { int cnt[256] = {0}; for (int x = 0; x < 256; x++) cnt[L[x ^ a] ^ L[x]]++; for (int b = 0; b < 256; b++) du = std::max(du, cnt[b]); }
  // components from the table itself: B_b(x, y) = b . (F(x+y) + F(x) + F(y) + F(0))
  int ranks[9] = {0}, hit[256] = {0};
  for (unsigned b = 1; b < 256; b++) {
    Rows R; memset(R.r, 0, 8);
    for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) if (i != j) { int beta = L[(1 << i) ^ (1 << j)] ^ L[1 << i] ^ L[1 << j] ^ L[0]; if (par8(beta & b)) R.r[i] |= (u8)(1u << j); }
    PS rs; int d = radical_set(R, rs); ranks[8 - d]++;
    for (int a = 1; a < 256; a++) if (rs.has(a)) hit[a]++;
  }
  bool part = true; for (int a = 1; a < 256; a++) if (hit[a] != 1) part = false;
  printf("differential uniformity %d (%s); component ranks 8:%d 6:%d 4:%d 2:%d; radicals partition V\\0: %s\n", du, du == 2 ? "APN" : "NOT APN",
         ranks[8], ranks[6], ranks[4], ranks[2], part ? "yes" : "NO");
  return du == 2 && part ? 0 : 1;
}
