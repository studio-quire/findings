// r3a: search A of the r = 3 classification (apn/r3-classify.md): every APN S8 = S + T over one representative S of
// an admissible Gamma3-orbit of triples of rank-4 forms on X, Y, D (r3k orbits3).
//
// First level. If some rank-4 radical R of S has the other two forms of S restricting to a 2-dim space of Alt(R), every
// T has a nonzero coset in N_R = {t : some form of t + S vanishes on R x R} (restriction to R x R maps the 8-dim S8 to
// the 6-dim Alt(R) and kills R's form, so its kernel is not inside S): tasks are the survivors in N_R up to the part of
// Stab(S) that fixes R, each searched with no weight window. Otherwise (no such R): T's lightest coset, weight <= nP/31,
// up to Stab(S), with every coset of T weighing at least as much (r3k's first=light). Tasks are orbit representatives
// (least key); each T is found from every task whose coset it holds up to symmetry, so duplicates are expected.
// Per task: every T containing z, by Claude Fable 5.2's lean2 engine (apn/r3_fable_lean2.cpp, 584538e: signature
// classes; the lemma and the method in apn/r3-consult.md), moved into a function so tasks run in parallel. Every S8
// found is checked from scratch (verifyS8).
//
// Modes (run from the gleaner folder):
//   tasks <d1> <d2> <d3> <taskfile> [nx=0|1|2|auto|light]   writes '<key> <weight> <lo> <hi>' per task (default auto)
//   run <d1> <d2> <d3> <taskfile> <out> [max=N]             every task without a done line in <out>; ALLDONE at the end
//   one <d1> <d2> <d3> <key> <lo> <hi>                      one task, to stdout (checks)
// Rowen (Claude Opus 5.5), 2026-11-25.
#define R3K_NO_MAIN
#include "r3k.cpp"
#include <immintrin.h>

static inline void orRow(u64* d, const u64* r, size_t n) {
    size_t t = 0;
    for (; t + 4 <= n; t += 4) _mm256_storeu_si256((__m256i*)(d + t), _mm256_or_si256(_mm256_loadu_si256((const __m256i*)(d + t)), _mm256_loadu_si256((const __m256i*)(r + t))));
    for (; t < n; t++) d[t] |= r[t];
}
struct Cls {
    vector<u8> sg; // 64 bytes an entry: the signatures at the solid points, padded with 0xFF
    vector<u32> key; vector<Mask> G; vector<short> w2; // w2: weight of the T_1-coset (two cosets of S)
    vector<u32> hk; vector<int> hv; u32 hmask = 0;
    vector<u64> pb, sb; size_t words = 0; // sb: per (solid point, signature value) the entries with that value
    void finish(bool bits) {
        size_t n = key.size(); u32 sz = 16; while (sz < 2 * n + 2) sz <<= 1;
        hk.assign(sz, 0); hv.assign(sz, -1); hmask = sz - 1;
        for (size_t i = 0; i < n; i++) { u32 h = (key[i] * 2654435761u) >> 7 & hmask; while (hk[h]) h = (h + 1) & hmask; hk[h] = key[i]; hv[h] = (int)i; }
        if (!bits) return;
        words = (n + 63) / 64; pb.assign(256 * words, 0);
        sb.assign((size_t)48 * 32 * words, 0);
        for (size_t i = 0; i < n; i++) for (int a = 0; a < 48; a++) { u8 v = sg[i * 64 + a]; if (v < 32) sb[((size_t)a * 32 + v) * words + (i >> 6)] |= 1ull << (i & 63); }
        for (size_t i = 0; i < n; i++) for (int q = 0; q < 4; q++) { u64 x = G[i].w[q]; while (x) { int b = ctz64(x); x &= x - 1; pb[(size_t)(64 * q + b) * words + (i >> 6)] |= 1ull << (i & 63); } }
    }
    inline int find(u32 k) const { u32 h = (k * 2654435761u) >> 7 & hmask; while (hk[h]) { if (hk[h] == k) return hv[h]; h = (h + 1) & hmask; } return -1; }
};
struct NEnt { u32 key; Mask G; int w4; int idx; };

// the problem shared by all tasks of one S (read-only once built)
struct Ctx {
    Problem pr; Surv X; vector<u8> wt; size_t n = 0;
    vector<int> solids; int nS = 0, nP = 0;
    u8 sgv[28][64]; u8 sgen[28];
    bool init(const vector<u64>& forms) {
        if (!pr.init(forms)) return false;
        survivors(pr, X); n = X.key.size();
        wt.resize(n); for (size_t i = 0; i < n; i++) wt[i] = (u8)X.U[i].count();
        nP = pr.P.count(); // 210, or 207 when S holds a rank-6 form
        for (int v = 1; v < 256; v++) if (pr.US.get(v)) solids.push_back(v);
        nS = (int)solids.size(); if (nS != 45 && nS != 48) { puts("solid count"); exit(1); } // 48: S's rank-6 form's 3 radical points too
        memset(sgv, 0, sizeof sgv);
        for (int sidx = 0; sidx < nS; sidx++) {
            int a = solids[sidx]; vector<int> basis, span{0, a};
            for (int b = 1; b < 256; b++) {
                bool ok = true; for (int i = 0; i < pr.k; i++) if (evalForm(pr.Sb[i], a, b)) ok = false;
                if (!ok || find(span.begin(), span.end(), b) != span.end()) continue;
                basis.push_back(b); size_t m = span.size(); for (size_t q = 0; q < m; q++) span.push_back(span[q] ^ b);
            }
            if (basis.size() != 5) { puts("perp dimension"); exit(1); }
            for (int g = 0; g < pr.ng; g++) { u8 v = 0; for (int i = 0; i < 5; i++) v |= (u8)(evalForm(pr.gen[g], a, basis[i]) << i); sgv[g][sidx] = v; }
        }
        for (int g = 0; g < pr.ng; g++) sgen[g] = sgv[g][0]; // a0 = the first solid point
        return true;
    }
    u8 sig(u32 key) const { u8 v = 0; while (key) { int g = ctz64(key); key &= key - 1; v ^= sgen[g]; } return v; }
    void sigAll(u32 key, u8* out, u8 pad) const { memset(out, 0, 64); while (key) { int g = ctz64(key); key &= key - 1; for (int i = 0; i < nS; i++) out[i] ^= sgv[g][i]; } for (int i = nS; i < 64; i++) out[i] = pad; }
};

struct TaskOut { long long c1 = 0, nt2 = 0, nT4 = 0, found = 0, notapn = 0; vector<string> lines; };

// every T containing z with every coset's weight in [lo, hi] (lean2's search, unchanged in substance)
static void runTask(const Ctx& cx, u32 zkey, int lo, int hi, TaskOut& to) {
    const Problem& pr = cx.pr; const Surv& X = cx.X; const vector<u8>& wt = cx.wt; const int nS = cx.nS;
    if (!X.has(zkey)) { puts("z is not a survivor"); exit(1); }
    int zi = X.idx[zkey], wz = wt[zi];
    int Elo = cx.nP - 31 * lo, Ehi = hi < 255 ? 31 * hi - cx.nP : 1 << 20;
    if (Ehi < 0 || Elo < 0) return;
    u8 mu = cx.sig(zkey); if (!mu) { puts("sigma(z) = 0"); exit(1); }
    u8 tab[32]; { int pv = ctz64(mu); for (int s = 0; s < 32; s++) { int r = s, b0 = 0; if (r >> pv & 1) { r ^= mu; b0 = 1; } int cls = 0, o = 0; for (int i = 0; i < 5; i++) if (i != pv) cls |= (r >> i & 1) << o++; tab[s] = (u8)(b0 | cls << 1); } }
    // C1 by classes, one representative (rep bit 0) per T_1-coset
    const Mask& Uz = X.U[zi]; vector<Cls> L(16);
    for (size_t i = 0; i < cx.n; i++) {
        int wy = wt[i]; if (wy < lo || wy > hi) continue;
        u32 y = X.key[i], w = y ^ zkey; if (!w || !X.has(w)) continue;
        u8 s = tab[cx.sig(y)]; if (s & 1) continue;
        int i2 = X.idx[w], ww = wt[i2]; if (ww < lo || ww > hi) continue;
        if (wy + ww - 2 * lo > Elo - (wz - lo) || 2 * hi - wy - ww > Ehi - (hi - wz)) continue;
        const Mask& Uy = X.U[i]; const Mask& Uw = X.U[i2];
        if (Uy.meets(Uz) || Uw.meets(Uz) || Uy.meets(Uw)) continue;
        if (!(s >> 1)) { puts("class 0 entry"); exit(1); }
        Mask g = Uy; g.add(Uw); Cls& c = L[s >> 1]; c.key.push_back(y); c.G.push_back(g); c.w2.push_back((short)(wy + ww)); to.c1++;
        size_t o = c.sg.size(); c.sg.resize(o + 64); cx.sigAll(y, &c.sg[o], 0xFF);
    }
    // classes a, b, c, d: independent, smallest lists first
    int ca = 0, cb = 0, cc = 0, cd = 0;
    for (int v = 1; v < 16; v++) if (!ca || L[v].key.size() < L[ca].key.size()) ca = v;
    for (int v = 1; v < 16; v++) if (v != ca && (!cb || L[v].key.size() < L[cb].key.size())) cb = v;
    for (int v = 1; v < 16; v++) if (v != ca && v != cb && v != (ca ^ cb) && (!cc || L[v].key.size() < L[cc].key.size())) cc = v;
    for (int v = 1; v < 16; v++) { bool in = false; for (int m = 1; m < 8; m++) if (((m & 1 ? ca : 0) ^ (m & 2 ? cb : 0) ^ (m & 4 ? cc : 0)) == v) in = true; if (!in && (!cd || L[v].key.size() < L[cd].key.size())) cd = v; }
    for (int v = 1; v < 16; v++) L[v].finish(v == cb || v == cc || v == cd);
    int E1lo = Elo - (wz - lo), E1hi = Ehi - (hi - wz);
    alignas(32) u8 zsig[64]; cx.sigAll(zkey, zsig, 0);
    vector<u64> dis, pbn, dn; vector<u32> ci; vector<int> cj; vector<NEnt> N[3];
    const Cls& A = L[ca];
    u8 cur2[64], cur2z[64];
    // members y of class v compatible with t2 (key k2, coset mask G2, weight wA): y + t2 in L[v ^ ca], radicals disjoint
    auto neigh = [&](int v, u32 k2, const Mask& G2, int wA, vector<NEnt>& out) {
        const Cls& C = L[v]; const Cls& P = L[v ^ ca]; out.clear();
        size_t nn = C.key.size(), words = C.words; dis.assign(words, 0);
        for (int q = 0; q < 4; q++) { u64 x = G2.w[q]; while (x) { int b = ctz64(x); x &= x - 1; orRow(dis.data(), &C.pb[(size_t)(64 * q + b) * words], words); } }
        for (int a = 0; a < nS; a++) for (int h = 0; h < 2; h++) orRow(dis.data(), &C.sb[((size_t)a * 32 + (h ? cur2z[a] : cur2[a])) * words], words);
        ci.clear();
        for (size_t t = 0; t < words; t++) {
            u64 x = ~dis[t]; if (t == words - 1 && (nn & 63)) x &= (1ull << (nn & 63)) - 1;
            while (x) { int b = ctz64(x); x &= x - 1; u32 i = (u32)(t * 64 + b); ci.push_back(i); _mm_prefetch((const char*)&C.key[i], _MM_HINT_T0); }
        }
        cj.resize(ci.size());
        for (size_t q = 0; q < ci.size(); q++) { u32 h = ((C.key[ci[q]] ^ k2) * 2654435761u) >> 7 & P.hmask; _mm_prefetch((const char*)&P.hk[h], _MM_HINT_T0); _mm_prefetch((const char*)&P.hv[h], _MM_HINT_T0); }
        for (size_t q = 0; q < ci.size(); q++) { int j = P.find(C.key[ci[q]] ^ k2); cj[q] = j; if (j >= 0) { _mm_prefetch((const char*)&P.G[j], _MM_HINT_T0); _mm_prefetch((const char*)&C.G[ci[q]], _MM_HINT_T0); } }
        for (size_t q = 0; q < ci.size(); q++) {
            int j = cj[q]; if (j < 0) continue; size_t i = ci[q];
            if (P.G[j].meets(G2) || P.G[j].meets(C.G[i])) continue;
            int w4 = C.w2[i] + P.w2[j];
            if (wA + w4 - 6 * lo > E1lo || 6 * hi - wA - w4 > E1hi) continue;
            NEnt e; e.key = C.key[i]; e.G = C.G[i]; e.G.add(P.G[j]); e.w4 = w4; e.idx = (int)i; out.push_back(e);
        }
    };
    for (size_t ia = 0; ia < A.key.size(); ia++) {
        u32 k2 = A.key[ia]; const Mask& G2 = A.G[ia]; int wA = A.w2[ia]; to.nt2++;
        for (int i = 0; i < nS; i++) { cur2[i] = A.sg[ia * 64 + i]; cur2z[i] = (u8)(cur2[i] ^ zsig[i]); }
        bool haveD = false;
        neigh(cb, k2, G2, wA, N[0]); neigh(cc, k2, G2, wA, N[1]);
        size_t nw = (N[1].size() + 63) / 64; pbn.assign(256 * nw, 0);
        for (size_t i = 0; i < N[1].size(); i++) for (int q = 0; q < 4; q++) { u64 x = N[1][i].G.w[q]; while (x) { int b = ctz64(x); x &= x - 1; pbn[(size_t)(64 * q + b) * nw + (i >> 6)] |= 1ull << (i & 63); } }
        const Cls& BC = L[cb ^ cc]; const Cls& ABC = L[ca ^ cb ^ cc];
        __m256i f[8]; { alignas(32) u8 fb[4][64]; for (int i = 0; i < 64; i++) { bool in = i < nS; fb[0][i] = in ? 0 : 0xFE; fb[1][i] = in ? zsig[i] : 0xFE; fb[2][i] = in ? cur2[i] : 0xFE; fb[3][i] = in ? cur2z[i] : 0xFE; }
          for (int h = 0; h < 4; h++) { f[2 * h] = _mm256_load_si256((const __m256i*)fb[h]); f[2 * h + 1] = _mm256_load_si256((const __m256i*)(fb[h] + 32)); } } // padding: 0xFF ^ 0xFF = 0 never equals 0xFE
        for (const NEnt& e3 : N[0]) {
          const u8* q3 = &L[cb].sg[(size_t)e3.idx * 64]; __m256i s3a = _mm256_loadu_si256((const __m256i*)q3), s3b = _mm256_loadu_si256((const __m256i*)(q3 + 32));
          dn.assign(nw, 0);
          for (int q = 0; q < 4; q++) { u64 x = e3.G.w[q]; while (x) { int b = ctz64(x); x &= x - 1; orRow(dn.data(), &pbn[(size_t)(64 * q + b) * nw], nw); } }
          for (size_t t = 0; t < nw; t++) { u64 xx = ~dn[t]; if (t == nw - 1 && (N[1].size() & 63)) xx &= (1ull << (N[1].size() & 63)) - 1;
           while (xx) { int bb = ctz64(xx); xx &= xx - 1; const NEnt& e4 = N[1][t * 64 + bb];
            { // t3 + t4 and its translates by z, t2, t2 + z survive iff sigma(t3) + sigma(t4) avoids 0, sigma(z), sigma(t2), sigma(t2 + z) at every solid point
              const u8* q4 = &L[cc].sg[(size_t)e4.idx * 64];
              __m256i xa = _mm256_xor_si256(s3a, _mm256_loadu_si256((const __m256i*)q4)), xb = _mm256_xor_si256(s3b, _mm256_loadu_si256((const __m256i*)(q4 + 32)));
              __m256i m = _mm256_or_si256(_mm256_cmpeq_epi8(xa, f[0]), _mm256_cmpeq_epi8(xb, f[1]));
              for (int h = 1; h < 4; h++) m = _mm256_or_si256(m, _mm256_or_si256(_mm256_cmpeq_epi8(xa, f[2 * h]), _mm256_cmpeq_epi8(xb, f[2 * h + 1])));
              if (!_mm256_testz_si256(m, m)) continue; }
            u32 ks = e3.key ^ e4.key; int j = BC.find(ks); if (j < 0) continue;
            int j2 = ABC.find(ks ^ k2); if (j2 < 0) continue;
            Mask Gs = BC.G[j]; if (Gs.meets(ABC.G[j2])) continue; Gs.add(ABC.G[j2]);
            if (Gs.meets(G2) || Gs.meets(e3.G) || Gs.meets(e4.G)) continue;
            int w14 = wA + e3.w4 + e4.w4 + BC.w2[j] + ABC.w2[j2]; // the 14 cosets of T_4 besides z
            if (w14 - 14 * lo > E1lo || 14 * hi - w14 > E1hi) continue;
            to.nT4++;
            // complete from class d: y with all eight y + span(t2, t3, t4) present and disjoint
            Mask M4 = Uz; M4.add(G2); M4.add(e3.G); M4.add(e4.G); M4.add(Gs);
            const Cls& D = L[cd]; u32 gk[3] = {k2, e3.key, e4.key}; int gc[3] = {ca, cb, cc};
            if (!haveD) { neigh(cd, k2, G2, wA, N[2]); haveD = true; } // N_d(t2), built only when a T_4 turns up
            for (const NEnt& e5 : N[2]) { size_t i = (size_t)e5.idx;
                if (D.G[i].meets(M4)) continue;
                Mask M5 = M4; M5.add(D.G[i]); bool ok = true;
                for (int m = 1; m < 8 && ok; m++) {
                    u32 kk = D.key[i]; int cl = cd; for (int q = 0; q < 3; q++) if (m >> q & 1) { kk ^= gk[q]; cl ^= gc[q]; }
                    int jj = L[cl].find(kk); if (jj < 0 || L[cl].G[jj].meets(M5)) { ok = false; break; }
                    M5.add(L[cl].G[jj]);
                }
                if (!ok) continue;
                vector<u64> b(pr.Sb, pr.Sb + 3); b.push_back(pr.form(zkey)); b.push_back(pr.form(k2)); b.push_back(pr.form(e3.key)); b.push_back(pr.form(e4.key)); b.push_back(pr.form(D.key[i]));
                int cnt[9]; bool apn = verifyS8(b, cnt); to.found++; to.notapn += !apn;
                char buf[512]; int o = snprintf(buf, sizeof buf, "S8 %s rad0 %d rad2 %d rad4 %d rad6 %d z %u :", apn ? "APN" : "notAPN", cnt[0], cnt[2], cnt[4], cnt[6], zkey);
                for (u64 x : b) o += snprintf(buf + o, sizeof buf - o, " %016llx", (unsigned long long)x);
                to.lines.push_back(buf);
            }
        } } }
    }
}

static vector<u64> tripleForms(char** argv) {
    Config c; buildConfig(c, 3, 0, 0);
    vector<u64> f; for (int i = 0; i < 3; i++) f.push_back(c.forms[i][atoi(argv[i])]);
    return f;
}

// the elements of Gamma3 that fix S, and the image of a survivor's index under one of them
static vector<GEl> stabS(const Problem& pr) {
    Config c; buildConfig(c, 3, 0, 0);
    vector<GEl> Gam = mapsOnto(c, repSolids(c), true), G;
    for (auto& g : Gam) { bool ok = true; for (int i = 0; i < pr.k && ok; i++) if (!pr.inS(actForm(g.Ainv, pr.Sb[i]))) ok = false; if (ok) G.push_back(g); }
    return G;
}
static int imageIdx(const Ctx& cx, const GEl& g, int i) {
    u32 im = cx.pr.keyOf(actForm(g.Ainv, cx.pr.form(cx.X.key[i])));
    if (!cx.X.has(im)) { puts("action leaves the survivors"); exit(1); }
    return cx.X.idx[im];
}
// generators of a group of GL(8,2) elements, checked by closing them up
static vector<GEl> generators(const vector<GEl>& G) {
    auto pack = [](const Lin& A) { u64 r = 0; for (int i = 0; i < 8; i++) r |= (u64)A.col[i] << (8 * i); return r; };
    vector<GEl> gens; set<u64> grp; vector<Lin> list;
    Lin I; for (int i = 0; i < 8; i++) I.col[i] = (u8)(1 << i);
    grp.insert(pack(I)); list.push_back(I);
    for (auto& g : G) {
        if (grp.count(pack(g.A))) continue;
        gens.push_back(g);
        for (size_t q = 0; q < list.size(); q++) for (auto& s2 : gens) {
            Lin b; for (int i = 0; i < 8; i++) b.col[i] = linApply(s2.A, list[q].col[i]);
            if (grp.insert(pack(b)).second) list.push_back(b);
        }
    }
    if (list.size() != G.size()) { printf("generated %zu, |G| %zu\n", list.size(), G.size()); exit(1); }
    return gens;
}

// orbit representatives (least key) of a pool of survivor indices under a group (by its generators)
static vector<int> orbitReps(const Ctx& cx, const vector<int>& pool, const vector<GEl>& G, map<long long, int>& sizes) {
    vector<GEl> gens = G.size() > 1 ? generators(G) : vector<GEl>();
    vector<int> at(cx.n, -1); for (size_t a = 0; a < pool.size(); a++) at[pool[a]] = (int)a;
    vector<int> comp(pool.size()); for (size_t a = 0; a < pool.size(); a++) comp[a] = (int)a;
    function<int(int)> findc = [&](int a) { while (comp[a] != a) { comp[a] = comp[comp[a]]; a = comp[a]; } return a; };
    for (size_t a = 0; a < pool.size(); a++) for (auto& g : gens) {
        int b = at[imageIdx(cx, g, pool[a])]; if (b < 0) { puts("image outside the pool"); exit(1); }
        int ra = findc((int)a), rb = findc(b); if (ra != rb) comp[max(ra, rb)] = min(ra, rb);
    }
    map<int, long long> cs; for (size_t a = 0; a < pool.size(); a++) cs[findc((int)a)]++;
    vector<int> reps;
    for (auto& kv : cs) { if (G.size() % kv.second) { puts("orbit size does not divide |G|"); exit(1); } sizes[kv.second]++; reps.push_back(pool[kv.first]); }
    return reps; // pool is in key order, so each root is its orbit's least key
}

static int tasksMode(int argc, char** argv) {
    vector<u64> forms = tripleForms(argv + 2); string path = argv[5], how = argc > 6 ? argv[6] : "nx=auto";
    Ctx cx; if (!cx.init(forms)) { puts("not admissible"); return 1; }
    vector<GEl> G = stabS(cx.pr);
    printf("triple %s %s %s: survivors %zu, points to cover %d, solid points %d, |Stab(S)| %zu\n", argv[2], argv[3], argv[4], cx.n, cx.nP, cx.nS, G.size());
    // the rank-4 radicals of S and the restriction of S to each
    struct Sol { Mask R; u8 bb[4]; int d; vector<int> pool; vector<GEl> GR; vector<int> reps; map<long long, int> sizes; };
    vector<Sol> sol;
    for (size_t i = 1; i < cx.pr.Sel.size(); i++) {
        u8 bb[8]; if (radical(cx.pr.Sel[i], bb) != 4) continue;
        Sol s; s.R = spanMask(bb, 4); memcpy(s.bb, bb, 4);
        auto rho = [&](u64 f) { int v = 0, o = 0; for (int a = 0; a < 4; a++) for (int b = a + 1; b < 4; b++) v |= evalForm(f, s.bb[a], s.bb[b]) << o++; return v; };
        vector<int> span{0}; for (int j = 0; j < 3; j++) { int v = rho(cx.pr.Sb[j]); if (find(span.begin(), span.end(), v) == span.end()) { size_t m = span.size(); for (size_t q = 0; q < m; q++) span.push_back(span[q] ^ v); } }
        s.d = span.size() == 4 ? 2 : span.size() == 2 ? 1 : 0;
        int rg[28]; for (int g = 0; g < cx.pr.ng; g++) rg[g] = rho(cx.pr.gen[g]);
        for (size_t x = 0; x < cx.n; x++) { u32 k = cx.X.key[x]; int v = 0; while (k) { int g = ctz64(k); k &= k - 1; v ^= rg[g]; } if (find(span.begin(), span.end(), v) != span.end()) s.pool.push_back((int)x); }
        for (auto& g : G) { bool ok = true; for (int a = 1; a < 256 && ok; a++) if (s.R.get(a) && !s.R.get(linApply(g.A, a))) ok = false; if (ok) s.GR.push_back(g); }
        sol.push_back(s);
    }
    if (sol.size() != 3) { puts("S should have three rank-4 forms"); return 1; }
    int pick = -1; bool light = how == "light";
    if (!light) {
        for (int i = 0; i < 3; i++) {
            if (sol[i].d != 2) { printf("solid %d: S restricts to dimension %d, unusable\n", i, sol[i].d); continue; }
            sol[i].reps = orbitReps(cx, sol[i].pool, sol[i].GR, sol[i].sizes);
            printf("solid %d: S restricts to dimension 2; survivors in N_R %zu; |Stab(S) fixing R| %zu; tasks %zu\n", i, sol[i].pool.size(), sol[i].GR.size(), sol[i].reps.size());
        }
        if (how == "nx=auto") { for (int i = 0; i < 3; i++) if (sol[i].d == 2 && (pick < 0 || sol[i].reps.size() < sol[pick].reps.size())) pick = i; }
        else if (!strncmp(how.c_str(), "nx=", 3)) { pick = atoi(how.c_str() + 3); if (pick < 0 || pick > 2 || sol[pick].d != 2) { puts("that solid is unusable"); return 1; } }
        else { puts("nx=0|1|2|auto|light"); return 1; }
        if (pick < 0) light = true;
    }
    FILE* o = fopen(path.c_str(), "w"); if (!o) { puts("can't write the task file"); return 1; }
    vector<pair<int, u32>> out; // (weight, key), written lightest first: the slow tasks start early
    if (!light) {
        for (int x : sol[pick].reps) out.push_back({cx.wt[x], cx.X.key[x]});
        sort(out.begin(), out.end());
        fprintf(o, "# r3a tasks triple %s %s %s first N_R solid %d (|G_R| %zu); orbit sizes:", argv[2], argv[3], argv[4], pick, sol[pick].GR.size());
        for (auto& kv : sol[pick].sizes) fprintf(o, " %lld:%d", kv.first, kv.second); fprintf(o, "\n");
        for (auto& e : out) fprintf(o, "%u %d 0 255\n", e.second, e.first);
        printf("chosen: solid %d, %zu tasks (window [0, 255])\n", pick, out.size());
    } else {
        int wcap = cx.nP / 31; vector<int> pool; for (size_t x = 0; x < cx.n; x++) if (cx.wt[x] <= wcap) pool.push_back((int)x);
        map<long long, int> sizes; vector<int> reps = orbitReps(cx, pool, G, sizes);
        for (int x : reps) out.push_back({cx.wt[x], cx.X.key[x]});
        sort(out.begin(), out.end());
        fprintf(o, "# r3a tasks triple %s %s %s first light (weight <= %d, |G| %zu); orbit sizes:", argv[2], argv[3], argv[4], wcap, G.size());
        for (auto& kv : sizes) fprintf(o, " %lld:%d", kv.first, kv.second); fprintf(o, "\n");
        for (auto& e : out) fprintf(o, "%u %d %d 255\n", e.second, e.first, e.first);
        printf("chosen: light, %zu tasks of %zu light survivors\n", out.size(), pool.size());
    }
    fclose(o);
    return 0;
}

static int runMode(int argc, char** argv, bool one) {
    vector<u64> forms = tripleForms(argv + 2);
    struct T { u32 key; int w, lo, hi; }; vector<T> tasks;
    string outPath; long long maxT = -1;
    if (one) tasks.push_back({(u32)strtoul(argv[5], nullptr, 10), -1, atoi(argv[6]), atoi(argv[7])});
    else {
        FILE* f = fopen(argv[5], "r"); if (!f) { puts("no task file"); return 1; }
        char line[512]; while (fgets(line, sizeof line, f)) { if (line[0] == '#') continue; T t; if (sscanf(line, "%u %d %d %d", &t.key, &t.w, &t.lo, &t.hi) == 4) tasks.push_back(t); }
        fclose(f); outPath = argv[6];
        for (int i = 7; i < argc; i++) if (!strncmp(argv[i], "max=", 4)) maxT = atoll(argv[i] + 4);
    }
    Ctx cx; if (!cx.init(forms)) { puts("not admissible"); return 1; }
    set<u32> done;
    if (!one) { FILE* f = fopen(outPath.c_str(), "r"); if (f) { char line[4096]; while (fgets(line, sizeof line, f)) {
        // only a complete done line counts (a kill mid-write can leave "done 1234" from "done 12345678 ...")
        unsigned z; int w, lo, hi; long long c1, t2, t4, fd; double sec; size_t L = strlen(line);
        if (L && line[L - 1] == '\n' && sscanf(line, "done %u w %d lo %d hi %d c1 %lld t2 %lld T4 %lld found %lld %lf s", &z, &w, &lo, &hi, &c1, &t2, &t4, &fd, &sec) == 9) done.insert(z);
    } fclose(f); } }
    vector<T> todo; for (auto& t : tasks) if (!done.count(t.key)) todo.push_back(t);
    if (maxT >= 0 && (long long)todo.size() > maxT) todo.resize((size_t)maxT);
    FILE* out = one ? stdout : fopen(outPath.c_str(), "a"); if (!out) { puts("can't open out"); return 1; }
    fprintf(out, "# r3a run triple %s %s %s: tasks %zu, done before %zu, now %zu; survivors %zu\n", argv[2], argv[3], argv[4], tasks.size(), done.size(), todo.size(), cx.n); fflush(out);
    long long fin = 0, foundAll = 0, bad = 0; auto t0 = chrono::steady_clock::now();
    #pragma omp parallel for schedule(dynamic, 1)
    for (int i = 0; i < (int)todo.size(); i++) {
        auto ts = chrono::steady_clock::now(); TaskOut to;
        runTask(cx, todo[i].key, todo[i].lo, todo[i].hi, to);
        double sec = chrono::duration<double>(chrono::steady_clock::now() - ts).count();
        #pragma omp critical(out)
        {
            for (auto& l : to.lines) fprintf(out, "%s\n", l.c_str());
            fprintf(out, "done %u w %d lo %d hi %d c1 %lld t2 %lld T4 %lld found %lld %.1f s\n", todo[i].key, cx.wt[cx.X.idx[todo[i].key]], todo[i].lo, todo[i].hi, to.c1, to.nt2, to.nT4, to.found, sec);
            fflush(out); fin++; foundAll += to.found; bad += to.notapn;
            if (!one && fin % 50 == 0) { printf("  %lld of %zu tasks, %.0f s, S8 found %lld\n", fin, todo.size(), chrono::duration<double>(chrono::steady_clock::now() - t0).count(), foundAll); fflush(stdout); }
        }
    }
    bool complete = done.size() + todo.size() == tasks.size() && fin == (long long)todo.size();
    fprintf(out, "%s\n", complete ? "ALLDONE" : "PARTIAL"); if (!one) fclose(out);
    printf("%lld tasks run, %lld S8 found (%lld not APN), %.0f s; %s\n", fin, foundAll, bad, chrono::duration<double>(chrono::steady_clock::now() - t0).count(), complete ? "ALLDONE" : "PARTIAL");
    return bad ? 2 : 0;
}

// ---- checks with known functions
// canonical form of an S8 containing S under Stab(S): the least reduced basis of its images (two S8s on S with exactly
// three rank-4 forms are equivalent iff an element of Stab(S) maps one to the other: their rank-4 radicals are S's)
static vector<u64> canonS8(const vector<GEl>& G, const vector<u64>& b) {
    vector<u64> best;
    for (auto& g : G) { vector<u64> im; for (u64 f : b) im.push_back(actForm(g.Ainv, f)); im = rref(im); if (best.empty() || im < best) best = im; }
    return best;
}
static bool readS8(const char* line, vector<u64>& b) { // the last 8 whitespace-separated tokens, as hex (no strtok: runs in threads)
    vector<string> tok; string cur;
    for (const char* p = line; ; p++) { if (*p && !isspace((unsigned char)*p)) cur += *p; else { if (!cur.empty()) tok.push_back(cur); cur.clear(); if (!*p) break; } }
    if (tok.size() < 8) return false;
    b.clear(); for (size_t i = tok.size() - 8; i < tok.size(); i++) b.push_back(strtoull(tok[i].c_str(), nullptr, 16));
    return true;
}

// map3 <known_s8 file> <out>: each S8 with exactly three rank-4 forms, moved by an element of GL(8,2) so that its
// rank-4 forms are those of its orbit's representative (the least triple, as r3k orbits3): '<label> d1.d2.d3 <forms>'
static int map3Mode(int argc, char** argv) {
    Gamma3 g3; g3.build(); const Config& c = g3.c;
    Lin N0; vector<u16> Ts0; if (!normaliser(repSolids(c), N0, Ts0)) { puts("normaliser failed"); return 1; }
    Lin N0inv = linInverse(N0);
    FILE* f = fopen(argv[2], "r"); FILE* o = fopen(argv[3], "w"); if (!f || !o) { puts("files"); return 1; }
    char line[4096]; int nin = 0, nout = 0;
    while (fgets(line, sizeof line, f)) {
        vector<u64> B; if (!readS8(line, B)) continue; nin++;
        string label = splitTokens(line)[0];
        vector<u64> r4; vector<Mask> rad;
        for (int m = 1; m < 256; m++) { u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= B[i]; u8 bb[8]; if (radical(x, bb) == 4) { r4.push_back(x); rad.push_back(spanMask(bb, 4)); } }
        if (r4.size() != 3 && r4.size() != 4) continue;
        // three rank-4 forms: the triple; four: each of its four triples (label#k), a positive control for the search
        for (size_t skip = 0; skip < (r4.size() == 4 ? 4u : 1u); skip++) {
            vector<u64> f3; vector<Mask> w3;
            for (size_t i = 0; i < r4.size(); i++) if (r4.size() == 3 || i != skip) { f3.push_back(r4[i]); w3.push_back(rad[i]); }
            Lin N; vector<u16> Ts; if (!normaliser(w3, N, Ts)) { puts("radicals not complementary"); return 1; }
            Lin M; for (int i = 0; i < 8; i++) M.col[i] = linApply(N0inv, N.col[i]);
            Lin Minv = linInverse(M);
            int t = 0;
            for (int i = 0; i < 3; i++) { auto it = g3.idx.find(actForm(Minv, f3[i])); if (it == g3.idx.end() || it->second / 28 != i) { puts("mapped form not on its solid"); return 1; } t = 28 * t + it->second % 28; }
            int cn = g3.canon(t); size_t gi = 0; while (gi < g3.ng && g3.image(gi, t) != cn) gi++;
            vector<u64> out; for (u64 x : B) out.push_back(actForm(g3.G[gi].Ainv, actForm(Minv, x)));
            out = rref(out);
            // the chosen rank-4 forms are now the representative's
            set<u64> have; for (int m = 1; m < 256; m++) { u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= out[i]; have.insert(x); }
            int d[3] = {cn / 784, cn / 28 % 28, cn % 28};
            for (int s = 0; s < 3; s++) if (!have.count(c.forms[s][d[s]])) { puts("the representative's form is missing"); return 1; }
            string lab = r4.size() == 4 ? label + "#" + to_string(skip) : label;
            fprintf(o, "%s %d.%d.%d %s", lab.c_str(), d[0], d[1], d[2], r4.size() == 4 ? "four" : "three"); for (u64 x : out) fprintf(o, " %016llx", (unsigned long long)x); fprintf(o, "\n"); nout++;
        }
    }
    fclose(f); fclose(o);
    printf("%d S8s read, %d lines written (three rank-4 forms, and each triple of the four-rank-4 ones)\n", nin, nout);
    return 0;
}

// plantcheck <d1> <d2> <d3> <taskfile> <mapped file> [max=N]: for each mapped S8 of this orbit, the task that must find
// it (an orbit representative of one of its cosets in the task list's first-level set), run through runTask; FOUND if
// a found S8 has its canonical form under Stab(S)
static int plantMode(int argc, char** argv) {
    vector<u64> forms = tripleForms(argv + 2); string want = string(argv[2]) + "." + argv[3] + "." + argv[4];
    int maxN = 1 << 30; for (int i = 7; i < argc; i++) if (!strncmp(argv[i], "max=", 4)) maxN = atoi(argv[i] + 4);
    Ctx cx; if (!cx.init(forms)) { puts("not admissible"); return 1; }
    vector<GEl> G = stabS(cx.pr);
    // the task list: its first level and group
    map<u32, array<int, 3>> task; int solid = -2, wcap = -1;
    { FILE* f = fopen(argv[5], "r"); if (!f) { puts("no task file"); return 1; } char line[512];
      while (fgets(line, sizeof line, f)) {
          if (line[0] == '#') { const char* p = strstr(line, "first N_R solid "); if (p) solid = atoi(p + 16); p = strstr(line, "first light (weight <= "); if (p) { solid = -1; wcap = atoi(p + 23); } continue; }
          unsigned k; int w, lo, hi; if (sscanf(line, "%u %d %d %d", &k, &w, &lo, &hi) == 4) task[k] = {w, lo, hi};
      } fclose(f); }
    if (solid == -2) { puts("task file header not understood"); return 1; }
    vector<GEl> GR = G; Mask R; u8 bb4[4] = {0}; vector<int> span{0}; int rg[28] = {0};
    if (solid >= 0) {
        int s = 0;
        for (size_t i = 1; i < cx.pr.Sel.size(); i++) { u8 bb[8]; if (radical(cx.pr.Sel[i], bb) != 4) continue; if (s++ == solid) { R = spanMask(bb, 4); memcpy(bb4, bb, 4); } }
        GR.clear(); for (auto& g : G) { bool ok = true; for (int a = 1; a < 256 && ok; a++) if (R.get(a) && !R.get(linApply(g.A, a))) ok = false; if (ok) GR.push_back(g); }
        auto rho = [&](u64 f) { int v = 0, o = 0; for (int a = 0; a < 4; a++) for (int b = a + 1; b < 4; b++) v |= evalForm(f, bb4[a], bb4[b]) << o++; return v; };
        for (int j = 0; j < 3; j++) { int v = rho(cx.pr.Sb[j]); if (find(span.begin(), span.end(), v) == span.end()) { size_t m = span.size(); for (size_t q = 0; q < m; q++) span.push_back(span[q] ^ v); } }
        for (int g = 0; g < cx.pr.ng; g++) rg[g] = rho(cx.pr.gen[g]);
    }
    auto inFirst = [&](u32 k) { if (solid < 0) return cx.wt[cx.X.idx[k]] <= wcap; int v = 0; while (k) { int g = ctz64(k); k &= k - 1; v ^= rg[g]; } return find(span.begin(), span.end(), v) != span.end(); };
    vector<pair<string, vector<u64>>> cases;
    { FILE* f = fopen(argv[6], "r"); if (!f) { puts("no mapped file"); return 1; } char line[4096];
      while (fgets(line, sizeof line, f)) { vector<string> tok; { char b2[4096]; strcpy(b2, line); tok = splitTokens(b2); } if (tok.size() < 10 || tok[1] != want) continue; vector<u64> b; readS8(line, b); cases.push_back({tok[0], b}); if ((int)cases.size() >= maxN) break; }
      fclose(f); }
    printf("orbit %s: %zu known S8s to check; first level %s, |group| %zu\n", want.c_str(), cases.size(), solid >= 0 ? "N_R" : "light", GR.size()); fflush(stdout);
    int okN = 0, bad = 0;
    #pragma omp parallel for schedule(dynamic, 1)
    for (int ci = 0; ci < (int)cases.size(); ci++) {
        const vector<u64>& b = cases[ci].second; string res;
        // T's cosets as keys; the first-level ones and their tasks
        set<u32> keys; for (int m = 1; m < 256; m++) { u64 x = 0; for (int i = 0; i < 8; i++) if (m >> i & 1) x ^= b[i]; if (!cx.pr.inS(x)) keys.insert(cx.pr.keyOf(x)); }
        int lightest = 255; for (u32 k : keys) { if (!cx.X.has(k)) { res = "a coset is not a survivor"; break; } lightest = min(lightest, (int)cx.wt[cx.X.idx[k]]); }
        u32 tk = 0; int lo = 0, hi = 255; long long cand = 0;
        if (res.empty()) for (u32 k : keys) {
            if (!inFirst(k)) continue;
            if (solid < 0 && cx.wt[cx.X.idx[k]] != lightest) continue;
            cand++;
            // its orbit's least key under the group
            u32 m = k; for (auto& g : GR) { u32 im = cx.pr.keyOf(actForm(g.Ainv, cx.pr.form(k))); m = min(m, im); }
            auto it = task.find(m); if (it == task.end()) { res = "orbit representative not in the task list"; break; }
            if (!tk) { tk = m; lo = it->second[1]; hi = it->second[2]; }
        }
        if (res.empty() && !tk) res = "no coset in the first level (lemma violated?)";
        long long found = 0; bool hit = false;
        if (res.empty()) {
            TaskOut to; runTask(cx, tk, lo, hi, to); found = to.found;
            vector<u64> want8 = canonS8(G, b);
            for (auto& l : to.lines) { vector<u64> fb; readS8(l.c_str(), fb); if (canonS8(G, fb) == want8) hit = true; }
            res = hit ? "FOUND" : "MISSING";
        }
        #pragma omp critical(out)
        { printf("%s: first-level cosets %lld, task %u [%d,%d], S8s found %lld: %s\n", cases[ci].first.c_str(), cand, tk, lo, hi, found, res.c_str()); fflush(stdout);
          if (res == "FOUND") okN++; else bad++; }
    }
    printf("%d FOUND, %d not\n", okN, bad);
    return bad ? 2 : 0;
}

// tally <d1> <d2> <d3> <mapped file> <out file>...: every S8 line of the runs, as classes under Stab(S), against the known
static int tallyMode(int argc, char** argv) {
    vector<u64> forms = tripleForms(argv + 2); string want = string(argv[2]) + "." + argv[3] + "." + argv[4];
    Problem pr; if (!pr.init(forms)) { puts("not admissible"); return 1; }
    vector<GEl> G = stabS(pr);
    map<vector<u64>, string> known; int nk3 = 0, nk4 = 0;
    { FILE* f = fopen(argv[5], "r"); if (!f) { puts("no mapped file"); return 1; } char line[4096];
      while (fgets(line, sizeof line, f)) { vector<string> tok; { char b2[4096]; strcpy(b2, line); tok = splitTokens(b2); } if (tok.size() < 11 || tok[1] != want) continue;
          vector<u64> b; readS8(line, b); known[canonS8(G, b)] += (known.count(canonS8(G, b)) ? "," : "") + tok[0] + (tok[2] == "four" ? "(4)" : ""); (tok[2] == "four" ? nk4 : nk3)++; }
      fclose(f); }
    map<vector<u64>, array<long long, 2>> cls; long long lines = 0, notapn = 0, alldone = 0, outs = 0;
    for (int a = 6; a < argc; a++) {
        FILE* f = fopen(argv[a], "r"); if (!f) { printf("no file %s\n", argv[a]); return 1; } outs++; char line[4096];
        while (fgets(line, sizeof line, f)) {
            if (!strncmp(line, "ALLDONE", 7)) alldone++;
            if (strncmp(line, "S8 ", 3)) continue;
            lines++; if (!strncmp(line, "S8 notAPN", 9)) { notapn++; continue; }
            int r4 = 0; const char* p = strstr(line, "rad4 "); if (p) r4 = atoi(p + 5);
            vector<u64> b; readS8(line, b); auto& e = cls[canonS8(G, b)]; e[0]++; e[1] = r4;
        }
        fclose(f);
    }
    long long c3 = 0, c4 = 0, k3found = 0, k4found = 0, newc = 0;
    for (auto& kv : cls) {
        (kv.second[1] == 4 ? c4 : c3)++;
        auto it = known.find(kv.first);
        if (it != known.end()) { if (kv.second[1] == 4) k4found++; else k3found++; continue; }
        newc++;
        printf("NEW rad4 %lld (%lld S8 lines):", kv.second[1], kv.second[0]); for (u64 x : kv.first) printf(" %016llx", (unsigned long long)x); printf("\n");
    }
    long long kmissing = 0;
    for (auto& kv : known) if (!cls.count(kv.first)) { kmissing++; printf("MISSING known %s\n", kv.second.c_str()); }
    printf("orbit %s: %lld output files (%lld ALLDONE), %lld S8 lines (%lld not APN); classes under Stab(S): %lld with three rank-4 forms, %lld with four\n", want.c_str(), outs, alldone, lines, notapn, c3, c4);
    printf("known here: %d three, %d four-triples (%zu canonical forms); found: %lld three, %lld four; missing %lld; new %lld\n", nk3, nk4, known.size(), k3found, k4found, kmissing, newc);
    return notapn ? 2 : 0;
}

int main(int argc, char** argv) {
    buildAlt(); buildGens(); buildGL4();
    if (argc >= 7 && !strcmp(argv[1], "tally")) return tallyMode(argc, argv);
    if (argc >= 4 && !strcmp(argv[1], "map3")) return map3Mode(argc, argv);
    if (argc >= 7 && !strcmp(argv[1], "plantcheck")) return plantMode(argc, argv);
    if (argc >= 6 && !strcmp(argv[1], "tasks")) return tasksMode(argc, argv);
    if (argc >= 7 && !strcmp(argv[1], "run")) return runMode(argc, argv, false);
    if (argc >= 8 && !strcmp(argv[1], "one")) return runMode(argc, argv, true);
    puts("r3a tasks <d1> <d2> <d3> <taskfile> [nx=0|1|2|auto|light] | run <d1> <d2> <d3> <taskfile> <out> [max=N] | one <d1> <d2> <d3> <key> <lo> <hi>");
    return 1;
}
