// rv5_check: recomputations for the review of M <= 4 (apn/review-m5.md). Claude Fable 5.2, 2026-12-13.
// Written without copying from m5a / m5b / m5f; deliberately naive: every DDR test is done from the definition
// (radical of every new form computed, point sets compared), no A6 lemma, no Pfaffian, no K_x signatures.
// A form is a 28-bit code, bit k = k-th pair (i<j) in row-major order (the same numbering as both searches, so
// files can be read), turned into a symmetric 8x8 matrix M (byte i = row i). Cosets of a space are represented by
// the codes that vanish at the pivots of a lowest-bit echelon basis.
//   rv5_check self
//   rv5_check pencils                      DDR pencils through one rank-6 and one rank-4 form, by type
//   rv5_check lev3 <a> <b>                 number of DDR 3-spaces over the pencil <a,b>
//   rv5_check lev5 <a> <b> <c>             |E3| and the number of DDR 5-spaces over the 3-space
//   rv5_check decide <file>                lines whose last five (or eight: control) hex words are forms
// Hex words of 16 digits are row matrices (bit 8i+j), shorter ones are 28-bit codes.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <random>
#include <immintrin.h>
#include <intrin.h>
#include <omp.h>
typedef uint64_t u64; typedef uint32_t u32; typedef uint8_t u8;

static u64 TLO[1 << 14], THI[1 << 14];
static int PA[28], PB[28];
static void init() {
  int k = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { PA[k] = i; PB[k] = j; k++; }
  for (int half = 0; half < 2; half++) for (u32 v = 0; v < (1u << 14); v++) {
    u64 m = 0; for (int b = 0; b < 14; b++) if (v >> b & 1) { int q = 14 * half + b; m |= 1ULL << (8 * PA[q] + PB[q]); m |= 1ULL << (8 * PB[q] + PA[q]); }
    (half ? THI : TLO)[v] = m;
  }
}
static inline u64 mat(u32 c) { return TLO[c & 0x3FFF] ^ THI[c >> 14]; }
static u32 code_of_mat(u64 m) { u32 c = 0; for (int q = 0; q < 28; q++) if (m >> (8 * PA[q] + PB[q]) & 1) c |= 1u << q; return c; }

struct Pts { u64 w[4]; };
static inline bool hit(const Pts& a, const Pts& b) { return ((a.w[0] & b.w[0]) | (a.w[1] & b.w[1]) | (a.w[2] & b.w[2]) | (a.w[3] & b.w[3])) != 0; }
static inline void join(Pts& a, const Pts& b) { for (int i = 0; i < 4; i++) a.w[i] |= b.w[i]; }
static inline int count(const Pts& a) { return (int)(__popcnt64(a.w[0]) + __popcnt64(a.w[1]) + __popcnt64(a.w[2]) + __popcnt64(a.w[3])); }

// radical of M: nonzero x with M x = 0, as a point set; returns its dimension. Elimination on the rows.
static inline int radical(u64 M, Pts& p, u8* basis = nullptr) {
  u8 r[8]; for (int i = 0; i < 8; i++) r[i] = (u8)(M >> (8 * i));
  int lead[8], rk = 0;
  for (int col = 0; col < 8; col++) {
    int s = -1; for (int i = rk; i < 8; i++) if (r[i] >> col & 1) { s = i; break; }
    if (s < 0) continue;
    u8 t = r[s]; r[s] = r[rk]; r[rk] = t;
    for (int i = 0; i < 8; i++) if (i != rk && (r[i] >> col & 1)) r[i] ^= r[rk];
    lead[rk++] = col;
  }
  int d = 8 - rk; p.w[0] = p.w[1] = p.w[2] = p.w[3] = 0;
  if (!d) return 0;
  u8 isl = 0; for (int i = 0; i < rk; i++) isl |= (u8)(1 << lead[i]);
  u8 bs[8]; int n = 0;
  for (int f = 0; f < 8; f++) if (!(isl >> f & 1)) { u8 x = (u8)(1 << f); for (int i = 0; i < rk; i++) if (r[i] >> f & 1) x |= (u8)(1 << lead[i]); bs[n++] = x; }
  for (u32 s = 1; s < (1u << d); s++) { u8 x = 0; for (int i = 0; i < d; i++) if (s >> i & 1) x ^= bs[i]; p.w[x >> 6] |= 1ULL << (x & 63); }
  if (basis) memcpy(basis, bs, d);
  return d;
}
// the same from the definition, for the self test
static int radical_naive(u64 M, Pts& p) {
  p.w[0] = p.w[1] = p.w[2] = p.w[3] = 0; int n = 0;
  for (int x = 1; x < 256; x++) { u8 v = 0; for (int i = 0; i < 8; i++) if (x >> i & 1) v ^= (u8)(M >> (8 * i)); if (!v) { p.w[x >> 6] |= 1ULL << (x & 63); n++; } }
  int d = 0; while ((1 << d) - 1 < n) d++; return d;
}
static int spandim(const u8* v, int n) { u8 b[8] = {0}; int d = 0; for (int i = 0; i < n; i++) { u8 x = v[i]; for (int k = 0; k < 8 && x; k++) if (x >> k & 1) { if (b[k]) x ^= b[k]; else { b[k] = x; d++; x = 0; } } } return d; }

// a DDR space under construction: its elements, their radical points, a lowest-bit echelon basis
struct Sp {
  std::vector<u32> el{0}; Pts used{{0, 0, 0, 0}}; u32 piv = 0; std::vector<u32> eb; bool ddr = true;
  void add(u32 f) {
    size_t n = el.size();
    for (size_t i = 0; i < n; i++) { u32 g = el[i] ^ f; el.push_back(g); Pts p; int d = radical(mat(g), p); if (!d || hit(p, used)) ddr = false; join(used, p); }
    u32 r = f; for (u32 b : eb) { unsigned long lb; _BitScanForward(&lb, b); if (r >> lb & 1) r ^= b; }
    if (!r) { ddr = false; return; }
    unsigned long lb; _BitScanForward(&lb, r);
    for (u32& b : eb) if (b >> lb & 1) b ^= r;
    eb.push_back(r); piv |= 1u << lb;
  }
  u32 free_mask() const { return ~piv & 0x0FFFFFFFu; }
  // is span + <f> DDR (f not in the span)? mine: the radical points of the coset f + span
  bool ext(u32 f, Pts* mine = nullptr) const {
    Pts seen = used, m{{0, 0, 0, 0}};
    for (u32 b : el) { Pts p; int d = radical(mat(f ^ b), p); if (!d || hit(p, seen)) return false; join(seen, p); join(m, p); }
    if (mine) *mine = m;
    return true;
  }
  // is span + <f> DR (new forms may be nondegenerate)?
  bool ext_dr(u32 f) const {
    Pts seen = used;
    for (u32 b : el) { Pts p; int d = radical(mat(f ^ b), p); if (d && hit(p, seen)) return false; if (d) join(seen, p); }
    return true;
  }
};

static int ptype(u32 a, u32 b, int* ranks = nullptr) {   // 0 (466,6) 1 (466,8) 2 (666,5) 3 (666,6), 4 other
  u32 f[3] = {a, b, a ^ b}; u8 v[24]; int nv = 0, n4 = 0, n6 = 0;
  for (int i = 0; i < 3; i++) { Pts p; u8 bs[8]; int d = radical(mat(f[i]), p, bs); if (d == 4) n4++; else if (d == 2) n6++; for (int j = 0; j < d; j++) v[nv++] = bs[j]; }
  int sd = spandim(v, nv);
  if (n4 == 1 && n6 == 2) return sd == 6 ? 0 : sd == 8 ? 1 : 4;
  if (n6 == 3) return sd == 5 ? 2 : sd == 6 ? 3 : 4;
  return 4;
}

static u32 parse(const char* s) { size_t n = strlen(s); u64 v = strtoull(s, nullptr, 16); return n >= 16 ? code_of_mat(v) : (u32)v; }

static int cmd_self() {
  std::mt19937_64 rng(99); int bad = 0;
  for (int t = 0; t < 200000; t++) {
    u32 c = (u32)(rng() & 0x0FFFFFFF); if (t % 2) { c &= (u32)rng(); c &= (u32)rng(); }   // sparse ones: low ranks too
    u64 M = mat(c); if (code_of_mat(M) != c) bad++;
    for (int i = 0; i < 8; i++) { if (M >> (9 * i) & 1) bad++; for (int j = 0; j < 8; j++) if ((M >> (8 * i + j) & 1) != (M >> (8 * j + i) & 1)) bad++; }
    Pts p, q; int d = radical(M, p), e = radical_naive(M, q);
    if (d != e || memcmp(&p, &q, sizeof p)) bad++;
  }
  printf("self: 200000 random forms, matrix symmetric with zero diagonal, radical = naive radical: %d bad\n", bad);
  return bad != 0;
}

static int cmd_pencils() {
  // my own base forms (not the searches'): rank 6 = e07 + e16 + e25, rank 4 = e07 + e16
  auto pr = [](int i, int j) { for (int q = 0; q < 28; q++) if (PA[q] == i && PB[q] == j) return 1u << q; return 0u; };
  u32 base[2] = {pr(0, 7) | pr(1, 6) | pr(2, 5), pr(0, 7) | pr(1, 6)};
  for (int r = 0; r < 2; r++) {
    Sp S; S.add(base[r]); u32 fm = S.free_mask();
    long long cnt[5] = {0, 0, 0, 0, 0}; u32 first[5] = {~0u, ~0u, ~0u, ~0u, ~0u};
#pragma omp parallel
    {
      long long c5[5] = {0, 0, 0, 0, 0}; u32 f5[5] = {~0u, ~0u, ~0u, ~0u, ~0u};
#pragma omp for schedule(dynamic, 1 << 16)
      for (long long c = 1; c < (1LL << 27); c++) { u32 f = _pdep_u32((u32)c, fm); if (!S.ext(f)) continue; int t = ptype(base[r], f); c5[t]++; if (f < f5[t]) f5[t] = f; }
#pragma omp critical
      for (int t = 0; t < 5; t++) { cnt[t] += c5[t]; first[t] = std::min(first[t], f5[t]); }
    }
    printf("base rank %d (%07x): DDR pencils through it by type (466,6) (466,8) (666,5) (666,6) other: %lld %lld %lld %lld %lld; total %lld\n",
           r ? 4 : 6, base[r], cnt[0], cnt[1], cnt[2], cnt[3], cnt[4], cnt[0] + cnt[1] + cnt[2] + cnt[3] + cnt[4]);
    for (int t = 0; t < 4; t++) if (cnt[t]) printf("  PENCIL type %d: %07x %07x\n", t, base[r], first[t]);
    fflush(stdout);
  }
  return 0;
}

static int cmd_lev3(u32 a, u32 b) {
  Sp S; S.add(a); S.add(b); if (!S.ddr) { printf("pencil not DDR\n"); return 1; }
  u32 fm = S.free_mask(); long long n = 0;
#pragma omp parallel for schedule(dynamic, 1 << 16) reduction(+ : n)
  for (long long c = 1; c < (1LL << 26); c++) if (S.ext(_pdep_u32((u32)c, fm))) n++;
  printf("pencil %07x %07x type %d: %lld DDR 3-spaces over it\n", a, b, ptype(a, b), n);
  return 0;
}

static int cmd_lev5(u32 a, u32 b, u32 c3) {
  Sp S; S.add(a); S.add(b); S.add(c3); if (!S.ddr) { printf("3-space not DDR\n"); return 1; }
  u32 fm = S.free_mask();
  std::vector<std::vector<std::pair<u32, Pts>>> part(64);
#pragma omp parallel for schedule(dynamic, 1)
  for (int ch = 0; ch < 64; ch++) for (u32 c = (u32)ch << 19; c < ((u32)ch + 1) << 19; c++) { if (!c) continue; Pts m; if (S.ext(_pdep_u32(c, fm), &m)) part[ch].push_back({c, m}); }
  std::vector<u32> E; std::vector<Pts> N;
  for (auto& p : part) for (auto& e : p) { E.push_back(e.first); N.push_back(e.second); }
  std::vector<u64> in(1u << 19, 0); for (u32 c : E) in[c >> 6] |= 1ULL << (c & 63);
  long long n5 = 0; long long n = (long long)E.size();
#pragma omp parallel for schedule(dynamic, 64) reduction(+ : n5)
  for (long long i = 0; i < n; i++) for (long long j = i + 1; j < n; j++) {
    u32 s = E[i] ^ E[j]; if (s < E[j] || !(in[s >> 6] >> (s & 63) & 1)) continue;
    long long k = std::lower_bound(E.begin(), E.end(), s) - E.begin();
    if (hit(N[i], N[j]) || hit(N[i], N[k]) || hit(N[j], N[k])) continue;
    n5++;
  }
  printf("3-space %07x %07x %07x: radical points %d, |E3| %lld, DDR 5-spaces over it %lld\n", a, b, c3, count(S.used), n, n5);
  return 0;
}

// Does W lie in an 8-dim space with pairwise disjoint radicals? From the definitions: A = cosets f + W with W + <f>
// DR (every one of the 32 new forms' radicals computed), then planes and solids inside A u {0}, each solid's 8-space
// tested. For the control lines (eight forms) the last three give T, and its seven cosets are looked up in A.
static void decide_line(const char* id, const u32* W, const u32* T) {
  Sp S; for (int i = 0; i < 5; i++) S.add(W[i]);
  if (!S.ddr && !T) { printf("%s NOT-DDR\n", id); return; }
  bool dr = true; { Pts seen{{0, 0, 0, 0}}; for (size_t i = 1; i < S.el.size(); i++) { Pts p; if (radical(mat(S.el[i]), p) && hit(p, seen)) dr = false; join(seen, p); } S.used = seen; }
  if (!dr || S.eb.size() != 5) { printf("%s NOT-DR\n", id); return; }
  u32 fm = S.free_mask();
  std::vector<std::vector<u32>> part(64);
#pragma omp parallel for schedule(dynamic, 1)
  for (int ch = 0; ch < 64; ch++) for (u32 c = (u32)ch << 17; c < ((u32)ch + 1) << 17; c++) if (c && S.ext_dr(_pdep_u32(c, fm))) part[ch].push_back(c);
  std::vector<u32> A; for (auto& p : part) A.insert(A.end(), p.begin(), p.end());
  std::vector<u64> in(1u << 17, 0); for (u32 c : A) in[c >> 6] |= 1ULL << (c & 63);
  auto has = [&](u32 c) { return (in[c >> 6] >> (c & 63) & 1) != 0; };
  int tin = -1; u32 tc[3] = {0, 0, 0};
  if (T) {
    tin = 0;
    for (int q = 0; q < 3; q++) { u32 r = T[q]; for (u32 b : S.eb) { unsigned long lb; _BitScanForward(&lb, b); if (r >> lb & 1) r ^= b; } tc[q] = _pext_u32(r, fm); }
    for (int m = 1; m < 8; m++) { u32 c = 0; for (int q = 0; q < 3; q++) if (m >> q & 1) c ^= tc[q]; if (c && has(c)) tin++; }
  }
  long long planes = 0, meet = 0, ext = 0; bool big = A.size() > 40000;
  std::vector<std::pair<u32, u32>> pl;
  if (!big) {
    for (size_t i = 0; i < A.size(); i++) for (size_t j = i + 1; j < A.size(); j++) { u32 s = A[i] ^ A[j]; if (s > A[j] && has(s)) pl.push_back({A[i], A[j]}); }
    planes = (long long)pl.size();
    std::vector<std::vector<u32>> sol;
    for (auto& p : pl) for (u32 c : A) {
      u32 a = p.first, b = p.second; if (c == a || c == b || c == (a ^ b)) continue;
      if (!(has(c ^ a) && has(c ^ b) && has(c ^ a ^ b))) continue;
      meet++;
      std::vector<u32> key = {a, b, a ^ b, c, c ^ a, c ^ b, c ^ a ^ b}; std::sort(key.begin(), key.end());
      if (std::find(sol.begin(), sol.end(), key) != sol.end()) continue;
      sol.push_back(key);
      u32 f8[8] = {W[0], W[1], W[2], W[3], W[4], _pdep_u32(a, fm), _pdep_u32(b, fm), _pdep_u32(c, fm)};
      Pts seen{{0, 0, 0, 0}}; bool ok = true;
      for (u32 m = 1; m < 256 && ok; m++) { u32 f = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) f ^= f8[i]; if (!f) ok = false; Pts q; if (radical(mat(f), q) && hit(q, seen)) ok = false; join(seen, q); }
      if (ok && count(seen) == 255) ext++;
    }
    printf("%s radpts %d A6 %zu planes %lld solids %zu ext %lld", id, count(S.used), A.size(), planes, sol.size(), ext);
    if (meet != 28 * (long long)sol.size()) printf(" MEETINGS %lld", meet);
  } else printf("%s radpts %d A6 %zu (too big for the subspace search)", id, count(S.used), A.size());
  if (T) printf(" true-cosets-in-A6 %d/7", tin);
  printf("\n"); fflush(stdout);
}
static int cmd_decide(const char* path) {
  FILE* f = fopen(path, "r"); if (!f) return 1; char line[4096]; int ln = 0;
  while (fgets(line, sizeof line, f)) {
    ln++; std::vector<std::string> tok; char* p = strrchr(line, '|'); p = p ? p + 1 : line;
    for (char* t = strtok(p, " \t\r\n"); t; t = strtok(nullptr, " \t\r\n")) tok.push_back(t);
    std::vector<u32> forms; std::string id = std::to_string(ln);
    for (auto& t : tok) { bool hex = t.size() == 16 || t.size() == 7; for (char ch : t) if (!isxdigit((unsigned char)ch)) hex = false; if (hex) forms.push_back(parse(t.c_str())); else if (forms.empty()) id += ":" + t; }
    if (forms.size() == 8) decide_line(id.c_str(), forms.data(), forms.data() + 5);
    else if (forms.size() >= 5) decide_line(id.c_str(), forms.data(), nullptr);
  }
  fclose(f); return 0;
}

int main(int argc, char** argv) {
  init(); omp_set_num_threads(4);
  std::string c = argc > 1 ? argv[1] : "";
  if (c == "self") return cmd_self();
  if (c == "pencils") return cmd_pencils();
  if (c == "lev3" && argc >= 4) return cmd_lev3(parse(argv[2]), parse(argv[3]));
  if (c == "lev5" && argc >= 5) return cmd_lev5(parse(argv[2]), parse(argv[3]), parse(argv[4]));
  if (c == "decide" && argc >= 3) return cmd_decide(argv[2]);
  fprintf(stderr, "rv5_check self | pencils | lev3 a b | lev5 a b c | decide file\n"); return 1;
}
