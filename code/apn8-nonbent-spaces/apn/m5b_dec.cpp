// m5b_dec: does a 5-dim DR space W of alternating forms on F_2^8 lie in an 8-dim DR (= APN) space?
// Search B's own decider (Claude Opus 5.5, 2026-12-13), on the A6 restatement of Fable's consult (apn/m5-consult.md
// section 1), written without reusing m5f_dec.cpp.
//   W + <f> is DR iff at every radical point x of W (rank of (w(x,.))_w = 4), f(x,.) is not zero on
//   K_x = {y : w(x,y) = 0 for all w in W} (K_x / x is 3-dim: 3 bits). A6 = such cosets f + W (2^23 cosets, one
//   Gray-code pass). An APN space above W is W + T with T a 3-dim subspace of Alt/W whose 7 nonzero elements lie in
//   A6 (a "solid"); every solid is then tested directly (8-dim DR). No solid, or no solid passing: W extends nowhere.
// Solids are listed by their least element e: the other six lie in N_e = {a in A6 : a > e, a ^ e in A6, a ^ e > e}
// and every 2-dim subspace of the solid avoiding e is a plane inside N_e.
//   m5b_dec run <l5 dir> <out dir> <first> <last> [threads]   kept 5-spaces of m5b_lev5 (resumable per file)
//   m5b_dec file <file> [threads]          lines with five hex forms (est300 format, or "W f f f f f ...")
//   m5b_dec x3                             controls: 5-subspaces of x^3's form space must extend
//   m5b_dec lut <file> [max]               controls from APN look-up tables: M, and 5-spaces through a DDR 4-space
#include "m5b_core.h"
#include <omp.h>
#include <chrono>
#include <set>
#include <string>
#include <random>
using namespace m5b;

struct Dec {
    int nrad = 0; long long nA = 0, nplanes = 0, nsolids = 0, next = 0; bool valid = true; double ms = 0;
    std::vector<std::array<u32, 3>> ext;   // forms of T for each solid that passed the direct test
};

// target: optional, 3 forms of a known T (control): reports whether its 7 cosets are in A6 and whether it is found
static Dec decide(const u32 *w, const u32 *target = nullptr, int *tgt_in = nullptr, bool *tgt_found = nullptr) {
    auto t0 = std::chrono::steady_clock::now();
    Dec D;
    u8 T[5][256]; for (int s = 0; s < 5; s++) ftab(w[s], T[s]);
    // radical points, K_x / x
    int px[256], np = 0; u32 fm[256][3];
    for (int x = 1; x < 256; x++) {
        u8 v[5]; for (int s = 0; s < 5; s++) v[s] = T[s][x];
        int r = dimspan(v, 5);
        if (r < 4) { D.valid = false; return D; }
        if (r == 5) continue;
        Set256 sp = {{1, 0, 0, 0}}; sp = extend256(sp, x); int ny = 0;
        for (int y = 1; y < 256 && ny < 3; y++) {
            bool k = true; for (int s = 0; s < 5 && k; s++) if (par32(T[s][x] & y)) k = false;
            if (!k || in256(sp, y)) continue;
            fm[np][ny++] = WEDGE[x][y]; sp = extend256(sp, y);
        }
        if (ny != 3) { D.valid = false; return D; }
        px[np++] = x;
    }
    D.nrad = np;
    if (np > 128) { D.valid = false; return D; }
    // RREF pivots of W, complement positions
    u32 v[5] = {w[0], w[1], w[2], w[3], w[4]}; int piv[5];
    for (int i = 0; i < 5; i++) {
        for (int j = 0; j < i; j++) if (v[i] >> piv[j] & 1) v[i] ^= v[j];
        if (!v[i]) { D.valid = false; return D; }
        unsigned long p; _BitScanReverse(&p, v[i]); piv[i] = (int)p;
        for (int j = 0; j < i; j++) if (v[j] >> piv[i] & 1) v[j] ^= v[i];
    }
    u32 pm = 0x0FFFFFFF; for (int i = 0; i < 5; i++) pm &= ~(1u << piv[i]);
    int pos[23], n = 0; for (int q = 0; q < 28; q++) if (pm >> q & 1) pos[n++] = q;
    // signature contributions of each complement unit vector: 3 planes x 2 words
    u64 SG[23][6]; memset(SG, 0, sizeof SG);
    for (int t = 0; t < np; t++) for (int l = 0; l < 3; l++) for (int j = 0; j < 23; j++) if (fm[t][l] >> pos[j] & 1) SG[j][2 * l + (t >> 6)] |= 1ull << (t & 63);
    u64 F0 = np >= 64 ? ~0ull : ((1ull << np) - 1), F1 = np > 64 ? (np == 128 ? ~0ull : ((1ull << (np - 64)) - 1)) : 0;
    std::vector<u32> A; A.reserve(1 << 12);
    {
        u64 s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, s5 = 0; u32 g = 0;
        for (u32 i = 1; i < (1u << 23); i++) {
            unsigned long j; _BitScanForward(&j, i); g ^= 1u << j;
            const u64 *c = SG[j]; s0 ^= c[0]; s1 ^= c[1]; s2 ^= c[2]; s3 ^= c[3]; s4 ^= c[4]; s5 ^= c[5];
            if ((s0 | s2 | s4) == F0 && (s1 | s3 | s5) == F1) A.push_back(g);
        }
    }
    std::sort(A.begin(), A.end());
    D.nA = (long long)A.size();
    std::vector<u64> bm(1u << 17, 0); for (u32 a : A) bm[a >> 6] |= 1ull << (a & 63);
    auto in = [&](u32 a) { return (bm[a >> 6] >> (a & 63) & 1) != 0; };
    auto coset = [&](u32 f) { for (int i = 0; i < 5; i++) if (f >> piv[i] & 1) f ^= v[i]; return (u32)_pext_u32(f, pm); };
    auto form = [&](u32 c) { return (u32)_pdep_u32(c, pm); };
    u32 tg[3] = {0, 0, 0};
    if (target) { int k = 0; for (int m = 1; m < 8; m++) { u32 f = 0; for (int q = 0; q < 3; q++) if (m >> q & 1) f ^= target[q]; if (in(coset(f))) k++; } *tgt_in = k; for (int q = 0; q < 3; q++) tg[q] = coset(target[q]); }
    // planes (each once: a < b < a^b)
    for (size_t i = 0; i < A.size(); i++) for (size_t j = i + 1; j < A.size(); j++) { u32 c = A[i] ^ A[j]; if (c > A[j] && in(c)) D.nplanes++; }
    // solids by least element
    std::set<std::array<u32, 3>> solids;
    std::vector<u32> Ne;
    for (size_t i = 0; i < A.size(); i++) {
        u32 e = A[i]; Ne.clear();
        for (size_t j = i + 1; j < A.size(); j++) { u32 a = A[j], b = a ^ e; if (b > e && in(b)) Ne.push_back(a); }
        if (Ne.size() < 6) continue;   // Ne is sorted (A is), so binary search below
        for (size_t p = 0; p < Ne.size(); p++) for (size_t q = p + 1; q < Ne.size(); q++) {
            u32 c = Ne[p] ^ Ne[q];
            if (!std::binary_search(Ne.begin(), Ne.end(), c)) continue;
            // solid <e, Ne[p], Ne[q]>: canonical RREF basis
            u32 bsv[3] = {e, Ne[p], Ne[q]}; int pv[3];
            for (int r = 0; r < 3; r++) {
                for (int s = 0; s < r; s++) if (bsv[r] >> pv[s] & 1) bsv[r] ^= bsv[s];
                unsigned long pp; _BitScanReverse(&pp, bsv[r]); pv[r] = (int)pp;
                for (int s = 0; s < r; s++) if (bsv[s] >> pv[r] & 1) bsv[s] ^= bsv[r];
            }
            std::array<u32, 3> key = {bsv[0], bsv[1], bsv[2]}; std::sort(key.begin(), key.end());
            solids.insert(key);
        }
    }
    D.nsolids = (long long)solids.size();
    if (target && tgt_found) {
        u32 bsv[3] = {tg[0], tg[1], tg[2]}; int pv[3]; bool okb = true;
        for (int r = 0; r < 3 && okb; r++) {
            for (int s = 0; s < r; s++) if (bsv[r] >> pv[s] & 1) bsv[r] ^= bsv[s];
            if (!bsv[r]) { okb = false; break; }
            unsigned long pp; _BitScanReverse(&pp, bsv[r]); pv[r] = (int)pp;
            for (int s = 0; s < r; s++) if (bsv[s] >> pv[r] & 1) bsv[s] ^= bsv[r];
        }
        std::array<u32, 3> key = {bsv[0], bsv[1], bsv[2]}; std::sort(key.begin(), key.end());
        *tgt_found = okb && solids.count(key);
    }
    for (auto &s : solids) {
        u32 b8[8] = {w[0], w[1], w[2], w[3], w[4], form(s[0]), form(s[1]), form(s[2])};
        if (is_dr(b8, 8)) { D.next++; D.ext.push_back({b8[5], b8[6], b8[7]}); }
    }
    D.ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    return D;
}

static int parse_forms(const char *line, u32 *f, int maxn) {
    const char *p = strrchr(line, '|'); p = p ? p + 1 : line;
    while (*p == ' ') p++;
    if (p[0] == 'W' && p[1] == ' ') p += 2;
    int got = 0; char *e;
    for (; got < maxn; got++) { while (*p == ' ') p++; if (!isxdigit((unsigned char)*p)) break; u64 r = strtoull(p, &e, 16); if (e - p != 16) break; f[got] = to_packed(r); p = e; }
    return got;
}

// --- GF(2^8) and look-up tables, for controls
static u8 gmul(u8 a, u8 b) { u8 r = 0; while (b) { if (b & 1) r ^= a; b >>= 1; a = (u8)((a << 1) ^ ((a & 0x80) ? 0x1D : 0)); } return r; }
static void forms_of_lut(const u8 *F, u32 *S) {   // S[i] = form of the component e_i . F
    for (int i = 0; i < 8; i++) {
        u32 f = 0;
        for (int q = 0; q < 28; q++) { int x = 1 << PI[q], y = 1 << PJ[q]; int v = (F[x ^ y] ^ F[x] ^ F[y] ^ F[0]) >> i & 1; f |= (u32)v << q; }
        S[i] = f;
    }
}
// largest subspace inside the set of nonzero forms marked nb (indices 1..255 over the basis S of an 8-dim space)
static int max_subspace(const bool *nb, std::vector<u32> &best) {
    std::vector<std::vector<u32>> cur; for (u32 c = 1; c < 256; c++) if (nb[c]) cur.push_back({c});
    int d = cur.empty() ? 0 : 1; if (!cur.empty()) best = cur[0];
    while (!cur.empty()) {
        std::set<std::vector<u32>> nxt;
        for (auto &B : cur) {
            // span of B
            std::vector<u32> sp = {0}; for (u32 b : B) { size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ b); }
            for (u32 c = 1; c < 256; c++) {
                if (!nb[c]) continue; bool inside = false; for (u32 s : sp) if (s == c) inside = true; if (inside) continue;
                bool ok = true; for (u32 s : sp) if (s && !nb[s ^ c]) ok = false;
                if (!ok) continue;
                // canonical: sorted span (as a set) -> RREF basis
                std::vector<u32> nb2 = B; nb2.push_back(c);
                // RREF over 8 bits
                std::vector<u32> r = nb2; std::vector<int> pv;
                for (size_t i = 0; i < r.size(); i++) {
                    for (size_t j = 0; j < i; j++) if (r[i] >> pv[j] & 1) r[i] ^= r[j];
                    unsigned long p; _BitScanReverse(&p, r[i]); pv.push_back((int)p);
                    for (size_t j = 0; j < i; j++) if (r[j] >> pv[i] & 1) r[j] ^= r[i];
                }
                std::sort(r.begin(), r.end()); nxt.insert(r);
            }
        }
        if (nxt.empty()) break;
        cur.assign(nxt.begin(), nxt.end()); d++; best = cur[0];
    }
    return d;
}

static bool file_done(const std::string &fn) {
    FILE *f = fopen(fn.c_str(), "r"); if (!f) return false;
    char line[4096]; bool done = false; while (fgets(line, sizeof line, f)) if (!strncmp(line, "DONE", 4)) done = true;
    fclose(f); return done;
}

int main(int argc, char **argv) {
    init();
    if (argc < 2) { fprintf(stderr, "see header\n"); return 1; }
    std::string mode = argv[1];
    if (mode == "file") {
        int threads = argc > 3 ? atoi(argv[3]) : 1;
        std::vector<std::array<u32, 5>> W; std::vector<std::string> ids;
        FILE *f = fopen(argv[2], "r"); char line[2048]; int ln = 0;
        while (fgets(line, sizeof line, f)) { ln++; u32 b[5]; if (parse_forms(line, b, 5) == 5) { W.push_back({b[0], b[1], b[2], b[3], b[4]}); char id[64]; sscanf(line, "%63s", id); ids.push_back(std::to_string(ln) + ":" + id); } }
        fclose(f);
        std::vector<Dec> R(W.size());
        omp_set_num_threads(threads);
        #pragma omp parallel for schedule(dynamic, 1)
        for (int i = 0; i < (int)W.size(); i++) R[i] = decide(W[i].data());
        double tot = 0, mx = 0; long long ext = 0, inval = 0;
        for (size_t i = 0; i < W.size(); i++) {
            const Dec &d = R[i];
            if (!d.valid) { printf("%s INVALID\n", ids[i].c_str()); inval++; continue; }
            printf("%s radpts %d A6 %lld planes %lld solids %lld ext %lld %.1f ms\n", ids[i].c_str(), d.nrad, d.nA, d.nplanes, d.nsolids, d.next, d.ms);
            tot += d.ms; mx = std::max(mx, d.ms); ext += d.next;
        }
        printf("# %zu spaces, %lld invalid, mean %.1f ms, max %.1f ms, extensions %lld\n", W.size(), inval, W.empty() ? 0 : tot / W.size(), mx, ext);
        return 0;
    }
    if (mode == "run") {
        std::string l5 = argv[2], od = argv[3]; int first = atoi(argv[4]), last = atoi(argv[5]); int threads = argc > 6 ? atoi(argv[6]) : 1;
        omp_set_num_threads(threads);
        long long total = 0, totext = 0;
        for (int r = first; r <= last; r++) {
            char a[64], b[64]; sprintf(a, "/r%03d.txt", r); sprintf(b, "/d%03d.txt", r);
            std::string in = l5 + a, out = od + b;
            if (!file_done(in)) { printf("rep %d: level-5 file not done, skipped\n", r); continue; }
            if (file_done(out)) continue;
            std::vector<std::array<u32, 5>> W; std::vector<int> ms;
            FILE *f = fopen(in.c_str(), "r"); char line[2048];
            while (fgets(line, sizeof line, f)) { if (line[0] != 'W') continue; u32 bb[5]; if (parse_forms(line, bb, 5) == 5) { W.push_back({bb[0], bb[1], bb[2], bb[3], bb[4]}); } }
            fclose(f);
            std::vector<Dec> R(W.size());
            #pragma omp parallel for schedule(dynamic, 1)
            for (int i = 0; i < (int)W.size(); i++) R[i] = decide(W[i].data());
            std::string tmp = out + ".tmp"; FILE *fo = fopen(tmp.c_str(), "w");
            long long ext = 0, inval = 0, cand = 0;
            for (size_t i = 0; i < W.size(); i++) {
                const Dec &d = R[i];
                if (!d.valid) { inval++; fprintf(fo, "%zu INVALID\n", i); continue; }
                fprintf(fo, "%zu %d %lld %lld %lld %lld %.1f\n", i, d.nrad, d.nA, d.nplanes, d.nsolids, d.next, d.ms);
                if (d.nsolids) cand++;
                for (auto &t : d.ext) fprintf(fo, "EXTENDS %zu %016llx %016llx %016llx\n", i, (unsigned long long)to_rows(t[0]), (unsigned long long)to_rows(t[1]), (unsigned long long)to_rows(t[2]));
                ext += d.next;
            }
            fprintf(fo, "DONE %d spaces %zu invalid %lld with_solids %lld extensions %lld\n", r, W.size(), inval, cand, ext);
            fclose(fo); remove(out.c_str()); rename(tmp.c_str(), out.c_str());
            total += W.size(); totext += ext;
            if (W.size()) { printf("rep %d: %zu decided, %lld invalid, %lld with solids, %lld extensions\n", r, W.size(), inval, cand, ext); fflush(stdout); }
        }
        printf("# %lld decided, %lld extensions\n", total, totext);
        return 0;
    }
    if (mode == "x3") {
        u8 F[256]; for (int x = 0; x < 256; x++) F[x] = gmul(gmul((u8)x, (u8)x), (u8)x);
        u32 S[8]; forms_of_lut(F, S);
        printf("x^3 form space DR (APN): %s\n", is_dr(S, 8) ? "yes" : "NO");
        u32 C[256]; combos(S, 8, C);
        bool nb[256] = {false}; int nnb = 0; for (int c = 1; c < 256; c++) if (!pf8(C[c])) { nb[c] = true; nnb++; }
        std::vector<u32> best; int M = max_subspace(nb, best);
        printf("non-bent components %d, M = %d\n", nnb, M);
        // 5-subspaces of S: complete the top subspace of non-bent forms by the forms that keep most non-bent members
        std::mt19937_64 rng(5);
        int fails = 0;
        for (int trial = 0; trial < 8; trial++) {
            std::vector<u32> B = best;   // coefficient vectors (8-bit)
            while (B.size() < 5) {
                int bestc = -1, bestn = -1;
                std::vector<u32> sp = {0}; for (u32 b : B) { size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ b); }
                for (u32 c = 1; c < 256; c++) {
                    bool insp = false; for (u32 s : sp) if (s == c) insp = true; if (insp) continue;
                    int k = 0; for (u32 s : sp) if (nb[s ^ c]) k++;
                    k = k * 64 + (int)(rng() & 63);   // random tie-break, so trials differ
                    if (k > bestn) { bestn = k; bestc = (int)c; }
                }
                B.push_back((u32)bestc);
            }
            // complement: three more coefficient vectors making a basis of F_2^8
            std::vector<u32> sp = {0}; for (u32 b : B) { size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ b); }
            std::vector<u32> Tc;
            for (u32 c = 1; c < 256 && Tc.size() < 3; c++) {
                bool insp = false; for (u32 s : sp) if (s == c) insp = true; if (insp) continue;
                Tc.push_back(c); size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ c);
            }
            u32 w[5], t[3]; for (int i = 0; i < 5; i++) w[i] = C[B[i]]; for (int i = 0; i < 3; i++) t[i] = C[Tc[i]];
            int tin = 0; bool found = false;
            Dec d = decide(w, t, &tin, &found);
            int nbw = 0; { std::vector<u32> s2 = {0}; for (u32 b : B) { size_t m = s2.size(); for (size_t i = 0; i < m; i++) s2.push_back(s2[i] ^ b); } for (u32 s : s2) if (s && nb[s]) nbw++; }
            printf("x3 control %d: non-bent in W %d, radpts %d, A6 %lld, true cosets in A6 %d/7, planes %lld, solids %lld, true solid found %s, extensions %lld, %.0f ms\n",
                   trial, nbw, d.nrad, d.nA, tin, d.nplanes, d.nsolids, found ? "yes" : "NO", d.next, d.ms);
            if (tin != 7 || !found || d.next < 1) fails++;
        }
        printf(fails ? "X3 CONTROLS FAILED\n" : "x3 controls ok\n");
        return fails ? 1 : 0;
    }
    if (mode == "lut") {
        int mx = argc > 3 ? atoi(argv[3]) : 1 << 30;
        FILE *f = fopen(argv[2], "r"); static char line[1 << 16]; int nf = 0, napn = 0; int Mh[9] = {0}; int fails = 0, ctl = 0;
        while (nf < mx && fgets(line, sizeof line, f)) {
            u8 F[256]; int k = 0; char *p = line;
            while (*p && k < 256) { while (*p && !isdigit((unsigned char)*p)) p++; if (!*p) break; F[k++] = (u8)strtol(p, &p, 10); }
            if (k != 256) continue;
            nf++;
            u32 S[8]; forms_of_lut(F, S);
            // quadratic: every F(x+y)+F(x)+F(y)+F(0) is the bilinear map read off the basis pairs
            bool quad = true;
            for (int x = 1; x < 256 && quad; x++) for (int y = x + 1; y < 256 && quad; y++) {
                int val = F[x ^ y] ^ F[x] ^ F[y] ^ F[0], bil = 0;
                for (int i = 0; i < 8; i++) bil |= fval(S[i], x, y) << i;
                if (val != bil) quad = false;
            }
            if (!quad || !is_dr(S, 8)) continue;   // only quadratic APN functions serve as controls
            napn++;
            u32 C[256]; combos(S, 8, C);
            bool nb[256] = {false}; for (int c = 1; c < 256; c++) if (!pf8(C[c])) nb[c] = true;
            std::vector<u32> best; int M = max_subspace(nb, best); Mh[M]++;
            if (M < 4 || ctl >= 6) continue;
            // a DDR 4-space U, then W5 = U + <s> with the most non-bent forms, and T completing it
            std::vector<u32> B(best.begin(), best.begin() + 4);
            u32 u4[4]; for (int i = 0; i < 4; i++) u4[i] = C[B[i]];
            bool ddr4 = is_ddr(u4, 4);
            std::vector<u32> sp = {0}; for (u32 b : B) { size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ b); }
            int bc = -1, bn = -1;
            for (u32 c = 1; c < 256; c++) { bool insp = false; for (u32 s : sp) if (s == c) insp = true; if (insp) continue; int kk = 0; for (u32 s : sp) if (nb[s ^ c]) kk++; if (kk > bn) { bn = kk; bc = (int)c; } }
            B.push_back((u32)bc); { size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ (u32)bc); }
            std::vector<u32> Tc; for (u32 c = 1; c < 256 && Tc.size() < 3; c++) { bool insp = false; for (u32 s : sp) if (s == c) insp = true; if (insp) continue; Tc.push_back(c); size_t m = sp.size(); for (size_t i = 0; i < m; i++) sp.push_back(sp[i] ^ c); }
            u32 w[5], t[3]; for (int i = 0; i < 5; i++) w[i] = C[B[i]]; for (int i = 0; i < 3; i++) t[i] = C[Tc[i]];
            int tin = 0; bool found = false; Dec d = decide(w, t, &tin, &found);
            printf("function %d: M = %d, U DDR %s, W5 non-bent %d, radpts %d, A6 %lld, true cosets %d/7, planes %lld, solids %lld, true solid found %s, extensions %lld, %.0f ms\n",
                   nf, M, ddr4 ? "yes" : "NO", bn + 15, d.nrad, d.nA, tin, d.nplanes, d.nsolids, found ? "yes" : "NO", d.next, d.ms);
            printf("  U: %016llx %016llx %016llx %016llx\n", (unsigned long long)to_rows(u4[0]), (unsigned long long)to_rows(u4[1]), (unsigned long long)to_rows(u4[2]), (unsigned long long)to_rows(u4[3]));
            if (!ddr4 || tin != 7 || !found || d.next < 1) fails++;
            ctl++;
        }
        printf("# %d tables, %d with an 8-dim DR form space; M histogram:", nf, napn); for (int m = 0; m <= 8; m++) if (Mh[m]) printf(" M=%d:%d", m, Mh[m]); printf("\n");
        printf(fails ? "LUT CONTROLS FAILED\n" : "lut controls ok (%d)\n", ctl);
        return fails ? 1 : 0;
    }
    fprintf(stderr, "unknown mode\n"); return 1;
}
