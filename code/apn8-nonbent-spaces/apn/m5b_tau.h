// m5b_tau.h: an isomorphism invariant tau3 of DDR 3-spaces (search B; Claude Opus 5.5, 2026-12-13).
// The 7 forms of W3 are the points of a Fano plane PG(2,2), labelled by
//   points: rank 4 (1) or 6 (0);   lines (pencils): pencil type 0..3 (m5b_pencils numbering: (4,6,6) span 6,
//   (4,6,6) span 8, (6,6,6) span 5, (6,6,6) span 6);   triangles (28 non-collinear triples): dim of the sum of their
//   three radicals;   quadrangles (complements of the 7 lines): dim of the sum of their four radicals;
// plus the dim of the sum of all 7 radicals. The code is the least label sequence over the 168 relabellings by
// GL(3,2), so it does not depend on the basis of W3, and g in GL(8,2) preserves every label. Any invariant is enough
// for correctness downstream; a finer one only means fewer orbits per bucket and fewer duplicate 5-spaces.
#pragma once
#include "m5b_core.h"
#include <unordered_map>

namespace m5b {

typedef std::array<u8, 50> Code3;
struct Code3Hash { size_t operator()(const Code3 &c) const { u64 h = 1469598103934665603ull; for (u8 v : c) { h ^= v; h *= 1099511628211ull; } return (size_t)h; } };

struct Fano {
    int lines[7][3], tris[28][3], quads[7][4];
    int nperm; u8 perm[168][8], lperm[168][7], tperm[168][28], qperm[168][7];
    int lineof[8][8];   // lineof[a][b] = index of the line through a, b
    void build() {
        int nl = 0;
        for (int a = 1; a < 8; a++) for (int b = a + 1; b < 8; b++) { int c = a ^ b; if (c > b) { lines[nl][0] = a; lines[nl][1] = b; lines[nl][2] = c; nl++; } }
        for (int l = 0; l < 7; l++) for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) if (i != j) lineof[lines[l][i]][lines[l][j]] = l;
        int nt = 0;
        for (int a = 1; a < 8; a++) for (int b = a + 1; b < 8; b++) for (int c = b + 1; c < 8; c++) if ((a ^ b) != c) { tris[nt][0] = a; tris[nt][1] = b; tris[nt][2] = c; nt++; }
        for (int l = 0; l < 7; l++) { int n = 0; for (int c = 1; c < 8; c++) if (c != lines[l][0] && c != lines[l][1] && c != lines[l][2]) quads[l][n++] = c; }
        nperm = 0;
        for (int v0 = 1; v0 < 8; v0++) for (int v1 = 1; v1 < 8; v1++) for (int v2 = 1; v2 < 8; v2++) {
            if (v1 == v0 || v2 == v0 || v2 == v1 || v2 == (v0 ^ v1)) continue;
            u8 *p = perm[nperm]; p[0] = 0;
            for (int c = 1; c < 8; c++) p[c] = (u8)(((c & 1) ? v0 : 0) ^ ((c & 2) ? v1 : 0) ^ ((c & 4) ? v2 : 0));
            for (int l = 0; l < 7; l++) lperm[nperm][l] = (u8)lineof[p[lines[l][0]]][p[lines[l][1]]];
            for (int t = 0; t < 28; t++) {
                int s[3] = {p[tris[t][0]], p[tris[t][1]], p[tris[t][2]]}; std::sort(s, s + 3);
                for (int u = 0; u < 28; u++) if (tris[u][0] == s[0] && tris[u][1] == s[1] && tris[u][2] == s[2]) tperm[nperm][t] = (u8)u;
            }
            for (int q = 0; q < 7; q++) qperm[nperm][q] = lperm[nperm][q];   // quad q is the complement of line q
            nperm++;
        }
    }
};
static Fano FANO;

static inline int pencil_type(int r0, int r1, int r2, int span) {
    int r[3] = {r0, r1, r2}; std::sort(r, r + 3);
    if (r[0] == 4 && r[1] == 6 && r[2] == 6) return span == 6 ? 0 : span == 8 ? 1 : 255;
    if (r[0] == 6 && r[1] == 6 && r[2] == 6) return span == 5 ? 2 : span == 6 ? 3 : 255;
    return 255;
}

// radicals of the forms F[c], c = 1..n-1
struct Rads { u8 bas[32][8]; int dim[32]; };
static inline void rads_of(const u32 *F, int n, Rads &R) { for (int c = 1; c < n; c++) R.dim[c] = kernel(F[c], R.bas[c]); }

static inline int span_of(const Rads &R, const int *cs, int m) {
    u8 v[32]; int n = 0; for (int i = 0; i < m; i++) for (int j = 0; j < R.dim[cs[i]]; j++) v[n++] = R.bas[cs[i]][j];
    return dimspan(v, n);
}

// labels of the 3-space with forms F[1..7] (indices are the 3-bit coefficient vectors) and radicals R (indices map
// through idx: the radical of F[c] is R at idx[c], so the same Rads can serve the 3-subspaces of a bigger space).
// Returns false if some line is not a DDR pencil type.
struct Labels3 { u8 pt[8], ln[7], tr[28], qd[7], glob; };
static inline bool labels3(const Rads &R, const int *idx, Labels3 &L) {
    for (int c = 1; c < 8; c++) L.pt[c] = (u8)(R.dim[idx[c]] == 4);
    for (int l = 0; l < 7; l++) {
        int cs[3] = {idx[FANO.lines[l][0]], idx[FANO.lines[l][1]], idx[FANO.lines[l][2]]};
        int t = pencil_type(8 - R.dim[cs[0]], 8 - R.dim[cs[1]], 8 - R.dim[cs[2]], span_of(R, cs, 3));
        if (t == 255) return false;
        L.ln[l] = (u8)t;
    }
    for (int t = 0; t < 28; t++) { int cs[3] = {idx[FANO.tris[t][0]], idx[FANO.tris[t][1]], idx[FANO.tris[t][2]]}; L.tr[t] = (u8)span_of(R, cs, 3); }
    for (int q = 0; q < 7; q++) { int cs[4] = {idx[FANO.quads[q][0]], idx[FANO.quads[q][1]], idx[FANO.quads[q][2]], idx[FANO.quads[q][3]]}; L.qd[q] = (u8)span_of(R, cs, 4); }
    { int cs[7]; for (int c = 1; c < 8; c++) cs[c - 1] = idx[c]; L.glob = (u8)span_of(R, cs, 7); }
    return true;
}

// coarse summary (a function of the code): n4, line-type counts, triangle and quadrangle span histograms, glob
static inline u64 coarse3(const Labels3 &L) {
    u64 n4 = 0; for (int c = 1; c < 8; c++) n4 += L.pt[c];
    u64 lc[4] = {0}; for (int l = 0; l < 7; l++) lc[L.ln[l]]++;
    u64 th[5] = {0}; for (int t = 0; t < 28; t++) th[L.tr[t] - 4]++;
    u64 qh[5] = {0}; for (int q = 0; q < 7; q++) qh[L.qd[q] - 4]++;
    u64 v = n4;
    for (int i = 0; i < 4; i++) v = v * 8 + lc[i];
    for (int i = 0; i < 5; i++) v = v * 32 + th[i];
    for (int i = 0; i < 5; i++) v = v * 8 + qh[i];
    return v * 16 + L.glob;
}

// the 3-dim subspaces of F_2^k: for each, idx[c] (c = 0..7) = the k-bit vector of the combination c of its RREF basis
static std::vector<std::array<int, 8>> subspaces3(int k) {
    std::vector<std::array<int, 8>> out;
    for (int a = 1; a < (1 << k); a++) for (int b = a + 1; b < (1 << k); b++) for (int c = b + 1; c < (1 << k); c++) {
        if ((a ^ b) == c) continue;
        // keep only the RREF basis of span{a,b,c}: pivots = top bits, each basis vector zero at the others' pivots
        int v[3] = {a, b, c}; int piv[3];
        bool rref = true;
        for (int i = 0; i < 3; i++) { unsigned long p; _BitScanReverse(&p, (unsigned long)v[i]); piv[i] = (int)p; }
        if (!(piv[0] < piv[1] && piv[1] < piv[2])) rref = false;
        for (int i = 0; i < 3 && rref; i++) for (int j = 0; j < 3; j++) if (i != j && (v[i] >> piv[j] & 1)) rref = false;
        if (!rref) continue;
        std::array<int, 8> t; for (int m = 0; m < 8; m++) t[m] = ((m & 1) ? a : 0) ^ ((m & 2) ? b : 0) ^ ((m & 4) ? c : 0);
        out.push_back(t);
    }
    return out;
}

static inline void code3(const Labels3 &L, Code3 &best) {
    u8 cur[50]; bool have = false;
    for (int s = 0; s < FANO.nperm; s++) {
        const u8 *p = FANO.perm[s];
        int n = 0; int cmp = have ? 0 : -1;   // -1: already smaller, 0: equal so far
        auto put = [&](u8 v) -> bool {        // false: this relabelling is larger, stop
            cur[n] = v;
            if (cmp == 0) { if (v < best[n]) cmp = -1; else if (v > best[n]) return false; }
            n++; return true;
        };
        bool ok = true;
        for (int c = 1; c < 8 && ok; c++) ok = put(L.pt[p[c]]);
        for (int l = 0; l < 7 && ok; l++) ok = put(L.ln[FANO.lperm[s][l]]);
        for (int t = 0; t < 28 && ok; t++) ok = put(L.tr[FANO.tperm[s][t]]);
        for (int q = 0; q < 7 && ok; q++) ok = put(L.qd[FANO.qperm[s][q]]);
        if (ok) ok = put(L.glob);
        if (!ok) continue;
        if (!have || cmp < 0) { memcpy(best.data(), cur, 50); have = true; }
    }
}

}  // namespace m5b
