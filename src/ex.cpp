// ex(n, D_s): max edges of n-vertex graph with no s-subset of induced min degree >= 2.
// f(n,s-2) = C(n,2) - ex(n,D_s).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <unordered_set>
#include <algorithm>
extern "C" {
#include <nauty/nauty.h>
}
using std::vector; typedef uint64_t u64; typedef uint32_t u32;
struct G { u32 a[32]; };
static int S_;
static std::string canon(const G&g,int n, G*out){
  static graph gg[64], cg[64]; static int lab[64],ptn[64],orbits[64];
  static DEFAULTOPTIONS_GRAPH(opt); static statsblk st;
  opt.getcanon=TRUE; opt.defaultptn=TRUE;
  EMPTYGRAPH(gg,1,n);
  for(int i=0;i<n;i++) for(u32 b=g.a[i];b;b&=b-1){int j=__builtin_ctz(b); if(j>i) ADDONEEDGE(gg,i,j,1);}
  densenauty(gg,lab,ptn,orbits,&opt,&st,1,n,cg);
  std::string s((const char*)cg, n*sizeof(graph));
  if(out){ memset(out,0,sizeof(G)); for(int i=0;i<n;i++){ for(int j=0;j<n;j++) if(ISELEMENT(GRAPHROW(cg,i,1),j)) out->a[i]|=1u<<j; } }
  return s;
}
// extend H (n vertices) by a min-degree vertex of degree d
struct Ext {
  int n,s; const G*H; u32 conf[32]; vector<std::pair<u32,u32>> hi[32];
  void build(){
    for(int i=0;i<n;i++){conf[i]=0;hi[i].clear();}
    int k=s-1; if(n<k) return;
    int idx[32];
    // enumerate k-subsets
    for(int i=0;i<k;i++) idx[i]=i;
    while(1){
      u32 S=0; for(int i=0;i<k;i++) S|=1u<<idx[i];
      u32 R=0; bool ok=true;
      for(int i=0;i<k;i++){ int d=__builtin_popcount(H->a[idx[i]]&S); if(d==0){ok=false;break;} if(d==1) R|=1u<<idx[i]; }
      if(ok){
        int r=__builtin_popcount(R);
        if(r==0){ for(int i=0;i<k;i++) conf[idx[i]]|=S&~(1u<<idx[i]); }
        else if(r==1){ int x=__builtin_ctz(R); conf[x]|=S&~R; for(u32 b=S&~R;b;b&=b-1) conf[__builtin_ctz(b)]|=R; }
        else if(r==2){ int x=__builtin_ctz(R), y=31-__builtin_clz(R); conf[x]|=1u<<y; conf[y]|=1u<<x; }
        else { for(u32 b=R;b;b&=b-1) hi[__builtin_ctz(b)].push_back({R,S}); }
      }
      int i=k-1; while(i>=0 && idx[i]==n-k+i) i--; if(i<0) break; idx[i]++; for(int j=i+1;j<k;j++) idx[j]=idx[j-1]+1;
    }
  }
  template<class F> void rec(u32 N,int cnt,u32 avail,int d,u32 must,F&f){
    if(cnt==d){ if((N&must)==must) f(N); return; }
    if(__builtin_popcount(avail)<d-cnt) return;
    if((must&~(N|avail))) return;
    if(__builtin_popcount(must&~N)>d-cnt) return;
    while(avail && __builtin_popcount(avail)>=d-cnt){
      int x=__builtin_ctz(avail); avail&=avail-1;
      u32 N2=N|(1u<<x); bool bad=false;
      for(auto&c:hi[x]) if(!(c.first&~N2)){bad=true;break;}
      if(!bad) rec(N2,cnt+1,avail&~conf[x],d,must,f);
      if(must&(1u<<x)) break;
    }
  }
};
int main(int argc,char**argv){
  if(argc<4){fprintf(stderr,"usage: ex s N target [outfile]\n");return 1;}
  int s=atoi(argv[1]), N=atoi(argv[2]), T=atoi(argv[3]); S_=s;
  nauty_check(WORDSIZE,1,32,NAUTYVERSIONID);
  vector<int> t(N+1,0); t[N]=T;
  for(int n=N;n>1;n--){ t[n-1]=std::max(0,t[n]-(2*t[n])/n); }
  vector<G> cur(1); memset(&cur[0],0,sizeof(G));
  for(int n=2;n<=N;n++){
    std::unordered_set<std::string> seen; vector<G> nxt; int best=-1;
    Ext E; E.s=s; E.n=n-1;
    for(auto&H:cur){
      int m=0,dmin=99; int deg[32];
      for(int i=0;i<n-1;i++){deg[i]=__builtin_popcount(H.a[i]); m+=deg[i]; dmin=std::min(dmin,deg[i]);} m/=2;
      int lo=std::max(0,t[n]-m), hi_=std::min(dmin+1,n-1);
      if(lo>hi_) continue;
      E.H=&H; E.build();
      for(int d=lo;d<=hi_;d++){
        // new min degree d: every old vertex with degree d-1 must be joined
        u32 must=0; for(int i=0;i<n-1;i++) if(deg[i]<d) must|=1u<<i;
        if(__builtin_popcount(must)>d) continue;
        auto f=[&](u32 Nb){
          G g=H; g.a[n-1]=Nb; for(u32 b=Nb;b;b&=b-1) g.a[__builtin_ctz(b)]|=1u<<(n-1);
          G c; auto key=canon(g,n,&c);
          if(seen.insert(key).second){ nxt.push_back(c); if(m+d>best) best=m+d; }
        };
        E.rec(0,0,(u32)((1ull<<(n-1))-1),d,must,f);
      }
    }
    fprintf(stderr,"s=%d n=%d thr=%d graphs=%zu best=%d\n",s,n,t[n],nxt.size(),best);
    cur.swap(nxt);
    if(cur.empty()) break;
  }
  int best=-1,cnt=0; G bg{};
  for(auto&g:cur){int m=0; for(int i=0;i<N;i++) m+=__builtin_popcount(g.a[i]); m/=2; if(m>best){best=m;cnt=0;bg=g;} if(m==best)cnt++;}
  if(best<T) { printf("RESULT s=%d n=%d NONE>=%d\n",s,N,T); return 2; }
  printf("RESULT s=%d n=%d ex=%d f=%d extremal=%d edges:",s,N,best,N*(N-1)/2-best,cnt);
  for(int i=0;i<N;i++) for(u32 b=bg.a[i];b;b&=b-1){int j=__builtin_ctz(b); if(j>i) printf(" %d-%d",i,j);} printf("\n");
  return 0;
}
