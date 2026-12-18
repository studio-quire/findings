// p15.cpp: independent checks of Zhao-Wu (arXiv 2611.03186v1) Proposition 15 (Table II, Appendix A Table IV) and of
// the part of Proposition 12 that Theorem 16 uses, on six-variable functions.
//
// Labels: the fifteen quadratic monomial masks in increasing order (3,5,6,...,48), label bit k <-> k-th mask, as in
// the paper's Appendix A. D_h(q) = nl1(h + q). A = {q: D = 15}, H = {q: D = 25}. Star(S, a, p) = {a + b : b in S,
// rank B_{a+b} = 2, p in im B_{a+b}}; its dimension is that of its XOR span.
//   p15 table                Wang's h6..h12 from the paper: |A|, |H|, min and max D, the source stars at Table IV's
//                            roots and points, the largest target star over all 2^15 roots and 63 points; h6 =
//                            cubic + point?
//   p15 classes FILE         Langevin's B-3-6-6.dat (classes mod RM(2,6)): for each odd class, nl2 and whether it is
//                            cubic + point; then the classes with nl2 = 15 and their (|A|,|H|,maxD) signatures.
// Rowen (Claude Opus 5.5), 2026-12-17.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <fstream>
#include <algorithm>
#include <intrin.h>
typedef uint64_t u64;

static u64 L6[64], Q6[32768];
static int qmask[15];
static unsigned char rk[32768];
static u64 img[32768];  // bit p set iff point p lies in the image of B_q

static inline int pc(u64 x) { return (int)__popcnt64(x); }

static int nl1(u64 g) {
    int best = 64;
    for (int u = 0; u < 64; u++) { int w = pc(g ^ L6[u]); if (64 - w < w) w = 64 - w; if (w < best) best = w; }
    return best;
}

static u64 mono(int m) { u64 t = 0; for (int y = 0; y < 64; y++) if ((y & m) == m) t |= 1ULL << y; return t; }

static void init() {
    for (int u = 0; u < 64; u++) { u64 t = 0; for (int y = 0; y < 64; y++) if (__popcnt(u & y) & 1) t |= 1ULL << y; L6[u] = t; }
    int k = 0;
    for (int m = 0; m < 64; m++) if (__popcnt(m) == 2) qmask[k++] = m;  // increasing order
    for (int q = 0; q < 32768; q++) {
        u64 t = 0;
        int rows[6] = {0};
        for (int b = 0; b < 15; b++) if (q >> b & 1) {
            t ^= mono(qmask[b]);
            int i = -1, j = -1;
            for (int v = 0; v < 6; v++) if (qmask[b] >> v & 1) { if (i < 0) i = v; else j = v; }
            rows[i] ^= 1 << j; rows[j] ^= 1 << i;
        }
        Q6[q] = t;
        // image = column space = row space (symmetric); rank by elimination; image as a set of points
        int r[6]; memcpy(r, rows, sizeof r);
        int rank = 0;
        for (int c = 0; c < 6; c++) {
            int p = -1;
            for (int i = rank; i < 6; i++) if (r[i] >> c & 1) { p = i; break; }
            if (p < 0) continue;
            std::swap(r[rank], r[p]);
            for (int i = 0; i < 6; i++) if (i != rank && (r[i] >> c & 1)) r[i] ^= r[rank];
            rank++;
        }
        rk[q] = (unsigned char)rank;
        u64 span = 1;  // point 0
        for (int i = 0; i < rank; i++) { u64 add = 0; for (int y = 0; y < 64; y++) if (span >> y & 1) add |= 1ULL << (y ^ r[i]); span |= add; }
        img[q] = span;
    }
}

static int spandim(const std::vector<int>& v) {
    int basis[15] = {0}, d = 0;
    for (int x : v) {
        for (int b = 14; b >= 0; b--) if (x >> b & 1) { if (basis[b]) x ^= basis[b]; else { basis[b] = x; d++; break; } }
    }
    return d;
}

static int degree(u64 tt) {
    // Moebius transform to the ANF; degree = max popcount of a monomial present
    u64 a = tt;
    for (int i = 0; i < 6; i++) {
        u64 m = 0;
        for (int y = 0; y < 64; y++) if (y >> i & 1) m |= 1ULL << y;
        a ^= (a & ~m) << (1 << i);
    }
    int d = -1;
    for (int y = 0; y < 64; y++) if (a >> y & 1) d = std::max(d, (int)__popcnt(y));
    return d;
}

static bool cubic_plus_point(u64 g) {
    for (int p = 0; p < 64; p++) if (degree(g ^ (1ULL << p)) <= 3) return true;
    return false;
}

// "x123456 + x126 + ..." with x1 = bit 0
static u64 parse_x(const std::string& s) {
    u64 t = 0;
    size_t i = 0;
    while ((i = s.find('x', i)) != std::string::npos) {
        int m = 0; i++;
        while (i < s.size() && s[i] >= '1' && s[i] <= '6') { m |= 1 << (s[i] - '1'); i++; }
        t ^= mono(m);
    }
    return t;
}

// "abc+acd+..." with a = bit 0
static u64 parse_letters(const std::string& s0) {
    std::string s = s0.substr(s0.find('=') + 1);
    u64 t = 0;
    size_t i = 0;
    while (i <= s.size()) {
        size_t j = s.find('+', i); if (j == std::string::npos) j = s.size();
        std::string term = s.substr(i, j - i); i = j + 1;
        if (term.empty()) continue;
        int m = 0;
        if (term != "0" && term != "1") for (char c : term) m |= 1 << (c - 'a');
        if (term == "0") continue;
        t ^= mono(m);
    }
    return t;
}

struct Prof { std::vector<unsigned char> D; int mn, mx, nA, nH; };
static Prof profile(u64 h) {
    Prof P; P.D.resize(32768); P.mn = 99; P.mx = 0; P.nA = P.nH = 0;
    for (int q = 0; q < 32768; q++) {
        int d = nl1(h ^ Q6[q]); P.D[q] = (unsigned char)d;
        P.mn = std::min(P.mn, d); P.mx = std::max(P.mx, d);
        if (d == 15) P.nA++;
        if (d == 25) P.nH++;
    }
    return P;
}

static std::vector<int> star(const Prof& P, int level, int a, int p) {
    std::vector<int> out;
    for (int r = 0; r < 32768; r++) if (rk[r] == 2 && (img[r] >> p & 1) && P.D[r ^ a] == level) out.push_back(r);
    return out;
}

int main(int argc, char** argv) {
    init();
    std::string mode = argc > 1 ? argv[1] : "table";
    if (mode == "table") {
        const char* hs[7] = {
            "x123456 + x126 + x135 + x234",
            "x123456 + x1234 + x126 + x145 + x235 + x45",
            "x123456 + x1234 + x135 + x146 + x235 + x236 + x245",
            "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x46",
            "x123456 + x1234 + x134 + x156 + x234 + x236 + x245 + x34 + x36 + x45",
            "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x236 + x245 + x35 + x45 + x46",
            "x123456 + x2345 + x1256 + x1346 + x124 + x125 + x235 + x345 + x126 + x346"};
        int root[7] = {-1, 1610, -1, 8194, 0, 0, 0}, pt[7] = {-1, 3, -1, 1, 2, 1, 2};
        // R_p lists
        std::vector<int> Rp[64];
        for (int r = 0; r < 32768; r++) if (rk[r] == 2) for (int p = 1; p < 64; p++) if (img[r] >> p & 1) Rp[p].push_back(r);
        printf("rank-2 labels per point: %zu (point 1)\n", Rp[1].size());
        for (int i = 0; i < 7; i++) {
            u64 h = parse_x(hs[i]);
            Prof P = profile(h);
            printf("h%d: weight %d, nl2 (min D) %d, max D %d, |A15| %d, |H25| %d", i + 6, pc(h), P.mn, P.mx, P.nA, P.nH);
            if (i == 0) printf(", cubic+point %s", cubic_plus_point(h) ? "yes" : "no");
            printf("\n");
            if (root[i] >= 0) {
                auto s = star(P, 15, root[i], pt[i]);
                printf("   source star root %d point %d: %zu labels, span dim %d:", root[i], pt[i], s.size(), spandim(s));
                for (size_t k = 0; k < s.size() && k < 12; k++) printf(" %d", s[k]);  // the star elements a + b
                printf("\n");
                int best = 0, ba = -1, bp = -1;
                for (int a = 0; a < 32768; a++) for (int p = 1; p < 64; p++) {
                    std::vector<int> v;
                    for (int r : Rp[p]) if (P.D[r ^ a] == 25) v.push_back(r);
                    if ((int)v.size() > best) {  // span dim <= size; only compute when it could beat best
                        int d = spandim(v);
                        if (d > best) { best = d; ba = a; bp = p; }
                    }
                }
                printf("   largest target star in the 25 layer: span dim %d (root %d, point %d)\n", best, ba, bp);
            }
        }
        return 0;
    }

    if (mode == "maxstar") {  // the largest star in a layer over all roots and points, for h7, h9..h12
        int level = atoi(argv[2]);
        const char* hs[5] = {
            "x123456 + x1234 + x126 + x145 + x235 + x45",
            "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x46",
            "x123456 + x1234 + x134 + x156 + x234 + x236 + x245 + x34 + x36 + x45",
            "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x236 + x245 + x35 + x45 + x46",
            "x123456 + x2345 + x1256 + x1346 + x124 + x125 + x235 + x345 + x126 + x346"};
        int names[5] = {7, 9, 10, 11, 12};
        std::vector<int> Rp[64];
        for (int r = 0; r < 32768; r++) if (rk[r] == 2) for (int p = 1; p < 64; p++) if (img[r] >> p & 1) Rp[p].push_back(r);
        for (int i = 0; i < 5; i++) {
            Prof P = profile(parse_x(hs[i]));
            int best = 0, ba = -1, bp = -1;
            long long hist[16] = {0};
            for (int a = 0; a < 32768; a++) for (int p = 1; p < 64; p++) {
                std::vector<int> v;
                for (int r : Rp[p]) if (P.D[r ^ a] == level) v.push_back(r);
                int d = spandim(v);
                hist[d]++;
                if (d > best) { best = d; ba = a; bp = p; }
            }
            printf("h%d level %d: largest star span dim %d (root %d, point %d); stars by dim:", names[i], level, best, ba, bp);
            for (int d = 0; d < 16; d++) if (hist[d]) printf(" %d:%lld", d, hist[d]);
            printf("\n");
            fflush(stdout);
        }
        return 0;
    }

    if (mode == "variants") {  // what reading of 'target span' gives Table II's 4,3,3,3,3?
        const char* hs[5] = {
            "x123456 + x1234 + x126 + x145 + x235 + x45",
            "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x46",
            "x123456 + x1234 + x134 + x156 + x234 + x236 + x245 + x34 + x36 + x45",
            "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x236 + x245 + x35 + x45 + x46",
            "x123456 + x2345 + x1256 + x1346 + x124 + x125 + x235 + x345 + x126 + x346"};
        int names[5] = {7, 9, 10, 11, 12};
        std::vector<int> Rp[64];
        for (int r = 0; r < 32768; r++) if (rk[r] == 2) for (int p = 1; p < 64; p++) if (img[r] >> p & 1) Rp[p].push_back(r);
        for (int i = 0; i < 5; i++) {
            Prof P = profile(parse_x(hs[i]));
            int lin_all = 0, lin_root0 = 0, lin_rootH = 0, lin_rootA = 0, aff_all = 0, bspan_all = 0;
            for (int a = 0; a < 32768; a++) for (int p = 1; p < 64; p++) {
                std::vector<int> v, d, bs;
                for (int r : Rp[p]) if (P.D[r ^ a] == 25) v.push_back(r);
                if (v.empty()) continue;
                int l = spandim(v);
                for (size_t k = 1; k < v.size(); k++) d.push_back(v[k] ^ v[0]);
                for (int r : v) bs.push_back(r ^ a);
                int af = spandim(d), bsd = spandim(bs);
                lin_all = std::max(lin_all, l); aff_all = std::max(aff_all, af); bspan_all = std::max(bspan_all, bsd);
                if (a == 0) lin_root0 = std::max(lin_root0, l);
                if (P.D[a] == 25) lin_rootH = std::max(lin_rootH, l);
                if (P.D[a] == 15) lin_rootA = std::max(lin_rootA, l);
            }
            printf("h%d 25-layer: linear span, all roots %d | root 0 only %d | roots in H %d | roots in A %d | affine dim %d | span of the b's %d\n",
                   names[i], lin_all, lin_root0, lin_rootH, lin_rootA, aff_all, bspan_all);
            fflush(stdout);
        }
        return 0;
    }
    if (mode == "classes") {
        std::ifstream in(argv[2]);
        std::string line;
        int n = 0, odd = 0, odd_cp = 0, bad = 0;
        std::vector<std::string> fifteen;
        while (std::getline(in, line)) {
            while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();
            if (line.rfind("hdr=", 0) != 0) continue;
            n++;
            u64 g = parse_letters(line);
            if (!(pc(g) & 1)) continue;
            odd++;
            Prof P = profile(g);
            bool cp = cubic_plus_point(g);
            if (cp) odd_cp++;
            if (!cp && P.mn > 15) { bad++; printf("COUNTEREXAMPLE to the Prop 12 consequence: %s nl2 %d\n", line.c_str(), P.mn); }
            if (P.mn == 15) {
                char buf[128];
                snprintf(buf, sizeof buf, "nl2 15: |A15| %d |H25| %d maxD %d cubic+point %s", P.nA, P.nH, P.mx, cp ? "yes" : "no");
                fifteen.push_back(buf);
            }
            if (P.mn >= 17) printf("odd class with nl2 %d: cubic+point %s\n", P.mn, cp ? "yes" : "no");
        }
        printf("%d classes, %d odd, %d of them cubic+point; %d odd non-cubic+point classes with nl2 > 15\n", n, odd, odd_cp, bad);
        std::sort(fifteen.begin(), fifteen.end());
        printf("%zu odd classes with nl2 = 15:\n", fifteen.size());
        for (auto& s : fifteen) printf("   %s\n", s.c_str());
        return 0;
    }
    return 2;
}
