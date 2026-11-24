// t64_each: per-invariant weighted counts of t64_solve's orbit output, for the mass formula class by class.
// Reads the S file and its basis file line by line together; a line's weight is the orbit size of its level-1 code
// (the S line's second code), given as code:size arguments from the orbit run's log. The invariant and its hash are
// classify8's (apn/classify8.cpp: ortho-derivative's differential spectrum and extended Walsh spectrum, FNV-1a of the
// string), so hashes join with classify8's out file.
// Usage: t64_each <S file> <basis file> code:size ...   prints '<hash> <solutions> <weighted>' per invariant.
// Rowen (Claude Opus 5.5), 2026-11-24.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <array>
#include <omp.h>
typedef uint64_t u64; typedef uint32_t u32;

static int KI[28], KJ[28];

static void lut(const u32* basis, unsigned* F) {
    for (unsigned x = 0; x < 256; x++) {
        unsigned y = 0;
        for (int s = 0; s < 8; s++) {
            int v = 0;
            for (int k = 0; k < 28; k++) if (basis[s] >> k & 1) v ^= (x >> KI[k] & 1) & (x >> KJ[k] & 1);
            y |= (unsigned)v << s;
        }
        F[x] = y;
    }
}

static bool ortho(const unsigned* F, unsigned* pi) {
    pi[0] = 0;
    for (unsigned a = 1; a < 256; a++) {
        unsigned d[8]; for (int j = 0; j < 8; j++) { unsigned x = 1u << j; d[j] = F[x ^ a] ^ F[x] ^ F[a] ^ F[0]; }
        unsigned found = 0; int n = 0;
        for (unsigned c = 1; c < 256; c++) { bool ok = true; for (int j = 0; j < 8 && ok; j++) if (__popcnt(c & d[j]) & 1) ok = false; if (ok) { found = c; n++; } }
        if (n != 1) return false;
        pi[a] = found;
    }
    return true;
}

static u64 fnv(u64 h, u64 v) { for (int i = 0; i < 8; i++) { h ^= (v >> (8 * i)) & 0xFF; h *= 0x100000001B3ull; } return h; }

static std::string invariant(const unsigned* pi) {
    std::map<int, int> ds; static thread_local int cnt[256];
    for (unsigned a = 1; a < 256; a++) {
        memset(cnt, 0, sizeof cnt);
        for (unsigned x = 0; x < 256; x++) cnt[pi[x] ^ pi[x ^ a]]++;
        for (int b = 0; b < 256; b++) ds[cnt[b]]++;
    }
    std::map<int, int> ws; int w[256];
    for (unsigned v = 1; v < 256; v++) {
        for (unsigned x = 0; x < 256; x++) w[x] = (__popcnt(v & pi[x]) & 1) ? -1 : 1;
        for (int h = 1; h < 256; h <<= 1) for (int i = 0; i < 256; i += 2 * h) for (int j = i; j < i + h; j++) { int a = w[j], b = w[j + h]; w[j] = a + b; w[j + h] = a - b; }
        for (int u = 0; u < 256; u++) ws[abs(w[u])]++;
    }
    std::string s = "D";
    for (auto& kv : ds) s += " " + std::to_string(kv.first) + ":" + std::to_string(kv.second);
    s += " W";
    for (auto& kv : ws) s += " " + std::to_string(kv.first) + ":" + std::to_string(kv.second);
    return s;
}

int main(int argc, char** argv) {
    { int k = 0; for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { KI[k] = i; KJ[k] = j; k++; } }
    if (argc < 4) { fprintf(stderr, "usage: t64_each <S file> <basis file> code:size ...\n"); return 2; }
    std::map<u32, long long> wt;
    for (int a = 3; a < argc; a++) { u32 c; long long s; if (sscanf(argv[a], "%x:%lld", &c, &s) != 2) { fprintf(stderr, "bad %s\n", argv[a]); return 2; } wt[c] = s; }
    FILE* fs = fopen(argv[1], "r"); FILE* fb = fopen(argv[2], "r");
    if (!fs || !fb) { fprintf(stderr, "can't open inputs\n"); return 1; }
    std::map<u64, std::pair<long long, long long>> per; long long nl = 0, bad = 0;
    const size_t BATCH = 1 << 16; char ls[512], lb[512];
    std::vector<std::array<u32, 8>> bs; std::vector<long long> w; bs.reserve(BATCH); w.reserve(BATCH);
    auto flush = [&]() {
        size_t n = bs.size(); std::vector<u64> h(n); std::vector<char> ok(n);
        #pragma omp parallel for schedule(dynamic, 16)
        for (long i = 0; i < (long)n; i++) {
            unsigned F[256], pi[256]; lut(bs[i].data(), F);
            ok[i] = ortho(F, pi); if (!ok[i]) continue;
            std::string s = invariant(pi); u64 hh = 0xCBF29CE484222325ull; for (char c : s) hh = fnv(hh, (unsigned char)c); h[i] = hh;
        }
        for (size_t i = 0; i < n; i++) { if (!ok[i]) { bad++; continue; } auto& p = per[h[i]]; p.first++; p.second += w[i]; }
        bs.clear(); w.clear();
    };
    while (fgets(ls, sizeof ls, fs)) {
        if (!fgets(lb, sizeof lb, fb)) { fprintf(stderr, "basis file shorter than S file\n"); return 1; }
        nl++;
        u32 s0, s1; if (sscanf(ls, "S %x %x", &s0, &s1) != 2) { fprintf(stderr, "bad S line %lld\n", nl); return 1; }
        auto it = wt.find(s1); if (it == wt.end()) { fprintf(stderr, "no weight for level-1 code %07x (line %lld)\n", s1, nl); return 1; }
        std::array<u32, 8> b; char* p = strstr(lb, "basis");
        if (!p || sscanf(p + 5, "%x %x %x %x %x %x %x %x", &b[0], &b[1], &b[2], &b[3], &b[4], &b[5], &b[6], &b[7]) != 8) { fprintf(stderr, "bad basis line %lld\n", nl); return 1; }
        bs.push_back(b); w.push_back(it->second);
        if (bs.size() == BATCH) flush();
    }
    flush();
    long long tw = 0;
    for (auto& kv : per) { printf("%016llx %lld %lld\n", (unsigned long long)kv.first, kv.second.first, kv.second.second); tw += kv.second.second; }
    printf("lines %lld, not APN %lld, invariants %zu, weighted total %lld\n", nl, bad, per.size(), tw);
    return 0;
}
