// ex(n,D_s) by McKay canonical augmentation (depth first, constant memory).
// D_s-free: no s-vertex set whose induced subgraph has minimum degree >= 2.
// usage: dfs s N T res mod split   (searches all D_s-free graphs on N vertices with >= T edges)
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
using std::vector; typedef uint32_t u32;
static int S_, N_, RES, MOD, SPLIT; static int t_[40];
static long long splitIdx=0, nodes=0, found=0; static int best=-1; static u32 bestg[32];
struct Lev { u32 conf[32]; vector<std::pair<u32,u32>> hi[32]; std::unordered_set<std::string> seen; u32 g[32]; };
static Lev L[34];
// constraints of the n-vertex graph = those of its parent + those from k-subsets containing vertex n-1
static void build(Lev&E,const u32*a,int n){
  for(int i=0;i<n;i++){E.conf[i]= (n>1 && i<n-1)? L[n-1].conf[i] : 0; E.hi[i].clear();}
  int k=S_-1; if(n<k) return;
  int v=n-1; u32 all=(u32)((1ull<<n)-1);
  // choose the other k-1 vertices from 0..n-2 in decreasing order, pruning vertices left without a neighbour
  int idx[34]; u32 acc[34]; idx[0]=v; acc[0]=1u<<v; int d=1; idx[1]=v;
  while(d>=1){
    idx[d]--; if(idx[d] < k-1-d){d--; continue;}
    int x=idx[d]; acc[d]=acc[d-1]|(1u<<x);
    u32 S=acc[d], poss = (d<k-1)? (S | ((1u<<x)-1)) : S; bool ok=true;
    for(int i=0;i<=d;i++) if(!(a[idx[i]]&poss)){ok=false;break;}
    if(!ok) continue;
    if(d<k-1){ d++; idx[d]=x; continue; }
    u32 R=0; for(int i=0;i<k;i++){ u32 y=a[idx[i]]&S; if(!(y&(y-1))) R|=1u<<idx[i]; }
    if(!R){ for(int i=0;i<k;i++) E.conf[idx[i]]|=S&~(1u<<idx[i]); }
    else if(!(R&(R-1))){ int p=__builtin_ctz(R); E.conf[p]|=S&~R; for(u32 b=S&~R;b;b&=b-1) E.conf[__builtin_ctz(b)]|=R; }
    else { u32 R2=R&(R-1); if(!(R2&(R2-1))){ int p=__builtin_ctz(R), q=__builtin_ctz(R2); E.conf[p]|=1u<<q; E.conf[q]|=1u<<p; }
      else { for(u32 b=R;b;b&=b-1) E.hi[__builtin_ctz(b)].push_back({R,S}); } }
  }
  (void)all;
}
static graph gg[64], cg[64]; static int lab[64],ptn[64],orb[64];
static void nau(const u32*a,int n){
  static DEFAULTOPTIONS_GRAPH(opt); static statsblk st; opt.getcanon=TRUE; opt.defaultptn=TRUE;
  EMPTYGRAPH(gg,1,n);
  for(int i=0;i<n;i++) for(u32 b=a[i];b;b&=b-1){int j=__builtin_ctz(b); if(j>i) ADDONEEDGE(gg,i,j,1);}
  densenauty(gg,lab,ptn,orb,&opt,&st,1,n,cg);
}
static void dfs(int n,int m,bool trivialAut);
// try child of L[n].g (n vertices, m edges) with new neighbourhood Nb (|Nb|=d)
static void child(int n,int m,bool trivialAut,u32 Nb,int d){
  Lev&E=L[n]; u32*g=L[n+1].g;
  for(int i=0;i<n;i++) g[i]=E.g[i]; g[n]=Nb; for(u32 b=Nb;b;b&=b-1) g[__builtin_ctz(b)]|=1u<<n;
  int nn=n+1, mm=m+d;
  if(mm<t_[nn]) return;
  if(nn<N_ && t_[nn+1]-mm > d+1) return;
  int deg[32]; for(int i=0;i<nn;i++) deg[i]=__builtin_popcount(g[i]);
  // canonical deletion: min degree, then maximal invariant
  long best_inv=-1; int nbest=0; u32 Mset=0; long vinv=0;
  auto inv=[&](int u){ long s=0,tr=0; for(u32 b=g[u];b;b&=b-1){int w=__builtin_ctz(b); s+=deg[w]; tr+=__builtin_popcount(g[w]&g[u]);} return s*10000+tr; };
  vinv=inv(n);
  for(int u=0;u<nn;u++) if(deg[u]==d){ long x=(u==n)?vinv:inv(u); if(x>vinv) return; if(x==vinv) Mset|=1u<<u; }
  bool triv=false;
  if(!(trivialAut && Mset==(1u<<n))){
    nau(g,nn);
    if(Mset!=(1u<<n)){
      int w=-1; for(int p=nn-1;p>=0;p--) if(Mset>>lab[p]&1){w=lab[p];break;}
      if(orb[w]!=orb[n]) return;
    }
    if(!trivialAut){ if(!E.seen.insert(std::string((const char*)cg,nn*sizeof(graph))).second) return; }
  }
  if(nn==N_){ found++; if(mm>best){best=mm;found=1;memcpy(bestg,g,sizeof(u32)*nn);} else if(mm<best) found--; return; }
  // automorphism group of child trivial?
  { bool have = !(trivialAut && Mset==(1u<<n)); if(!have) nau(g,nn); triv=true; for(int i=0;i<nn;i++) if(orb[i]!=i){triv=false;break;} }
  if(nn==SPLIT){ if((splitIdx++)%MOD!=RES) return; }
  dfs(nn,mm,triv);
}
static void rec(int n,int m,bool triv,u32 Nb,int cnt,u32 avail,int d,u32 must){
  if(cnt==d){ if((Nb&must)==must) child(n,m,triv,Nb,d); return; }
  if(__builtin_popcount(avail)<d-cnt) return;
  if(must&~(Nb|avail)) return;
  if(__builtin_popcount(must&~Nb)>d-cnt) return;
  Lev&E=L[n];
  while(avail && __builtin_popcount(avail)>=d-cnt){
    int x=__builtin_ctz(avail); avail&=avail-1; u32 N2=Nb|(1u<<x); bool bad=false;
    for(int j=n;j>=S_-1&&!bad;j--) for(auto&c:L[j].hi[x]) if(!(c.first&~N2) && __builtin_popcount(c.second&N2)>=2){bad=true;break;}
    if(!bad) rec(n,m,triv,N2,cnt+1,avail&~E.conf[x],d,must);
    if(must&(1u<<x)) break;
  }
}
static void dfs(int n,int m,bool triv){
  nodes++;
  Lev&E=L[n]; int deg[32],dmin=99; for(int i=0;i<n;i++){deg[i]=__builtin_popcount(E.g[i]); dmin=std::min(dmin,deg[i]);}
  int lo=std::max(0,t_[n+1]-m), hi=std::min(dmin+1,n);
  if(lo>hi) return;
  E.seen.clear(); build(E,E.g,n);
  for(int d=hi;d>=lo;d--){
    u32 must=0; for(int i=0;i<n;i++) if(deg[i]<d) must|=1u<<i;
    if(__builtin_popcount(must)>d) continue;
    rec(n,m,triv,0,0,(u32)((1ull<<n)-1),d,must);
  }
}
int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage: dfs s N T res mod split\n");return 1;}
  S_=atoi(argv[1]); N_=atoi(argv[2]); int T=atoi(argv[3]); RES=atoi(argv[4]); MOD=atoi(argv[5]); SPLIT=atoi(argv[6]);
  nauty_check(WORDSIZE,1,32,NAUTYVERSIONID);
  t_[N_]=T; for(int n=N_;n>1;n--) t_[n-1]=std::max(0,t_[n]-(2*t_[n])/n);
  L[1].g[0]=0; dfs(1,0,true);
  printf("PART s=%d n=%d T=%d res=%d mod=%d best=%d count=%lld nodes=%lld",S_,N_,T,RES,MOD,best,best<0?0:found,nodes);
  if(best>=0){ printf(" edges:"); for(int i=0;i<N_;i++) for(u32 b=bestg[i];b;b&=b-1){int j=__builtin_ctz(b); if(j>i) printf(" %d-%d",i,j);} }
  printf("\n"); return 0;
}
