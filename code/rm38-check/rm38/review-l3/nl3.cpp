// nl3.cpp -- exhaustive list decoder for cosets of RM(3,8), by halving.
// Fable 5.2, 2026-12-18, written blind as an independent check (see README.md).
//
// A word on GF(2)^m is a truth table; point index p has bit i = x_{i+1} (a = bit 0 ... h = bit 7).
// P(m,r,u,T) = all words e in u + RM(r,m) with wt(e) <= T.  Split on the top variable:
// e = (e0|e1), e0 in u0 + RM(r,m-1), e0+e1 in u0+u1 + RM(r-1,m-1).
//   branch A: e0 in P(m-1,r,u0,floor(T/2)), then e1 in P(m-1,r-1,u1+u0+e0,T-wt(e0))
//   branch B: e1 in P(m-1,r,u1,floor(T/2)), then e0 in P(m-1,r-1,u0+u1+e1,T-wt(e1))
//             (with dedup on: only those with wt(e0) > floor(T/2), so A and B partition the list)
// Base cases: RM(1,5), RM(1,6): distance to each of the 64/128 affine functions by popcount.
//             RM(2,5): table of all words of weight <= TR by 16-bit syndrome (RM(2,5) is self-dual),
//                      or, for larger radius, all 1024 quadratic forms x 64 affine functions.
//             RM(3,5): all words of weight <= R whose 6-bit syndrome (dual RM(1,5)) matches.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <chrono>
#include <algorithm>
#include <intrin.h>
typedef uint32_t u32; typedef uint64_t u64;
static inline int pc32(u32 x){ return (int)__popcnt(x); }
static inline int pc64(u64 x){ return (int)__popcnt64(x); }

static int TR = 9;          // radius of the RM(2,5) syndrome table (0 = always brute force)
static bool DEDUP = true;
static u32 L5[32]; static u64 L6[64];
static u32 M2[16];          // monomials of degree <= 2 in 5 variables (basis of RM(2,5))
static u32 Q5[1024];        // the 1024 quadratic forms in 5 variables
static std::vector<u32> tab; static std::vector<u32> tstart;

static inline u32 syn52(u32 v){ u32 s=0; for(int i=0;i<16;i++) s |= (u32)(pc32(v&M2[i])&1)<<i; return s; }
static inline u32 syn53(u32 v){ u32 s = pc32(v)&1; for(int i=0;i<5;i++) s |= (u32)(pc32(v&L5[1u<<i])&1)<<(i+1); return s; }

static inline u32 next_comb(u32 x){ u32 c = x & (0u-x), r = x + c; return (((r ^ x) >> 2) / c) | r; }
template<class Fn> static void for_weight(int k, Fn fn){ // all 32-bit words of weight k
  if(k==0){ fn(0u); return; }
  if(k==32){ fn(0xffffffffu); return; }
  u32 x = (1u<<k)-1, last = x << (32-k);
  for(;;){ fn(x); if(x==last) break; x = next_comb(x); }
}

static void init(){
  for(int a=0;a<32;a++){ u32 t=0; for(int p=0;p<32;p++) if(pc32(a&p)&1) t|=1u<<p; L5[a]=t; }
  for(int a=0;a<64;a++){ u64 t=0; for(int p=0;p<64;p++) if(pc32(a&p)&1) t|=1ull<<p; L6[a]=t; }
  int n=0; u32 pairs[10]; int np=0;
  M2[n++]=0xffffffffu;
  for(int i=0;i<5;i++) M2[n++]=L5[1u<<i];
  for(int i=0;i<5;i++) for(int j=i+1;j<5;j++){ u32 m=L5[1u<<i]&L5[1u<<j]; M2[n++]=m; pairs[np++]=m; }
  for(int q=0;q<1024;q++){ u32 t=0; for(int k=0;k<10;k++) if(q>>k&1) t^=pairs[k]; Q5[q]=t; }
  tstart.assign(65537,0);
  if(TR>0){
    for(int k=0;k<=TR;k++) for_weight(k,[&](u32 e){ tstart[syn52(e)+1]++; });
    for(int i=0;i<65536;i++) tstart[i+1]+=tstart[i];
    tab.resize(tstart[65536]);
    std::vector<u32> pos(tstart.begin(), tstart.end()-1);
    for(int k=0;k<=TR;k++) for_weight(k,[&](u32 e){ tab[pos[syn52(e)]++]=e; }); // ascending weight within a bucket
  }
}

// ---- base cases ----
template<class Fn> static inline void P51(u32 v, int R, Fn fn){
  if(R<0) return;
  for(int a=0;a<32;a++){ u32 e=v^L5[a]; int d=pc32(e); if(d<=R) fn(e,d); if(32-d<=R) fn(~e,32-d); }
}
template<class Fn> static inline void P61(u64 v, int R, Fn fn){
  if(R<0) return;
  for(int a=0;a<64;a++){ u64 e=v^L6[a]; int d=pc64(e); if(d<=R) fn(e,d); if(64-d<=R) fn(~e,64-d); }
}
template<class Fn> static inline void P52(u32 v, int R, Fn fn){
  if(R<0) return;
  if(R<=TR){
    u32 s=syn52(v);
    for(u32 i=tstart[s]; i<tstart[s+1]; i++){ u32 e=tab[i]; int d=pc32(e); if(d>R) break; fn(e,d); }
  } else {
    for(int q=0;q<1024;q++) P51(v^Q5[q], R, fn);
  }
}
template<class Fn> static void P53(u32 v, int R, Fn fn){
  if(R<0) return;
  u32 s=syn53(v);
  for(int k=(s&1); k<=R && k<=32; k+=2) for_weight(k,[&](u32 e){ if(syn53(e)==s) fn(e,k); });
}

// ---- 6 variables ----
template<class Fn> static inline void P62(u64 u, int R, Fn fn){
  if(R<0) return;
  u32 lo=(u32)u, hi=(u32)(u>>32); int h=R/2;
  P52(lo,h,[&](u32 e0,int w0){ P51(hi^lo^e0, R-w0, [&](u32 e1,int w1){ fn((u64)e0|((u64)e1<<32), w0+w1); }); });
  P52(hi,h,[&](u32 e1,int w1){ P51(lo^hi^e1, R-w1, [&](u32 e0,int w0){ if(DEDUP && w0<=h) return; fn((u64)e0|((u64)e1<<32), w0+w1); }); });
}
template<class Fn> static void P63(u64 u, int R, Fn fn){
  if(R<0) return;
  u32 lo=(u32)u, hi=(u32)(u>>32); int h=R/2;
  P53(lo,h,[&](u32 e0,int w0){ P52(hi^lo^e0, R-w0, [&](u32 e1,int w1){ fn((u64)e0|((u64)e1<<32), w0+w1); }); });
  P53(hi,h,[&](u32 e1,int w1){ P52(lo^hi^e1, R-w1, [&](u32 e0,int w0){ if(DEDUP && w0<=h) return; fn((u64)e0|((u64)e1<<32), w0+w1); }); });
}

// ---- 7 variables ----
template<class Fn> static inline void P72(u64 v0, u64 v1, int R, Fn fn){
  if(R<0) return;
  int h=R/2;
  P62(v0,h,[&](u64 e0,int w0){ P61(v1^v0^e0, R-w0, [&](u64 e1,int w1){ fn(e0,e1,w0+w1); }); });
  P62(v1,h,[&](u64 e1,int w1){ P61(v0^v1^e1, R-w1, [&](u64 e0,int w0){ if(DEDUP && w0<=h) return; fn(e0,e1,w0+w1); }); });
}
struct Slice { u64 njobs=1, job=0; bool byhash=false;
  // which base words this job takes: by position in the base list (default), or by the word itself (order-free)
  bool mine(u64 idx, u64 e) const { return (byhash ? (e*0x9E3779B97F4A7C15ull>>20) : idx) % njobs == job; } };
static u64 g_base[2]={0,0};   // sizes of the two base lists of the last P73 call
template<class Fn> static void P73(u64 u0, u64 u1, int R, Slice sl, Fn fn){
  if(R<0) return;
  int h=R/2;
  std::vector<u64> base; u64 idx;
  P63(u0,h,[&](u64 e,int){ base.push_back(e); });
  g_base[0]=base.size(); idx=0;
  for(u64 e0: base){ if(!sl.mine(idx++,e0)) continue; int w0=pc64(e0);
    P62(u1^u0^e0, R-w0, [&](u64 e1,int w1){ fn(e0,e1,w0+w1); }); }
  base.clear();
  P63(u1,h,[&](u64 e,int){ base.push_back(e); });
  g_base[1]=base.size(); idx=0;
  for(u64 e1: base){ if(!sl.mine(idx++,e1)) continue; int w1=pc64(e1);
    P62(u0^u1^e1, R-w1, [&](u64 e0,int w0){ if(DEDUP && w0<=h) return; fn(e0,e1,w0+w1); }); }
}

// ---- 8 variables ----
struct W8 { u64 q[4]; };
static u64 st_light[2][130];   // light-half words by weight, per top branch
static u64 st_base[4];
template<class Fn> static void P83(const W8& F, int T, Slice sl, Fn fn){
  int h=T/2;
  P73(F.q[0],F.q[1],h,sl,[&](u64 e0,u64 e1,int wl){ st_light[0][wl]++;
    P72(F.q[2]^F.q[0]^e0, F.q[3]^F.q[1]^e1, T-wl, [&](u64 e2,u64 e3,int wh){ W8 g={{e0,e1,e2,e3}}; fn(g,wl+wh); }); });
  st_base[0]=g_base[0]; st_base[1]=g_base[1];
  P73(F.q[2],F.q[3],h,sl,[&](u64 e2,u64 e3,int wl){ st_light[1][wl]++;
    P72(F.q[0]^F.q[2]^e2, F.q[1]^F.q[3]^e3, T-wl, [&](u64 e0,u64 e1,int wh){ if(DEDUP && wh<=h) return; W8 g={{e0,e1,e2,e3}}; fn(g,wl+wh); }); });
  st_base[2]=g_base[0]; st_base[3]=g_base[1];
}

// ---- input ----
static W8 from_anf(const char* s){ // "bcde+abdf+..." ; "1" = constant; "0" or "" = zero
  W8 F={{0,0,0,0}}; std::string a(s); size_t i=0;
  while(i<=a.size()){
    size_t j=a.find('+',i); if(j==std::string::npos) j=a.size();
    std::string t=a.substr(i,j-i); i=j+1;
    if(t.empty()||t=="0") continue;
    int mask=0; if(t!="1") for(char c: t){ if(c<'a'||c>'h'){ fprintf(stderr,"bad anf\n"); exit(2);} mask|=1<<(c-'a'); }
    for(int p=0;p<256;p++) if((p&mask)==mask) F.q[p>>6]^=1ull<<(p&63);
  }
  return F;
}
static W8 from_hex(const char* s){ W8 F; if(sscanf(s,"%16llx%16llx%16llx%16llx",&F.q[0],&F.q[1],&F.q[2],&F.q[3])!=4){ fprintf(stderr,"bad hex\n"); exit(2);} return F; }
static void print_w8(const W8& g){ printf("%016llx%016llx%016llx%016llx",g.q[0],g.q[1],g.q[2],g.q[3]); }

static u64 rng_s=88172645463325252ull;
static u64 rnd(){ rng_s^=rng_s<<13; rng_s^=rng_s>>7; rng_s^=rng_s<<17; return rng_s; }

// self-tests of the base cases and 6-variable decoders against plain enumeration
static int selftest(){
  int bad=0;
  // RM(2,5) table against brute force
  for(int it=0; it<300; it++){
    u32 v=(u32)rnd(); if(it<100){ v=Q5[rnd()&1023]^L5[rnd()&31]; int k=(int)(rnd()%10); for(int i=0;i<k;i++) v^=1u<<(rnd()&31); }
    for(int R=0;R<=TR;R++){
      std::vector<u32> a,b; int save=TR;
      P52(v,R,[&](u32 e,int){ a.push_back(e); }); TR=0; P52(v,R,[&](u32 e,int){ b.push_back(e); }); TR=save;
      std::sort(a.begin(),a.end()); std::sort(b.begin(),b.end());
      if(a!=b){ bad++; printf("P52 mismatch v=%08x R=%d: %zu vs %zu\n",v,R,a.size(),b.size()); }
    }
  }
  printf("P52 table vs brute force: %s\n", bad?"FAIL":"ok");
  // RM(2,6): all 2^22 codewords
  { std::vector<u64> cw; cw.reserve(1<<22);
    u64 mon[22]; int n=0; mon[n++]=~0ull; for(int i=0;i<6;i++) mon[n++]=L6[1ull<<i];
    for(int i=0;i<6;i++) for(int j=i+1;j<6;j++) mon[n++]=L6[1ull<<i]&L6[1ull<<j];
    for(u32 c=0;c<(1u<<22);c++){ u64 t=0; for(int k=0;k<22;k++) if(c>>k&1) t^=mon[k]; cw.push_back(t); }
    int b2=0;
    for(int it=0; it<12; it++){
      u64 v=rnd(); if(it>=4){ v=cw[rnd()&((1<<22)-1)]; int k=4+(int)(rnd()%14); for(int i=0;i<k;i++) v^=1ull<<(rnd()&63); }
      for(int R: {8,12,16,19,22}){
        std::vector<u64> a,b;
        P62(v,R,[&](u64 e,int w){ if(pc64(e)!=w) b2++; a.push_back(e); });
        for(u64 c: cw){ if(pc64(v^c)<=R) b.push_back(v^c); }
        std::sort(a.begin(),a.end()); std::sort(b.begin(),b.end());
        if(a!=b){ b2++; printf("P62 mismatch R=%d: %zu vs %zu\n",R,a.size(),b.size()); }
        else if(it<6 && R>=16) printf("  P62 it=%d R=%d list %zu agrees\n",it,R,a.size());
      }
    }
    printf("P62 vs all 2^22 quadratics: %s\n", b2?"FAIL":"ok"); bad+=b2;
  }
  return bad;
}

int main(int argc, char** argv){
  // usage: nl3 selftest | nl3 <mode> <anf|hex:...> T [njobs job] [nodedup] [tr=N] [show=N] [want=HEX] [hslice]
  //   mode: d8 (RM(3,8) coset), d73 (RM(3,7) coset, variables a..g), d72 (RM(2,7)), d63, d62 (6 variables)
  if(argc<2){ fprintf(stderr,"usage\n"); return 2; }
  std::string mode=argv[1];
  Slice sl; int T=0; int show=3; W8 F={{0,0,0,0}}; W8 want={{0,0,0,0}}; bool have_want=false; u64 want_hits=0;
  int pos=0;
  for(int i=2;i<argc;i++){
    std::string a=argv[i];
    if(a=="nodedup") DEDUP=false;
    else if(a=="hslice") sl.byhash=true;
    else if(a.rfind("tr=",0)==0) TR=atoi(a.c_str()+3);
    else if(a.rfind("show=",0)==0) show=atoi(a.c_str()+5);
    else if(a.rfind("want=",0)==0){ want=from_hex(a.c_str()+5); have_want=true; }
    else if(pos==0){ F = a.rfind("hex:",0)==0 ? from_hex(a.c_str()+4) : from_anf(a.c_str()); pos++; }
    else if(pos==1){ T=atoi(a.c_str()); pos++; }
    else if(pos==2){ sl.njobs=strtoull(a.c_str(),0,10); pos++; }
    else if(pos==3){ sl.job=strtoull(a.c_str(),0,10); pos++; }
  }
  auto t0=std::chrono::steady_clock::now();
  init();
  double tinit=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
  if(mode=="selftest"){ int b=selftest(); printf("selftest %s\n", b?"FAILED":"passed"); return b?1:0; }
  printf("mode=%s T=%d slice=%llu/%llu dedup=%d TR=%d input=",mode.c_str(),T,sl.job,sl.njobs,(int)DEDUP,TR); print_w8(F); printf("\n");
  u64 hist[260]; memset(hist,0,sizeof hist); u64 total=0; int shown[260]; memset(shown,0,sizeof shown);
  auto rec=[&](const W8& g,int w){
    int ww=pc64(g.q[0])+pc64(g.q[1])+pc64(g.q[2])+pc64(g.q[3]);
    if(ww!=w || w>T){ printf("INTERNAL ERROR weight\n"); exit(3); }
    hist[w]++; total++;
    if(have_want && !memcmp(&g,&want,sizeof g)){ want_hits++; printf("WANTED word found (w=%d)\n",w); fflush(stdout); }
    if(shown[w]<show){ shown[w]++; printf("found w=%d e=",w); print_w8(g); printf("\n"); fflush(stdout); }
  };
  if(mode=="d8") P83(F,T,sl,rec);
  else if(mode=="d73") P73(F.q[0],F.q[1],T,sl,[&](u64 e0,u64 e1,int w){ W8 g={{e0,e1,0,0}}; rec(g,w); });
  else if(mode=="d72") P72(F.q[0],F.q[1],T,[&](u64 e0,u64 e1,int w){ W8 g={{e0,e1,0,0}}; rec(g,w); });
  else if(mode=="d63") P63(F.q[0],T,[&](u64 e0,int w){ W8 g={{e0,0,0,0}}; rec(g,w); });
  else if(mode=="d62") P62(F.q[0],T,[&](u64 e0,int w){ W8 g={{e0,0,0,0}}; rec(g,w); });
  else { fprintf(stderr,"bad mode\n"); return 2; }
  double tt=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
  if(mode=="d8"){
    printf("base lists (all slices): %llu %llu %llu %llu\n",st_base[0],st_base[1],st_base[2],st_base[3]);
    for(int b=0;b<2;b++){ printf("light halves, branch %c, by weight:",b?'B':'A'); for(int w=0;w<130;w++) if(st_light[b][w]) printf(" %d:%llu",w,st_light[b][w]); printf("\n"); }
  }
  printf("words by weight:"); for(int w=0;w<260;w++) if(hist[w]) printf(" %d:%llu",w,hist[w]); printf("\n");
  if(have_want) printf("wanted word hits in this slice: %llu\n",want_hits);
  printf("total=%llu init=%.1fs time=%.1fs\nDONE\n",total,tinit,tt);
  return 0;
}
