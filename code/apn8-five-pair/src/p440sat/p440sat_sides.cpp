// p440sat_sides: the first sides of profile (m,m,0), m = 3 or 4, classified from scratch.
// Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).  Shares no code or method with apn/shittu440*.
//
// A first side is the linear map N: W_1 -> M, N(w) = rows U_1 of B_w = [A_1(w) | C(w)] (m x 2m, A_1(w) alternating),
// with every N(w), w != 0, of rank m-1 and the left kernels pairwise distinct (so w -> kernel is a bijection
// W_1 \ 0 -> U_1 \ 0: Lemma 3.2 with the radical partition).  N is injective, so up to GL(W_1) it is its image, an
// m-dimensional subspace S of M with that property; classes are orbits of G = GL(U_1) x GL(U_2), acting on an element
// [A | C] (rows indexed by U_1) by g: [A | C] -> [g^T A g | g^T C] and h: C -> C h.
//
// Method: orderly generation by dimension (the property is inherited by subspaces), with a canonical form:
// for every ordered basis of S whose kernels are independent and every completion of those kernels to a basis of U_1
// (the columns of g), move the kernels to e_0, e_1, ...; the GL(U_2) part is fixed by the reduced echelon basis of the
// column space of the stacked C blocks.  The least (A-blocks, C-column space) over all these choices is the key.
// No use of Prop. 7.1 or Section 8 of the paper, and no matching is fixed in advance.
//
// Checks done here: at level 1 the orbit sizes |G|/|Aut| add up to the number of valid elements (counted directly);
// between levels the incidence count  sum_T (2^{k+1}-1)|G|/|Aut T| = sum_S ext(S)|G|/|Aut S|  holds, ext(S) being the
// number of valid one-dimensional extensions of S, counted directly.  |Aut S| = (number of choices reaching the key) x
// |{h : h fixes every C block of S}|.
//
//   p440sat_sides m out_file
// Element packing: row k of [A | C] in bits 8k..8k+7, A part in the low m bits, C part in the next m bits, i.e. the
// row k of c_j restricted to columns 0..2m-1, as the encoder's first side fs[j][k] expects.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <map>
#include <algorithm>
#include <chrono>
#include <intrin.h>

typedef unsigned long long u64;

static int m, n, na, dimM;
static uint32_t basisM[32];
static std::vector<uint8_t> kerTab;
static std::vector<uint32_t> glList;   // GL(U_2): m column masks packed 8 bits each

static inline int par(uint32_t v) { return __popcnt(v) & 1; }
static inline uint8_t rowOf(uint32_t e, int k) { return (uint8_t)(e >> (8 * k)); }

static uint32_t elemOfIndex(uint32_t idx) {
    uint32_t e = 0;
    for (int i = 0; i < dimM; i++) if (idx >> i & 1) e ^= basisM[i];
    return e;
}

static uint32_t indexOfElem(uint32_t e) {
    uint32_t idx = 0;
    int bi = 0;
    for (int a = 0; a < m; a++) for (int c = a + 1; c < m; c++) { if (rowOf(e, a) >> c & 1) idx |= 1u << bi; bi++; }
    for (int a = 0; a < m; a++) for (int l = 0; l < m; l++) { if (rowOf(e, a) >> (m + l) & 1) idx |= 1u << bi; bi++; }
    return idx;
}

// kernel vector (m-bit, nonzero) of an element if its left kernel is one-dimensional, else 0
static uint8_t kernelOf(uint32_t e) {
    uint8_t pr[4], pt[4], ph[4];
    int np = 0, nk = 0;
    uint8_t ker = 0;
    for (int i = 0; i < m; i++) {
        uint8_t v = rowOf(e, i), tag = (uint8_t)(1u << i);
        for (int p = 0; p < np; p++) if (v >> ph[p] & 1) { v ^= pr[p]; tag ^= pt[p]; }
        if (v) { int h = 7; while (!(v >> h & 1)) h--; pr[np] = v; pt[np] = tag; ph[np] = (uint8_t)h; np++; }
        else { nk++; ker = tag; }
    }
    return nk == 1 ? ker : 0;
}

struct Key {
    u64 hi, lo;
    bool operator<(const Key& o) const { return hi != o.hi ? hi < o.hi : lo < o.lo; }
    bool operator==(const Key& o) const { return hi == o.hi && lo == o.lo; }
};

// g with columns gc[0..m-1]: row i -> XOR of rows j in gc[i] (that is g^T [A|C]), then A -> A g
static uint32_t transformG(uint32_t e, const uint8_t* gc) {
    uint8_t nr[4];
    for (int i = 0; i < m; i++) {
        uint8_t r = 0;
        for (int j = 0; j < m; j++) if (gc[i] >> j & 1) r ^= rowOf(e, j);
        nr[i] = r;
    }
    uint8_t amask = (uint8_t)((1u << m) - 1);
    uint32_t out = 0;
    for (int i = 0; i < m; i++) {
        uint8_t a = 0;
        for (int l = 0; l < m; l++) if (par(nr[i] & gc[l] & amask)) a |= (uint8_t)(1u << l);
        out |= (uint32_t)(uint8_t)((nr[i] & ~amask) | a) << (8 * i);
    }
    return out;
}

static int rrefVec(uint32_t* v, int cnt) {   // in place; rows sorted by decreasing leading bit, zeros last
    int r = 0;
    for (int bit = 31; bit >= 0 && r < cnt; bit--) {
        int p = -1;
        for (int i = r; i < cnt; i++) if (v[i] >> bit & 1) { p = i; break; }
        if (p < 0) continue;
        std::swap(v[p], v[r]);
        for (int i = 0; i < cnt; i++) if (i != r && (v[i] >> bit & 1)) v[i] ^= v[r];
        r++;
    }
    return r;
}

static Key normalKey(const uint32_t* b, int k, const uint8_t* gc) {
    uint32_t t[4];
    for (int i = 0; i < k; i++) t[i] = transformG(b[i], gc);
    u64 hi = 0;
    for (int i = 0; i < k; i++) {
        u64 ap = 0;
        int bit = 0;
        for (int a = 0; a < m; a++)
            for (int c = a + 1; c < m; c++) { if (rowOf(t[i], a) >> c & 1) ap |= 1ull << bit; bit++; }
        hi = (hi << na) | ap;
    }
    uint32_t col[4];
    for (int l = 0; l < m; l++) {
        uint32_t v = 0;
        for (int i = 0; i < k; i++)
            for (int r = 0; r < m; r++) if (rowOf(t[i], r) >> (m + l) & 1) v |= 1u << (i * m + r);
        col[l] = v;
    }
    rrefVec(col, m);
    u64 lo = 0;
    for (int l = 0; l < m; l++) lo = (lo << (k * m)) | col[l];
    return Key{hi, lo};
}

// the normalized basis described by a key
static void fromKey(const Key& key, int k, uint32_t* out) {
    uint32_t col[4];
    u64 km = (1ull << (k * m)) - 1;
    for (int l = 0; l < m; l++) col[l] = (uint32_t)((key.lo >> (k * m * (m - 1 - l))) & km);
    for (int i = 0; i < k; i++) {
        u64 ap = (key.hi >> (na * (k - 1 - i))) & ((1ull << na) - 1);
        uint8_t rows[4] = {0, 0, 0, 0};
        int bit = 0;
        for (int a = 0; a < m; a++)
            for (int c = a + 1; c < m; c++) {
                if (ap >> bit & 1) { rows[a] |= (uint8_t)(1u << c); rows[c] |= (uint8_t)(1u << a); }
                bit++;
            }
        for (int r = 0; r < m; r++)
            for (int l = 0; l < m; l++) if (col[l] >> (i * m + r) & 1) rows[r] |= (uint8_t)(1u << (m + l));
        uint32_t e = 0;
        for (int r = 0; r < m; r++) e |= (uint32_t)rows[r] << (8 * r);
        out[i] = e;
    }
}

struct Canon { Key key; long long nmin; };

static Canon canon(const uint32_t* e, int k) {
    int N = 1 << k;
    uint32_t el[16];
    uint8_t kr[16];
    el[0] = 0; kr[0] = 0;
    for (int c = 1; c < N; c++) {
        uint32_t x = 0;
        for (int i = 0; i < k; i++) if (c >> i & 1) x ^= e[i];
        el[c] = x; kr[c] = kernelOf(x);
    }
    Canon best; best.key = Key{~0ull, ~0ull}; best.nmin = 0;
    uint8_t gc[4];
    uint32_t b[4];
    auto comp = [&](auto&& self, int p, uint32_t ks) -> void {
        if (p == m) {
            Key kk = normalKey(b, k, gc);
            if (kk < best.key) { best.key = kk; best.nmin = 1; }
            else if (kk == best.key) best.nmin++;
            return;
        }
        for (int v = 1; v < (1 << m); v++) {
            if (ks >> v & 1) continue;
            gc[p] = (uint8_t)v;
            uint32_t ns = ks;
            for (int s = 0; s < (1 << m); s++) if (ks >> s & 1) ns |= 1u << (s ^ v);
            self(self, p + 1, ns);
        }
    };
    auto rec = [&](auto&& self, int pos, uint32_t spanMask, uint32_t kspan) -> void {
        if (pos == k) { comp(comp, k, kspan); return; }
        for (int c = 1; c < N; c++) {
            if (spanMask >> c & 1) continue;
            uint8_t x = kr[c];
            if (x == 0) { fprintf(stderr, "canon: invalid subspace\n"); exit(3); }
            if (kspan >> x & 1) continue;
            gc[pos] = x; b[pos] = el[c];
            uint32_t ns = spanMask, nk = kspan;
            for (int s = 0; s < N; s++) if (spanMask >> s & 1) ns |= 1u << (s ^ c);
            for (int s = 0; s < (1 << m); s++) if (kspan >> s & 1) nk |= 1u << (s ^ x);
            self(self, pos + 1, ns, nk);
        }
    };
    rec(rec, 0, 1u, 1u);
    return best;
}

static int rank8(const uint8_t* v, int cnt) {
    uint8_t a[16]; memcpy(a, v, cnt);
    int r = 0;
    for (int bit = 7; bit >= 0 && r < cnt; bit--) {
        int p = -1;
        for (int i = r; i < cnt; i++) if (a[i] >> bit & 1) { p = i; break; }
        if (p < 0) continue;
        std::swap(a[p], a[r]);
        for (int i = 0; i < cnt; i++) if (i != r && (a[i] >> bit & 1)) a[i] ^= a[r];
        r++;
    }
    return r;
}

static long long khCount(const uint32_t* e, int k) {
    std::vector<uint8_t> rows;
    for (int i = 0; i < k; i++) for (int r = 0; r < m; r++) rows.push_back((uint8_t)((rowOf(e[i], r) >> m) & ((1u << m) - 1)));
    long long cnt = 0;
    for (uint32_t H : glList) {
        bool ok = true;
        for (uint8_t row : rows) {
            uint8_t img = 0;
            for (int l = 0; l < m; l++) if (par(row & (uint8_t)(H >> (8 * l)))) img |= (uint8_t)(1u << l);
            if (img != row) { ok = false; break; }
        }
        if (ok) cnt++;
    }
    return cnt;
}

struct Rep { std::vector<uint32_t> e; long long aut, nmin, kh, ext; };

static void printRep(FILE* f, const Rep& r) {
    for (size_t i = 0; i < r.e.size(); i++)
        for (int k = 0; k < m; k++) fprintf(f, "%02x", rowOf(r.e[i], k));
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: p440sat_sides m out\n"); return 2; }
    m = atoi(argv[1]); n = 2 * m; na = m * (m - 1) / 2; dimM = na + m * m;
    FILE* out = fopen(argv[2], "w");
    if (!out) return 2;
    auto T0 = std::chrono::steady_clock::now();
    auto secs = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - T0).count(); };
    int bi = 0;
    for (int a = 0; a < m; a++) for (int c = a + 1; c < m; c++) basisM[bi++] = (1u << (8 * a + c)) | (1u << (8 * c + a));
    for (int a = 0; a < m; a++) for (int l = 0; l < m; l++) basisM[bi++] = 1u << (8 * a + m + l);
    for (uint32_t i = 0; i < (1u << dimM); i += 12345)    // index <-> element round trip
        if (indexOfElem(elemOfIndex(i)) != i) { fprintf(stderr, "index mismatch\n"); return 3; }
    for (uint32_t code = 0; code < (1u << (m * m)); code++) {
        uint8_t cols[4];
        for (int l = 0; l < m; l++) cols[l] = (uint8_t)((code >> (m * l)) & ((1u << m) - 1));
        if (rank8(cols, m) == m) { uint32_t H = 0; for (int l = 0; l < m; l++) H |= (uint32_t)cols[l] << (8 * l); glList.push_back(H); }
    }
    long long G = (long long)glList.size() * (long long)glList.size();
    fprintf(out, "m %d dimM %d |GL_m| %zu |G| %lld\n", m, dimM, glList.size(), G);
    uint32_t NI = 1u << dimM;
    kerTab.assign(NI, 0);
    long long nvalid = 0;
    for (uint32_t i = 0; i < NI; i++) { kerTab[i] = kernelOf(elemOfIndex(i)); if (kerTab[i]) nvalid++; }
    fprintf(out, "valid elements (rank m-1): %lld\n", nvalid);
    printf("kernel table %.1fs, %lld valid elements\n", secs(), nvalid); fflush(stdout);

    std::map<Key, Rep> level;
    for (uint32_t i = 0; i < NI; i++) {
        if (kerTab[i] != 1) continue;
        uint32_t e = elemOfIndex(i);
        Canon c = canon(&e, 1);
        if (level.count(c.key)) continue;
        Rep r; r.e.resize(1); fromKey(c.key, 1, r.e.data());
        if (canon(r.e.data(), 1).key == c.key) {} else { fprintf(stderr, "key not reproduced\n"); return 3; }
        r.nmin = c.nmin; r.kh = khCount(r.e.data(), 1); r.aut = r.nmin * r.kh; r.ext = 0;
        level[c.key] = r;
    }
    {
        long long mass = 0;
        for (auto& kv : level) { if (G % kv.second.aut) { fprintf(stderr, "aut does not divide\n"); return 3; } mass += G / kv.second.aut; }
        fprintf(out, "level 1: %zu orbits, mass %lld, valid elements %lld: %s\n", level.size(), mass, nvalid,
                mass == nvalid ? "agree" : "DISAGREE");
        printf("level 1: %zu orbits, mass check %s (%.1fs)\n", level.size(), mass == nvalid ? "ok" : "FAILED", secs());
        fflush(stdout);
        if (mass != nvalid) return 4;
    }
    for (int k = 1; k < m; k++) {
        std::map<Key, Rep> next;
        long long survivors = 0;
        for (auto& kv : level) {
            Rep& S = kv.second;
            uint32_t idx[4], piv = 0;
            for (int i = 0; i < k; i++) idx[i] = indexOfElem(S.e[i]);
            uint32_t ech[4]; memcpy(ech, idx, sizeof(uint32_t) * k);
            rrefVec(ech, k);
            for (int i = 0; i < k; i++) { int h = 31; while (!(ech[i] >> h & 1)) h--; piv |= 1u << h; }
            uint32_t spanI[16];
            int NS = 1 << k;
            uint32_t used = 0;
            for (int c = 0; c < NS; c++) {
                uint32_t x = 0;
                for (int i = 0; i < k; i++) if (c >> i & 1) x ^= idx[i];
                spanI[c] = x;
                if (c) used |= 1u << kerTab[x];
            }
            long long ext = 0;
            for (uint32_t v = 1; v < NI; v++) {
                if (v & piv) continue;
                uint32_t u = used;
                bool ok = true;
                for (int c = 0; c < NS; c++) {
                    uint8_t kk = kerTab[v ^ spanI[c]];
                    if (!kk || (u >> kk & 1)) { ok = false; break; }
                    u |= 1u << kk;
                }
                if (!ok) continue;
                ext++;
                uint32_t T[4];
                for (int i = 0; i < k; i++) T[i] = S.e[i];
                T[k] = elemOfIndex(v);
                Canon c = canon(T, k + 1);
                if (next.count(c.key)) continue;
                Rep r; r.e.resize(k + 1); fromKey(c.key, k + 1, r.e.data());
                Canon c2 = canon(r.e.data(), k + 1);
                if (!(c2.key == c.key) || c2.nmin != c.nmin) { fprintf(stderr, "key not reproduced at level %d\n", k + 1); return 3; }
                r.nmin = c.nmin; r.kh = khCount(r.e.data(), k + 1); r.aut = r.nmin * r.kh; r.ext = 0;
                next[c.key] = r;
            }
            S.ext = ext;
            survivors += ext;
        }
        // incidence (mass) check between levels k and k+1
        long long lhs = 0, rhs = 0;
        for (auto& kv : next) { if (G % kv.second.aut) { fprintf(stderr, "aut does not divide\n"); return 3; } lhs += ((1ll << (k + 1)) - 1) * (G / kv.second.aut); }
        for (auto& kv : level) rhs += kv.second.ext * (G / kv.second.aut);
        fprintf(out, "level %d: %zu orbits from %lld extensions; incidence count %lld vs %lld: %s\n", k + 1, next.size(),
                survivors, lhs, rhs, lhs == rhs ? "agree" : "DISAGREE");
        printf("level %d: %zu orbits from %lld extensions, incidence check %s (%.1fs)\n", k + 1, next.size(), survivors,
               lhs == rhs ? "ok" : "FAILED", secs());
        fflush(stdout);
        if (lhs != rhs) return 4;
        level.swap(next);
    }
    long long total = 0;
    int id = 0;
    for (auto& kv : level) {
        const Rep& r = kv.second;
        total += G / r.aut;
        fprintf(out, "side %d aut %lld nmin %lld kh %lld rows ", id++, r.aut, r.nmin, r.kh);
        printRep(out, r);
        fprintf(out, "\n");
    }
    fprintf(out, "classes %d, first-side subspaces %lld (%.1fs)\n", id, total, secs());
    printf("classes %d (%.1fs)\n", id, secs());
    fclose(out);
    return 0;
}
