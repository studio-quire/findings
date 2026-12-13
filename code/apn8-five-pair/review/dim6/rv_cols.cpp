// rv_cols (review, Claude Fable 5.2): for forms A_1..A_d on F_2^6 (hex masks, pairs i<j in lexicographic order) whose
// nonzero combinations all have rank four: is there C_1..C_d (6 x 2 each) with, for every b != 0, the left kernel of
// [A(b) | C(b)] one vector u(b), and u injective?
// Method (my own, not the reviewed program's): unknowns are the 12d entries of the two columns. At a form b with
// radical {x0, x1, x2 = x0 + x1} the four values y = (c1.x0, c1.x1, c2.x0, c2.x1) of the pair decide everything; the
// kernel at b is exactly one vector iff y is one of nine points: (0,a,0,b') kernel x0; (a,0,b',0) kernel x1;
// (a,a,b',b') kernel x2; (a,b') != (0,0). Depth-first over forms: each choice is four affine equations added to a
// reduced affine system over F_2; a form's choice is viable iff its point lies in the image of the current solution
// set under y (and its kernel vector is unused). The form with fewest viable choices is branched on; none: dead.
// A leaf is a consistent system, hence a first side: one solution is extracted and tested by the bare definition.
// MODE: E existence (GL_2 on the two columns used once, at the root: there (a,b') = (1,0)); N existence, no symmetry;
//       C count all solutions (sum over leaves of 2^(12d - rank)); B brute-force count (d = 2 only).
// rv_cols MODE LIST [START COUNT STRIDE]
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <cmath>
#include <intrin.h>
typedef uint64_t u64;
static inline int ctz(u64 v) { unsigned long i; _BitScanForward64(&i, v); return (int)i; }
static inline int par(u64 v) { return (int)(__popcnt64(v) & 1); }
struct V { u64 a, b; };
static inline V operator^(V x, V y) { return V{x.a ^ y.a, x.b ^ y.b}; }
static const u64 VB = 0xFF, CB = 0x100;   // variable bits of .b (64..71) and the constant bit (72)
static int d, nb, nvar, PI_[15], PJ_[15];
static int rowsA[64][6], rad[64][3];
static V F[64][4];
static bool bij;
static const int YS[3][4] = {{0, 1, 0, 2}, {1, 0, 2, 0}, {1, 1, 2, 2}}; // which of (a, b') each y-coordinate carries
struct St { V row[72]; u64 pa, pb; int rank; signed char match[64]; u64 used; int nas; };
static u64 nodes, leaves; static double total; static bool found, wit_ok; static u64 w1, w2;
static char mode;
static inline int bitof(V v, int p) { return p < 64 ? (int)(v.a >> p & 1) : (int)(v.b >> (p - 64) & 1); }
static inline V reduce(const St &s, V v) {
    u64 m = v.a & s.pa; while (m) { v = v ^ s.row[ctz(m)]; m &= m - 1; }
    m = v.b & s.pb; while (m) { v = v ^ s.row[64 + ctz(m)]; m &= m - 1; }
    return v;
}
static bool insert(St &s, V v) {
    v = reduce(s, v);
    if (!v.a && !(v.b & VB)) return !(v.b & CB);
    int p = v.a ? ctz(v.a) : 64 + ctz(v.b & VB);
    u64 m = s.pa; while (m) { int q = ctz(m); m &= m - 1; if (bitof(s.row[q], p)) s.row[q] = s.row[q] ^ v; }
    m = s.pb; while (m) { int q = 64 + ctz(m); m &= m - 1; if (bitof(s.row[q], p)) s.row[q] = s.row[q] ^ v; }
    s.row[p] = v; if (p < 64) s.pa |= 1ull << p; else s.pb |= 1ull << (p - 64);
    s.rank++; return true;
}
static int ypoint(int i, int t) { int y = 0; for (int k = 0; k < 4; k++) { int c = YS[i][k]; if (c && (t >> (c - 1) & 1)) y |= 1 << k; } return y; }
static bool defcheck(u64 c1, u64 c2) {     // the bare definition; c1, c2 are 6d-bit columns, block k = column of C_k
    u64 used = 0;
    for (int b = 1; b <= nb; b++) {
        int cntk = 0, u = 0;
        for (int x = 1; x < 64; x++) {
            int y = 0; for (int i = 0; i < 6; i++) if (x >> i & 1) y ^= rowsA[b][i];
            if (y) continue;
            int v1 = 0, v2 = 0;
            for (int k = 0; k < d; k++) if (b >> k & 1) { v1 ^= par((c1 >> (6 * k)) & x); v2 ^= par((c2 >> (6 * k)) & x); }
            if (!v1 && !v2) { cntk++; u = x; }
        }
        if (cntk != 1 || (used >> u & 1)) return false;
        used |= 1ull << u;
    }
    return true;
}
static void rec(const St &s, int depth, bool allt1) {
    nodes++;
    if (s.nas == nb) {
        leaves++; total += std::ldexp(1.0, nvar - s.rank);
        if (!found) {
            found = true; u64 lo = 0, hi = 0;   // free variables 0: a pivot variable equals its row's constant
            u64 m = s.pa; while (m) { int q = ctz(m); m &= m - 1; if (s.row[q].b & CB) lo |= 1ull << q; }
            m = s.pb; while (m) { int q = ctz(m); m &= m - 1; if (s.row[64 + q].b & CB) hi |= 1ull << q; }
            u64 mask = (1ull << 36) - 1;
            w1 = lo & mask; w2 = (lo >> 36 | hi << 28) & mask;
            wit_ok = defcheck(w1, w2);
        }
        return;
    }
    // viable choices: code = b * 16 + i * 4 + t. sym1: nothing assigned yet, so GL_2 puts (a,b') = (1,0) at the form
    // branched on. sym2: every form assigned so far has b' = 0 (t = 1), so (c1,c2) -> (c1+c2,c2) keeps all of it and
    // swaps t = 2 with t = 3 at the form branched on: t = 3 may be dropped there. Both only in mode E, and only for
    // the choices branched on (the viability counts are taken without them).
    int best = 99, bopt[9], bn = 0; u64 reach = 0;
    int vopt[64][9], vn[64]; memset(vn, 0, sizeof vn);
    for (int b = 1; b <= nb; b++) {
        if (s.match[b] >= 0) continue;
        V R[4]; for (int k = 0; k < 4; k++) R[k] = reduce(s, F[b][k]);
        unsigned allowed = 0xFFFF;
        for (int m = 1; m < 16; m++) {
            V c = {0, 0}; for (int k = 0; k < 4; k++) if (m >> k & 1) c = c ^ R[k];
            if (c.a || (c.b & VB)) continue;
            int cst = (c.b & CB) ? 1 : 0;
            for (int y = 0; y < 16; y++) if (par((u64)(m & y)) != cst) allowed &= ~(1u << y);
        }
        int opt[9], n = 0;
        for (int i = 0; i < 3; i++) {
            int x = rad[b][i];
            if (s.used >> x & 1) continue;
            for (int t = 1; t < 4; t++)
                if (allowed >> ypoint(i, t) & 1) { opt[n++] = b * 16 + i * 4 + t; reach |= 1ull << x; if (bij) vopt[x][vn[x]++] = b * 16 + i * 4 + t; }
        }
        if (n == 0) return;
        if (n < best) { best = n; bn = n; memcpy(bopt, opt, sizeof opt); }
    }
    if (bij) {      // 63 forms, 63 vectors: u is onto, so every unused vector is the kernel vector of some free form
        for (int x = 1; x < 64; x++) {
            if (s.used >> x & 1) continue;
            if (vn[x] == 0) return;
            if (vn[x] < best) { best = vn[x]; bn = vn[x]; memcpy(bopt, vopt[x], sizeof(int) * 9); }
        }
    }
    for (int a = 0; a < bn; a++) {
        int bb = bopt[a] / 16, i = bopt[a] / 4 % 4, t = bopt[a] % 4, y = ypoint(i, t);
        if (mode == 'E' && depth == 0 && t != 1) continue;
        if (mode == 'E' && allt1 && t == 3) continue;
        St nx = s; bool ok = true;
        for (int k = 0; k < 4 && ok; k++) { V e = F[bb][k]; if (y >> k & 1) e.b ^= CB; ok = insert(nx, e); }
        if (!ok) { fprintf(stderr, "a viable choice was inconsistent: bug\n"); exit(3); }
        nx.match[bb] = (signed char)i; nx.used |= 1ull << rad[bb][i]; nx.nas++;
        rec(nx, depth + 1, allt1 && t == 1);
        if (found && mode != 'C') return;
    }
}
int main(int argc, char **argv) {
    if (argc < 3) return 2;
    mode = argv[1][0];
    { int k = 0; for (int i = 0; i < 6; i++) for (int j = i + 1; j < 6; j++) { PI_[k] = i; PJ_[k] = j; k++; } }
    long long start = argc > 3 ? atoll(argv[3]) : 0, count = argc > 4 ? atoll(argv[4]) : -1, stride = argc > 5 ? atoll(argv[5]) : 1;
    FILE *f = fopen(argv[2], "r"); if (!f) return 2;
    char line[512]; long long idx = -1; int nyes = 0, nno = 0, nbad = 0;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '#') continue;
        char *bar = strchr(line, '|'); char *p = bar ? bar + 1 : line, *end;
        std::vector<int> basis; for (;;) { long v = strtol(p, &end, 16); if (end == p) break; basis.push_back((int)v); p = end; }
        if (basis.empty()) continue;
        idx++;
        if (idx < start || (count >= 0 && idx >= start + count) || (idx - start) % stride) continue;
        d = (int)basis.size(); nb = (1 << d) - 1; nvar = 12 * d;
        u64 seen = 0; bool bad = false;
        for (int b = 1; b <= nb; b++) {
            int form = 0; for (int k = 0; k < d; k++) if (b >> k & 1) form ^= basis[k];
            for (int i = 0; i < 6; i++) rowsA[b][i] = 0;
            for (int k = 0; k < 15; k++) if (form >> k & 1) { rowsA[b][PI_[k]] |= 1 << PJ_[k]; rowsA[b][PJ_[k]] |= 1 << PI_[k]; }
            int c = 0, xs[64];
            for (int x = 1; x < 64; x++) { int y = 0; for (int i = 0; i < 6; i++) if (x >> i & 1) y ^= rowsA[b][i]; if (!y) xs[c++] = x; }
            if (c != 3) { bad = true; break; }
            for (int i = 0; i < 3; i++) { rad[b][i] = xs[i]; seen |= 1ull << xs[i]; }
            u64 l[2];
            for (int i = 0; i < 2; i++) { u64 m = 0; for (int k = 0; k < d; k++) if (b >> k & 1) m |= (u64)xs[i] << (6 * k); l[i] = m; }
            for (int i = 0; i < 2; i++) { F[b][i] = V{l[i], 0}; F[b][2 + i] = V{l[i] << 36, l[i] >> 28}; }
        }
        if (bad) { printf("%lld | not constant rank four\n", idx); nbad++; continue; }
        bij = ((int)__popcnt64(seen) == nb);
        if (mode == 'B') {
            if (d != 2) return 2;
            u64 n = 0; for (u64 c1 = 0; c1 < 4096; c1++) for (u64 c2 = 0; c2 < 4096; c2++) n += defcheck(c1, c2);
            printf("%lld | brute force: %llu first sides\n", idx, (unsigned long long)n); continue;
        }
        nodes = leaves = 0; total = 0; found = false; wit_ok = false;
        St s; memset(&s, 0, sizeof s); memset(s.match, -1, sizeof s.match);
        rec(s, 0, true);
        printf("%lld %c | d=%d vectors=%d | nodes=%llu leaves=%llu", idx, mode, d, (int)__popcnt64(seen), (unsigned long long)nodes, (unsigned long long)leaves);
        if (mode == 'C') printf(" | count=%.0f", total);
        if (found) { printf(" | FIRST SIDE %09llx %09llx %s\n", (unsigned long long)w1, (unsigned long long)w2, wit_ok ? "passes the definition" : "FAILS THE DEFINITION"); nyes++; if (!wit_ok) nbad++; }
        else { printf(" | none\n"); nno++; }
        fflush(stdout);
    }
    fprintf(stderr, "with a first side: %d; without: %d; bad: %d\n", nyes, nno, nbad);
    return nbad ? 1 : 0;
}
