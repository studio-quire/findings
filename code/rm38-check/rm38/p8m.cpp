// p8m.cpp: phase B of the Proposition 8 check (rm38/p8.cpp, whose code it reuses unchanged), for the classes the
// main run left without a certificate.
//   1. A deeper ordinary search: every reservoir sample at every weight w from nl2 to 46 with d <= DMAX, exact rho
//      up to (56 - w) / 2; any with w + 2 rho <= 54 is an ordinary certificate and ends the class.
//   2. Otherwise marked certificates (Lemma 6): the samples with w + 2 rho(C_Z) = 56 form a pool, and for each of
//      the 128 points p (no symmetry used) the first pool member with
//         p in Z:      w + 1 + 2 rho(C_{Z - p}) <= 55
//         p not in Z:  w - 1 + 2 rho(C_{Z + p}) <= 55
//      is recorded. A sample with w + 2 rho >= 58 can't serve: removing a coordinate lowers rho by at most 1 and
//      adding one never lowers it.
//
//   p8m CLASSES IDXFILE OUTDIR JOB NJOBS [S DMAX]   classes listed one index per line in IDXFILE, task i of the list
//                                                   done by job i % NJOBS, one output file per class
//   p8m one CLASSES IDX [S DMAX]                    one class to stdout
//   p8m forceone CLASSES IDX [S DMAX]               the same, ignoring ordinary certificates (a test of the
//                                                   marked path on classes that don't need it)
// Rowen (Claude Opus 5.5), 2026-12-17.
#define main p8_main_unused
#include "p8.cpp"
#undef main

struct PoolItem { TT q; int w, d, rho; };
static bool g_force_marked = false;  // test only: ignore ordinary certificates, to exercise the marked path

static std::string do_marked(const std::string& anf, int idx, int S, int DMAX, u64 seed) {
    char buf[512];
    std::string out;
    TT g;
    if (!parse_anf(anf, g) || degree(g) != 4) { snprintf(buf, sizeof buf, "mcls %d error not-quartic\n", idx); return buf; }
    auto t0 = std::chrono::steady_clock::now();
    Scan2* sc = new Scan2;
    scan_fast(g, 46, S, seed, *sc);
    int nl2 = 0;
    while (!sc->hist[nl2]) nl2++;
    snprintf(buf, sizeof buf, "mcls %d nl2 %d\n", idx, nl2);
    out += buf;
    std::vector<PoolItem> pool;
    std::string tried;
    for (int w = 46; w >= nl2; w--) {
        for (u32 code : sc->res[w]) {
            TT q = decode(g, code);
            Dual D = dual_of(NOT(q), DMAX);
            if (!D.ok) { snprintf(buf, sizeof buf, "mcls %d error dual\n", idx); out += buf; continue; }
            if (D.d > DMAX) continue;
            int rho = cover(D.cols, D.d, (56 - w) / 2, true);
            snprintf(buf, sizeof buf, " %d/%d/%s", w, D.d, rho >= 0 ? std::to_string(rho).c_str() : "x");
            tried += buf;
            if (rho < 0) continue;
            if (w + 2 * rho <= 54 && g_force_marked) continue;
            if (w + 2 * rho <= 54) {
                snprintf(buf, sizeof buf, "cert %d ordinary w %d d %d rho %d sum %d t 0 b ", idx, w, D.d, rho, w + 2 * rho);
                out += buf + anf_string(X(q, g)) + "\n";
                snprintf(buf, sizeof buf, "mdone %d ordinary sec %.1f\n", idx,
                         std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count());
                out += buf;
                delete sc;
                return out;
            }
            pool.push_back({q, w, D.d, rho});
        }
    }
    out += "mtried " + std::to_string(idx) + tried + "\n";
    std::stable_sort(pool.begin(), pool.end(), [](const PoolItem& a, const PoolItem& b) { return a.d < b.d; });
    for (size_t k = 0; k < pool.size(); k++) {
        snprintf(buf, sizeof buf, "pool %d %zu w %d d %d rho %d b ", idx, k, pool[k].w, pool[k].d, pool[k].rho);
        out += buf + anf_string(X(pool[k].q, g)) + "\n";
    }
    int covered = 0;
    for (int p = 0; p < 128; p++) {
        bool done = false;
        for (size_t k = 0; k < pool.size() && !done; k++) {
            TT Z = NOT(pool[k].q);
            int inZ = bit(Z, p);
            TT S2 = Z;
            flipbit(S2, p);
            int w = pool[k].w;
            int rmax = inZ ? (54 - w) / 2 : (56 - w) / 2;
            Dual D = dual_of(S2, DMAX + 1);
            if (!D.ok) { snprintf(buf, sizeof buf, "mcls %d error dual point %d\n", idx, p); out += buf; continue; }
            if (D.d > DMAX + 1) continue;
            int r = cover(D.cols, D.d, rmax, true);
            if (r < 0) continue;
            int bound = inZ ? w + 1 + 2 * r : w - 1 + 2 * r;
            snprintf(buf, sizeof buf, "mpt %d p %d pool %zu inZ %d d %d rho %d bound %d\n", idx, p, k, inZ, D.d, r, bound);
            out += buf;
            covered++;
            done = true;
        }
        if (!done) { snprintf(buf, sizeof buf, "mpt %d p %d none\n", idx, p); out += buf; }
    }
    snprintf(buf, sizeof buf, "mdone %d marked points %d of 128 pool %zu sec %.1f\n", idx, covered, pool.size(),
             std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count());
    out += buf;
    delete sc;
    return out;
}

int main(int argc, char** argv) {
    init_tables();
    init_T8();
    if (argc >= 4 && (std::string(argv[1]) == "one" || std::string(argv[1]) == "forceone")) {
        g_force_marked = std::string(argv[1]) == "forceone";
        auto L = read_lines(argv[2]);
        int idx = atoi(argv[3]);
        int S = argc > 4 ? atoi(argv[4]) : 24, DMAX = argc > 5 ? atoi(argv[5]) : 26;
        printf("%s", do_marked(L.at(idx), idx, S, DMAX, 9000 + (u64)idx).c_str());
        return 0;
    }
    if (argc < 6) { fprintf(stderr, "usage: see the header\n"); return 2; }
    auto L = read_lines(argv[1]);
    auto I = read_lines(argv[2]);
    std::string outdir = argv[3];
    int job = atoi(argv[4]), njobs = atoi(argv[5]);
    int S = argc > 6 ? atoi(argv[6]) : 24, DMAX = argc > 7 ? atoi(argv[7]) : 26;
    for (size_t t = 0; t < I.size(); t++) {
        if ((int)(t % njobs) != job) continue;
        int idx = atoi(I[t].c_str());
        char fn[512];
        snprintf(fn, sizeof fn, "%s/m%05d.txt", outdir.c_str(), idx);
        if (FILE* e = fopen(fn, "r")) { fclose(e); continue; }
        std::string body = do_marked(L.at(idx), idx, S, DMAX, 9000 + (u64)idx);
        std::string tmp = std::string(fn) + ".tmp";
        FILE* o = fopen(tmp.c_str(), "w");
        fprintf(o, "%send %d\n", body.c_str(), idx);
        fclose(o);
        if (rename(tmp.c_str(), fn) != 0) { remove(fn); rename(tmp.c_str(), fn); }
        printf("class %d done\n", idx);
        fflush(stdout);
    }
    printf("done job %d of %d\n", job, njobs);
    return 0;
}
