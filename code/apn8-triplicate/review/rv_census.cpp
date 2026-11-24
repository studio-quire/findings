// rv_census: reviewer's independent census of Baudrin-Galissant-Perrin's dimension-8 database for functions with a
// linear self-equivalence (A, I), A^2 + A + I = 0. Method (not t64_census's column-by-column search):
//   for every component v the radical of its polar form, by elimination; F is APN iff every nonzero a lies in exactly
//   one radical (checked for all functions: this also validates the decoding); if some radical has dimension > 2 the
//   function can't be a triplicate (all ranks are 6 or 8 there). Otherwise the 85 radicals are a spread, and any A as
//   above must send each a to another element of its radical (pi(Aa) = pi(a), A has no fixed point). So A e_i has two
//   candidates for each basis vector; backtrack over them, requiring A(x) in the radical of x for every x in the
//   span so far, then check A^2 + A + I = 0 and that A preserves all eight polar forms.
// Input: binary records of 9 uint32 (ccz_id, eight 28-bit masks: bit p of mask k = [x_i x_j in coordinate k], pairs
// i < j in lexicographic order), written by rv_dump.py.   Usage: rv_census <dump.bin> <hits out>
// Claude Fable 5.2 (review for Rowen), 2026-11-24.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <omp.h>
typedef uint32_t u32; typedef uint64_t u64; typedef uint8_t u8;

static inline int row(u64 m, int i) { return (int)((m >> (8 * i)) & 255); }
static inline int par(int x) { return __popcnt(x) & 1; }

// kernel of the symmetric 8x8 matrix m (rows as bytes); returns its dimension, basis in ker[]
static int kernel(u64 m, int* ker) {
    int r[8]; for (int i = 0; i < 8; i++) r[i] = row(m, i) | (1 << (8 + i));
    int used = 0, rank = 0;
    for (int c = 0; c < 8; c++) {
        int p = -1; for (int i = 0; i < 8; i++) if (!((used >> i) & 1) && ((r[i] >> c) & 1)) { p = i; break; }
        if (p < 0) continue;
        used |= 1 << p; rank++;
        for (int i = 0; i < 8; i++) if (i != p && ((r[i] >> c) & 1)) r[i] ^= r[p];
    }
    int d = 0; for (int i = 0; i < 8; i++) if (!((used >> i) & 1)) ker[d++] = r[i] >> 8;   // left kernel = kernel
    return d;
}

struct Fn { u64 B[8]; u8 fib[256]; };   // fib[a] = pi(a)
static inline int apply(const u8* A, int x) { int y = 0; for (int i = 0; i < 8; i++) if ((x >> i) & 1) y ^= A[i]; return y; }
static bool form_ok(const Fn& f, const u8* A) {
    u8 sq[8]; for (int i = 0; i < 8; i++) { sq[i] = (u8)(apply(A, A[i]) ^ A[i] ^ (1 << i)); if (sq[i]) return false; }
    for (int k = 0; k < 8; k++) for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) {
        int b0 = (row(f.B[k], i) >> j) & 1;
        int w = 0; for (int t = 0; t < 8; t++) if ((A[i] >> t) & 1) w ^= row(f.B[k], t);   // row vector A[i]^T B
        if (par(w & A[j]) != b0) return false;
    }
    return true;
}
static bool extend(const Fn& f, u8* A, u8* img, int i) {   // img[x] = A(x) for x < 2^i
    if (i == 8) return form_ok(f, A);
    int e = 1 << i, v = f.fib[e];
    for (int c = 1; c < 256; c++) {
        if (c == e || f.fib[c] != v) continue;
        bool ok = true;
        for (int x = 0; x < e && ok; x++) { int y = img[x] ^ c, z = x ^ e; if (y == z || f.fib[y] != f.fib[z]) ok = false; else img[z] = (u8)y; }
        if (!ok) continue;
        A[i] = (u8)c;
        if (extend(f, A, img, i + 1)) return true;
    }
    return false;
}

int main(int argc, char** argv) {
    if (argc < 3) return 2;
    FILE* in = fopen(argv[1], "rb"); if (!in) return 1;
    std::vector<u32> rec; { u32 buf[9]; while (fread(buf, 4, 9, in) == 9) rec.insert(rec.end(), buf, buf + 9); } fclose(in);
    long long n = (long long)rec.size() / 9, notapn = 0, classical = 0; std::vector<u32> hits;
    #pragma omp parallel for schedule(dynamic, 4096) reduction(+:notapn, classical)
    for (long long t = 0; t < n; t++) {
        const u32* r = &rec[9 * t]; Fn f; u8 M[8][8];
        for (int k = 0; k < 8; k++) {
            memset(M, 0, sizeof M); int p = 0;
            for (int i = 0; i < 8; i++) for (int j = i + 1; j < 8; j++) { if ((r[1 + k] >> p) & 1) { M[i][j] = 1; M[j][i] = 1; } p++; }
            u64 m = 0; for (int i = 0; i < 8; i++) { int b = 0; for (int j = 0; j < 8; j++) b |= M[i][j] << j; m |= (u64)b << (8 * i); }
            f.B[k] = m;
        }
        u64 Bv[256]; Bv[0] = 0; int cover[256] = {0}; bool small = true; memset(f.fib, 0, sizeof f.fib);
        for (int v = 1; v < 256; v++) {
            int low = 0; while (!((v >> low) & 1)) low++;
            Bv[v] = Bv[v & (v - 1)] ^ f.B[low];
            int ker[8]; int d = kernel(Bv[v], ker);
            if (d > 2) small = false;
            for (int c = 1; c < (1 << d); c++) { int x = 0; for (int b = 0; b < d; b++) if ((c >> b) & 1) x ^= ker[b]; cover[x]++; f.fib[x] = (u8)v; }
        }
        bool apn = true; for (int a = 1; a < 256; a++) if (cover[a] != 1) apn = false;
        if (!apn) { notapn++; continue; }
        if (!small) continue;
        classical++;
        u8 A[8], img[256]; img[0] = 0;
        if (extend(f, A, img, 0)) {
            #pragma omp critical
            hits.push_back(r[0]);
        }
    }
    FILE* out = fopen(argv[2], "w");
    for (size_t i = 0; i < hits.size(); i++) fprintf(out, "%u\n", hits[i]);
    fclose(out);
    printf("functions %lld, not APN %lld, classical spectrum (all radicals of dimension <= 2) %lld, with (A, I) %zu\n", n, notapn, classical, hits.size());
    return 0;
}
