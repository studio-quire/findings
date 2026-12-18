// p8v.cpp: a second, separately written verifier for p8's Proposition 8 certificates (Zhao-Wu, arXiv 2611.03186v1).
// It shares no code with p8.cpp. From a certificate line "cert IDX ordinary w W d D rho R ... b ANF" and the class
// file it rebuilds everything: g from its ANF (by its own parser and Moebius transform), b (checked to have degree
// <= 2), q = g + b and its weight, Z = {q = 0}, a parity-check matrix of C_Z = RM(3,7)|Z taken as the kernel of the
// 64 x |Z| generator matrix (no use of self-duality), and then an explicit breadth-first search over all 2^d
// syndromes in a byte array, giving the exact covering radius and the number of syndromes first reached at each level.
//
//   p8v CLASSES CERTFILE [MOD REM [OUTFILE]]   verify the ordinary certificates in CERTFILE (only those with
//                                    index % MOD == REM); with OUTFILE, results are appended there and indices
//                                    already in it are skipped, so a killed job resumes
// Output per certificate: "ok IDX w d rho levels..." or "BAD IDX reason". Rowen (Claude Opus 5.5), 2026-12-17.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>

typedef unsigned char byte;

// a function on GF(2)^7 as 128 bytes; point index x, variable letter 'a' + i is bit i of x
struct Fn { byte v[128]; };

// ANF coefficients (one per monomial mask) -> values, by the Moebius transform
static Fn from_anf(const byte* coef) {
    Fn f;
    for (int x = 0; x < 128; x++) f.v[x] = coef[x];
    for (int i = 0; i < 7; i++)
        for (int x = 0; x < 128; x++)
            if (x & (1 << i)) f.v[x] ^= f.v[x ^ (1 << i)];
    return f;
}

// "anf=abc+de+1" -> coefficients; returns false on a malformed term; maxdeg gets the largest monomial degree
static bool parse(const std::string& line, byte* coef, int& maxdeg) {
    memset(coef, 0, 128);
    maxdeg = -1;
    std::string s = line;
    size_t p = s.find('=');
    if (p != std::string::npos) s = s.substr(p + 1);
    std::string term;
    std::stringstream ss(s);
    while (std::getline(ss, term, '+')) {
        while (!term.empty() && (term.back() == '\r' || term.back() == ' ')) term.pop_back();
        if (term.empty() || term == "0") continue;
        int m = 0, deg = 0;
        if (term != "1") {
            for (char c : term) {
                if (c < 'a' || c > 'g') return false;
                if (m & (1 << (c - 'a'))) return false;
                m |= 1 << (c - 'a');
                deg++;
            }
        }
        coef[m] ^= 1;
        if (deg > maxdeg) maxdeg = deg;
    }
    // recompute the true degree after cancellation
    maxdeg = -1;
    for (int m = 0; m < 128; m++) if (coef[m]) { int d = 0; for (int i = 0; i < 7; i++) d += (m >> i) & 1; if (d > maxdeg) maxdeg = d; }
    return true;
}

// kernel of the generator matrix of C_Z: rows = the 64 monomials of degree <= 3 evaluated on the points of Z.
// Returns the parity-check columns (bit i of col[j] = coordinate j of kernel vector i) and d.
static bool parity_check(const std::vector<int>& Z, std::vector<uint32_t>& col, int& d, std::string& why) {
    const int n = (int)Z.size();
    std::vector<std::vector<byte>> G;  // 64 rows of n bytes
    for (int m = 0; m < 128; m++) {
        int deg = 0;
        for (int i = 0; i < 7; i++) deg += (m >> i) & 1;
        if (deg > 3) continue;
        std::vector<byte> row(n);
        for (int j = 0; j < n; j++) row[j] = ((Z[j] & m) == m) ? 1 : 0;
        G.push_back(row);
    }
    if (G.size() != 64) { why = "monomial count"; return false; }
    std::vector<std::vector<byte>> R = G;
    std::vector<int> pivcol;
    int r = 0;
    for (int c = 0; c < n && r < 64; c++) {
        int p = -1;
        for (int i = r; i < 64; i++) if (R[i][c]) { p = i; break; }
        if (p < 0) continue;
        std::swap(R[r], R[p]);
        for (int i = 0; i < 64; i++) if (i != r && R[i][c]) for (int k = 0; k < n; k++) R[i][k] ^= R[r][k];
        pivcol.push_back(c);
        r++;
    }
    std::vector<int> ispiv(n, -1);
    for (int i = 0; i < r; i++) ispiv[pivcol[i]] = i;
    std::vector<std::vector<byte>> K;  // kernel vectors (length n)
    for (int f = 0; f < n; f++) {
        if (ispiv[f] >= 0) continue;
        std::vector<byte> u(n, 0);
        u[f] = 1;
        for (int i = 0; i < r; i++) if (R[i][f]) u[pivcol[i]] = 1;
        K.push_back(u);
    }
    d = (int)K.size();
    if (d != n - r) { why = "kernel size"; return false; }
    if (d > 32) { why = "d too large"; return false; }  // columns are 32-bit; d 32 needs a 4 GB byte array
    // every kernel vector is orthogonal to every generator row
    for (auto& u : K) for (auto& g : G) {
        int s = 0;
        for (int j = 0; j < n; j++) s ^= u[j] & g[j];
        if (s) { why = "kernel not orthogonal"; return false; }
    }
    col.assign(n, 0);
    for (int i = 0; i < d; i++) for (int j = 0; j < n; j++) if (K[i][j]) col[j] |= 1u << i;
    return true;
}

// breadth-first search from syndrome 0; level[s] = fewest columns summing to s. Returns the largest level, or -1 if
// some syndrome is never reached. counts[j] = syndromes first reached at level j. Each pass scans the byte array for
// the previous level (no frontier lists, so memory is 2^d bytes).
static int bfs(const std::vector<uint32_t>& col, int d, std::vector<long long>& counts) {
    const size_t N = (size_t)1 << d;
    std::vector<byte> level(N, 255);
    level[0] = 0;
    counts.assign(1, 1);
    size_t reached = 1;
    int j = 0;
    for (;;) {
        j++;
        if (j >= 255) break;
        long long found = 0;
        for (size_t s = 0; s < N; s++) {
            if (level[s] != j - 1) continue;
            for (uint32_t h : col) {
                size_t t = s ^ h;
                if (level[t] == 255) { level[t] = (byte)j; found++; }
            }
        }
        if (!found) { j--; break; }
        counts.push_back(found);
        reached += (size_t)found;
    }
    return reached == N ? j : -1;
}

static std::vector<std::string> lines_of(const char* fn) {
    std::vector<std::string> v;
    std::ifstream in(fn);
    std::string s;
    while (std::getline(in, s)) {
        while (!s.empty() && (s.back() == '\r' || s.back() == '\n')) s.pop_back();
        if (!s.empty()) v.push_back(s);
    }
    return v;
}

// Marked certificates (p8m's output, one class per file): every one of the 128 points needs an "mpt" line naming a
// pool compensation b; rebuild q = g + b, check its weight and whether p is in Z, then on S' = Z less p (p in Z) or
// Z plus p (p not in Z) the exact covering radius rho' by the same independent route, and the bound
// w + 1 + 2 rho' (p in Z) or w - 1 + 2 rho' (p not in Z) <= 55.
static int verify_marked(const std::vector<std::string>& classes, const char* fn) {
    std::vector<std::string> L = lines_of(fn);
    std::vector<std::string> poolb;
    std::vector<int> poolw;
    int idx = -1, nok = 0, nbad = 0;
    std::vector<int> seen(128, 0);
    for (const std::string& l : L) {
        std::stringstream ss(l);
        std::string tag;
        ss >> tag;
        if (tag == "pool") {
            int i, k, W;
            std::string key, banf;
            ss >> i >> k;
            if (idx >= 0 && i != idx) { printf("MBAD %d mixed classes in one file\n", i); return 1; }
            idx = i;
            while (ss >> key) {
                if (key == "w") ss >> W;
                else if (key == "b") ss >> banf;
                else { std::string skip; ss >> skip; }
            }
            if (k != (int)poolb.size()) { printf("MBAD %d pool order\n", idx); return 1; }
            poolb.push_back(banf);
            poolw.push_back(W);
        } else if (tag == "mpt") {
            int i, p, k = -1, inZ = -1, D = -1, RHO = -1, B = -1;
            std::string key;
            ss >> i >> key >> p;
            if (idx >= 0 && i != idx) { printf("MBAD %d mixed classes in one file\n", i); return 1; }
            idx = i;
            bool none = false;
            while (ss >> key) {
                if (key == "pool") ss >> k;
                else if (key == "inZ") ss >> inZ;
                else if (key == "d") ss >> D;
                else if (key == "rho") ss >> RHO;
                else if (key == "bound") ss >> B;
                else if (key == "none") none = true;
            }
            auto bad = [&](const char* why) { printf("MBAD %d p %d %s\n", idx, p, why); nbad++; };
            if (p < 0 || p > 127) { bad("point"); continue; }
            if (none || k < 0 || k >= (int)poolb.size()) { bad("no compensation"); continue; }
            byte cg[128], cb[128];
            int dg, db;
            if (idx < 0 || idx >= (int)classes.size() || !parse(classes[idx], cg, dg) || dg != 4) { bad("class"); continue; }
            if (!parse(poolb[k], cb, db) || db > 2) { bad("b not quadratic"); continue; }
            Fn g = from_anf(cg), b = from_anf(cb);
            int w = 0;
            for (int x = 0; x < 128; x++) w += g.v[x] ^ b.v[x];
            if (w != poolw[k]) { bad("weight differs"); continue; }
            int pinZ = (g.v[p] ^ b.v[p]) == 0;
            if (pinZ != inZ) { bad("inZ differs"); continue; }
            std::vector<int> S;
            for (int x = 0; x < 128; x++) {
                int inz = (g.v[x] ^ b.v[x]) == 0;
                if (x == p) inz = !inz;  // remove p from Z, or add it
                if (inz) S.push_back(x);
            }
            std::vector<uint32_t> col;
            int d;
            std::string why;
            if (!parity_check(S, col, d, why)) { bad(why.c_str()); continue; }
            if (d != D) { bad("d differs"); continue; }
            std::vector<long long> counts;
            int rho = bfs(col, d, counts);
            if (rho < 0) { bad("not every syndrome reached"); continue; }
            if (rho != RHO) { bad("rho differs"); continue; }
            int bound = pinZ ? w + 1 + 2 * rho : w - 1 + 2 * rho;
            if (bound != B || bound > 55) { bad("bound"); continue; }
            seen[p]++;
            nok++;
        }
    }
    int missing = 0;
    for (int p = 0; p < 128; p++) if (seen[p] != 1) missing++;
    printf("mclass %d points-verified %d bad %d points-without-exactly-one %d %s\n", idx, nok, nbad, missing,
           (nok == 128 && nbad == 0 && missing == 0) ? "OK" : "INCOMPLETE");
    fflush(stdout);
    return (nok == 128 && nbad == 0 && missing == 0) ? 0 : 1;
}

int main(int argc, char** argv) {
    if (argc >= 4 && std::string(argv[1]) == "marked") {  // p8v marked CLASSES MFILE [MFILE ...]
        std::vector<std::string> classes = lines_of(argv[2]);
        int fails = 0;
        for (int i = 3; i < argc; i++) fails += verify_marked(classes, argv[i]);
        printf("marked files %d, not fully verified %d, build %s_%s\n", argc - 3, fails, __DATE__, __TIME__);
        return fails ? 1 : 0;
    }
    if (argc < 3) { fprintf(stderr, "usage: p8v CLASSES CERTFILE [MOD REM [OUTFILE]] | p8v marked CLASSES MFILE...\n"); return 2; }
    std::vector<std::string> classes = lines_of(argv[1]);
    std::vector<std::string> certs = lines_of(argv[2]);
    int mod = argc >= 5 ? atoi(argv[3]) : 1, rem = argc >= 5 ? atoi(argv[4]) : 0;
    std::vector<char> done(classes.size() + 1, 0);
    FILE* out = stdout;
    if (argc >= 6) {
        for (const std::string& l : lines_of(argv[5])) {
            std::stringstream ls(l);
            std::string tag;
            int i;
            if ((ls >> tag >> i) && (tag == "ok" || tag == "BAD") && i >= 0 && i < (int)classes.size()) done[i] = 1;
        }
        out = fopen(argv[5], "a");
        if (!out) { fprintf(stderr, "cannot open %s\n", argv[5]); return 2; }
    }
    int nok = 0, nbad = 0, nskip = 0;
    for (const std::string& c : certs) {
        if (c.rfind("cert ", 0) != 0) continue;
        std::stringstream ss(c);
        std::string tag, kind, key;
        int idx;
        ss >> tag >> idx >> kind;
        if (kind != "ordinary") continue;
        if (idx % mod != rem) continue;
        if (idx >= 0 && idx < (int)classes.size() && done[idx]) { nskip++; continue; }
        int W = -1, D = -1, RHO = -1;
        std::string banf;
        while (ss >> key) {
            if (key == "w") ss >> W;
            else if (key == "d") ss >> D;
            else if (key == "rho") ss >> RHO;
            else if (key == "b") ss >> banf;
            else { std::string skip; ss >> skip; }
        }
        auto bad = [&](const char* why) { fprintf(out, "BAD %d %s\n", idx, why); fflush(out); nbad++; };
        if (idx < 0 || idx >= (int)classes.size()) { bad("index"); continue; }
        byte cg[128], cb[128];
        int dg, db;
        if (!parse(classes[idx], cg, dg) || dg != 4) { bad("class not an exact quartic"); continue; }
        if (!parse(banf, cb, db) || db > 2) { bad("b not quadratic"); continue; }
        Fn g = from_anf(cg), b = from_anf(cb);
        std::vector<int> Z;
        int w = 0;
        for (int x = 0; x < 128; x++) { int q = g.v[x] ^ b.v[x]; if (q) w++; else Z.push_back(x); }
        if (w != W) { bad("weight differs"); continue; }
        std::vector<uint32_t> col;
        int d;
        std::string why;
        if (!parity_check(Z, col, d, why)) { bad(why.c_str()); continue; }
        if (d != D) { bad("d differs"); continue; }
        std::vector<long long> counts;
        int rho = bfs(col, d, counts);
        if (rho < 0) { bad("not every syndrome reached"); continue; }
        if (rho != RHO) { fprintf(out, "BAD %d rho %d claimed %d\n", idx, rho, RHO); fflush(out); nbad++; continue; }
        if (w + 2 * rho > 54) { bad("w + 2 rho > 54"); continue; }
        fprintf(out, "ok %d w %d d %d rho %d sum %d levels", idx, w, d, rho, w + 2 * rho);
        for (long long k : counts) fprintf(out, " %lld", k);
        fprintf(out, "\n");
        fflush(out);
        nok++;
    }
    printf("summary build %s_%s ok %d bad %d skipped-as-done %d\n", __DATE__, __TIME__, nok, nbad, nskip);
    return nbad ? 1 : 0;
}
