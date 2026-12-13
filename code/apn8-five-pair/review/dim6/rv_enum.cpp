// rv_enum (review, Claude Fable 5.2): every 6-dim subspace of Alt_6(F_2) through A0 = 0x201 whose nonzero forms all
// have rank four. Depth-first over chains A0 = K1 < K2 < ..., in NO particular order of generators; a subspace is
// recognised by its reduced echelon basis modulo A0 in a hash set, so nothing rests on an ordering argument.
// Rank four is decided by counting radical vectors (exactly three nonzero).
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <set>
#include <array>
#include <algorithm>
typedef uint64_t u64;
static const int A0 = 0x201;
static uint8_t r4[1 << 15];
static int PI_[15], PJ_[15];
static bool rank4(int f) {
    int row[6] = {0};
    for (int k = 0; k < 15; k++) if (f >> k & 1) { row[PI_[k]] |= 1 << PJ_[k]; row[PJ_[k]] |= 1 << PI_[k]; }
    int c = 0;
    for (int x = 1; x < 64; x++) { int y = 0; for (int i = 0; i < 6; i++) if (x >> i & 1) y ^= row[i]; if (!y) c++; }
    return c == 3;
}
struct Table { std::vector<u64> t; u64 mask; u64 n = 0;
    void init(int bits) { t.assign(1ull << bits, 0); mask = (1ull << bits) - 1; }
    bool insert(u64 key) { // true if new
        u64 h = key * 0x9E3779B97F4A7C15ull; h ^= h >> 29; h &= mask;
        while (t[h]) { if (t[h] == key) return false; h = (h + 1) & mask; }
        t[h] = key; n++; return true; } };
static Table vis[6];
static std::set<std::array<uint16_t, 5>> six;
static u64 cnt[8], ext[8];
static std::vector<uint16_t> G[8];
static uint32_t stamp[8][1 << 15], cur[8];
static uint16_t rows[8][6];   // rows[k][0..k-2]: reduced echelon rows of K/<A0> at depth k (bit 9 clear)
static int msb(int v) { int p = -1; while (v) { v >>= 1; p++; } return p; }
static void node(int k) {
    cnt[k]++; ext[k] += G[k].size();
    if (k == 6) return;
    uint32_t id = ++cur[k];
    for (uint16_t w : G[k]) stamp[k][w] = id;
    for (size_t a = 0; a < G[k].size(); a++) {
        int g = G[k][a], p = msb(g);
        uint16_t *nr = rows[k + 1];
        for (int i = 0; i < k - 1; i++) nr[i] = (rows[k][i] >> p & 1) ? rows[k][i] ^ g : rows[k][i];
        nr[k - 1] = (uint16_t)g;
        std::sort(nr, nr + k);
        if (k + 1 < 6) {
            u64 key = 0; for (int i = 0; i < k; i++) key = key << 15 | nr[i];
            if (!vis[k + 1].insert(key)) continue;
        } else {
            std::array<uint16_t, 5> key; for (int i = 0; i < 5; i++) key[i] = nr[i];
            if (!six.insert(key).second) continue;
        }
        G[k + 1].clear();
        for (uint16_t w : G[k]) if (!(w >> p & 1) && stamp[k][w ^ g] == id) G[k + 1].push_back(w);
        node(k + 1);
    }
}
int main(int argc, char **argv) {
    int k = 0; for (int i = 0; i < 6; i++) for (int j = i + 1; j < 6; j++) { PI_[k] = i; PJ_[k] = j; k++; }
    u64 n4 = 0; for (int f = 0; f < (1 << 15); f++) { r4[f] = rank4(f); n4 += r4[f]; }
    printf("rank-four forms: %llu\n", (unsigned long long)n4);
    if (!r4[A0]) return 1;
    for (int w = 1; w < (1 << 15); w++) if (!(w >> 9 & 1) && r4[w] && r4[w ^ A0]) G[1].push_back((uint16_t)w);
    vis[2].init(14); vis[3].init(22); vis[4].init(25); vis[5].init(23);
    node(1);
    for (int d = 1; d <= 6; d++) printf("dim %d: %llu subspaces, extensions summed %llu\n", d, (unsigned long long)cnt[d], (unsigned long long)ext[d]);
    printf("six-spaces: %zu\n", six.size());
    if (argc > 1) { FILE *f = fopen(argv[1], "w"); for (auto &s : six) { fprintf(f, "0201"); for (int i = 0; i < 5; i++) fprintf(f, " %04x", s[i]); fprintf(f, "\n"); } fclose(f); }
    return 0;
}
