// k3b_known.h -- quadratic functions from lookup tables: forms, APN check, ranks, an EA invariant (Claude Opus 5.5, 2026-11-24).
#pragma once
#include "k3b_core.h"
#include <string>
#include <fstream>
#include <sstream>
#include <map>

struct Lut { u8 v[256]; };

static inline bool parse_lut(const std::string &line, Lut &L) {
  std::vector<int> vals; int cur = -1;
  for (char ch : line) {
    if (ch >= '0' && ch <= '9') { cur = (cur < 0 ? 0 : cur * 10) + (ch - '0'); }
    else { if (cur >= 0) vals.push_back(cur); cur = -1; }
  }
  if (cur >= 0) vals.push_back(cur);
  if (vals.size() != 256) return false;
  for (int i = 0; i < 256; i++) { if (vals[i] < 0 || vals[i] > 255) return false; L.v[i] = (u8)vals[i]; }
  return true;
}

// differential uniformity by direct evaluation
static inline int diff_uniformity(const Lut &L) {
  int du = 0;
  for (int a = 1; a < 256; a++) {
    int cnt[256] = {0};
    for (int x = 0; x < 256; x++) cnt[L.v[x ^ a] ^ L.v[x]]++;
    for (int b = 0; b < 256; b++) du = std::max(du, cnt[b]);
  }
  return du;
}

// beta(x,y) = F(x+y)+F(x)+F(y)+F(0); quadratic iff beta is bilinear. Component form for b: B_b(x,y) = b.beta(x,y)
static inline bool is_quadratic(const Lut &L) {
  // beta(x, y) additive in y for every x: beta(x, y+z) = beta(x,y)+beta(x,z)
  for (int x = 0; x < 256; x++)
    for (int y = 0; y < 256; y++)
      for (int k = 0; k < 8; k++) {
        int z = 1 << k;
        int lhs = L.v[x ^ y ^ z] ^ L.v[x] ^ L.v[y ^ z] ^ L.v[0];
        int r1 = L.v[x ^ y] ^ L.v[x] ^ L.v[y] ^ L.v[0];
        int r2 = L.v[x ^ z] ^ L.v[x] ^ L.v[z] ^ L.v[0];
        if (lhs != (r1 ^ r2)) return false;
      }
  return true;
}
// form code of component b
static inline u32 component_form(const Lut &L, unsigned b) {
  Rows R; memset(R.r, 0, 8);
  for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) if (i != j) {
    int beta = L.v[(1 << i) ^ (1 << j)] ^ L.v[1 << i] ^ L.v[1 << j] ^ L.v[0];
    if (par8(beta & b)) R.r[i] |= (u8)(1u << j);
  }
  return to_code(R);
}

// ortho-derivative pi(a) = the b with a in rad B_b (APN quadratic); pi(0) = 0
static inline bool ortho_derivative(const Lut &L, u8 *pi) {
  u32 forms[256]; for (unsigned b = 0; b < 256; b++) forms[b] = component_form(L, b);
  pi[0] = 0;
  std::vector<int> hit(256, 0);
  for (unsigned b = 1; b < 256; b++) {
    PS rs; radical_set(to_rows(forms[b]), rs);
    for (int a = 1; a < 256; a++) if (rs.has(a)) { if (hit[a]) return false; hit[a] = 1; pi[a] = (u8)b; }
  }
  for (int a = 1; a < 256; a++) if (!hit[a]) return false;
  return true;
}
// EA invariant: differential spectrum of the ortho-derivative (multiset of counts) plus its extended Walsh spectrum
static inline std::string od_invariant(const u8 *pi) {
  std::map<int, long long> ds;
  for (int a = 1; a < 256; a++) {
    int cnt[256] = {0};
    for (int x = 0; x < 256; x++) cnt[pi[x ^ a] ^ pi[x]]++;
    for (int b = 0; b < 256; b++) ds[cnt[b]]++;
  }
  std::map<int, long long> ws;
  for (int b = 1; b < 256; b++) {
    int f[256]; for (int x = 0; x < 256; x++) f[x] = par8(pi[x] & b) ? -1 : 1;
    for (int len = 1; len < 256; len <<= 1) for (int i = 0; i < 256; i += 2 * len) for (int j = i; j < i + len; j++) { int u = f[j], v = f[j + len]; f[j] = u + v; f[j + len] = u - v; }
    for (int a = 0; a < 256; a++) ws[std::abs(f[a])]++;
  }
  std::ostringstream o; o << "D";
  for (auto &kv : ds) o << " " << kv.first << ":" << kv.second;
  o << " W";
  for (auto &kv : ws) o << " " << kv.first << ":" << kv.second;
  return o.str();
}
