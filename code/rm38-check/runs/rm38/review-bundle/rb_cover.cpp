// rb_cover.cpp: reviewer's own covering-radius checker for RM(3,7) restricted to a point set S (Fable 5.2, 2026-12-17).
// stdin: lines "TAG n p1 .. pn" (points of GF(2)^7 as integers). For each: the dual of C_S as the linear dependencies
// among the points' 64-bit evaluation vectors (all monomials of degree <= 3), then a level-by-level search over all
// 2^d syndromes with bitsets. stdout: "TAG n d all|PARTIAL c0 c1 ..." (c_j = syndromes whose least number of columns
// is j). No code shared with rm38/.
#include <cstdio>
#include <cstdint>
#include <vector>
#include <string>
#include <sstream>
#include <iostream>
#include <intrin.h>
typedef uint64_t u64;
struct Dep { u64 lo, hi; };  // a subset of the (at most 128) listed points
int main() {
    std::vector<int> mons;
    for (int m = 0; m < 128; m++) if (__popcnt(m) <= 3) mons.push_back(m);
    std::string line;
    while (std::getline(std::cin, line)) {
        std::istringstream ss(line);
        std::string tag; int n;
        if (!(ss >> tag >> n)) continue;
        std::vector<int> pts(n);
        for (int& p : pts) ss >> p;
        // evaluation vector of each point; incremental basis with the combination that produced each basis vector
        std::vector<u64> bvec; std::vector<Dep> bcomb; std::vector<int> blead;
        std::vector<Dep> deps;
        for (int j = 0; j < n; j++) {
            u64 v = 0;
            for (int k = 0; k < 64; k++) if ((pts[j] & mons[k]) == mons[k]) v |= 1ULL << k;
            Dep c = {0, 0};
            if (j < 64) c.lo = 1ULL << j; else c.hi = 1ULL << (j - 64);
            for (size_t i = 0; i < bvec.size(); i++) if (v >> blead[i] & 1) { v ^= bvec[i]; c.lo ^= bcomb[i].lo; c.hi ^= bcomb[i].hi; }
            if (v) { unsigned long b; _BitScanForward64(&b, v); bvec.push_back(v); bcomb.push_back(c); blead.push_back((int)b); }
            else deps.push_back(c);
        }
        int d = (int)deps.size();
        if (d > 30) { printf("%s %d %d TOO-LARGE\n", tag.c_str(), n, d); continue; }
        // check every dependency against every monomial directly
        bool okdep = true;
        for (auto& c : deps) for (int m : mons) {
            int s = 0;
            for (int j = 0; j < n; j++) if (((j < 64 ? c.lo >> j : c.hi >> (j - 64)) & 1) && (pts[j] & m) == m) s ^= 1;
            if (s) okdep = false;
        }
        if (!okdep || d != n - (int)bvec.size()) { printf("%s %d %d DUAL-ERROR\n", tag.c_str(), n, d); continue; }
        std::vector<uint32_t> col(n, 0);
        for (int i = 0; i < d; i++) for (int j = 0; j < n; j++) if ((j < 64 ? deps[i].lo >> j : deps[i].hi >> (j - 64)) & 1) col[j] |= 1u << i;
        size_t N = (size_t)1 << d, W = (N + 63) / 64;
        std::vector<u64> seen(W, 0), cur(W, 0), nxt(W, 0);
        seen[0] = cur[0] = 1;
        std::vector<long long> counts(1, 1);
        long long total = 1;
        for (;;) {
            long long found = 0;
            for (size_t w = 0; w < W; w++) {
                u64 bits = cur[w];
                while (bits) {
                    unsigned long b; _BitScanForward64(&b, bits); bits &= bits - 1;
                    size_t s = w * 64 + b;
                    for (uint32_t h : col) {
                        size_t t = s ^ h;
                        u64 mask = 1ULL << (t & 63);
                        if (!(seen[t >> 6] & mask)) { seen[t >> 6] |= mask; nxt[t >> 6] |= mask; found++; }
                    }
                }
            }
            if (!found) break;
            counts.push_back(found); total += found;
            cur.swap(nxt);
            std::fill(nxt.begin(), nxt.end(), 0);
        }
        printf("%s %d %d %s", tag.c_str(), n, d, total == (long long)N ? "all" : "PARTIAL");
        for (long long c : counts) printf(" %lld", c);
        printf("\n");
        fflush(stdout);
    }
    return 0;
}
