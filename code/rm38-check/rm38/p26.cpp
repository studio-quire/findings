// p26.cpp: an independent check of Zhao-Wu (arXiv 2611.03186v1) Proposition 26: for each of the eight odd
// 7-variable representatives with nonzero centred covariance, nl2(O + c) <= 37 for every cubic c (mod quadratics).
//
// A cubic modulo quadratics on 7 variables is c(y,t) = P(y) + t*s(y), P in H3(6) (2^20), s in H2(6) (2^15), t the
// last variable (g, bit 6). A quadratic on 7 variables has one homogeneous label q on both slices and free affine
// tails, so nl2(O + c) = min_q A(q) + B(q ^ s) with A(q) = nl1(f0 + P + q), B(r) = nl1(f1 + P + r) on the slices
// f0 = O(.,0), f1 = O(.,1). Every P and every s is checked; no symmetry is used.
//
//   p26 check REPS OUTDIR JOB NJOBS    tasks (rep, chunk of 2^14 P) with task % NJOBS == JOB; one result file per task
//   p26 brute REPS REP PIDX S          nl2 of O + c both by the slice formula (exact min) and by all 2^21 labels of
//                                      7-variable quadratics with all 256 affine tails (a separate computation)
//   p26 bruteanf ANF PIDX S            the same for an ANF given on the command line (controls)
//   p26 checkanf ANF PIDX              the <= 37 test over all s for one P, for an ANF on the command line (controls)
// Rowen (Claude Opus 5.5), 2026-12-17.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <fstream>
#include <chrono>
#include <intrin.h>
typedef uint64_t u64;

static u64 L6[64], Q6[32768], C6[20];
static int bound = 37;

static inline int pc(u64 x) { return (int)__popcnt64(x); }

static int nl1_6(u64 g) {
    int best = 64;
    for (int u = 0; u < 64; u++) {
        int w = pc(g ^ L6[u]);
        if (64 - w < w) w = 64 - w;
        if (w < best) best = w;
    }
    return best;
}

static void init6() {
    for (int u = 0; u < 64; u++) {
        u64 t = 0;
        for (int y = 0; y < 64; y++) if (__popcnt(u & y) & 1) t |= 1ULL << y;
        L6[u] = t;
    }
    int k = 0;
    u64 P2[15];
    for (int i = 0; i < 6; i++) for (int j = i + 1; j < 6; j++) {
        u64 t = 0;
        for (int y = 0; y < 64; y++) if ((y >> i & 1) && (y >> j & 1)) t |= 1ULL << y;
        P2[k++] = t;
    }
    for (int q = 0; q < 32768; q++) {
        u64 t = 0;
        for (int b = 0; b < 15; b++) if (q >> b & 1) t ^= P2[b];
        Q6[q] = t;
    }
    k = 0;
    for (int i = 0; i < 6; i++) for (int j = i + 1; j < 6; j++) for (int l = j + 1; l < 6; l++) {
        u64 t = 0;
        for (int y = 0; y < 64; y++) if ((y >> i & 1) && (y >> j & 1) && (y >> l & 1)) t |= 1ULL << y;
        C6[k++] = t;
    }
}

static u64 cubic6(int pidx) {
    u64 t = 0;
    for (int b = 0; b < 20; b++) if (pidx >> b & 1) t ^= C6[b];
    return t;
}

// ANF over letters a..g = bits 0..6; returns the two slices (t = bit 6).
static bool parse_anf(const std::string& s, u64& f0, u64& f1) {
    f0 = f1 = 0;
    size_t i = 0;
    std::string a = s;
    size_t eq = a.find('=');
    if (eq != std::string::npos) a = a.substr(eq + 1);
    while (i <= a.size()) {
        size_t j = a.find('+', i);
        if (j == std::string::npos) j = a.size();
        std::string term = a.substr(i, j - i);
        i = j + 1;
        if (term.empty()) continue;
        int m = 0;
        if (term != "1") for (char ch : term) {
            if (ch < 'a' || ch > 'g') return false;
            m |= 1 << (ch - 'a');
        }
        for (int x = 0; x < 128; x++) if ((x & m) == m) {
            if (x < 64) f0 ^= 1ULL << x; else f1 ^= 1ULL << (x - 64);
        }
    }
    return true;
}

struct Fibre {
    unsigned char A[32768], B[32768];
    unsigned short order[32768];
    int Bmin;
    void build(u64 g0, u64 g1) {
        int cnt[65] = {0};
        Bmin = 64;
        for (int q = 0; q < 32768; q++) {
            A[q] = (unsigned char)nl1_6(g0 ^ Q6[q]);
            B[q] = (unsigned char)nl1_6(g1 ^ Q6[q]);
            cnt[A[q]]++;
            if (B[q] < Bmin) Bmin = B[q];
        }
        int start[65], acc = 0;
        for (int v = 0; v < 65; v++) { start[v] = acc; acc += cnt[v]; }
        for (int q = 0; q < 32768; q++) order[start[A[q]]++] = (unsigned short)q;
    }
    // first sum <= bound found scanning q by increasing A, or 0 if none; probes counted
    int test(int s, long long& probes) const {
        for (int k = 0; k < 32768; k++) {
            int q = order[k], a = A[q];
            if (a + Bmin > bound) return 0;
            probes++;
            int v = a + B[q ^ s];
            if (v <= bound) return v;
        }
        return 0;
    }
    int exact(int s) const {
        int best = 1 << 30;
        for (int k = 0; k < 32768; k++) {
            int q = order[k], a = A[q];
            if (a + Bmin >= best) break;
            int v = a + B[q ^ s];
            if (v < best) best = v;
        }
        return best;
    }
};

static std::vector<std::string> read_reps(const char* fn) {
    std::vector<std::string> r;
    std::ifstream in(fn);
    std::string line;
    while (std::getline(in, line)) {
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n' || line.back() == ' ')) line.pop_back();
        if (!line.empty()) r.push_back(line);
    }
    return r;
}

// nl2 of a 7-variable function by brute force: all 2^21 homogeneous quadratic labels, all 128 linear functions and
// both constants; a computation that shares nothing with the slice formula but the truth table.
static int nl2_7_brute(u64 lo, u64 hi) {
    static u64 L7lo[128], L7hi[128], P7lo[21], P7hi[21];
    static bool done = false;
    if (!done) {
        for (int u = 0; u < 128; u++) {
            L7lo[u] = L7hi[u] = 0;
            for (int x = 0; x < 128; x++) if (__popcnt(u & x) & 1) {
                if (x < 64) L7lo[u] |= 1ULL << x; else L7hi[u] |= 1ULL << (x - 64);
            }
        }
        int k = 0;
        for (int i = 0; i < 7; i++) for (int j = i + 1; j < 7; j++) {
            P7lo[k] = P7hi[k] = 0;
            for (int x = 0; x < 128; x++) if ((x >> i & 1) && (x >> j & 1)) {
                if (x < 64) P7lo[k] |= 1ULL << x; else P7hi[k] |= 1ULL << (x - 64);
            }
            k++;
        }
        done = true;
    }
    int best = 128;
    u64 qlo = 0, qhi = 0;
    for (unsigned g = 0; g < (1u << 21); g++) {
        if (g) {  // Gray code: flip the label monomial of the lowest set bit of g
            unsigned long b;
            _BitScanForward(&b, g);
            qlo ^= P7lo[b]; qhi ^= P7hi[b];
        }
        u64 flo = lo ^ qlo, fhi = hi ^ qhi;
        for (int u = 0; u < 128; u++) {
            int w = pc(flo ^ L7lo[u]) + pc(fhi ^ L7hi[u]);
            if (128 - w < w) w = 128 - w;
            if (w < best) best = w;
        }
    }
    return best;
}

static int do_brute(u64 f0, u64 f1, int pidx, int s) {
    u64 P = cubic6(pidx);
    Fibre* F = new Fibre;
    F->build(f0 ^ P, f1 ^ P);
    int ex = F->exact(s);
    delete F;
    int br = nl2_7_brute(f0 ^ P, f1 ^ P ^ Q6[s]);
    printf("P=%d s=%d slice-formula=%d brute-force=%d %s\n", pidx, s, ex, br, ex == br ? "agree" : "DISAGREE");
    return ex == br ? 0 : 1;
}

int main(int argc, char** argv) {
    init6();
    if (argc < 2) { fprintf(stderr, "usage: see the header\n"); return 2; }
    std::string mode = argv[1];
    if (mode == "brute" || mode == "bruteanf") {
        u64 f0, f1;
        int pidx, s;
        if (mode == "brute") {
            auto reps = read_reps(argv[2]);
            int r = atoi(argv[3]);
            if (!parse_anf(reps.at(r), f0, f1)) return 2;
            pidx = atoi(argv[4]); s = atoi(argv[5]);
        } else {
            if (!parse_anf(argv[2], f0, f1)) return 2;
            pidx = atoi(argv[3]); s = atoi(argv[4]);
        }
        return do_brute(f0, f1, pidx, s);
    }
    if (mode == "checkanf") {
        u64 f0, f1;
        if (!parse_anf(argv[2], f0, f1)) return 2;
        int pidx = atoi(argv[3]);
        u64 P = cubic6(pidx);
        Fibre* F = new Fibre;
        F->build(f0 ^ P, f1 ^ P);
        long long probes = 0;
        int fails = 0, first = -1;
        for (int s = 0; s < 32768; s++) if (!F->test(s, probes)) { if (first < 0) first = s; fails++; }
        printf("P=%d: %d of 32768 s fail the <= %d test (first %d); probes %lld\n", pidx, fails, bound, first, probes);
        delete F;
        return 0;
    }
    if (mode == "check") {
        auto reps = read_reps(argv[2]);
        std::string out = argv[3];
        int job = atoi(argv[4]), njobs = atoi(argv[5]);
        const int CH = 1 << 14, NCH = (1 << 20) / CH;
        Fibre* F = new Fibre;
        for (int task = 0; task < (int)reps.size() * NCH; task++) {
            if (task % njobs != job) continue;
            int r = task / NCH, ch = task % NCH;
            char fn[512];
            snprintf(fn, sizeof fn, "%s/rep%d-chunk%02d.txt", out.c_str(), r, ch);
            if (FILE* e = fopen(fn, "r")) { fclose(e); continue; }
            u64 f0, f1;
            if (!parse_anf(reps[r], f0, f1)) { fprintf(stderr, "bad anf %d\n", r); return 2; }
            auto t0 = std::chrono::steady_clock::now();
            long long probes = 0, fails = 0;
            int hist[129] = {0};
            std::string failures;
            for (int pidx = ch * CH; pidx < (ch + 1) * CH; pidx++) {
                u64 P = cubic6(pidx);
                F->build(f0 ^ P, f1 ^ P);
                for (int s = 0; s < 32768; s++) {
                    int v = F->test(s, probes);
                    if (v) hist[v]++;
                    else {
                        fails++;
                        if (fails <= 20) failures += " " + std::to_string(pidx) + ":" + std::to_string(s);
                    }
                }
            }
            double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            std::string tmp = std::string(fn) + ".tmp";
            FILE* o = fopen(tmp.c_str(), "w");
            fprintf(o, "rep %d chunk %d P %d..%d pairs %lld fails %lld probes %lld sec %.1f\nfound-sum histogram:",
                    r, ch, ch * CH, (ch + 1) * CH - 1, (long long)CH * 32768, fails, probes, sec);
            for (int v = 0; v <= 128; v++) if (hist[v]) fprintf(o, " %d:%d", v, hist[v]);
            fprintf(o, "\nfirst failures (P:s):%s\n", failures.c_str());
            fclose(o);
            if (rename(tmp.c_str(), fn) != 0) { remove(fn); rename(tmp.c_str(), fn); }
            printf("rep %d chunk %d fails %lld sec %.1f\n", r, ch, fails, sec);
            fflush(stdout);
        }
        delete F;
        printf("done job %d of %d\n", job, njobs);
        return 0;
    }
    fprintf(stderr, "unknown mode\n");
    return 2;
}
