#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>
#define N 1733
#define NT 26
static float lm[24*24*24*24];
int main(){
  for(int i=0;i<24*24*24*24;i++) lm[i]=-(float)(rand()%1000)/100.f;
  unsigned char ct[N]; for(int i=0;i<N;i++) ct[i]=rand()%NT;
  long iters=20000; int chains=480; double t=omp_get_wtime(); double acc=0;
  #pragma omp parallel for reduction(+:acc) schedule(dynamic)
  for(int c=0;c<chains;c++){
    unsigned s=c*7919+1; unsigned char key[NT]; for(int i=0;i<NT;i++) key[i]=i%24;
    unsigned char p[N]; float cur=-1e30;
    for(long it=0;it<iters;it++){
      s=s*1664525u+1013904223u; int a=(s>>8)%NT; unsigned char old=key[a]; key[a]=(s>>16)%24;
      int cnt[24]={0}; for(int i=0;i<N;i++){p[i]=key[ct[i]];cnt[p[i]]++;}
      float sc=0; for(int i=0;i<N-3;i++) sc+=lm[((p[i]*24+p[i+1])*24+p[i+2])*24+p[i+3]];
      float kl=0; for(int k=0;k<24;k++) if(cnt[k]) kl+=cnt[k]*logf(cnt[k]/(float)N);
      sc-=0.001f*kl;
      s=s*1664525u+1013904223u;
      if(sc>cur || (s&1023)<10) cur=sc; else key[a]=old;
    }
    acc+=cur;
  }
  t=omp_get_wtime()-t;
  printf("hilos %d: %.3e ventanas/s (%.1f s) %f\n",omp_get_max_threads(),(double)chains*iters*N/t,t,acc);
}
