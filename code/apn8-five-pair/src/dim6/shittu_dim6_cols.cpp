// shittu_dim6_cols: the second half of Shittu's Proposition 5.1, decided for a given space of forms by two exhaustive
// searches that share only their setup.
//
// The question. Forms A(b) = sum b_k A_k (b in F_2^d, d <= 6) on U = F_2^6, every nonzero one of rank four, so with a
// radical D_b = {0, x_0, x_1, x_2}, and no vector in more than three of the radicals (so it is in the six-spaces of
// the list, where the forms killing a vector make a 2-dimensional space, and in their subspaces; the program refuses
// anything else). Are there matrices C_1..C_d of size 6 x 2 such that, with C(b) = sum b_k C_k,
//       for every b != 0 the left kernel of [A(b) | C(b)] is spanned by one vector u(b), and u is injective?
// The left kernel is {x in D_b : x^t C(b) = 0}. A column is a vector col in F_2^(6d) (column j of C_1..C_d), and
// lam(b, x) = b (x) x is the functional col -> (x^t C(b))_j. Call the pair (b, x), x in D_b \ 0, an EDGE (form b,
// vector x); the PATTERN of a column is its value on every edge, and R is the space of patterns (dimension r; the
// columns of pattern zero are those the condition cannot see, such as the shears A(b) v of the complement T). At a
// form the three values of a pattern sum to zero, so a pattern is zero at a form or zero on exactly one of its edges.
// A first side over the forms is a pair of patterns (p, q) with: at every form exactly one edge where both vanish,
// and those edges have different vectors.
//
// Search M ("matching first"; nothing but the definition). Choose u(b) for one form after another, three
// alternatives each, u injective. Both columns then satisfy the linear equations lam(b, u(b)) . col = 0, whose
// solution space is S. Three consequences prune, each forced by the definition:
//   - if every member of S vanishes on two edges of a form (hence on its whole radical), the kernel there cannot be
//     one vector: dead;
//   - if every member of S vanishes on one edge (b, x) of a form not yet assigned, then u(b) = x: assign it, dead if
//     x is taken;
//   - when there are as many vectors as forms (d = 6), u is onto: a vector none of whose forms is free is dead.
// The form or vector with the fewest alternatives is branched on, so every injective u consistent with the equations
// is reached once. With all forms assigned, the pair must be two members of S that do not both vanish at any form:
// all pairs of patterns of S are tried.
//
// Search P ("smallest zero set"). For a first side let p, q be the patterns of the columns; p, q, p + q are
// interchangeable (a change of basis of T), and the forms where each vanishes partition the forms (at each form
// exactly one of the three vanishes, or two are zero and the third is zero as well, which is excluded). So one of
// them, say p, vanishes at no more than a third of the forms, and off its zero forms its kernel vectors u_p(b) are
// different. Run through ALL 2^r patterns p (Gray code); for each with that property, q must vanish on the edges
// (b, u_p(b)), which is a linear system; every solution q is tested against the rest of the definition (q not zero
// at the zero forms of p; the 2^d - 1 kernel vectors different). The case q in {0, p} (one column in effect) is
// among the solutions tested. Along the way it counts the patterns "injective off their zero set" by the number of
// zero forms, which are the paper's single-column counts.
//
//   shittu_dim6_cols MODE LIST OUT [THREADS [START COUNT [STRIDE]]]
//     MODE  M | P | MP, with "c" appended (Mc, Pc, MPc) to count every ordered pair (p, q) instead of stopping at
//           the first (small d only: the counts are compared with a plain enumeration)
//     LIST  one space per line, d hex forms (the paper's encoding)
//     OUT   one result line per space, appended (each ends with " ."); whole lines already there are not recomputed
//     START COUNT STRIDE   only the spaces START, START + STRIDE, ... below START + COUNT (COUNT -1: to the end)
//
// Claude Opus 5.5, 2026-12-08, for Rowen.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <set>
#include <intrin.h>
#include <omp.h>

typedef uint64_t u64;
static inline int ctz64(u64 v) { unsigned long i; _BitScanForward64(&i, v); return (int)i; }
static inline int pop64(u64 v) { return (int)__popcnt64(v); }

static const int PI_[15] = {0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 3, 3, 4};
static const int PJ_[15] = {1, 2, 3, 4, 5, 2, 3, 4, 5, 3, 4, 5, 4, 5, 5};

struct Setup {
    int d, nb, nvar, ne;
    int form[64];
    int rows[64][6];          // rows of A(b)
    int rad[64][3];
    u64 lam[192];             // edge e = 3 (b - 1) + i
    int deg[64], inc[64][3];  // the edges at a vector
    int nx;                   // vectors that lie in some radical
    bool bij;                 // as many such vectors as forms
    int r, nker;
    u64 colOf[40];            // a column whose pattern is the k-th basis pattern
    u64 edgeR[192];           // bit k: the k-th basis pattern is 1 on this edge
    u64 fmask;                // bits 1..nb
};

struct Pat { u64 w[3]; };     // a pattern: one bit per edge

static bool build(Setup &S, const std::vector<int> &basis, std::string &err) {
    S.d = (int)basis.size(); S.nb = (1 << S.d) - 1; S.nvar = 6 * S.d; S.ne = 3 * S.nb;
    S.fmask = ((S.nb == 63) ? ~0ull : ((1ull << (S.nb + 1)) - 1)) & ~1ull;
    S.form[0] = 0;
    memset(S.deg, 0, sizeof S.deg);
    for (int b = 1; b <= S.nb; b++) {
        int low = b & -b;
        S.form[b] = S.form[b ^ low] ^ basis[ctz64((u64)low)];
        int *rw = S.rows[b];
        for (int i = 0; i < 6; i++) rw[i] = 0;
        for (int k = 0; k < 15; k++)
            if (S.form[b] >> k & 1) { rw[PI_[k]] |= 1 << PJ_[k]; rw[PJ_[k]] |= 1 << PI_[k]; }
        int cnt = 0, xs[64];
        for (int x = 1; x < 64; x++) {
            int y = 0;
            for (int i = 0; i < 6; i++) if (x >> i & 1) y ^= rw[i];
            if (!y) xs[cnt++] = x;
        }
        if (cnt != 3 || (xs[0] ^ xs[1]) != xs[2]) { err = "a nonzero form is not of rank four"; return false; }
        for (int i = 0; i < 3; i++) {
            int e = 3 * (b - 1) + i, x = xs[i];
            S.rad[b][i] = x;
            u64 m = 0;
            for (int k = 0; k < S.d; k++) if (b >> k & 1) m |= (u64)x << (6 * k);
            S.lam[e] = m;
            if (S.deg[x] == 3) { err = "a vector in the radicals of more than three of the forms"; return false; }
            S.inc[x][S.deg[x]++] = e;
        }
    }
    S.nx = 0;
    for (int x = 1; x < 64; x++) if (S.deg[x]) S.nx++;
    S.bij = (S.nx == S.nb);
    // a basis of the pattern space: the patterns of the unit columns, reduced
    std::vector<Pat> bp; std::vector<u64> bc; std::vector<int> piv;
    S.nker = 0;
    for (int k = 0; k < S.nvar; k++) {
        Pat p = {{0, 0, 0}}; u64 col = 1ull << k;
        for (int e = 0; e < S.ne; e++) if (S.lam[e] >> k & 1) p.w[e >> 6] |= 1ull << (e & 63);
        for (size_t t = 0; t < bp.size(); t++)
            if (p.w[piv[t] >> 6] >> (piv[t] & 63) & 1) { for (int w = 0; w < 3; w++) p.w[w] ^= bp[t].w[w]; col ^= bc[t]; }
        int pv = -1;
        for (int w = 0; w < 3 && pv < 0; w++) if (p.w[w]) pv = 64 * w + ctz64(p.w[w]);
        if (pv < 0) { S.nker++; continue; }
        bp.push_back(p); bc.push_back(col); piv.push_back(pv);
    }
    S.r = (int)bp.size();
    for (int k = 0; k < S.r; k++) S.colOf[k] = bc[k];
    for (int e = 0; e < S.ne; e++) {
        u64 m = 0;
        for (int k = 0; k < S.r; k++) if (bp[k].w[e >> 6] >> (e & 63) & 1) m |= 1ull << k;
        S.edgeR[e] = m;
    }
    return true;
}

static inline int par64(u64 v) { return pop64(v) & 1; }

// the definition, directly: all 63 vectors tried at every b
static bool is_first_side(const Setup &S, u64 col1, u64 col2) {
    u64 used = 0;
    for (int b = 1; b <= S.nb; b++) {
        int found = 0, u = 0;
        for (int x = 1; x < 64; x++) {
            int y = 0;
            for (int i = 0; i < 6; i++) if (x >> i & 1) y ^= S.rows[b][i];
            if (y) continue;
            u64 m = 0;
            for (int k = 0; k < S.d; k++) if (b >> k & 1) m |= (u64)x << (6 * k);
            if (par64(m & col1) || par64(m & col2)) continue;
            found++; u = x;
        }
        if (found != 1 || (used >> u & 1)) return false;
        used |= 1ull << u;
    }
    return true;
}

struct Result {
    // P
    u64 single_total = 0, single_empty = 0, hist[64] = {0}, tested = 0, p_pairs = 0;
    int maxnull = 0;
    // M
    u64 nodes = 0, leaves = 0, leaf_by_dim[40] = {0}, m_pairs = 0;
    bool found = false, checked = false;
    u64 w1 = 0, w2 = 0;       // a witness: the two columns
};

static u64 col_of(const Setup &S, u64 y) { u64 c = 0; while (y) { c ^= S.colOf[ctz64(y)]; y &= y - 1; } return c; }

// ---------------------------------------------------------------- search P
static int nullspace(const u64 *rowsIn, int nrows, int r, u64 *out) {
    u64 piv[40]; int pcol[40]; int rank = 0; u64 ispiv = 0;
    for (int a = 0; a < nrows; a++) {
        u64 v = rowsIn[a];
        for (int t = 0; t < rank; t++) if (v >> pcol[t] & 1) v ^= piv[t];
        if (!v) continue;
        int c = ctz64(v);
        for (int t = 0; t < rank; t++) if (piv[t] >> c & 1) piv[t] ^= v;
        piv[rank] = v; pcol[rank] = c; rank++; ispiv |= 1ull << c;
    }
    int k = 0;
    for (int f = 0; f < r; f++) {
        if (ispiv >> f & 1) continue;
        u64 nv = 1ull << f;
        for (int t = 0; t < rank; t++) if (piv[t] >> f & 1) nv |= 1ull << pcol[t];
        out[k++] = nv;
    }
    return k;
}

static void search_P(const Setup &S, bool count, Result &res) {
    const int r = S.r;
    // the words of each basis pattern: by form (E0, E1: its value on the first two edges of each form) and by
    // vector and slot (X: the value on the j-th edge at x; Y: the value on the next edge of that edge's form)
    std::vector<u64> wE0(r), wE1(r), wX0(r), wX1(r), wX2(r), wY0(r), wY1(r), wY2(r);
    for (int k = 0; k < r; k++) {
        u64 e0 = 0, e1 = 0, X[3] = {0, 0, 0}, Y[3] = {0, 0, 0};
        for (int b = 1; b <= S.nb; b++) {
            if (S.edgeR[3 * (b - 1)] >> k & 1) e0 |= 1ull << b;
            if (S.edgeR[3 * (b - 1) + 1] >> k & 1) e1 |= 1ull << b;
        }
        for (int x = 1; x < 64; x++)
            for (int j = 0; j < S.deg[x]; j++) {
                int e = S.inc[x][j], nxt = 3 * (e / 3) + (e % 3 + 1) % 3;
                if (S.edgeR[e] >> k & 1) X[j] |= 1ull << x;
                if (S.edgeR[nxt] >> k & 1) Y[j] |= 1ull << x;
            }
        wE0[k] = e0; wE1[k] = e1; wX0[k] = X[0]; wX1[k] = X[1]; wX2[k] = X[2]; wY0[k] = Y[0]; wY1[k] = Y[1]; wY2[k] = Y[2];
    }
    const int third = S.nb / 3;
    u64 E0 = 0, E1 = 0, X0 = 0, X1 = 0, X2 = 0, Y0 = 0, Y1 = 0, Y2 = 0;
    const u64 total = 1ull << r;
    for (u64 g = 0; g < total; g++) {
        if (g) {
            int k = ctz64(g);
            E0 ^= wE0[k]; E1 ^= wE1[k]; X0 ^= wX0[k]; X1 ^= wX1[k]; X2 ^= wX2[k]; Y0 ^= wY0[k]; Y1 ^= wY1[k]; Y2 ^= wY2[k];
        }
        // K_j at x: the j-th edge at x is zero and its form is not a zero form (the next edge of that form is 1),
        // i.e. x is the kernel vector of that form. Two such at one x: not injective off the zero set.
        u64 K0 = ~X0 & Y0, K1 = ~X1 & Y1, K2 = ~X2 & Y2;
        if ((K0 & K1) | (K0 & K2) | (K1 & K2)) continue;
        u64 Zf = ~(E0 | E1) & S.fmask;
        int nz = pop64(Zf);
        res.single_total++; res.hist[nz]++;
        if (nz == 0) res.single_empty++;
        if (!count && nz > third) continue;
        if (res.found && !count) continue;                  // keep counting single columns
        res.tested++;
        // q vanishes on the zero edge of p at every form where p is not zero
        u64 eq[64]; int neq = 0;
        for (int b = 1; b <= S.nb; b++) {
            if (Zf >> b & 1) continue;
            int i = !(E0 >> b & 1) ? 0 : !(E1 >> b & 1) ? 1 : 2;
            eq[neq++] = S.edgeR[3 * (b - 1) + i];
        }
        u64 nul[40];
        int m = nullspace(eq, neq, r, nul);
        if (m > res.maxnull) res.maxnull = m;
        if (m > 26) { fprintf(stderr, "a partner space of dimension %d: too large to run through\n", m); exit(3); }
        u64 nE0[40], nE1[40];
        for (int t = 0; t < m; t++) {
            u64 a = 0, c = 0, y = nul[t];
            while (y) { int k = ctz64(y); a ^= wE0[k]; c ^= wE1[k]; y &= y - 1; }
            nE0[t] = a; nE1[t] = c;
        }
        u64 q0 = 0, q1 = 0, yq = 0;
        for (u64 h = 0; h < (1ull << m); h++) {
            if (h) { int t = ctz64(h); q0 ^= nE0[t]; q1 ^= nE1[t]; yq ^= nul[t]; }
            if (~(q0 | q1) & Zf) continue;                  // q zero at a zero form of p
            u64 used = 0; bool ok = true;
            for (int b = 1; b <= S.nb && ok; b++) {
                u64 a0 = (Zf >> b & 1) ? q0 : E0, a1 = (Zf >> b & 1) ? q1 : E1;
                int i = !(a0 >> b & 1) ? 0 : !(a1 >> b & 1) ? 1 : 2;
                int x = S.rad[b][i];
                if (used >> x & 1) ok = false;
                used |= 1ull << x;
            }
            if (!ok) continue;
            res.p_pairs++;
            if (!res.found) {
                res.found = true;
                res.w1 = col_of(S, g ^ (g >> 1)); res.w2 = col_of(S, yq);
                res.checked = is_first_side(S, res.w1, res.w2);
            }
            if (!count) break;
        }
    }
}

// ---------------------------------------------------------------- search M
struct MState {
    u64 red[192];             // each edge functional reduced modulo the equations so far; 0 = vanishes on all of S
    signed char match[64];    // the edge index chosen at a form, or -1
    u64 used;
    int nassigned, rank;
};

static inline void add_equation(const Setup &S, MState &st, int e) {
    u64 v = st.red[e];
    if (!v) return;
    int p = ctz64(v);
    for (int f = 0; f < S.ne; f++) if (st.red[f] >> p & 1) st.red[f] ^= v;
    st.rank++;
}

static bool propagate(const Setup &S, MState &st) {
    for (int b = 1; b <= S.nb; b++) {
        const u64 *rd = st.red + 3 * (b - 1);
        int z = (rd[0] == 0) + (rd[1] == 0) + (rd[2] == 0);
        if (z >= 2) return false;
        if (z == 1 && st.match[b] < 0) {
            int i = rd[0] == 0 ? 0 : rd[1] == 0 ? 1 : 2, x = S.rad[b][i];
            if (st.used >> x & 1) return false;
            st.match[b] = (signed char)i; st.used |= 1ull << x; st.nassigned++;
        }
    }
    return true;
}

static void leaf_M(const Setup &S, const MState &st, bool count, Result &res) {
    res.leaves++;
    int m = S.r - st.rank;
    res.leaf_by_dim[m]++;
    // S as a null space in column coordinates, and for each member the set of forms where it is not zero
    u64 eq[64];
    for (int b = 1; b <= S.nb; b++) eq[b - 1] = S.lam[3 * (b - 1) + st.match[b]];
    u64 nul[40];
    int dim = nullspace(eq, S.nb, S.nvar, nul);
    std::vector<u64> W, C;        // independent masks and their columns
    std::vector<int> pv;
    for (int t = 0; t < dim; t++) {
        u64 w = 0, col = nul[t];
        for (int b = 1; b <= S.nb; b++)
            if (par64(S.lam[3 * (b - 1) + (st.match[b] + 1) % 3] & col)) w |= 1ull << b;
        for (size_t a = 0; a < W.size(); a++) if (w >> pv[a] & 1) { w ^= W[a]; col ^= C[a]; }
        if (!w) continue;
        W.push_back(w); C.push_back(col); pv.push_back(ctz64(w));
    }
    if ((int)W.size() != m) { fprintf(stderr, "leaf dimension mismatch\n"); exit(3); }
    if (m > 13) { fprintf(stderr, "a leaf space of dimension %d: too large to run through\n", m); exit(3); }
    std::vector<u64> masks(1ull << m), cols(1ull << m);
    masks[0] = 0; cols[0] = 0;
    for (int t = 0; t < m; t++)
        for (u64 a = 0; a < (1ull << t); a++) { masks[(1ull << t) | a] = masks[a] ^ W[t]; cols[(1ull << t) | a] = cols[a] ^ C[t]; }
    for (u64 a = 0; a < (1ull << m); a++)
        for (u64 c = 0; c < (1ull << m); c++)
            if ((masks[a] | masks[c]) == S.fmask) {
                res.m_pairs++;
                if (!res.found) {
                    res.found = true; res.w1 = cols[a]; res.w2 = cols[c];
                    res.checked = is_first_side(S, res.w1, res.w2);
                }
                if (!count) return;
            }
}

static void rec_M(const Setup &S, const MState &st, bool count, Result &res) {
    res.nodes++;
    if (st.nassigned == S.nb) { leaf_M(S, st, count, res); return; }
    int best = 99, opt[3], nopt = 0;
    for (int b = 1; b <= S.nb; b++) {
        if (st.match[b] >= 0) continue;
        int cnt = 0, o[3];
        for (int i = 0; i < 3; i++) if (!(st.used >> S.rad[b][i] & 1)) o[cnt++] = 3 * (b - 1) + i;
        if (cnt == 0) return;
        if (cnt < best) { best = cnt; nopt = cnt; for (int i = 0; i < cnt; i++) opt[i] = o[i]; }
    }
    if (S.bij)
        for (int x = 1; x < 64; x++) {
            if (!S.deg[x] || (st.used >> x & 1)) continue;
            int cnt = 0, o[3];
            for (int j = 0; j < S.deg[x]; j++) if (st.match[S.inc[x][j] / 3 + 1] < 0) o[cnt++] = S.inc[x][j];
            if (cnt == 0) return;
            if (cnt < best) { best = cnt; nopt = cnt; for (int i = 0; i < cnt; i++) opt[i] = o[i]; }
        }
    for (int a = 0; a < nopt; a++) {
        MState nx = st;
        int e = opt[a], b = e / 3 + 1, i = e % 3;
        nx.match[b] = (signed char)i; nx.used |= 1ull << S.rad[b][i]; nx.nassigned++;
        add_equation(S, nx, e);
        if (propagate(S, nx)) rec_M(S, nx, count, res);
        if (res.found && !count) return;
    }
}

static void search_M(const Setup &S, bool count, Result &res) {
    MState st;
    for (int e = 0; e < S.ne; e++) st.red[e] = S.lam[e];
    memset(st.match, -1, sizeof st.match);
    st.used = 0; st.nassigned = 0; st.rank = 0;
    bool saved = res.found; res.found = false;
    if (propagate(S, st)) rec_M(S, st, count, res);
    res.found = res.found || saved;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: shittu_dim6_cols MODE LIST OUT [THREADS [START COUNT [STRIDE]]]\n"); return 2; }
    std::string mode = argv[1];
    bool doM = mode.find('M') != std::string::npos, doP = mode.find('P') != std::string::npos, count = mode.find('c') != std::string::npos;
    int threads = argc > 4 ? atoi(argv[4]) : 1;
    long long start = argc > 6 ? atoll(argv[5]) : 0, cnt = argc > 6 ? atoll(argv[6]) : -1, stride = argc > 7 ? atoll(argv[7]) : 1;
    if (stride < 1) stride = 1;
    std::vector<std::vector<int>> spaces;
    {
        FILE *f = fopen(argv[2], "r");
        if (!f) { fprintf(stderr, "cannot read %s\n", argv[2]); return 2; }
        char line[512];
        while (fgets(line, sizeof line, f)) {
            if (line[0] == '#') continue;
            char *bar = strchr(line, '|');
            char *p = bar ? bar + 1 : line;          // "... | forms" lines of orbit_reps.txt are accepted too
            std::vector<int> b; char *end;
            for (;;) { long v = strtol(p, &end, 16); if (end == p) break; b.push_back((int)v); p = end; }
            if (!b.empty()) spaces.push_back(b);
        }
        fclose(f);
    }
    std::set<long long> done;
    {
        FILE *f = fopen(argv[3], "r");
        if (f) {
            char line[4096];
            bool ends = true;
            while (fgets(line, sizeof line, f)) {
                size_t n = strlen(line);
                ends = n > 0 && line[n - 1] == '\n';
                long long i; char m[16];
                // a line counts only if it is whole: it ends with " ." (a killed run can leave a torn last line)
                if (n >= 3 && line[n - 3] == ' ' && line[n - 2] == '.' && ends && sscanf(line, "%lld %15s", &i, m) == 2 && mode == m) done.insert(i);
            }
            fclose(f);
            if (!ends) { FILE *fix = fopen(argv[3], "a"); if (fix) { fputc('\n', fix); fclose(fix); } }
        }
    }
    FILE *out = fopen(argv[3], "a");
    if (!out) { fprintf(stderr, "cannot write %s\n", argv[3]); return 2; }
    long long lo = start, hi = (cnt < 0) ? (long long)spaces.size() : start + cnt;
    if (hi > (long long)spaces.size()) hi = (long long)spaces.size();
    int nfound = 0, nbad = 0;
    omp_set_num_threads(threads < 1 ? 1 : threads);
    #pragma omp parallel for schedule(dynamic, 1)
    for (long long idx = lo; idx < hi; idx++) {
        if ((idx - lo) % stride || done.count(idx)) continue;
        Setup S; std::string err; Result res;
        std::string line = std::to_string(idx) + " " + mode + " |";
        char buf[256];
        for (int f : spaces[idx]) { snprintf(buf, sizeof buf, " %04x", f); line += buf; }
        if (!build(S, spaces[idx], err)) {
            line += " | ERROR " + err + " .";
            #pragma omp critical
            { fprintf(out, "%s\n", line.c_str()); fflush(out); nbad++; }
            continue;
        }
        snprintf(buf, sizeof buf, " | d=%d forms=%d vectors=%d rank=%d kernel=%d", S.d, S.nb, S.nx, S.r, S.nker); line += buf;
        if (doP) {
            search_P(S, count, res);
            snprintf(buf, sizeof buf, " | P: single=%llu empty=%llu tested=%llu maxpartnerdim=%d pairs=%llu hist=", (unsigned long long)res.single_total,
                     (unsigned long long)res.single_empty, (unsigned long long)res.tested, res.maxnull, (unsigned long long)res.p_pairs);
            line += buf;
            bool first = true;
            for (int z = 0; z < 64; z++) if (res.hist[z]) { snprintf(buf, sizeof buf, "%s%d:%llu", first ? "" : ",", z, (unsigned long long)res.hist[z]); line += buf; first = false; }
        }
        if (doM) {
            search_M(S, count, res);
            snprintf(buf, sizeof buf, " | M: nodes=%llu leaves=%llu pairs=%llu leafdims=", (unsigned long long)res.nodes, (unsigned long long)res.leaves,
                     (unsigned long long)res.m_pairs);
            line += buf;
            bool first = true;
            for (int z = 0; z < 40; z++) if (res.leaf_by_dim[z]) { snprintf(buf, sizeof buf, "%s%d:%llu", first ? "" : ",", z, (unsigned long long)res.leaf_by_dim[z]); line += buf; first = false; }
            if (first) line += "-";
        }
        if (res.found) {
            snprintf(buf, sizeof buf, " | FIRST SIDE cols %09llx %09llx %s", (unsigned long long)res.w1, (unsigned long long)res.w2,
                     res.checked ? "checked" : "FAILS-THE-DEFINITION");
            line += buf;
        } else line += " | none";
        line += " .";
        #pragma omp critical
        {
            fprintf(out, "%s\n", line.c_str()); fflush(out);
            if (res.found) nfound++;
            if (res.found && !res.checked) nbad++;
        }
    }
    fclose(out);
    printf("%lld spaces in range (every %lld-th); newly found with a first side: %d; errors: %d\n", hi - lo, stride, nfound, nbad);
    return nbad ? 1 : 0;
}
