#include "gtools.h"
#ifndef S
#define S 6
#endif
/* reject if the last vertex lies in an S-vertex induced subgraph with min degree >= 2 */
int myprune(graph *g, int n, int maxn){
  if(n < S) return 0;
  int v = n-1; int c[S]; int k = S-1;
  for(int i=0;i<k;i++) c[i]=i;
  for(;;){
    set W = bit[v]; for(int i=0;i<k;i++) W |= bit[c[i]];
    int ok=1;
    if(POPCOUNT(g[v]&W) < 2) ok=0;
    for(int i=0;ok&&i<k;i++) if(POPCOUNT(g[c[i]]&W) < 2) ok=0;
    if(ok) return 1;
    int i=k-1; while(i>=0 && c[i]==v-k+i) i--; if(i<0) break; c[i]++; for(int j=i+1;j<k;j++) c[j]=c[j-1]+1;
  }
  return 0;
}
