// fv.cpp: reviewer's own verifier for p8 certificates (Claude Fable 5.2, 2026-12-17). Written without reading
// p8v.cpp, sharing nothing with p8.cpp.
//   fv CLASSES LIST [NF]
// LIST lines: "IDX W RHO B-ANF" (RHO = -1: only an upper claim is unknown; exact rho is computed and printed anyway).
// For each: g from the class file, b (degree <= 2 checked), q = g + b, Z = zeros of q; H = a basis of the kernel of
// the 64 x |Z| evaluation matrix of the monomials of degree <= 3 (so the dual of C_Z by definition); a queue BFS over
// all 2^d syndromes with a byte distance array -> exact covering radius. Then, end to end and at the level of the
// 8-variable statement: for NF first slices f (random, plus one whose restriction is a deepest coset leader) it
// decodes f|Z through the BFS table to an explicit 7-variable cubic a, and checks by direct evaluation on all 256
// points that wt(f + t g + a + t b) = w + 2 dist <= w + 2 rho, with a of degree <= 3.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>
#include <bitset>
typedef std::bitset<128> V;
typedef uint64_t u64;

static int pc(int m) { int c = 0; while (m) { c += m & 1; m >>= 1; } return c; }

// ANF string -> coefficient per monomial mask
static bool coeffs(std::string s, int* co) {
    for (int i = 0; i < 128; i++) co[i] = 0;
    size_t e = s.find('=');
    if (e != std::string::npos) s = s.substr(e + 1);
    std::stringstream ss(s);
    std::string term;
    while (std::getline(ss, term, '+')) {
        while (!term.empty() && isspace((unsigned char)term.back())) term.pop_back();
        if (term.empty()) return false;
        if (term == "0") continue;
        int m = 0;
        if (term != "1") for (char ch : term) { if (ch < 'a' || ch > 'g') return false; m |= 1 << (ch - 'a'); }
        co[m] ^= 1;
    }
    return true;
}
static V values(const int* co) {  // direct evaluation, no transform
    V f;
    for (int x = 0; x < 128; x++) {
        int v = 0;
        for (int m = 0; m < 128; m++) if (co[m] && (x & m) == m) v ^= 1;
        f[x] = v;
    }
    return f;
}
static int deg(const int* co) { int d = -1; for (int m = 0; m < 128; m++) if (co[m] && pc(m) > d) d = pc(m); return d; }

static u64 rs = 0x1234567887654321ULL;
static u64 rnd() { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

int main(int argc, char** argv) {
    if (argc < 3) return 2;
    std::vector<std::string> L;
    { std::ifstream in(argv[1]); std::string l; while (std::getline(in, l)) { while (!l.empty() && isspace((unsigned char)l.back())) l.pop_back(); if (!l.empty()) L.push_back(l); } }
    int NF = argc > 3 ? atoi(argv[3]) : 20;
    std::vector<int> mons;
    for (int m = 0; m < 128; m++) if (pc(m) <= 3) mons.push_back(m);
    std::ifstream li(argv[2]);
    std::string line;
    int nbad = 0, nok = 0;
    while (std::getline(li, line)) {
        std::stringstream ss(line);
        int idx, wclaim, rclaim; std::string banf;
        if (!(ss >> idx >> wclaim >> rclaim >> banf)) continue;
        int cg[128], cb[128];
        if (!coeffs(L.at(idx), cg) || !coeffs(banf, cb)) { printf("BAD %d parse\n", idx); nbad++; continue; }
        if (deg(cg) != 4 || deg(cb) > 2) { printf("BAD %d degrees g %d b %d\n", idx, deg(cg), deg(cb)); nbad++; continue; }
        V g = values(cg), b = values(cb), q = g ^ b;
        int w = (int)q.count();
        std::vector<int> Z;
        for (int x = 0; x < 128; x++) if (!q[x]) Z.push_back(x);
        int n = (int)Z.size();
        // G: 64 rows (monomials) over the n coordinates of Z; reduce, kernel
        std::vector<V> G(64);
        for (int j = 0; j < 64; j++) for (int i = 0; i < n; i++) if ((Z[i] & mons[j]) == mons[j]) G[j][i] = 1;
        std::vector<int> pivcol; int rk = 0;
        for (int c = n - 1; c >= 0 && rk < 64; c--) {  // pivots from the high coordinates down
            int p = -1;
            for (int r = rk; r < 64; r++) if (G[r][c]) { p = r; break; }
            if (p < 0) continue;
            std::swap(G[rk], G[p]);
            for (int r = 0; r < 64; r++) if (r != rk && G[r][c]) G[r] ^= G[rk];
            pivcol.push_back(c); rk++;
        }
        int d = n - rk;
        std::vector<char> isp(n, 0);
        for (int c : pivcol) isp[c] = 1;
        std::vector<V> H;  // kernel basis: one per free coordinate
        for (int fc = 0; fc < n; fc++) if (!isp[fc]) {
            V y; y[fc] = 1;
            for (int r = 0; r < rk; r++) if (G[r][fc]) y[pivcol[r]] = 1;
            H.push_back(y);
        }
        bool okH = (int)H.size() == d;
        // orthogonality against the unreduced generator, recomputed
        for (int j = 0; j < 64 && okH; j++) {
            V row; for (int i = 0; i < n; i++) if ((Z[i] & mons[j]) == mons[j]) row[i] = 1;
            for (auto& y : H) if ((y & row).count() & 1) okH = false;
        }
        if (!okH || d > 28 || d < 1) { printf("BAD %d kernel d %d\n", idx, d); nbad++; continue; }
        std::vector<uint32_t> col(n, 0);
        for (int i = 0; i < n; i++) for (int k = 0; k < d; k++) if (H[k][i]) col[i] |= 1u << k;
        // BFS
        size_t N = (size_t)1 << d;
        std::vector<unsigned char> dist(N, 255);
        std::vector<uint32_t> fr{0}, nx;
        dist[0] = 0;
        std::vector<long long> lev{1};
        int rho = 0;
        while (!fr.empty()) {
            nx.clear();
            for (uint32_t s : fr) for (int i = 0; i < n; i++) { uint32_t t = s ^ col[i]; if (dist[t] == 255) { dist[t] = (unsigned char)(rho + 1); nx.push_back(t); } }
            if (nx.empty()) break;
            rho++; lev.push_back((long long)nx.size());
            fr.swap(nx);
        }
        long long tot = 0; for (auto v : lev) tot += v;
        if (tot != (long long)N) { printf("BAD %d unreachable syndromes\n", idx); nbad++; continue; }
        uint32_t deepest = fr[0];
        // end to end
        int worst = 0; bool e2e = true;
        for (int t = 0; t < NF; t++) {
            V f;
            if (t == 0) {  // a deepest coset leader, extended by random values off Z
                uint32_t s = deepest;
                while (s) { for (int i = 0; i < n; i++) if (dist[s ^ col[i]] == dist[s] - 1) { f.flip(Z[i]); s ^= col[i]; break; } }
                for (int x = 0; x < 128; x++) if (q[x]) f[x] = rnd() & 1;
            } else for (int x = 0; x < 128; x++) f[x] = (rnd() >> 17) & 1;
            uint32_t s = 0;
            for (int i = 0; i < n; i++) if (f[Z[i]]) s ^= col[i];
            int ds = dist[s];
            V c;  // target codeword on Z, as values at the points of Z
            for (int i = 0; i < n; i++) c[Z[i]] = f[Z[i]];
            int steps = 0;
            while (s) { bool mv = false; for (int i = 0; i < n; i++) if (dist[s ^ col[i]] == dist[s] - 1) { c.flip(Z[i]); s ^= col[i]; steps++; mv = true; break; } if (!mv) { e2e = false; break; } }
            // solve for a cubic a with a = c on Z: unknowns 64 coefficients
            std::vector<std::bitset<65>> E(n);
            for (int i = 0; i < n; i++) { for (int j = 0; j < 64; j++) if ((Z[i] & mons[j]) == mons[j]) E[i][j] = 1; E[i][64] = c[Z[i]]; }
            int r = 0; std::vector<int> pj;
            for (int j = 0; j < 64; j++) {
                int p = -1; for (int i = r; i < n; i++) if (E[i][j]) { p = i; break; }
                if (p < 0) continue;
                std::swap(E[r], E[p]);
                for (int i = 0; i < n; i++) if (i != r && E[i][j]) E[i] ^= E[r];
                pj.push_back(j); r++;
            }
            for (int i = r; i < n; i++) if (E[i][64]) e2e = false;  // inconsistent: c is not a codeword
            int ca[128] = {0};
            for (int i = 0; i < r; i++) if (E[i][64]) ca[mons[pj[i]]] = 1;
            V a = values(ca);
            // 8-variable residual F + C, F = f + t g, C = a + t b: slice t = 0 is f + a, slice t = 1 is f + g + a + b
            int wt8 = (int)(f ^ a).count() + (int)(f ^ g ^ a ^ b).count();
            if (deg(ca) > 3 || wt8 != w + 2 * ds || steps != ds || ds > rho) e2e = false;
            if (wt8 > worst) worst = wt8;
            if (t == 0 && ds != rho) e2e = false;
        }
        bool match = (w == wclaim) && (rclaim < 0 || rclaim == rho);
        printf("%s %d w %d n %d d %d rho %d sum %d claim w %d rho %d e2e %s worst8 %d levels", (match && e2e) ? "ok" : "BAD", idx, w, n, d, rho,
               w + 2 * rho, wclaim, rclaim, e2e ? "yes" : "NO", worst);
        for (auto v : lev) printf(" %lld", v);
        printf("\n");
        fflush(stdout);
        if (match && e2e) nok++; else nbad++;
    }
    printf("total ok %d bad %d\n", nok, nbad);
    return nbad ? 1 : 0;
}
