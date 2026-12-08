// scan_luts: rank type of every function in lists of 8-bit lookup tables, with exact checks that each is
// quadratic and APN. Written to test the r >= 3 classification against lists it was not made from: Bellini's
// class database (github.com/peacker/quadratic-apn-classes-n8-n10, n8/luts/XX.tsv: 'key<TAB>v0,v1,...,v255' after a
// header line) and Langevin's data file (lines 'TT= v0 v1 ... v255').
// Shares no code with the searches or the review. Rowen (Claude Opus 5.5), 2026-12-07.
//
// Usage: scan_luts [--rare-only] <out> <in> [<in> ...]        ('-' reads stdin)
//   out: one line per function, '<key> r2 <n> r4 <n> r6 <n> r8 <n> apn <0/1> quad <0/1>' (r_k = components of
//        rank k), followed by ' lut <512 hex digits>' when the function has r4 >= 3 or r2 >= 1.
//        With --rare-only, only the functions with r4 >= 2 or r2 >= 1, and any that is not quadratic or not APN.
//        A line without a key gets 'L<line number in its input>'.
//   stdout: per rank type (r2, r4) the number of functions; totals; anything not quadratic, not APN or unreadable.
// Lines are read in batches, so a list of any length fits in memory.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <intrin.h>
#include <omp.h>

struct Res { int r2, r4, r6, r8, r0, apn, quad, bad; unsigned char F[256]; };

static int rank8(uint8_t* m) {            // rank of 8 rows of 8 bits over GF(2); destroys m
    int rk = 0;
    for (int col = 0; col < 8; col++) {
        int p = -1;
        for (int i = rk; i < 8; i++) if (m[i] >> col & 1) { p = i; break; }
        if (p < 0) continue;
        uint8_t t = m[p]; m[p] = m[rk]; m[rk] = t;
        for (int i = 0; i < 8; i++) if (i != rk && (m[i] >> col & 1)) m[i] ^= m[rk];
        rk++;
    }
    return rk;
}

// 'key<TAB>values' or 'TT= values'; values separated by commas or blanks
static bool parse(const std::string& line, long long lineno, std::string& key, unsigned* F) {
    const char* p;
    size_t tab = line.find('\t');
    if (line.compare(0, 3, "TT=") == 0) { key = "L" + std::to_string(lineno); p = line.c_str() + 3; }
    else if (tab != std::string::npos) { key = line.substr(0, tab); p = line.c_str() + tab + 1; }
    else return false;
    for (int i = 0; i < 256; i++) {
        while (*p == ' ' || *p == ',' || *p == '\t') p++;
        if (*p < '0' || *p > '9') return false;
        char* e; long v = strtol(p, &e, 10);
        if (v < 0 || v > 255) return false;
        F[i] = (unsigned)v; p = e;
    }
    while (*p == ' ' || *p == ',' || *p == '\r' || *p == '\n' || *p == '\t') p++;
    return *p == 0;
}

static void scan(const unsigned* F, Res& r) {
    memset(&r, 0, sizeof r);
    for (int i = 0; i < 256; i++) r.F[i] = (unsigned char)F[i];
    unsigned c = F[0], lin[8], d[8][8];
    for (int i = 0; i < 8; i++) lin[i] = F[1u << i] ^ c;
    for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++)
        d[i][j] = (i == j) ? 0 : (F[(1u << i) ^ (1u << j)] ^ F[1u << i] ^ F[1u << j] ^ c);
    // quadratic: F(x) = c + sum_i x_i lin_i + sum_{i<j} x_i x_j d_ij for every x
    r.quad = 1;
    for (unsigned x = 0; x < 256 && r.quad; x++) {
        unsigned y = c;
        for (int i = 0; i < 8; i++) if (x >> i & 1) {
            y ^= lin[i];
            for (int j = i + 1; j < 8; j++) if (x >> j & 1) y ^= d[i][j];
        }
        if (y != F[x]) r.quad = 0;
    }
    // components: B_b(e_i, e_j) = b . d_ij
    for (unsigned b = 1; b < 256; b++) {
        uint8_t m[8];
        for (int i = 0; i < 8; i++) {
            uint8_t row = 0;
            for (int j = 0; j < 8; j++) row |= (uint8_t)((__popcnt(b & d[i][j]) & 1) << j);
            m[i] = row;
        }
        int rk = rank8(m);
        if (rk == 8) r.r8++; else if (rk == 6) r.r6++; else if (rk == 4) r.r4++; else if (rk == 2) r.r2++; else r.r0++;
    }
    // APN: for every a != 0 the map x -> B(a, x) (as a vector over the components) has rank 7
    r.apn = 1;
    for (unsigned a = 1; a < 256 && r.apn; a++) {
        uint8_t m[8];
        for (int j = 0; j < 8; j++) {
            unsigned v = 0;
            for (int i = 0; i < 8; i++) if (a >> i & 1) v ^= d[i][j];
            m[j] = (uint8_t)v;
        }
        if (rank8(m) != 7) r.apn = 0;
    }
}

static bool getline_file(FILE* f, std::string& s) {
    s.clear();
    char buf[4096];
    while (fgets(buf, sizeof buf, f)) {
        s += buf;
        if (!s.empty() && s.back() == '\n') { s.pop_back(); if (!s.empty() && s.back() == '\r') s.pop_back(); return true; }
    }
    return !s.empty();
}

int main(int argc, char** argv) {
    int arg = 1; bool rareOnly = false;
    if (arg < argc && strcmp(argv[arg], "--rare-only") == 0) { rareOnly = true; arg++; }
    if (argc - arg < 2) { fprintf(stderr, "usage: scan_luts [--rare-only] <out> <in> [<in> ...]\n"); return 2; }
    FILE* out = fopen(argv[arg], "w");
    if (!out) { fprintf(stderr, "cannot write %s\n", argv[arg]); return 2; }
    arg++;
    std::map<std::pair<int, int>, long long> types;
    long long total = 0, bad = 0, notquad = 0, notapn = 0, headers = 0; int files = 0;
    const size_t BATCH = 65536;
    for (int f = arg; f < argc; f++) {
        FILE* in = strcmp(argv[f], "-") == 0 ? stdin : fopen(argv[f], "r");
        if (!in) { fprintf(stderr, "cannot read %s\n", argv[f]); return 2; }
        files++;
        long long lineno = 0; bool more = true;
        std::vector<std::string> lines; std::vector<long long> nums; std::vector<Res> res; std::vector<std::string> keys;
        while (more) {
            lines.clear(); nums.clear(); std::string s;
            while (lines.size() < BATCH) {
                if (!getline_file(in, s)) { more = false; break; }
                lineno++;
                if (s.empty()) continue;
                if (lineno == 1 && s.compare(0, 4, "inv\t") == 0) { headers++; continue; }
                lines.push_back(s); nums.push_back(lineno);
            }
            long long n = (long long)lines.size();
            res.resize(n); keys.assign(n, std::string());
            #pragma omp parallel for schedule(dynamic, 256)
            for (long long i = 0; i < n; i++) {
                unsigned F[256];
                if (!parse(lines[i], nums[i], keys[i], F)) { memset(&res[i], 0, sizeof(Res)); res[i].bad = 1; continue; }
                scan(F, res[i]);
            }
            for (long long i = 0; i < n; i++) {
                total++;
                if (res[i].bad) { bad++; printf("BAD LINE %s:%lld\n", argv[f], nums[i]); continue; }
                const Res& r = res[i];
                bool rare = r.r4 >= 3 || r.r2 >= 1, odd = !r.quad || !r.apn || r.r0;
                if (!rareOnly || r.r4 >= 2 || rare || odd) {
                    fprintf(out, "%s r2 %d r4 %d r6 %d r8 %d apn %d quad %d", keys[i].c_str(), r.r2, r.r4, r.r6, r.r8, r.apn, r.quad);
                    if (rare) { fprintf(out, " lut "); for (int k = 0; k < 256; k++) fprintf(out, "%02x", r.F[k]); }
                    fprintf(out, "\n");
                }
                if (!r.quad) { notquad++; printf("NOT QUADRATIC %s\n", keys[i].c_str()); }
                if (!r.apn || r.r0) { notapn++; printf("NOT APN %s\n", keys[i].c_str()); }
                types[{r.r2, r.r4}]++;
                if (rare) printf("RARE %s r2 %d r4 %d r6 %d r8 %d\n", keys[i].c_str(), r.r2, r.r4, r.r6, r.r8);
            }
        }
        if (in != stdin) fclose(in);
    }
    fclose(out);
    printf("files %d headers %lld functions %lld bad %lld not-quadratic %lld not-APN %lld\n", files, headers, total, bad, notquad, notapn);
    for (auto& kv : types) printf("type r2 %d r4 %d : %lld\n", kv.first.first, kv.first.second, kv.second);
    return 0;
}
