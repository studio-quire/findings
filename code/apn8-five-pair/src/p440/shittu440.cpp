// Shittu's profile (4,4,0): the search of shittu440.md. First sides from runs/shittu/p440/sides.txt (shittu440_sides.py).
//
//   shittu440 selftest
//   shittu440 count SIDE                  valid P for the side (line number in sides.txt), by kind
//   shittu440 list SIDE                   the pairs P(b_1) P(b_2) that some valid P has, and how many P
//   shittu440 run SIDE P0 P1              all valid P with P(b_1) = P0, P(b_2) = P1: the search; one result line at the end
//                                         (with P440_ORBITS set, list and run take only the least P of each orbit under
//                                         the side's symmetries, stab.txt from shittu440_stab.py)
//   shittu440 one SIDE P0 P1 P2 P3 [R0 FILE]   one P, with the numbers of every branch; or one branch's pool to FILE
//   shittu440 sample SIDE N SEED gold|any N random valid P (gold: A_2 = 0 allowed), in full
//   shittu440 relaxed FILE                control: extensions of real first sides (shittu440_real.py's file), the
//                                         second side's conditions on U_2 left out
//
// V = U_1 + U_2, a point p = x | y << 4. A form: Q on U_1 and A on U_2 (6-bit alternating forms over the pairs 01 02 03
// 12 13 23), D between them (16 bits, bit 4i+k = entry (x_i, y_k)). B(p, .) as 8 bits: low 4 on U_1 = Qx + Dy, high 4 on
// U_2 = D^t x + Ay.
// Rowen (Claude Opus 5.5), 2026-12-11.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <string>
#include <vector>
#include <intrin.h>
using namespace std;
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint64_t u64;

static const int PI_[6] = {0, 0, 0, 1, 1, 2}, PJ_[6] = {1, 2, 3, 2, 3, 3};
static inline int par(u32 v) { return __popcnt(v) & 1; }

// ---- tables
static u64 mulRow[65536];  // D^t x, nibble x
static u64 mulCol[65536];  // D y, nibble y
static u16 ker16[65536];   // bit y: D y = 0
static u64 compd[65536];   // bit 6n + m: the minor of D on the rows outside pair m and the columns outside pair n
static u8 det4[65536];
static u64 altMul[64];     // A z, nibble z
static u8 pf4[64];
static u16 rad16[64];      // bit y: A y = 0
static u64 QV[16][16];     // the Q (as 64 bits) with Q x = v
static u64 LIN[64];        // truth table over Q of parity(L & Q)
static u64 PFQ;            // truth table over Q of Pf(Q)
static u64 COVER[64];      // bits over the 35 two-spaces of F_2^4: the form is nonzero on it
static u64 THRU[16];       // the two-spaces through y
static u64 COVALL;
static u8 rev6[64];

static void init() {
    for (int d = 0; d < 65536; d++) {
        u64 r = 0, c = 0;
        u16 k = 0;
        auto bit = [&](int i, int j) { return (d >> (4 * i + j)) & 1; };
        for (int x = 0; x < 16; x++) {
            int v = 0, w = 0;
            for (int i = 0; i < 4; i++) {
                int row = (d >> (4 * i)) & 15;
                if (x >> i & 1) v ^= row;
                w |= par(row & x) << i;
            }
            r |= (u64)v << (4 * x);
            c |= (u64)w << (4 * x);
            if (!w) k |= 1 << x;
        }
        mulRow[d] = r; mulCol[d] = c; ker16[d] = k;
        u64 cp = 0;
        auto minr = [&](int m, int n) {  // rows pair m, columns pair n
            return (bit(PI_[m], PI_[n]) & bit(PJ_[m], PJ_[n])) ^ (bit(PI_[m], PJ_[n]) & bit(PJ_[m], PI_[n]));
        };
        int det = 0;
        for (int n = 0; n < 6; n++) {
            for (int m = 0; m < 6; m++) cp |= (u64)minr(5 - m, 5 - n) << (6 * n + m);
            det ^= minr(0, n) & minr(5, 5 - n);
        }
        compd[d] = cp; det4[d] = det;
    }
    PFQ = 0;
    int nsub = 0;
    for (int a = 1; a < 16; a++)
        for (int b = a + 1; b < 16; b++) {
            if ((a ^ b) < b) continue;  // a < b < a^b: each two-space once
            THRU[a] |= 1ull << nsub; THRU[b] |= 1ull << nsub; THRU[a ^ b] |= 1ull << nsub;
            for (int q = 0; q < 64; q++) {
                int v = 0;
                for (int n = 0; n < 6; n++)
                    if (q >> n & 1) v ^= ((a >> PI_[n]) & (b >> PJ_[n]) & 1) ^ ((a >> PJ_[n]) & (b >> PI_[n]) & 1);
                if (v) COVER[q] |= 1ull << nsub;
            }
            nsub++;
        }
    if (nsub != 35) { printf("two-spaces %d\n", nsub); exit(1); }
    COVALL = (1ull << 35) - 1;
    for (int q = 0; q < 64; q++) {
        u64 t = 0;
        u16 k = 0;
        for (int z = 0; z < 16; z++) {
            int v = 0;
            for (int n = 0; n < 6; n++)
                if (q >> n & 1) {
                    if (z >> PI_[n] & 1) v ^= 1 << PJ_[n];
                    if (z >> PJ_[n] & 1) v ^= 1 << PI_[n];
                }
            t |= (u64)v << (4 * z);
            if (!v) k |= 1 << z;
            QV[z][v] |= 1ull << q;
        }
        altMul[q] = t; rad16[q] = k;
        pf4[q] = ((q & 1) & (q >> 5 & 1)) ^ ((q >> 1 & 1) & (q >> 4 & 1)) ^ ((q >> 2 & 1) & (q >> 3 & 1));
        if (pf4[q]) PFQ |= 1ull << q;
        for (int l = 0; l < 64; l++)
            if (par(l & q)) LIN[l] |= 1ull << q;
        rev6[q] = 0;
        for (int n = 0; n < 6; n++)
            if (q >> n & 1) rev6[q] |= 1 << (5 - n);
    }
}

// ---- sides
struct Side { string kind; int id; double stab; int ulin; int A1[4]; int C[4]; };
static vector<Side> sides;
static void read_sides(const char* path = "runs/shittu/p440/sides.txt") {
    FILE* f = fopen(path, "r");
    if (!f) { printf("no %s\n", path); exit(1); }
    char kind[16];
    Side s;
    while (fscanf(f, "%15s %d %lf %d %d %d %d %d %d %d %d %d", kind, &s.id, &s.stab, &s.ulin, &s.A1[0], &s.A1[1],
                  &s.A1[2], &s.A1[3], &s.C[0], &s.C[1], &s.C[2], &s.C[3]) == 12) {
        s.kind = kind;
        sides.push_back(s);
    }
    fclose(f);
}

// the symmetries of a side (stab.txt, shittu440_stab.py), as they act on P
struct Sym { u8 pb[64]; u8 k[4]; };
static vector<vector<Sym>> syms;
static void read_syms(const char* path = "runs/shittu/p440/stab.txt") {
    FILE* f = fopen(path, "r");
    if (!f) { printf("no %s\n", path); exit(1); }
    int side, n;
    while (fscanf(f, "%d %d", &side, &n) == 2) {
        if (side != (int)syms.size()) { printf("stab.txt: side %d out of order\n", side); exit(1); }
        vector<Sym> v(n);
        for (Sym& s : v) {
            int h[4], k[4];
            for (int j = 0; j < 4; j++) if (fscanf(f, "%d", &h[j]) != 1) exit(1);
            for (int j = 0; j < 4; j++) if (fscanf(f, "%d", &k[j]) != 1) exit(1);
            for (int j = 0; j < 4; j++) s.k[j] = k[j];
            for (int q = 0; q < 64; q++) {
                int r = 0;
                for (int m = 0; m < 6; m++)
                    if (par((int)(altMul[q] >> (4 * h[PI_[m]])) & 15 & h[PJ_[m]])) r |= 1 << m;
                s.pb[q] = r;
            }
        }
        syms.push_back(v);
    }
    fclose(f);
}
// P is the least of its orbit
static bool least(int side, const int* P) {
    u32 key = P[0] << 18 | P[1] << 12 | P[2] << 6 | P[3];
    for (const Sym& s : syms[side]) {
        u32 im = 0;
        for (int j = 0; j < 4; j++) {
            int q = 0;
            for (int i = 0; i < 4; i++) if (s.k[j] >> i & 1) q ^= P[i];
            im = im << 6 | s.pb[q];
        }
        if (im < key) return false;
    }
    return true;
}

struct Z256 {
    u64 w[4];
    void clear() { w[0] = w[1] = w[2] = w[3] = 0; }
    void set(int p) { w[p >> 6] |= 1ull << (p & 63); }
    bool get(int p) const { return w[p >> 6] >> (p & 63) & 1; }
    int count() const { return (int)(__popcnt64(w[0]) + __popcnt64(w[1]) + __popcnt64(w[2]) + __popcnt64(w[3])); }
};
static inline bool meet(const Z256& a, const Z256& b) {
    return ((a.w[0] & b.w[0]) | (a.w[1] & b.w[1]) | (a.w[2] & b.w[2]) | (a.w[3] & b.w[3])) != 0;
}

// ---- the first side with its P: everything the search needs
static int A1b[16], Cb[16], Pb[16];
static u8 Xel[256][16];        // B_b(p, .)
static u64 inX[256][4];        // the set X_p, for points outside the radicals
static Z256 Urad;              // union of R_b \ 0, b in W_1 \ 0
static vector<int> Upts, Gpts;
static u64 Tforb[256][256];    // [i-th point of Upts][h << 4 | c]: the Q with (Qx + c, h) in X_p
static int nPoints4;           // rank-4 forms in W_1

static Z256 radB[16][64];      // for the side: R_b \ 0 for P(b) = value
static bool radOK[16][64];
static int radN[16][64];

static void side_tables(const Side& s) {
    for (int b = 0; b < 16; b++) {
        A1b[b] = Cb[b] = 0;
        for (int j = 0; j < 4; j++)
            if (b >> j & 1) { A1b[b] ^= s.A1[j]; Cb[b] ^= s.C[j]; }
    }
    for (int b = 1; b < 16; b++)
        for (int q = 0; q < 64; q++) {
            Z256 z; z.clear();
            bool ok = true;
            int onU1 = 0;
            for (int p = 1; p < 256; p++) {
                int x = p & 15, y = p >> 4;
                int lo = ((altMul[A1b[b]] >> (4 * x)) ^ (mulCol[Cb[b]] >> (4 * y))) & 15;
                int hi = ((mulRow[Cb[b]] >> (4 * x)) ^ (altMul[q] >> (4 * y))) & 15;
                if (!lo && !hi) {
                    z.set(p);
                    if (!x) ok = false;
                    if (!y) onU1++;
                }
            }
            radB[b][q] = z; radOK[b][q] = ok; radN[b][q] = z.count();
            if (onU1 != 1) { printf("side %s %d: R_b meets U_1 in %d points at b=%d\n", s.kind.c_str(), s.id, onU1, b); exit(1); }
            if (ok && radN[b][q] != 3 && radN[b][q] != 15) { printf("radical of %d points\n", radN[b][q]); exit(1); }
        }
}

// P(b_4) ranges for P(b_1..b_3) given; calls f(P3) for valid P
static bool compat(Z256& acc, const int* Pbasis, int top) {
    // forms b with highest bit top: check each against acc and one another, adding them
    for (int b = 1 << top; b < (2 << top); b++) {
        int q = 0;
        for (int j = 0; j <= top; j++)
            if (b >> j & 1) q ^= Pbasis[j];
        if (!radOK[b][q] || meet(acc, radB[b][q])) return false;
        for (int i = 0; i < 4; i++) acc.w[i] |= radB[b][q].w[i];
    }
    return true;
}

static void setup_S4(const int* Pbasis) {
    for (int b = 0; b < 16; b++) {
        Pb[b] = 0;
        for (int j = 0; j < 4; j++)
            if (b >> j & 1) Pb[b] ^= Pbasis[j];
    }
    Urad.clear(); nPoints4 = 0;
    for (int p = 0; p < 256; p++) {
        int x = p & 15, y = p >> 4;
        for (int b = 0; b < 16; b++) {
            int lo = ((altMul[A1b[b]] >> (4 * x)) ^ (mulCol[Cb[b]] >> (4 * y))) & 15;
            int hi = ((mulRow[Cb[b]] >> (4 * x)) ^ (altMul[Pb[b]] >> (4 * y))) & 15;
            Xel[p][b] = lo | hi << 4;
            if (b && p && !Xel[p][b]) Urad.set(p);
        }
    }
    Upts.clear(); Gpts.clear();
    for (int p = 1; p < 16; p++) Upts.push_back(p);  // U_1 first: all in radicals
    for (int p = 16; p < 256; p++) if (Urad.get(p)) Upts.push_back(p);
    for (int p = 1; p < 256; p++)
        if (!Urad.get(p)) {
            Gpts.push_back(p);
            inX[p][0] = inX[p][1] = inX[p][2] = inX[p][3] = 0;
            for (int b = 0; b < 16; b++) inX[p][Xel[p][b] >> 6] |= 1ull << (Xel[p][b] & 63);
        }
    nPoints4 = ((int)Upts.size() - 45) / 12;
    for (size_t i = 0; i < Upts.size(); i++) {
        int p = Upts[i], x = p & 15;
        memset(Tforb[i], 0, sizeof Tforb[i]);
        bool seen[256] = {0};
        for (int b = 0; b < 16; b++) {
            int el = Xel[p][b];
            if (seen[el]) continue;
            seen[el] = true;
            u64* t = Tforb[i] + ((el >> 4) << 4);
            for (int c = 0; c < 16; c++) t[c] |= QV[x][(el & 15) ^ c];
        }
    }
}

static inline void csa(u64& h, u64& l, u64 a, u64 b, u64 c) { u64 u = a ^ b; h = (a & b) | (u & c); l = u ^ c; }

// per A: which compound columns to add for each b, and the rest of the Pfaffian's shape
struct AB { int n; int sh[6]; u64 pfword; int pfa; int a1; int rev; int pfaa1; };
static AB ab[16];
static void setup_A(int A) {
    for (int b = 0; b < 16; b++) {
        int a = A ^ Pb[b];
        ab[b].n = 0;
        for (int n = 0; n < 6; n++)
            if (a >> n & 1) ab[b].sh[ab[b].n++] = 6 * n;
        ab[b].pfa = pf4[a];
        ab[b].pfword = pf4[a] ? PFQ : 0;
        ab[b].a1 = A1b[b];
        ab[b].rev = pf4[a] ? rev6[A1b[b]] : 0;
        ab[b].pfaa1 = pf4[a] & pf4[A1b[b]];
    }
}
static u64 oddWord;  // must stay 0: the evenness lemma
// the Q with at least 12 nonsingular forms in the coset (Q, D, A) + W_1
static inline u64 bent12(int D) {
    u64 w[16];
    for (int b = 0; b < 16; b++) {
        int d = D ^ Cb[b];
        u64 cp = compd[d];
        u32 m = 0;
        for (int k = 0; k < ab[b].n; k++) m ^= (u32)(cp >> ab[b].sh[k]);
        m &= 63;
        int cst = det4[d] ^ par(m & ab[b].a1) ^ ab[b].pfaa1;
        w[b] = LIN[m ^ ab[b].rev] ^ ab[b].pfword ^ (0 - (u64)cst);
    }
    u64 ones = 0, twos = 0, fours = 0, eights = 0, t2a, t2b, t4a, t4b, t8a, t8b, t16;
    csa(t2a, ones, ones, w[0], w[1]); csa(t2b, ones, ones, w[2], w[3]); csa(t4a, twos, twos, t2a, t2b);
    csa(t2a, ones, ones, w[4], w[5]); csa(t2b, ones, ones, w[6], w[7]); csa(t4b, twos, twos, t2a, t2b);
    csa(t8a, fours, fours, t4a, t4b);
    csa(t2a, ones, ones, w[8], w[9]); csa(t2b, ones, ones, w[10], w[11]); csa(t4a, twos, twos, t2a, t2b);
    csa(t2a, ones, ones, w[12], w[13]); csa(t2b, ones, ones, w[14], w[15]); csa(t4b, twos, twos, t2a, t2b);
    csa(t8b, fours, fours, t4a, t4b);
    csa(t16, eights, eights, t8a, t8b);
    oddWord |= ones;
    return t16 | (eights & fours);
}

struct Heavy { u32 key; Z256 z; };
static inline u32 mkkey(int A, int D, int Q) { return (u32)A << 22 | (u32)D << 6 | (u32)Q; }

// Z of a form: the points outside the radicals of W_1 with B_f(p, .) in X_p
static inline int zset(u32 key, Z256& z, int limit) {
    int Q = key & 63, D = key >> 6 & 0xFFFF, A = key >> 22;
    u8 vx[16], vy[16];
    u64 q = altMul[Q], r = mulRow[D], c = mulCol[D], a = altMul[A];
    for (int t = 0; t < 16; t++) {
        vx[t] = (u8)(((q >> (4 * t)) & 15) | (((r >> (4 * t)) & 15) << 4));
        vy[t] = (u8)(((c >> (4 * t)) & 15) | (((a >> (4 * t)) & 15) << 4));
    }
    z.clear();
    int n = 0;
    for (int p : Gpts) {
        int v = vx[p & 15] ^ vy[p >> 4];
        if (inX[p][v >> 6] >> (v & 63) & 1) {
            z.set(p);
            if (++n > limit) return n;
        }
    }
    return n;
}

// pools by A
static vector<u32> pool[64];
static vector<Heavy> heavy[64];
static long long nD;

static u16 colToD[4][16];
static clock_t tPool, tPair;
static void make_pool(int A, bool relaxed) {
    struct Timer { clock_t t0 = clock(); ~Timer() { tPool += clock() - t0; } } timer;
    pool[A].clear(); heavy[A].clear();
    setup_A(A);
    u64 aw = altMul[A];
    u16 F[16] = {0};
    if (!relaxed)
        for (int y = 1; y < 16; y++) {
            int Ay = (int)(aw >> (4 * y)) & 15;
            for (int b = 1; b < 16; b++)
                if ((Xel[y << 4][b] >> 4) == Ay) F[y] |= 1 << (Xel[y << 4][b] & 15);
        }
    u16 SF[16][16];  // SF[y][c]: the v with v ^ c in F[y]
    for (int y = 8; y < 16; y++)
        for (int c = 0; c < 16; c++) {
            u16 m = 0;
            for (int v = 0; v < 16; v++)
                if (F[y] >> (v ^ c) & 1) m |= 1 << v;
            SF[y][c] = m;
        }
    int nU = (int)Upts.size();
    static int px[256], py[256], ay[256];
    for (int i = 0; i < nU; i++) { px[i] = 4 * (Upts[i] & 15); py[i] = 4 * (Upts[i] >> 4); ay[i] = (int)(aw >> py[i]) & 15; }
    u16 radA = rad16[A] & 0xFFFE;
    int s[8];
    s[0] = 0;
    for (int c0 = 0; c0 < 16; c0++) {
        if (F[1] >> c0 & 1) continue;
        s[1] = c0;
        for (int c1 = 0; c1 < 16; c1++) {
            s[2] = c1; s[3] = c0 ^ c1;
            if ((F[2] >> s[2] | F[3] >> s[3]) & 1) continue;
            for (int c2 = 0; c2 < 16; c2++) {
                s[4] = c2; s[5] = c2 ^ s[1]; s[6] = c2 ^ s[2]; s[7] = c2 ^ s[3];
                if ((F[4] >> s[4] | F[5] >> s[5] | F[6] >> s[6] | F[7] >> s[7]) & 1) continue;
                u16 bad = 0;
                for (int y = 0; y < 8; y++) bad |= SF[8 + y][s[y]];
                u16 all = (u16)~bad;
                int base = colToD[0][c0] | colToD[1][c1] | colToD[2][c2];
                while (all) {
                    unsigned long c3;
                    _BitScanForward(&c3, all);
                    all &= all - 1;
                    int D = base | colToD[3][c3];
                    if (!relaxed) {
                        u16 k = ker16[D] & radA;
                        if (!k || (k & (k - 1))) continue;
                    }
                    nD++;
                    u64 mask = ~0ull, rd = mulRow[D], cd = mulCol[D];
                    for (int i = 0; i < nU; i++) {
                        int h = ((int)(rd >> px[i]) & 15) ^ ay[i], c = (int)(cd >> py[i]) & 15;
                        mask &= ~Tforb[i][h << 4 | c];
                        if (!mask) break;
                    }
                    if (!mask) continue;
                    u64 hv = mask & bent12(D);
                    for (u64 t = mask; t; t &= t - 1) {
                        unsigned long q;
                        _BitScanForward64(&q, t);
                        pool[A].push_back(mkkey(A, D, q));
                    }
                    for (; hv; hv &= hv - 1) {
                        unsigned long q;
                        _BitScanForward64(&q, hv);
                        Heavy e;
                        e.key = mkkey(A, D, q);
                        int nz = zset(e.key, e.z, 12);
                        if (nz <= 12) {
                            if (!relaxed && nz != 6 && nz != 12) { printf("a coset of weight not 12 or 14: |Z| = %d\n", nz); exit(1); }
                            heavy[A].push_back(e);
                        }
                    }
                }
            }
        }
    }
}

// ---- membership: a linear-hashed bitmap of 2^22 bits (exact when A = 0) in front of an exact table
static inline u32 lin22(u32 k) { u32 A = k >> 22; return (k & 0x3FFFFF) ^ A << 2 ^ A << 9 ^ A << 16; }  // linear over F_2
struct Set {
    int lh;               // log2 of the slots
    vector<u64> bm;
    vector<u32> slot;
    bool exact;           // every member has A = 0: the bitmap decides
    void init(int lh_) { lh = lh_; bm.assign(1 << 16, 0); slot.assign((size_t)1 << lh, 0); exact = true; }
    void clear() { fill(bm.begin(), bm.end(), 0); if (!exact) fill(slot.begin(), slot.end(), 0); exact = true; }
    inline u32 h(u32 k) const { return (k * 0x9E3779B1u) >> (32 - lh); }
    void add(u32 k) {
        u32 l = lin22(k);
        bm[l >> 6] |= 1ull << (l & 63);
        if (k >> 22) exact = false;
    }
    void add_exact(u32 k) {
        u32 i = h(k);
        while (slot[i]) i = (i + 1) & ((1u << lh) - 1);
        slot[i] = k + 1;
    }
    void fill_from(const vector<u32>& v) {
        clear();
        for (u32 k : v) add(k);
        if (!exact) for (u32 k : v) add_exact(k);
    }
    inline bool maybe(u32 l) const { return bm[l >> 6] >> (l & 63) & 1; }
    inline bool has(u32 k) const {
        if (!maybe(lin22(k))) return false;
        if (exact) return k >> 22 == 0;
        u32 i = h(k);
        while (slot[i]) {
            if (slot[i] == k + 1) return true;
            i = (i + 1) & ((1u << lh) - 1);
        }
        return false;
    }
};
static Set S;

struct Stat { long long pool, heavy, h14, linesA, linesB, planes, spaces; };
static Stat tot[4];            // by branch: 0 zero/zero, 1 alt3/zero, 2 alt3/alt3
static bool verbose;
static int printedHits;
static vector<u32> realKeys;  // the control's known second side (its 15 forms)
static int realHits, otherHits;

static void report(const char* what, const vector<u32>& ks) {
    printf("%s A1", what);
    for (int j = 0; j < 4; j++) printf(" %d", A1b[1 << j]);
    printf(" C");
    for (int j = 0; j < 4; j++) printf(" %d", Cb[1 << j]);
    printf(" P");
    for (int j = 0; j < 4; j++) printf(" %d", Pb[1 << j]);
    printf(" f(A,D,Q)");
    for (u32 k : ks) printf(" %u,%u,%u", k >> 22, k >> 6 & 0xFFFF, k & 63);
    printf("\n");
    fflush(stdout);
}

static vector<u32> members;   // the branch's pool
static vector<Heavy> hs;      // its heavy ones
static vector<vector<int>> adj;

// a plane <ki, kj, kk> whose seven forms are known to be in the pool: Z disjoint, then any fourth form
static void plane(Stat& st, u32 ki, u32 kj, u32 kk) {
    u32 pl[8] = {0, ki, kj, ki ^ kj, kk, ki ^ kk, kj ^ kk, ki ^ kj ^ kk};
    Z256 zu, z;
    zu.clear();
    for (int a = 1; a < 8; a++) {
        zset(pl[a], z, 255);
        if (meet(zu, z)) return;
        for (int q = 0; q < 4; q++) zu.w[q] |= z.w[q];
    }
    st.planes++;
    if (verbose && st.planes <= 3) report("plane", {ki, kj, kk});
    for (u32 f : members) {
        bool in = true;
        for (int a = 1; in && a < 8; a++)
            if (f == pl[a] || !S.has(f ^ pl[a])) in = false;
        if (!in) continue;
        Z256 acc = zu;
        for (int a = 0; in && a < 8; a++) {
            zset(f ^ pl[a], z, 255);
            if (meet(acc, z)) in = false;
            for (int q = 0; q < 4; q++) acc.w[q] |= z.w[q];
        }
        if (!in) continue;
        st.spaces++;
        if (!realKeys.empty()) {
            auto r = [&](u32 k) { return find(realKeys.begin(), realKeys.end(), k) != realKeys.end(); };
            if (r(ki) && r(kj) && r(kk) && r(f)) { realHits++; continue; }
            otherHits++;
        }
        if (printedHits++ < 50) report("HIT", {ki, kj, kk, f});
    }
}

static bool plainMode;        // every triple of heavy forms (slow), for comparison

// plain: any three independent heavy forms, pairwise compatible (shittu440.md: at least five of the 15 are heavy)
static void branch_plain(Stat& st) {
    int n = (int)hs.size();
    static vector<u32> L;
    L.resize(n);
    for (int i = 0; i < n; i++) L[i] = lin22(hs[i].key);
    if ((int)adj.size() < n) adj.resize(n);
    for (int i = 0; i < n; i++) adj[i].clear();
    for (int i = 0; i < n; i++) {
        u32 li = L[i];
        for (int j = i + 1; j < n; j++)
            if (S.maybe(li ^ L[j]) && !meet(hs[i].z, hs[j].z) && S.has(hs[i].key ^ hs[j].key)) adj[i].push_back(j);
        st.linesA += adj[i].size();
    }
    vector<char> mark(n, 0);
    for (int i = 0; i < n; i++) {
        for (int j : adj[i]) mark[j] = 1;
        for (int j : adj[i])
            for (int k : adj[j]) {
                if (!mark[k]) continue;
                u32 ki = hs[i].key, kj = hs[j].key, kk = hs[k].key;
                if ((ki ^ kj) != kk && S.has(ki ^ kj ^ kk)) plane(st, ki, kj, kk);
            }
        for (int j : adj[i]) mark[j] = 0;
    }
}

// Either some f has weight 14 (A), and it and two more heavy forms are independent; or none has, so at least ten of
// the 15 weigh 12 (12h + 10(15 - h) >= 170), some plane of W_2 holds at least five of those (their mean is 14/3), and
// the at most two others in it miss at least two of its seven lines: two lines of weight-12 forms, which meet (B).
static void branch_fast(Stat& st) {
    int n = (int)hs.size();
    static vector<u32> L;
    static vector<int> near_;
    L.resize(n);
    for (int i = 0; i < n; i++) L[i] = lin22(hs[i].key);
    vector<int> h12;
    // A
    for (int i = 0; i < n; i++) {
        if (hs[i].z.count() != 6) { h12.push_back(i); continue; }
        st.h14++;
        near_.clear();
        u32 li = L[i], ki = hs[i].key;
        for (int j = 0; j < n; j++)
            if (j != i && S.maybe(li ^ L[j]) && !meet(hs[i].z, hs[j].z) && S.has(ki ^ hs[j].key)) near_.push_back(j);
        st.linesA += near_.size();
        int m = (int)near_.size();
        for (int a = 0; a < m; a++)
            for (int b = a + 1; b < m; b++) {
                int j = near_[a], k = near_[b];
                u32 kj = hs[j].key, kk = hs[k].key;
                if (!S.maybe(L[j] ^ L[k]) || (kj ^ kk) == ki || meet(hs[j].z, hs[k].z)) continue;
                if (S.has(kj ^ kk) && S.has(ki ^ kj ^ kk)) plane(st, ki, kj, kk);
            }
    }
    // B: lines inside the weight-12 forms. By the top 8 bits of lin22: a line's buckets are x, y, x^y
    int m = (int)h12.size();
    static vector<int> byb[256];
    static vector<u32> rest[256];
    static vector<u32> small_;        // 256 bitmaps of 2^14 bits, as 32-bit words
    small_.assign(256 * 512, 0);
    for (int b = 0; b < 256; b++) { byb[b].clear(); rest[b].clear(); }
    for (int t : h12) byb[L[t] >> 14].push_back(t);
    for (int b = 0; b < 256; b++)
        for (int t : byb[b]) {
            u32 r = L[t] & 0x3FFF;
            rest[b].push_back(r);
            small_[b * 512 + (r >> 5)] |= 1u << (r & 31);
        }
    for (int b = 0; b < 256; b++) while (rest[b].size() % 8) rest[b].push_back(0xFFFFFFFFu);  // padding, masked below
    static vector<vector<pair<int, int>>> thru;   // lines through each weight-12 form
    if ((int)thru.size() < n) thru.resize(n);
    for (int i = 0; i < n; i++) thru[i].clear();
    const __m256i c31 = _mm256_set1_epi32(31), one = _mm256_set1_epi32(1), m14 = _mm256_set1_epi32(0x3FFF);
    for (int x = 0; x < 256; x++)
        for (int y = x; y < 256; y++) {
            int z = x ^ y;
            if (z < y || byb[x].empty() || byb[y].empty() || byb[z].empty()) continue;
            const int* bm = (const int*)&small_[z * 512];
            int ny = (int)byb[y].size();
            for (size_t a = 0; a < byb[x].size(); a++) {
                int i = byb[x][a];
                __m256i ri = _mm256_set1_epi32((int)(L[i] & 0x3FFF));
                for (int c = 0; c < ny; c += 8) {
                    __m256i r = _mm256_and_si256(_mm256_xor_si256(ri, _mm256_loadu_si256((const __m256i*)&rest[y][c])), m14);
                    __m256i w = _mm256_i32gather_epi32(bm, _mm256_srli_epi32(r, 5), 4);
                    __m256i t = _mm256_and_si256(_mm256_srlv_epi32(w, _mm256_and_si256(r, c31)), one);
                    int hit = _mm256_movemask_ps(_mm256_castsi256_ps(_mm256_cmpeq_epi32(t, one)));
                    for (; hit; hit &= hit - 1) {
                        unsigned long q;
                        _BitScanForward(&q, hit);
                        if (c + (int)q >= ny) continue;
                        int j = byb[y][c + q];
                        if (j == i) continue;
                        u32 want = hs[i].key ^ hs[j].key;
                        for (int k : byb[z]) {
                            if (hs[k].key != want) continue;
                            // each line once: the buckets fix the roles unless two are equal
                            if (y == z && k < j) break;
                            if (x == y && j < i) break;
                            if (!meet(hs[i].z, hs[j].z)) {
                                thru[i].push_back({j, k}); thru[j].push_back({i, k}); thru[k].push_back({i, j});
                                st.linesB++;
                            }
                            break;
                        }
                    }
                }
            }
        }
    (void)m;
    for (int i : h12) {
        auto& t = thru[i];
        u32 ki = hs[i].key;
        for (size_t a = 0; a < t.size(); a++)
            for (size_t b = a + 1; b < t.size(); b++) {
                u32 kj = hs[t[a].first].key, kk = hs[t[b].first].key;
                if (S.has(kj ^ kk) && S.has(ki ^ kj ^ kk)) plane(st, ki, kj, kk);
            }
    }
}

static FILE* dumpTo;          // dump mode: the branch's pool and heavy forms, instead of the search
static int dumpR;             // the branch wanted: r0, or 0 for A_2 = 0
static int branchR;
static void branch(int kind) {
    if (dumpTo) {
        if (branchR == dumpR) {
            for (u32 k : members) fprintf(dumpTo, "p %u\n", k);
            for (const Heavy& h : hs) fprintf(dumpTo, "h %u %d\n", h.key, h.z.count());
        }
        return;
    }
    Stat st = {(long long)members.size(), (long long)hs.size(), 0, 0, 0, 0, 0};
    clock_t t0 = clock();
    if (hs.size() >= 3) {
        S.fill_from(members);
        if (plainMode) branch_plain(st); else branch_fast(st);
    }
    tPair += clock() - t0;
    tot[kind].pool += st.pool; tot[kind].heavy += st.heavy; tot[kind].h14 += st.h14; tot[kind].linesA += st.linesA;
    tot[kind].linesB += st.linesB; tot[kind].planes += st.planes; tot[kind].spaces += st.spaces;
    if (verbose) printf("  branch %d: pool %lld heavy %lld (weight 14: %lld) lines A %lld B %lld planes %lld spaces %lld\n", kind, st.pool, st.heavy, st.h14, st.linesA, st.linesB, st.planes, st.spaces);
}

static long long nS4[4], nPair[4];
static void search(const Side& s, const int* P, u64 cov) {
    bool zero = s.kind == "zero";
    bool gold = cov == COVALL;
    int r0s = 0;
    if (!zero)
        for (int r = 1; r < 16; r++)
            if ((cov & THRU[r]) == THRU[r]) r0s |= 1 << r;
    if (!gold && !r0s) return;
    setup_S4(P);
    make_pool(0, false);
    if (gold) {
        int kind = zero ? 0 : 1;
        nS4[kind]++; nPair[kind]++;
        members = pool[0]; hs = heavy[0];
        branchR = 0;
        branch(kind);
    }
    if (!zero && r0s) {
        nS4[2]++;
        for (int A = 1; A < 64; A++)
            if (!pf4[A] && (rad16[A] & 0xFFFE & ~0) ) {
                if (rad16[A] & r0s) make_pool(A, false);
                else { pool[A].clear(); heavy[A].clear(); }
            }
        for (int r = 1; r < 16; r++) {
            if (!(r0s >> r & 1)) continue;
            nPair[2]++;
            members.clear(); hs.clear();
            auto u2ok = [&](u32 k) {
                int A = k >> 22;
                u16 u = ker16[k >> 6 & 0xFFFF] & rad16[A] & 0xFFFE;
                return A == 0 ? u == (1 << r) : u != (1 << r);
            };
            for (int A = 0; A < 64; A++) {
                if (pf4[A] || (A && !(rad16[A] >> r & 1))) continue;
                for (u32 k : pool[A]) if (u2ok(k)) members.push_back(k);
                for (const Heavy& h : heavy[A]) if (u2ok(h.key)) hs.push_back(h);
            }
            branchR = r;
            branch(2);
        }
    }
}

// rank of the form, by elimination (for the self-test)
static int rank8(int Q, int D, int A) {
    u8 m[8];
    for (int i = 0; i < 8; i++) {
        int p = 1 << i, x = p & 15, y = p >> 4;
        m[i] = (u8)((((altMul[Q] >> (4 * x)) ^ (mulCol[D] >> (4 * y))) & 15) | ((((mulRow[D] >> (4 * x)) ^ (altMul[A] >> (4 * y))) & 15) << 4));
    }
    for (int i = 0; i < 8; i++)
        for (int j = 0; j < 8; j++)
            if (((m[i] >> j) & 1) != ((m[j] >> i) & 1) || (i == j && (m[i] >> i & 1))) { printf("not alternating\n"); exit(1); }
    int r = 0;
    for (int c = 0; c < 8; c++) {
        int k = r;
        while (k < 8 && !(m[k] >> c & 1)) k++;
        if (k == 8) continue;
        swap(m[k], m[r]);
        for (int i = 0; i < 8; i++) if (i != r && (m[i] >> c & 1)) m[i] ^= m[r];
        r++;
    }
    return r;
}

static void selftest() {
    srand(1);
    auto rnd = [&]() { return ((u32)rand() << 15 ^ (u32)rand()); };
    // the bent words against ranks, on random P over every side (P need not be valid for this)
    long long checked = 0;
    for (const Side& s : sides) {
        side_tables(s);
        for (int t = 0; t < 40; t++) {
            int P[4];
            for (int j = 0; j < 4; j++) P[j] = rnd() & 63;
            for (int b = 0; b < 16; b++) {
                Pb[b] = 0;
                for (int j = 0; j < 4; j++) if (b >> j & 1) Pb[b] ^= P[j];
            }
            int A = rnd() & 63, D = rnd() & 0xFFFF;
            setup_A(A);
            u64 h = bent12(D);
            for (int Q = 0; Q < 64; Q++) {
                int c = 0;
                for (int b = 0; b < 16; b++) c += rank8(Q ^ A1b[b], D ^ Cb[b], A ^ Pb[b]) == 8;
                if ((c >= 12) != (int)(h >> Q & 1) || (c & 1)) { printf("selftest: side %s %d Q %d: %d nonsingular, word says %d\n", s.kind.c_str(), s.id, Q, c, (int)(h >> Q & 1)); exit(1); }
                checked++;
            }
        }
    }
    if (oddWord) { printf("odd coset\n"); exit(1); }
    printf("selftest: %lld cosets: the >= 12 words and the evenness agree with ranks\n", checked);
}

template <class F> static void each_P(int P0from, int P0to, F f) {
    for (int P0 = P0from; P0 < P0to; P0++) {
        int P[4] = {P0, 0, 0, 0};
        Z256 a0; a0.clear();
        if (!compat(a0, P, 0)) continue;
        for (P[1] = 0; P[1] < 64; P[1]++) {
            Z256 a1 = a0;
            if (!compat(a1, P, 1)) continue;
            for (P[2] = 0; P[2] < 64; P[2]++) {
                Z256 a2 = a1;
                if (!compat(a2, P, 2)) continue;
                for (P[3] = 0; P[3] < 64; P[3]++) {
                    Z256 a3 = a2;
                    if (!compat(a3, P, 3)) continue;
                    f(P, (a3.count() - 45) / 12, COVER[P[0]] | COVER[P[1]] | COVER[P[2]] | COVER[P[3]]);
                }
            }
        }
    }
}

// ---- control: a real function's first side
static void relaxed(const char* path) {
    FILE* f = fopen(path, "r");
    if (!f) { printf("no %s\n", path); exit(1); }
    // each line: name, A1[4] C[4] P[4], then 4 coset representatives of Alt(U_2) mod P(W_1), then n and n real forms (A D Q)
    char name[64];
    while (fscanf(f, "%63s", name) == 1) {
        Side s;
        int P[4], reps[4], n;
        for (int j = 0; j < 4; j++) if (fscanf(f, "%d", &s.A1[j]) != 1) exit(1);
        for (int j = 0; j < 4; j++) if (fscanf(f, "%d", &s.C[j]) != 1) exit(1);
        for (int j = 0; j < 4; j++) if (fscanf(f, "%d", &P[j]) != 1) exit(1);
        for (int j = 0; j < 4; j++) if (fscanf(f, "%d", &reps[j]) != 1) exit(1);
        if (fscanf(f, "%d", &n) != 1) exit(1);
        vector<u32> real;
        for (int i = 0; i < n; i++) {
            int A, D, Q;
            if (fscanf(f, "%d %d %d", &A, &D, &Q) != 3) exit(1);
            real.push_back(mkkey(A, D, Q));
        }
        int nm;
        vector<u32> masks;
        if (fscanf(f, "%d", &nm) != 1) exit(1);
        for (int i = 0; i < nm; i++) { u32 m; if (fscanf(f, "%u", &m) != 1) exit(1); masks.push_back(m); }
        realKeys = real;
        realHits = otherHits = 0;
        s.kind = "real"; s.id = 0;
        for (int b = 0; b < 16; b++) {
            A1b[b] = Cb[b] = 0;
            for (int j = 0; j < 4; j++) if (b >> j & 1) { A1b[b] ^= s.A1[j]; Cb[b] ^= s.C[j]; }
        }
        setup_S4(P);
        members.clear(); hs.clear();
        clock_t t0 = clock();
        for (int j = 0; j < 4; j++) {
            make_pool(reps[j], true);
            auto in = [&](u32 k) { for (u32 m : masks) if (par(k & m)) return false; return true; };
            for (u32 k : pool[reps[j]]) if (in(k)) members.push_back(k);
            for (const Heavy& h : heavy[reps[j]]) if (in(h.key)) hs.push_back(h);
        }
        printf("%s: k %d, radicals cover %d points, pool %zu, heavy %zu (%.1f s)\n", name, nPoints4, (int)Upts.size(), members.size(), hs.size(), (clock() - t0) / (double)CLOCKS_PER_SEC);
        // the real cosets: all in the pool; their weights
        vector<u32> sorted = members;
        sort(sorted.begin(), sorted.end());
        int in = 0, heavyReal = 0;
        string ws;
        int sum = 0;
        for (u32 k : real) {
            in += binary_search(sorted.begin(), sorted.end(), k);
            Z256 z;
            int c = zset(k, z, 255);
            int sw = (48 - c) / 3;
            sum += sw; heavyReal += c <= 12;
            ws += to_string(sw) + " ";
        }
        printf("  the %d real cosets: %d in the pool, %d heavy, weights %s(sum %d, 170 + 4k = %d)\n", n, in, heavyReal, ws.c_str(), sum, 170 + 4 * nPoints4);
        fflush(stdout);
        S.init(24);
        verbose = true;
        branch(3);
        printf("  found the real second side %d times, others %d times; %.1f s\n", realHits, otherHits, (clock() - t0) / (double)CLOCKS_PER_SEC);
        fflush(stdout);
    }
}

int main(int argc, char** argv) {
    init();
    for (int k = 0; k < 4; k++)
        for (int v = 0; v < 16; v++)
            for (int i = 0; i < 4; i++)
                if (v >> i & 1) colToD[k][v] |= 1 << (4 * i + k);
    string mode = argc > 1 ? argv[1] : "";
    plainMode = getenv("P440_PLAIN") != nullptr;
    if (mode == "relaxed") { S.init(24); relaxed(argv[2]); return 0; }
    read_sides();
    S.init(19);
    if (mode == "selftest") { selftest(); return 0; }
    if (mode == "count") {
        const Side& s = sides.at(atoi(argv[2]));
        side_tables(s);
        long long n = 0, by[16] = {0}, gold0 = 0, goldk = 0, r0any = 0, r0pairs = 0, goldAll = 0, r0anyk0 = 0;
        read_syms();
        long long orb = 0, orbGold0 = 0, orbGoldk = 0;
        each_P(0, 64, [&](const int* P, int k, u64 cov) {
            n++; by[k]++;
            bool g = cov == COVALL;
            if (least(atoi(argv[2]), P)) { orb++; if (g) { if (k) orbGoldk++; else orbGold0++; } }
            if (g) { goldAll++; if (k) goldk++; else gold0++; }
            int c = 0;
            for (int r = 1; r < 16; r++) c += (cov & THRU[r]) == THRU[r];
            if (c) { r0any++; if (!k) r0anyk0++; }
            r0pairs += c;
        });
        printf("side %d %s %d: valid P %lld; by rank-4 forms", atoi(argv[2]), s.kind.c_str(), s.id, n);
        for (int k = 0; k < 16; k++) if (by[k]) printf(" %d:%lld", k, by[k]);
        printf("; nonzero on every two-space %lld (all rank 6 %lld, some rank 4 %lld); through some r0 %lld (all rank 6 %lld), pairs (P, r0) %lld\n",
               goldAll, gold0, goldk, r0any, r0anyk0, r0pairs);
        printf("   orbits: %lld; nonzero on every two-space, all rank 6: %lld, some rank 4: %lld\n", orb, orbGold0, orbGoldk);
        return 0;
    }
    if (mode == "list") {  // the pairs P(b_1), P(b_2) that some valid P has, with how many
        side_tables(sides.at(atoi(argv[2])));
        vector<int> cnt(4096, 0);
        bool orbits = getenv("P440_ORBITS") != nullptr;
        if (orbits) read_syms();
        each_P(0, 64, [&](const int* P, int, u64) { if (!orbits || least(atoi(argv[2]), P)) cnt[P[0] * 64 + P[1]]++; });
        for (int i = 0; i < 4096; i++) if (cnt[i]) printf("%d %d %d\n", i / 64, i % 64, cnt[i]);
        return 0;
    }
    if (mode == "run") {  // run SIDE P0 P1
        int si = atoi(argv[2]), P0 = atoi(argv[3]), P1 = atoi(argv[4]);
        const Side& s = sides.at(si);
        side_tables(s);
        clock_t t0 = clock();
        long long n = 0;
        bool orbits = getenv("P440_ORBITS") != nullptr;   // one P of each orbit
        if (orbits) read_syms();
        each_P(P0, P0 + 1, [&](const int* P, int, u64 cov) {
            if (P[1] != P1) return;
            if (orbits && !least(si, P)) return;
            n++;
            search(s, P, cov);
        });
        if (oddWord) { printf("odd coset\n"); return 1; }
        printf("%d %d %d valid %lld |", si, P0, P1, n);
        for (int k = 0; k < 3; k++)
            printf(" b%d S4 %lld runs %lld pool %lld heavy %lld h14 %lld linesA %lld linesB %lld planes %lld spaces %lld |", k, nS4[k], nPair[k], tot[k].pool, tot[k].heavy, tot[k].h14, tot[k].linesA, tot[k].linesB, tot[k].planes, tot[k].spaces);
        printf(" %.1f s .\n", (clock() - t0) / (double)CLOCKS_PER_SEC);
        return 0;
    }
    if (mode == "sample") {  // sample SIDE N SEED gold|any: N random valid P, every number and the time of each
        const Side& s = sides.at(atoi(argv[2]));
        side_tables(s);
        int N = atoi(argv[3]);
        srand(atoi(argv[4]));
        bool gold = !strcmp(argv[5], "gold");
        vector<vector<int>> res;
        long long n = 0;
        each_P(0, 64, [&](const int* P, int, u64 cov) {
            if (gold && cov != COVALL) return;
            long long r = n < N ? n : (((long long)rand() << 30) ^ ((long long)rand() << 15) ^ rand()) % (n + 1);
            n++;
            if (r < N) {
                vector<int> v(P, P + 4);
                if ((int)res.size() < N) res.push_back(v); else res[r] = v;
            }
        });
        verbose = true;
        for (auto& P : res) {
            printf("side %s P %d %d %d %d\n", argv[2], P[0], P[1], P[2], P[3]);
            clock_t t0 = clock();
            search(s, P.data(), COVER[P[0]] | COVER[P[1]] | COVER[P[2]] | COVER[P[3]]);
            printf("  %.3f s (pools %.3f, pairs %.3f)\n", (clock() - t0) / (double)CLOCKS_PER_SEC, tPool / (double)CLOCKS_PER_SEC, tPair / (double)CLOCKS_PER_SEC);
            tPool = tPair = 0;
        }
        return 0;
    }
    if (mode == "one") {
        const Side& s = sides.at(atoi(argv[2]));
        side_tables(s);
        int P[4];
        for (int j = 0; j < 4; j++) P[j] = atoi(argv[3 + j]);
        Z256 a; a.clear();
        for (int j = 0; j < 4; j++) if (!compat(a, P, j)) { printf("P not valid\n"); return 1; }
        verbose = true;
        if (argc > 8) { dumpTo = fopen(argv[8], "w"); dumpR = atoi(argv[7]); }  // one SIDE P0 P1 P2 P3 R0 FILE
        clock_t t0 = clock();
        search(s, P, COVER[P[0]] | COVER[P[1]] | COVER[P[2]] | COVER[P[3]]);
        if (dumpTo) fclose(dumpTo);
        printf("%.3f s; D looked at %lld\n", (clock() - t0) / (double)CLOCKS_PER_SEC, nD);
        return 0;
    }
    printf("see the head of the source\n");
    return 1;
}
