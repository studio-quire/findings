// k3b_b.cpp -- search B for the dependent-four case, and its controls (Claude Opus 5.5, 2026-11-24).
//
// Method (k3-check.md section 4). Base S, U = Alt(8)/S, psi_a as in k3b_engine.h. A solution is a subspace Tb of U of
// dim 8 - dim S with: psi_a injective on Tb at every covered point a, and every uncovered point covered at most once.
// First level: the Stab(S)-orbits of all valid cosets. Each valid coset t gets the invariant key(t) = (number of
// uncovered points it covers, index of its Stab(S)-orbit); the subtree of an orbit representative r searches the
// solutions Tb containing r all of whose cosets have key <= key(r). Every solution has a coset of maximal key, and some
// element of Stab(S) moves that coset to its orbit's representative, so every solution is found up to Stab(S).
// Deeper levels: exact cover on the covered-point items (a, v), v a class of Q_a not yet hit by psi_a(Tb_k): branch on
// the item with the fewest compatible candidates. Uncovered points only prune.
//
// usage:  k3b_b real [opts]
//         k3b_b lut <file> <line> <i,j,k[,l]> [opts]      (controls: base = those rank-4 components of that table)
// opts:   --threads n --slices n --slice i --out f --sample n --uncov --info
//         --orbitof <coset hex>  run only the level-1 orbit containing this coset (with --all: every member of it)
//         --keepkey               (with --orbitof/--all) keep the key restriction of the representative
//         --findknown             (lut mode) report where the table's own S8 sits: its Tb, keys, max-key orbit
#include "k3b_engine.h"
#include "k3b_config.h"
#include "k3b_known.h"
#include <omp.h>
#include <chrono>
#include <string>

static double now_s() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

struct Prep {
  Engine E;
  std::vector<u32> posof;   // coset index -> position in E.vind, or ~0u
  std::vector<u8> csize;    // uncovered points covered, per position
  std::vector<u32> orb;     // orbit id per position
  std::vector<u64> key;     // per position: csize << 32 | orbit id
  std::vector<int> reps, orbsize;
  std::vector<Lin> G;
};

static const int MAXL = 6;

#ifdef K3B_PROF
#define PROF_START(v) auto v = std::chrono::steady_clock::now()
#define PROF_END(v, acc) acc += std::chrono::duration<double>(std::chrono::steady_clock::now() - v).count()
#else
#define PROF_START(v)
#define PROF_END(v, acc)
#endif

struct LevelRef {
  u32 M[256]; u8 closed[256];
  int basis[MAXL];          // positions
  u32 span[64]; int nspan;  // coset indices of Tb_k
  std::vector<int> pos;     // candidate positions
  std::vector<u8> rows;     // local psi rows (levels >= 2)
  const u8 *row(const Engine &E, size_t i, int k) const { return k == 1 ? E.psi(pos[i]) : &rows[i * 256]; }
};

// reference implementation (every element of every class kept); used by --ref to cross-check SearchB
struct SearchRef {
  const Prep &P; const Engine &E;
  bool uncov_items = false;
  std::vector<u64> allowed;  // bitmap over cosets: valid and key <= key(rep)
  long long nodes[MAXL + 2], early[MAXL + 2];
  std::vector<std::vector<u32>> sols;
  LevelRef L[MAXL + 1];
  u32 cnt[256][32]; u32 zc[256];
  SearchRef(const Prep &p) : P(p), E(p.E) { allowed.assign(((size_t)1 << E.nf) / 64 + 1, 0); }
  size_t cand1() const { return L[1].pos.size(); }  // elements
  void print_prof(FILE *) const {}

  bool allow(u32 t) const { return allowed[t >> 6] >> (t & 63) & 1; }

  // is candidate i of level k compatible with the child Tb_k + <t> (t = coset index, pt = its psi row)?
  // cl/cm: closed uncovered points of the child with their masks
  bool compatible(int k, size_t i, u32 t, const int *cl, const u32 *cm, int ncl) const {
    const LevelRef &A = L[k];
    u32 tq = E.vind[A.pos[i]] ^ t;
    for (int j = 0; j < A.nspan; j++) if (!allow(tq ^ A.span[j])) return false;
    const u8 *r = A.row(E, i, k);
    for (int j = 0; j < ncl; j++) if (cm[j] >> r[cl[j]] & 1) return false;
    return true;
  }

  void dfs(int k) {
    nodes[k]++;
    LevelRef &A = L[k];
    if (k == E.target) { std::vector<u32> b; for (int i = 0; i < k; i++) b.push_back(E.vind[A.basis[i]]); sols.push_back(b); return; }
    size_t n = A.pos.size();
    for (int a : E.covered) memset(cnt[a], 0, 4 << E.dq[a]);
    for (int a : E.uncovered) zc[a] = 0;
    for (size_t i = 0; i < n; i++) {
      const u8 *r = A.row(E, i, k);
      for (int a : E.covered) cnt[a][r[a]]++;
      for (int a : E.uncovered) zc[a] += (r[a] == 0);
    }
    // items: (count, a, v); v = 0xff marks an open uncovered point
    struct Item { u32 c; int a; int v; };
    std::vector<Item> items;
    for (int a : E.uncovered) if (!A.closed[a]) { if (zc[a] == 0) return; items.push_back({zc[a], a, 0xff}); }
    for (int a : E.covered) { u32 m = A.M[a]; for (int v = 1; v < (1 << E.dq[a]); v++) if (!(m >> v & 1)) { if (cnt[a][v] == 0) return; items.push_back({cnt[a][v], a, v}); } }
    // branching item
    int bi = -1;
    for (size_t j = 0; j < items.size(); j++) {
      if (items[j].v == 0xff && !uncov_items) continue;
      if (bi < 0 || items[j].c < items[bi].c) bi = (int)j;
    }
    // hard items for the children's early death test: the 8 smallest
    std::vector<int> order(items.size()); for (size_t j = 0; j < items.size(); j++) order[j] = (int)j;
    int H = std::min<int>(8, (int)items.size());
    std::partial_sort(order.begin(), order.begin() + H, order.end(), [&](int x, int y) { return items[x].c < items[y].c; });
    std::vector<std::vector<int>> hl(H);
    for (size_t i = 0; i < n; i++) {
      const u8 *r = A.row(E, i, k);
      for (int h = 0; h < H; h++) { const Item &it = items[order[h]]; if ((it.v == 0xff ? 0 : it.v) == r[it.a]) hl[h].push_back((int)i); }
    }
    const Item &B = items[bi];
    int bv = B.v == 0xff ? 0 : B.v;
    std::vector<int> br; for (size_t i = 0; i < n; i++) if (A.row(E, i, k)[B.a] == bv) br.push_back((int)i);
    LevelRef &C = L[k + 1];
    int cl[256]; u32 cm[256];
    for (int bix : br) {
      const u8 *pb = A.row(E, bix, k);
      u32 tb = E.vind[A.pos[bix]];
      // child masks
      for (int a = 1; a < 256; a++) { u32 m = A.M[a]; unsigned v = pb[a]; C.closed[a] = A.closed[a] | (u8)((m >> v) & 1); C.M[a] = m | xorperm(m, v); }
      int ncl = 0; for (int a : E.uncovered) if (C.closed[a]) { cl[ncl] = a; cm[ncl] = C.M[a]; ncl++; }
      // early death: a hard item, not resolved by the child's own class, with no compatible candidate
      bool dead = false;
      for (int h = 0; h < H && !dead; h++) {
        const Item &it = items[order[h]];
        unsigned v = pb[it.a];
        if (it.v == 0xff) { if (A.M[it.a] >> v & 1) continue; }            // child's class covers this point
        else if (A.M[it.a] >> (v ^ (unsigned)it.v) & 1) continue;          // child's class hits this class
        bool any = false;
        for (int i : hl[h]) if (compatible(k, i, tb, cl, cm, ncl)) { any = true; break; }
        if (!any) dead = true;
      }
      if (dead) { nodes[k + 1]++; early[k + 1]++; continue; }
      // full child
      for (int i = 0; i < k; i++) C.basis[i] = A.basis[i];
      C.basis[k] = A.pos[bix];
      C.nspan = 2 * A.nspan; for (int j = 0; j < A.nspan; j++) { C.span[j] = A.span[j]; C.span[A.nspan + j] = A.span[j] ^ tb; }
      C.pos.clear(); C.rows.clear();
      for (size_t i = 0; i < n; i++) if (compatible(k, i, tb, cl, cm, ncl)) {
        C.pos.push_back(A.pos[i]);
        const u8 *r = A.row(E, i, k); C.rows.insert(C.rows.end(), r, r + 256);
      }
      dfs(k + 1);
    }
  }

  // run the subtree of a first-level coset at position p0, with the key bound kb
  void run_level1(int p0, u64 kb) {
    memset(nodes, 0, sizeof nodes); memset(early, 0, sizeof early); sols.clear();
    std::fill(allowed.begin(), allowed.end(), 0);
    for (size_t p = 0; p < E.vind.size(); p++) if (P.key[p] <= kb) { u32 t = E.vind[p]; allowed[t >> 6] |= 1ull << (t & 63); }
    LevelRef &A = L[1];
    const u8 *ps = E.psi(p0);
    u32 t1 = E.vind[p0];
    for (int a = 1; a < 256; a++) { A.M[a] = 1u | (1u << ps[a]); A.closed[a] = (u8)(E.cov[a] || ps[a] == 0); }
    A.basis[0] = p0; A.nspan = 2; A.span[0] = 0; A.span[1] = t1;
    std::vector<int> cl; for (int a : E.uncovered) if (A.closed[a]) cl.push_back(a);
    A.pos.clear(); A.rows.clear();
    for (size_t q = 0; q < E.vind.size(); q++) {
      u32 tq = E.vind[q];
      if (!allow(tq) || !allow(tq ^ t1)) continue;   // the class {q, q+t1} within the key bound (q = t1 fails: 0 not allowed)
      const u8 *pq = E.psi(q);
      bool ok = true; for (int a : cl) if (pq[a] == 0) { ok = false; break; }
      if (ok) A.pos.push_back((int)q);
    }
    dfs(1);
  }
};

// The search proper. Candidates are kept one per class of U/Tb_k (its smallest coset index), with their psi rows;
// a class's covered-point items and coverage of an open point are read off any member, since psi_a of the members of
// a class runs over psi_a(rep) + M_a.
struct Level {
  u32 M[256]; u8 closed[256];
  int basis[MAXL];
  u32 span[64]; int nspan;  // coset indices of Tb_k
  std::vector<u32> idx;     // class representatives (smallest coset index of the class)
  std::vector<int> pos;     // level 1: positions in E.vind (psi rows read from E.vpsi)
  std::vector<u8> rows;     // levels >= 2: local psi rows
  u8 canon[256][32];        // covered points: smallest element of v + M_a (kept per level: used after recursing)
  const u8 *row(const Engine &E, size_t i, int k) const { return k == 1 ? E.psi(pos[i]) : &rows[i * 256]; }
};

struct SearchB {
  const Prep &P; const Engine &E;
  bool uncov_items = false; bool noearly = false;
  std::vector<u64> allowed;  // bitmap over cosets: valid and key <= key(rep)
  std::vector<u64> c1bits;   // bitmap of the level-1 class representatives
  long long nodes[MAXL + 2], early[MAXL + 2];
  std::vector<std::vector<u32>> sols;
  Level L[MAXL + 1];
  u32 cnt[256][32]; u32 zc[256];
  std::vector<int> s1; // scratch
  double prof_early = 0, prof_filter = 0, prof_count = 0;
  void print_prof(FILE *o) const {
#ifdef K3B_PROF
    fprintf(o, " prof count %.2f early %.2f filter %.2f", prof_count, prof_early, prof_filter);
#else
    (void)o;
#endif
  }
  SearchB(const Prep &p) : P(p), E(p.E) { allowed.assign(((size_t)1 << E.nf) / 64 + 1, 0); c1bits.assign(allowed.size(), 0); }
  size_t cand1() const { return 2 * L[1].idx.size(); }  // elements (two per class)

  bool allow(u32 t) const { return allowed[t >> 6] >> (t & 63) & 1; }
  bool c1has(u32 t) const { return c1bits[t >> 6] >> (t & 63) & 1; }

  // the class of candidate i (level k) merged with the child's new class Tb_k + t: all its cosets allowed and no
  // closed uncovered point of the child hit. Returns false, or true with *minhalf = smallest index of the new half.
  bool compatible(int k, size_t i, u32 t, const int *cl, const u32 *cm, int ncl, u32 *minhalf) const {
    const Level &A = L[k];
    u32 tq = A.idx[i] ^ t, mh = tq;
    if (k == 1) {
      // the new half tq + {0, t1} is a level-1 class: it must be one of C_1 (implies both cosets allowed)
      u32 o = tq ^ A.span[1]; mh = tq < o ? tq : o;
      if (!c1has(mh)) return false;
    } else {
      for (int j = 0; j < A.nspan; j++) { u32 x = tq ^ A.span[j]; if (!allow(x)) return false; if (x < mh) mh = x; }
    }
    const u8 *r = A.row(E, i, k);
    for (int j = 0; j < ncl; j++) if (cm[j] >> r[cl[j]] & 1) return false;
    *minhalf = mh;
    return true;
  }

  void dfs(int k) {
    nodes[k]++;
    Level &A = L[k];
    if (k == E.target) { std::vector<u32> b; for (int i = 0; i < k; i++) b.push_back(E.vind[A.basis[i]]); sols.push_back(b); return; }
    PROF_START(tc);
    size_t n = A.idx.size();
    // canonical representative of each class of Q_a / M_a, covered points
    for (int a : E.covered) {
      u32 m = A.M[a]; int D = 1 << E.dq[a];
      for (int v = 0; v < D; v++) { int c = v; u32 mm = m; while (mm) { int x = (int)_tzcnt_u32(mm); mm &= mm - 1; int w = v ^ x; if (w < c) c = w; } A.canon[a][v] = (u8)c; }
      memset(cnt[a], 0, 4 * D);
    }
    for (int a : E.uncovered) zc[a] = 0;
    for (size_t i = 0; i < n; i++) {
      const u8 *r = A.row(E, i, k);
      for (int a : E.covered) cnt[a][A.canon[a][r[a]]]++;
      for (int a : E.uncovered) zc[a] += (A.M[a] >> r[a]) & 1;
    }
    struct Item { u32 c; int a; int v; };  // v = 0xff: an open uncovered point; else the canonical class
    std::vector<Item> items;
    for (int a : E.uncovered) if (!A.closed[a]) { if (zc[a] == 0) return; items.push_back({zc[a], a, 0xff}); }
    for (int a : E.covered) { int D = 1 << E.dq[a]; for (int v = 1; v < D; v++) if (A.canon[a][v] == v) { if (cnt[a][v] == 0) return; items.push_back({cnt[a][v], a, v}); } }
    int bi = -1;
    for (size_t j = 0; j < items.size(); j++) {
      if (items[j].v == 0xff && !uncov_items) continue;
      if (bi < 0 || items[j].c < items[bi].c) bi = (int)j;
    }
    std::vector<int> order(items.size()); for (size_t j = 0; j < items.size(); j++) order[j] = (int)j;
    int H = std::min<int>(8, (int)items.size());
    std::partial_sort(order.begin(), order.begin() + H, order.end(), [&](int x, int y) { return items[x].c < items[y].c; });
    auto hits = [&](const Item &it, const u8 *r) { return it.v == 0xff ? (bool)((A.M[it.a] >> r[it.a]) & 1) : A.canon[it.a][r[it.a]] == it.v; };
    std::vector<std::vector<int>> hl(H);
    std::vector<int> br;
    const Item &B = items[bi];
    for (size_t i = 0; i < n; i++) {
      const u8 *r = A.row(E, i, k);
      for (int h = 0; h < H; h++) if (hits(items[order[h]], r)) hl[h].push_back((int)i);
      if (hits(B, r)) br.push_back((int)i);
    }
    PROF_END(tc, prof_count);
    Level &C = L[k + 1];
    int cl[256]; u32 cm[256];
    int lastkill = -1;  // the hard item that killed the previous child is tried first (order only affects time)
    for (int bix : br) {
      PROF_START(t0);
      const u8 *pb = A.row(E, bix, k);
      u32 tb = A.idx[bix];
      for (int a = 1; a < 256; a++) { u32 m = A.M[a]; unsigned v = pb[a]; C.closed[a] = A.closed[a] | (u8)((m >> v) & 1); C.M[a] = m | xorperm(m, v); }
      int ncl = 0; for (int a : E.uncovered) if (C.closed[a]) { cl[ncl] = a; cm[ncl] = C.M[a]; ncl++; }
      bool dead = false; u32 mh;
      for (int hh = -1; hh < (noearly ? -1 : H) && !dead; hh++) {
        int h = hh < 0 ? lastkill : hh;
        if (h < 0 || (hh >= 0 && h == lastkill)) continue;
        const Item &it = items[order[h]];
        if (hits(it, pb)) continue;   // the child's own class resolves this item
        bool any = false;
        for (int i : hl[h]) if (compatible(k, i, tb, cl, cm, ncl, &mh)) { any = true; break; }
        if (!any) { dead = true; lastkill = h; }
      }
      PROF_END(t0, prof_early);
      if (dead) { nodes[k + 1]++; early[k + 1]++; continue; }
      PROF_START(t1);
      for (int i = 0; i < k; i++) C.basis[i] = A.basis[i];
      C.basis[k] = k == 1 ? A.pos[bix] : (int)P.posof[tb];
      C.nspan = 2 * A.nspan; for (int j = 0; j < A.nspan; j++) { C.span[j] = A.span[j]; C.span[A.nspan + j] = A.span[j] ^ tb; }
      C.idx.clear(); C.rows.clear(); C.pos.clear();
      if (k == 1) {
        // two passes: cheap membership test, then rows (prefetched) for the survivors
        s1.clear();
        for (size_t i = 0; i < n; i++) { u32 tq = A.idx[i] ^ tb, o = tq ^ A.span[1]; if (c1has(tq < o ? tq : o)) s1.push_back((int)i); }
        for (size_t j = 0; j < s1.size(); j++) {
          if (j + 8 < s1.size()) { const char *pf = (const char *)E.psi(A.pos[s1[j + 8]]); _mm_prefetch(pf, _MM_HINT_T0); _mm_prefetch(pf + 64, _MM_HINT_T0); _mm_prefetch(pf + 128, _MM_HINT_T0); _mm_prefetch(pf + 192, _MM_HINT_T0); }
          int i = s1[j];
          if (compatible(k, i, tb, cl, cm, ncl, &mh) && A.idx[i] < mh) {
            C.idx.push_back(A.idx[i]); const u8 *r = A.row(E, i, k); C.rows.insert(C.rows.end(), r, r + 256);
          }
        }
      } else {
        for (size_t i = 0; i < n; i++) if (compatible(k, i, tb, cl, cm, ncl, &mh) && A.idx[i] < mh) {
          C.idx.push_back(A.idx[i]); const u8 *r = A.row(E, i, k); C.rows.insert(C.rows.end(), r, r + 256);
        }
      }
      PROF_END(t1, prof_filter);
      dfs(k + 1);
    }
  }

  void run_level1(int p0, u64 kb) {
    memset(nodes, 0, sizeof nodes); memset(early, 0, sizeof early); sols.clear();
    prof_early = prof_filter = prof_count = 0;
    std::fill(allowed.begin(), allowed.end(), 0);
    for (size_t p = 0; p < E.vind.size(); p++) if (P.key[p] <= kb) { u32 t = E.vind[p]; allowed[t >> 6] |= 1ull << (t & 63); }
    Level &A = L[1];
    const u8 *ps = E.psi(p0);
    u32 t1 = E.vind[p0];
    for (int a = 1; a < 256; a++) { A.M[a] = 1u | (1u << ps[a]); A.closed[a] = (u8)(E.cov[a] || ps[a] == 0); }
    A.basis[0] = p0; A.nspan = 2; A.span[0] = 0; A.span[1] = t1;
    std::vector<int> cl; for (int a : E.uncovered) if (A.closed[a]) cl.push_back(a);
    A.idx.clear(); A.pos.clear(); A.rows.clear();
    for (size_t q = 0; q < E.vind.size(); q++) {
      u32 tq = E.vind[q];
      if (tq > (tq ^ t1)) continue;                     // one representative per class {q, q+t1}
      if (!allow(tq) || !allow(tq ^ t1)) continue;      // (q = t1 fails: 0 is never allowed)
      const u8 *pq = E.psi(q);
      bool ok = true; for (int a : cl) if (pq[a] == 0) { ok = false; break; }
      if (ok) { A.idx.push_back(tq); A.pos.push_back((int)q); }
    }
    for (u32 t : A.idx) c1bits[t >> 6] |= 1ull << (t & 63);
    dfs(1);
    for (u32 t : A.idx) c1bits[t >> 6] &= ~(1ull << (t & 63));
  }
};

static void build_prep(Prep &P, const u32 *bf, int s0, int threads, FILE *out, bool real) {
  double t0 = now_s();
  Engine &E = P.E;
  E.init(bf, s0);
  if (!E.ok) { fprintf(out, "BASE INVALID\n"); exit(1); }
  E.build_valid(threads);
  fprintf(out, "# base dim %d, covered %zu, uncovered %zu, valid cosets %zu (%.1fs)\n", s0, E.covered.size(), E.uncovered.size(), E.vind.size(), now_s() - t0);
  P.posof.assign((size_t)1 << E.nf, ~0u);
  for (size_t p = 0; p < E.vind.size(); p++) P.posof[E.vind[p]] = (u32)p;
  P.csize.resize(E.vind.size());
  for (size_t p = 0; p < E.vind.size(); p++) { const u8 *r = E.psi(p); int c = 0; for (int a : E.uncovered) c += (r[a] == 0); P.csize[p] = (u8)c; }
  P.G = general_stab(bf, s0);
  fprintf(out, "# |Stab(base)| = %zu\n", P.G.size());
  {
    std::set<std::array<u8, 8>> gs; for (auto &h : P.G) { std::array<u8, 8> k; memcpy(&k[0], h.c, 8); gs.insert(k); }
    long long outside = 0; for (auto &g : P.G) for (auto &h : P.G) { Lin c = compose(g, h); std::array<u8, 8> k; memcpy(&k[0], c.c, 8); if (!gs.count(k)) outside++; }
    fprintf(out, "# Stab(base) closed under composition: %s\n", outside ? "NO" : "yes");
    if (outside) exit(1);
  }
  if (real) {
    Config K; make_config(K); make_stab(K);
    std::set<std::array<u8, 8>> a1, a2;
    for (auto &h : P.G) { std::array<u8, 8> k; memcpy(&k[0], h.c, 8); a1.insert(k); }
    for (auto &h : K.stab) { std::array<u8, 8> k; memcpy(&k[0], h.c, 8); a2.insert(k); }
    fprintf(out, "# general_stab == make_stab (k3b_config.h): %s\n", a1 == a2 ? "yes" : "NO");
    if (a1 != a2) exit(1);
  }
  // orbits of Stab(base) on valid cosets, with orbit-stabiliser and invariance checks
  P.orb.assign(E.vind.size(), ~0u);
  long long bad = 0, osum = 0;
  std::vector<Lin> Ginv; for (auto &h : P.G) Ginv.push_back(inverse(h));
  for (size_t p = 0; p < E.vind.size(); p++) {
    if (P.orb[p] != ~0u) continue;
    u32 id = (u32)P.reps.size();
    u32 t = E.vind[p]; u32 f = E.spread(t);
    std::vector<u32> imgs(P.G.size());
    #pragma omp parallel for num_threads(threads)
    for (long long g = 0; g < (long long)P.G.size(); g++) imgs[g] = E.reduce(pullback_code(f, P.G[g]));
    int stab = 0; std::set<u32> distinct;
    for (size_t g = 0; g < P.G.size(); g++) {
      u32 q = P.posof[imgs[g]];
      if (q == ~0u) { bad++; continue; }
      if (P.csize[q] != P.csize[p]) bad++;
      if (imgs[g] == t) stab++;
      distinct.insert(q);
    }
    for (u32 q : distinct) { if (P.orb[q] != ~0u && P.orb[q] != id) bad++; P.orb[q] = id; }
    if ((size_t)stab * distinct.size() != P.G.size()) bad++;
    P.reps.push_back((int)p); P.orbsize.push_back((int)distinct.size()); osum += (long long)distinct.size();
  }
  // the action really is psi-compatible: a sample of images keeps the covered-point classes consistent
  {
    long long checked = 0, wrong = 0;
    for (size_t p = 0; p < E.vind.size(); p += 997) for (size_t g = 0; g < P.G.size(); g += 37) {
      const Lin &h = P.G[g]; u32 img = E.reduce(pullback_code(E.spread(E.vind[p]), h));
      u32 q = P.posof[img]; if (q == ~0u) { wrong++; continue; }
      // covered points: psi_{h^-1 a}(h* t) == 0 iff psi_a(t) == 0 for uncovered a (cover sets move with h^-1)
      const u8 *r1 = E.psi(p), *r2 = E.psi(q);
      for (int a : E.uncovered) { int b = apply(Ginv[g], a); if ((r1[a] == 0) != (r2[b] == 0)) wrong++; }
      checked++;
    }
    fprintf(out, "# group action vs covers: %lld images checked, %lld inconsistent\n", checked, wrong);
    if (wrong) exit(1);
  }
  P.key.resize(E.vind.size());
  for (size_t p = 0; p < E.vind.size(); p++) P.key[p] = ((u64)P.csize[p] << 32) | P.orb[p];
  std::map<int, long long> byc; for (int r : P.reps) byc[P.csize[r]]++;
  fprintf(out, "# orbits of valid cosets: %zu (sizes sum %lld = %zu; orbit-stabiliser/invariance failures %lld); by cover size:", P.reps.size(), osum, E.vind.size(), bad);
  for (auto &kv : byc) fprintf(out, " %d:%lld", kv.first, kv.second);
  fprintf(out, " (%.1fs)\n", now_s() - t0);
  if (bad || osum != (long long)E.vind.size()) { fprintf(out, "ORBIT CHECK FAILED\n"); exit(1); }
  fflush(out);
}

// from-scratch check of a solution: S8 = base + lifts; radicals partition; LUT APN; ranks; invariant
static std::string verify_solution(const Engine &E, const std::vector<u32> &b, std::vector<u32> &s8codes, Lut &lut) {
  std::vector<u32> basis; for (int i = 0; i < E.s0; i++) basis.push_back(E.base[i]); for (u32 t : b) basis.push_back(E.spread(t));
  if (basis.size() != 8) return "wrong dimension";
  s8codes.clear();
  for (u32 m = 0; m < 256; m++) { u32 c = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) c ^= basis[i]; s8codes.push_back(c); }
  std::vector<int> hit(256, 0); int ranks[9] = {0};
  for (u32 m = 1; m < 256; m++) { if (s8codes[m] == 0) return "dependent"; PS rs; radical_set(to_rows(s8codes[m]), rs); ranks[rank_of(to_rows(s8codes[m]))]++; for (int a = 1; a < 256; a++) if (rs.has(a)) hit[a]++; }
  for (int a = 1; a < 256; a++) if (hit[a] != 1) return "radicals do not partition";
  for (int x = 0; x < 256; x++) { u8 y = 0; for (int i = 0; i < 8; i++) { Rows R = to_rows(basis[i]); int v = 0; for (int j = 0; j < 8; j++) for (int k2 = j + 1; k2 < 8; k2++) if ((x >> j & 1) && (x >> k2 & 1) && (R.r[j] >> k2 & 1)) v ^= 1; if (v) y |= (u8)(1u << i); } lut.v[x] = y; }
  int du = diff_uniformity(lut);
  u8 pi[256]; bool od = ortho_derivative(lut, pi);
  char buf[256]; snprintf(buf, sizeof buf, "APN-by-LUT %s (du %d), ranks 8:%d 6:%d 4:%d 2:%d", du == 2 ? "yes" : "NO", du, ranks[8], ranks[6], ranks[4], ranks[2]);
  return std::string(buf) + " inv " + (od ? od_invariant(pi) : "odfail");
}

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "see header\n"); return 2; }
  std::string mode = argv[1]; int ai = 2;
  u32 bf[4]; int s0 = 0; std::string label; bool real = false;
  Lut known; bool have_known = false;
  if (mode == "real") { Config K; make_config(K); bf[0] = K.cA; bf[1] = K.cB; bf[2] = K.cC; s0 = 3; label = "real"; real = true; }
  else if (mode == "lut") {
    if (argc < 5) return 2;
    std::string file = argv[2]; int line = atoi(argv[3]); std::string idxs = argv[4]; ai = 5;
    std::ifstream in(file); std::string s; int n = 0;
    while (std::getline(in, s)) { Lut t; if (!parse_lut(s, t)) continue; if (++n == line) { known = t; have_known = true; break; } }
    if (!have_known) { fprintf(stderr, "no line %d\n", line); return 1; }
    std::vector<u32> r4; for (unsigned b = 1; b < 256; b++) { u32 f = component_form(known, b); if (rank_of(to_rows(f)) == 4) r4.push_back(f); }
    std::stringstream ss(idxs); std::string tok; while (std::getline(ss, tok, ',')) { int i = atoi(tok.c_str()); if (i < 0 || i >= (int)r4.size()) return 1; bf[s0++] = r4[i]; }
    label = "lut " + file + " " + argv[3] + " " + idxs;
  } else return 2;
  int threads = omp_get_max_threads(), nslices = 1, slice = 0, sample = -1; long long from = 0;
  bool uncov = false, info = false, all = false, keepkey = false, findknown = false, ref = false, noearly = false; long long orbitof = -1; std::string outf;
  for (; ai < argc; ai++) {
    std::string o = argv[ai];
    if (o == "--threads") threads = atoi(argv[++ai]);
    else if (o == "--slices") nslices = atoi(argv[++ai]);
    else if (o == "--slice") slice = atoi(argv[++ai]);
    else if (o == "--out") outf = argv[++ai];
    else if (o == "--sample") sample = atoi(argv[++ai]);
    else if (o == "--uncov") uncov = true;
    else if (o == "--info") info = true;
    else if (o == "--orbitof") orbitof = strtoll(argv[++ai], 0, 16);
    else if (o == "--all") all = true;
    else if (o == "--keepkey") keepkey = true;
    else if (o == "--findknown") findknown = true;
    else if (o == "--ref") ref = true;
    else if (o == "--noearly") noearly = true;
    else if (o == "--from") from = atoll(argv[++ai]);
    else { fprintf(stderr, "unknown option %s\n", o.c_str()); return 2; }
  }
  FILE *out = stdout;
  std::set<long long> done;
  if (!outf.empty()) {
    FILE *f = fopen(outf.c_str(), "r");
    if (f) { char buf[8192]; bool fin = false; while (fgets(buf, sizeof buf, f)) { long long i; if (sscanf(buf, "R %lld", &i) == 1) done.insert(i); if (!strncmp(buf, "DONE", 4)) fin = true; } fclose(f); if (fin) { printf("already done\n"); return 0; } }
    out = fopen(outf.c_str(), "a");
  }
  double t0 = now_s();
  fprintf(out, "# k3b_b %s slices %d slice %d threads %d uncov %d sample %d orbitof %llx all %d keepkey %d ref %d\n", label.c_str(), nslices, slice, threads, uncov, sample, orbitof, all, keepkey, ref);
  Prep P; build_prep(P, bf, s0, threads, out, real);
  const Engine &E = P.E;

  if (findknown && have_known) {
    // the table's own S8: is it base + a subspace Tb? its cosets' keys; the max-key coset and its orbit
    std::vector<u32> s8; for (int i = 0; i < 8; i++) s8.push_back(component_form(known, 1u << i));
    std::set<u32> img; for (u32 m = 1; m < 256; m++) { u32 c = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) c ^= s8[i]; img.insert(E.reduce(c)); }
    img.erase(0);
    u64 kmax = 0; u32 tmax = 0; int nvalid = 0;
    for (u32 t : img) { u32 p = P.posof[t]; if (p == ~0u) continue; nvalid++; if (P.key[p] > kmax) { kmax = P.key[p]; tmax = t; } }
    fprintf(out, "# known S8: %zu nonzero cosets mod base (expect %d), %d valid; max key cover %llu orbit %llu at coset %07x\n",
            img.size(), (1 << E.target) - 1, nvalid, kmax >> 32, kmax & 0xffffffffu, tmax);
  }
  // first-level node list
  std::vector<std::pair<int, u64>> level1; // (position, key bound)
  if (orbitof >= 0) {
    u32 p = P.posof[(u32)orbitof];
    if (p == ~0u) { fprintf(out, "# orbitof: not a valid coset\n"); return 1; }
    u32 o = P.orb[p]; int rp = P.reps[o];
    if (all) { for (size_t q = 0; q < E.vind.size(); q++) if (P.orb[q] == o) level1.push_back({(int)q, keepkey ? P.key[rp] : P.key[q]}); }
    else level1.push_back({rp, P.key[rp]});
  } else {
    // representatives, most expensive (largest key) first
    std::vector<int> rs = P.reps;
    std::sort(rs.begin(), rs.end(), [&](int x, int y) { return P.key[x] > P.key[y]; });
    for (int r : rs) level1.push_back({r, P.key[r]});
  }
  fprintf(out, "# level-1 nodes: %zu\n", level1.size()); fflush(out);
  if (info) return 0;
  std::vector<long long> todo;
  for (long long i = from; i < (long long)level1.size(); i++) if (i % nslices == slice && !done.count(i)) { todo.push_back(i); if (sample > 0 && (long long)todo.size() >= sample) break; }
  long long tn[MAXL + 2] = {0}, te[MAXL + 2] = {0}, tsol = 0;
  auto runall = [&](auto &S) {
    S.uncov_items = uncov;
    #pragma omp for schedule(dynamic, 1)
    for (long long ii = 0; ii < (long long)todo.size(); ii++) {
      long long i = todo[ii]; int p = level1[i].first; u64 kb = level1[i].second;
      double ts = now_s();
      S.run_level1(p, kb);
      double el = now_s() - ts;
      #pragma omp critical
      {
        fprintf(out, "R %lld coset %07x cover %d orbit %u cand1 %zu nodes", i, E.vind[p], P.csize[p], P.orb[p], S.cand1());
        for (int k = 1; k <= E.target; k++) fprintf(out, " %lld", S.nodes[k]);
        fprintf(out, " early"); for (int k = 2; k <= E.target; k++) fprintf(out, " %lld", S.early[k]);
        fprintf(out, " sols %zu ms %.0f", S.sols.size(), el * 1000); S.print_prof(out); fprintf(out, "\n");
        for (auto &b : S.sols) {
          fprintf(out, "SOL %lld", i); for (u32 x : b) fprintf(out, " %07x", x);
          std::vector<u32> s8c; Lut lt; std::string v = verify_solution(E, b, s8c, lt);
          fprintf(out, " | %s", v.c_str());
          if (have_known) {
            // is this S8 the image of the table's own S8 under an element of Stab(base)?
            std::vector<u32> ks; for (int j = 0; j < 8; j++) ks.push_back(component_form(known, 1u << j));
            std::set<u32> found(s8c.begin(), s8c.end()); bool same = false;
            for (auto &h : P.G) { bool all_in = true; for (u32 m = 1; m < 256 && all_in; m++) { u32 c = 0; for (int j = 0; j < 8; j++) if (m >> j & 1) c ^= ks[j]; if (!found.count(pullback_code(c, h))) all_in = false; } if (all_in) { same = true; break; } }
            fprintf(out, " | known S8 up to Stab(base): %s", same ? "YES" : "no");
          }
          fprintf(out, "\n");
        }
        fflush(out);
        for (int k = 1; k <= E.target; k++) { tn[k] += S.nodes[k]; te[k] += S.early[k]; }
        tsol += (long long)S.sols.size();
      }
    }
  };
  #pragma omp parallel num_threads(threads)
  {
    if (ref) { SearchRef S(P); runall(S); } else { SearchB S(P); S.noearly = noearly; runall(S); }
  }
  fprintf(out, "# this run: %zu level-1 nodes; nodes by level", todo.size());
  for (int k = 1; k <= E.target; k++) fprintf(out, " %lld", tn[k]);
  fprintf(out, "; early deaths"); for (int k = 2; k <= E.target; k++) fprintf(out, " %lld", te[k]);
  fprintf(out, "; solutions %lld; %.1fs\n", tsol, now_s() - t0);
  if (sample < 0) fprintf(out, "DONE slice %d of %d\n", slice, nslices);
  if (out != stdout) fclose(out);
  return 0;
}
