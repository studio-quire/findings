// p440b_ref: the search of one (first side, P) done slowly from the definitions, as a control for p440b_search.
// Claude Fable 5.2, 2026-12-11.  Shares no code with p440b_search.cpp: forms are 8x8 symmetric bit matrices built
// entry by entry, B(p, .) is a matrix times a vector, weights come from ranks by elimination (s = #rank 8 - 4 #rank 4
// in the coset f + W_1, heavy when s >= 12), Z from the radicals of the sixteen forms f + b, membership from a bitmap,
// and every count from plain loops.  Slow (seconds to a minute per branch).
//
//   p440b_ref SIDES CLASS P      prints the same lines as "p440b_search one"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <bitset>
#include <map>
#include <algorithm>
#include <intrin.h>

typedef unsigned char byte;
struct Mat { byte r[8]; };                       // r[i] bit j = entry (i, j)
typedef std::bitset<256> Pts;

static int parity(unsigned v) { v ^= v >> 4; v ^= v >> 2; v ^= v >> 1; return v & 1; }
static void put(Mat& m, int i, int j, int bit) { if (bit) { m.r[i] ^= (byte)(1 << j); m.r[j] ^= (byte)(1 << i); } }
static int apply(const Mat& m, int p) { int v = 0; for (int i = 0; i < 8; i++) v |= parity(m.r[i] & p) << i; return v; }
static Mat add(const Mat& a, const Mat& b) { Mat c; for (int i = 0; i < 8; i++) c.r[i] = a.r[i] ^ b.r[i]; return c; }
static int rank_of(Mat m) {
    int rk = 0;
    for (int col = 0; col < 8; col++) {
        int piv = -1;
        for (int i = rk; i < 8; i++) if (m.r[i] >> col & 1) { piv = i; break; }
        if (piv < 0) continue;
        std::swap(m.r[piv], m.r[rk]);
        for (int i = 0; i < 8; i++) if (i != rk && (m.r[i] >> col & 1)) m.r[i] ^= m.r[rk];
        rk++;
    }
    return rk;
}
static Pts radical(const Mat& m) { Pts s; for (int p = 1; p < 256; p++) if (apply(m, p) == 0) s.set(p); return s; }

static const int PAIR[6][2] = {{0, 1}, {0, 2}, {0, 3}, {1, 2}, {1, 3}, {2, 3}};
static void put_alt(Mat& m, int off, int bits) { for (int t = 0; t < 6; t++) put(m, off + PAIR[t][0], off + PAIR[t][1], bits >> t & 1); }

static Mat W[16];
static bool inX[256][256];        // inX[p][v]: v = B_b(p, .) for some b in W_1
static bool inXnz[256][256];      // the same for b != 0

static Mat second(int Q, int D, int A) {
    Mat m; memset(&m, 0, sizeof m);
    put_alt(m, 0, Q); put_alt(m, 4, A);
    for (int i = 0; i < 4; i++) for (int l = 0; l < 4; l++) put(m, i, 4 + l, D >> (4 * i + l) & 1);
    return m;
}
static Mat of_key(unsigned key) { return second(key & 63, key >> 6 & 0xFFFF, key >> 22); }
static int weight(const Mat& f, Pts* z) {      // s(f); and Z, the union of the radicals of f + b
    int n8 = 0, n4 = 0;
    if (z) z->reset();
    for (int b = 0; b < 16; b++) {
        Mat m = add(f, W[b]); int rk = rank_of(m);
        if (rk == 8) n8++; else if (rk == 4) n4++; else if (rk != 6) { printf("rank %d in a coset\n", rk); exit(3); }
        if (z && rk < 8) {
            Pts r = radical(m);
            if ((r & *z).any()) { printf("two radicals of a coset meet\n"); exit(3); }
            *z |= r;
        }
    }
    return n8 - 4 * n4;
}

int main(int argc, char** argv) {
    if (argc < 4) return 2;
    int cls = atoi(argv[2]); unsigned P = (unsigned)strtoul(argv[3], 0, 10);
    FILE* f = fopen(argv[1], "r"); char line[512]; byte fs[16]; bool have = false;
    while (fgets(line, sizeof line, f)) {
        int id, a, b, c; char hex[64];
        if (sscanf(line, "side %d aut %d nmin %d kh %d rows %40s", &id, &a, &b, &c, hex) == 5 && id == cls) {
            for (int i = 0; i < 16; i++) { unsigned v; sscanf(hex + 2 * i, "%2x", &v); fs[i] = (byte)v; }
            have = true;
        }
    }
    fclose(f);
    if (!have) return 2;
    bool alt3 = false;
    Mat gen[4];
    for (int j = 0; j < 4; j++) {
        memset(&gen[j], 0, sizeof(Mat));
        for (int k = 0; k < 4; k++) {
            for (int i = k + 1; i < 4; i++) { int bit = fs[4 * j + k] >> i & 1; put(gen[j], k, i, bit); if (bit) alt3 = true; }
            for (int l = 0; l < 4; l++) put(gen[j], k, 4 + l, fs[4 * j + k] >> (4 + l) & 1);
        }
        put_alt(gen[j], 4, P >> (6 * j) & 63);
    }
    for (int b = 0; b < 16; b++) { memset(&W[b], 0, sizeof(Mat)); for (int j = 0; j < 4; j++) if (b >> j & 1) W[b] = add(W[b], gen[j]); }
    // P valid: the fifteen radicals disjoint, off U_2, each with one point of U_1
    Pts radu; int k4 = 0;
    for (int b = 1; b < 16; b++) {
        Pts r = radical(W[b]); int on1 = 0;
        for (int p = 1; p < 256; p++) if (r[p]) { if ((p & 15) == 0) { printf("class %d P %u: not valid\n", cls, P); return 1; } if ((p >> 4) == 0) on1++; }
        if ((r & radu).any() || on1 != 1) { printf("class %d P %u: not valid\n", cls, P); return 1; }
        radu |= r; if (r.count() == 15) k4++;
    }
    for (int p = 1; p < 256; p++) for (int b = 0; b < 16; b++) { int v = apply(W[b], p); inX[p][v] = true; if (b) inXnz[p][v] = true; }
    // branches
    unsigned br = 0; bool all = true;
    for (int r = 1; r < 16; r++) {
        bool thru = true;
        for (int y = 1; y < 16; y++) if (y != r) {
            bool cov = false;
            for (int b = 1; b < 16; b++) if (parity(apply(W[b], r << 4) & (y << 4))) cov = true;
            if (!cov) thru = false;
        }
        if (thru) br |= 1u << r; else all = false;
    }
    if (all) br |= 1;
    if (!alt3) br &= 1;
    printf("class %d P %u k %d branches %x\n", cls, P, k4, br);
    std::vector<int> radpts;
    for (int p = 1; p < 256; p++) if (radu[p]) radpts.push_back(p);
    static std::vector<bool> inpool; inpool.assign((size_t)1 << 28, false);
    for (int r = 0; r < 16; r++) if (br >> r & 1) {
        std::fill(inpool.begin(), inpool.end(), false);
        std::vector<unsigned> pool;
        for (int A = 0; A < 64; A++) {
            if (r == 0 && A != 0) continue;
            if (r != 0) { Mat a = second(0, 0, A); if (apply(a, r << 4) != 0) continue; }      // r in the radical of A
            for (int D = 0; D < 65536; D++) {
                Mat m0 = second(0, D, A);
                int nker = 0, ker = 0; bool ok = true;
                for (int y = 1; y < 16 && ok; y++) {
                    int v = apply(m0, y << 4);
                    if (v == 0) { nker++; ker = y; } else if (inXnz[y << 4][v]) ok = false;
                }
                if (!ok || nker != 1) continue;
                if (r != 0 && ((A == 0) != (ker == r))) continue;
                for (int Q = 0; Q < 64; Q++) {
                    Mat m = second(Q, D, A); bool good = true;
                    for (size_t i = 0; i < radpts.size() && good; i++) if (inX[radpts[i]][apply(m, radpts[i])]) good = false;
                    if (good) { unsigned key = (unsigned)Q | (unsigned)D << 6 | (unsigned)A << 22; pool.push_back(key); inpool[key] = true; }
                }
            }
        }
        // weights
        struct H { unsigned key; int s; Pts z; };
        std::vector<H> heavy; std::map<unsigned, int> hidx;
        for (unsigned key : pool) {
            Mat m = of_key(key);
            int s = weight(m, 0);
            if (s & 1 || s > 14) { printf("weight %d\n", s); exit(3); }
            if (s >= 12) { H h; h.key = key; h.s = weight(m, &h.z); if ((int)h.z.count() != 48 - 3 * s) { printf("|Z| is not 48 - 3s\n"); exit(3); } hidx[key] = (int)heavy.size(); heavy.push_back(h); }
        }
        auto Z = [&](unsigned key) { Pts z; weight(of_key(key), &z); return z; };
        auto plane_ok = [&](unsigned a, unsigned b, unsigned c, Pts& acc) {
            unsigned e[7] = {a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c};
            acc.reset();
            for (int i = 0; i < 7; i++) { if (!inpool[e[i]]) return false; Pts z = Z(e[i]); if ((z & acc).any()) return false; acc |= z; }
            return true;
        };
        auto fourth = [&](unsigned a, unsigned b, unsigned c, const Pts& acc) {
            unsigned e[8] = {0, a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c}; long long n = 0;
            for (unsigned g : pool) {
                bool ok = true;
                for (int i = 0; i < 8 && ok; i++) ok = (g ^ e[i]) != 0 && inpool[g ^ e[i]];
                if (!ok) continue;
                Pts a2 = acc;
                for (int i = 0; i < 8 && ok; i++) { Pts z = Z(g ^ e[i]); if ((z & a2).any()) ok = false; a2 |= z; }
                if (ok) n++;
            }
            return n;
        };
        long long h14 = 0, linesA = 0, linesB = 0, planesA = 0, planesB = 0, spaces = 0;
        const int n = (int)heavy.size();
        // (A)
        for (int i = 0; i < n; i++) if (heavy[i].s == 14) {
            h14++;
            std::vector<int> near;
            for (int j = 0; j < n; j++) if (j != i && inpool[heavy[i].key ^ heavy[j].key] && (heavy[i].z & heavy[j].z).none()) near.push_back(j);
            linesA += (long long)near.size();
            for (size_t a = 0; a < near.size(); a++) for (size_t b = a + 1; b < near.size(); b++) {
                unsigned g = heavy[near[a]].key, g2 = heavy[near[b]].key;
                if ((g ^ g2) == heavy[i].key) continue;
                if (!inpool[g ^ g2] || !inpool[heavy[i].key ^ g ^ g2]) continue;
                Pts acc;
                if (plane_ok(heavy[i].key, g, g2, acc)) { planesA++; spaces += fourth(heavy[i].key, g, g2, acc); }
            }
        }
        // (B): the lines {f, g, f + g} of forms with s = 12 and Z pairwise disjoint; two of them through a point
        std::vector<std::vector<unsigned>> lines_at(n);       // for each form the lines through it, by one other form
        for (int i = 0; i < n; i++) if (heavy[i].s == 12) for (int j = 0; j < n; j++) if (heavy[j].s == 12 && heavy[j].key > heavy[i].key) {
            unsigned k = heavy[i].key ^ heavy[j].key;
            if (k < heavy[j].key) continue;
            auto it = hidx.find(k);
            if (it == hidx.end() || heavy[it->second].s != 12) continue;
            const Pts& zk = heavy[it->second].z;
            if ((heavy[i].z & heavy[j].z).any() || (heavy[i].z & zk).any() || (heavy[j].z & zk).any()) continue;
            linesB++;
            lines_at[i].push_back(heavy[j].key); lines_at[j].push_back(heavy[i].key); lines_at[it->second].push_back(heavy[i].key);
        }
        for (int i = 0; i < n; i++) for (size_t a = 0; a < lines_at[i].size(); a++) for (size_t b = a + 1; b < lines_at[i].size(); b++) {
            Pts acc;
            if (plane_ok(heavy[i].key, lines_at[i][a], lines_at[i][b], acc)) { planesB++; spaces += fourth(heavy[i].key, lines_at[i][a], lines_at[i][b], acc); }
        }
        printf("  branch %s%d: pool %llu heavy %llu h14 %llu linesA %llu linesB %llu planesA %llu planesB %llu spaces %llu\n", r ? "r=" : "A2=", r,
               (unsigned long long)pool.size(), (unsigned long long)n, (unsigned long long)h14, (unsigned long long)linesA, (unsigned long long)linesB,
               (unsigned long long)planesA, (unsigned long long)planesB, (unsigned long long)spaces);
        fflush(stdout);
    }
    return 0;
}
