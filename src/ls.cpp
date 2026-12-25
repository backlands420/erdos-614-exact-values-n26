// local search lower bound for ex(n,D_s): maximal D_s-free graphs with remove/add perturbation
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <random>
#include <vector>
#include <algorithm>
#include <ctime>
typedef uint32_t u32;
int n,s;
// does S (grown from fixed set) reach size s with min degree>=2 ?
static bool rec(const u32*a,u32 S,int size,u32 avail){
  // count deficiency
  int need=s-size, def=0; u32 low=0;
  for(u32 b=S;b;b&=b-1){int v=__builtin_ctz(b); int d=__builtin_popcount(a[v]&S); int lack=2-d; if(lack>0){ int can=__builtin_popcount(a[v]&avail); if(can<lack||lack>need) return false; def+=lack; low|=1u<<v;} }
  if(need==0) return def==0;
  if(__builtin_popcount(avail)<need) return false;
  if(low){ int v=__builtin_ctz(low); u32 c=a[v]&avail; u32 av=avail; for(;c;c&=c-1){int x=__builtin_ctz(c); av&=~(1u<<x); if(rec(a,S|(1u<<x),size+1,av)) return true;} return false; }
  u32 av=avail; while(__builtin_popcount(av)>=need){int x=__builtin_ctz(av); av&=av-1; if(rec(a,S|(1u<<x),size+1,av)) return true;} return false;
}
static bool canAdd(u32*a,int u,int v){ a[u]|=1u<<v; a[v]|=1u<<u; u32 S=(1u<<u)|(1u<<v); bool bad=rec(a,S,2,(u32)((1ull<<n)-1)&~S); a[u]&=~(1u<<v); a[v]&=~(1u<<u); return !bad; }
int main(int argc,char**argv){
  s=atoi(argv[1]); n=atoi(argv[2]); double secs=atof(argv[3]); std::mt19937 rng(argc>4?atoi(argv[4]):1);
  u32 a[32]={0}, best_a[32]={0}; int m=0,best=0; std::vector<std::pair<int,int>> pairs; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++) pairs.push_back({i,j});
  time_t t0=time(0); long it=0,lastimp=0;
  auto fill=[&](){ std::shuffle(pairs.begin(),pairs.end(),rng); for(auto&p:pairs){int u=p.first,v=p.second; if(!(a[u]>>v&1) && canAdd(a,u,v)){a[u]|=1u<<v;a[v]|=1u<<u;m++;}} };
  fill(); best=m;
  while(difftime(time(0),t0)<secs){
    it++; u32 save[32]; int sm=m; std::copy(a,a+32,save);
    int k=1+rng()%4; 
    if(rng()%3==0){ int v=rng()%n; for(u32 b=a[v];b;b&=b-1){a[__builtin_ctz(b)]&=~(1u<<v); m--;} a[v]=0; }
    else for(int i=0;i<k&&m>0;){int u=rng()%n; if(!a[u]) continue; int d=rng()%__builtin_popcount(a[u]); u32 b=a[u]; while(d--) b&=b-1; int v=__builtin_ctz(b); a[u]&=~(1u<<v); a[v]&=~(1u<<u); m--; i++;}
    fill();
    if(m<sm){ std::copy(save,save+32,a); m=sm; }
    if(m>best){best=m; lastimp=it; std::copy(a,a+32,best_a); printf("s=%d n=%d lb=%d it=%ld t=%.0f\n",s,n,best,it,difftime(time(0),t0)); fflush(stdout);}
    if(it-lastimp>20000){ for(int i=0;i<n;i++)a[i]=0; m=0; fill(); lastimp=it; }
  }
}
