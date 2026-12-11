#include <stdint.h>
static int32_t ema_cross_wfo(const int32_t *p, int n, int f, int s) {
  int32_t pos=0, e1=0, e2=0; int32_t ret=0;
  for(int i=0;i<n;i++){
    e1 = (e1*(f-1) + p[i])/f;
    e2 = (e2*(s-1) + p[i])/s;
    int sig = e1>e2 ? 1 : -1;
    if(sig!=pos){ ret += sig*(p[i]-p[i-1]); pos=sig; }
  }
  return ret;
}
