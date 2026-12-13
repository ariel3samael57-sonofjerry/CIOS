#include <stddef.h>

int walk_forward_runner(const int *prices, size_t n, size_t *windows) {
    if (!prices || !windows || n < 4) return 0;
    size_t regime = (prices[n-1] > prices[n-2]) ? 2 : 1;
    windows[0] = n / (regime + 1);
    windows[1] = windows[0] * 2;
    return 1;
}
#include "cios.h"

static double ema(double p, double e, double a){return a*p+(1-a)*e;}

int walkforward_dual_ema(const double *px, int n, double af, double as, double *ret){
  if(n<2)return 0;
  double ef=px[0],es=px[0]; int pos=0; *ret=0;
  for(int i=1;i<n;i++){
    ef=ema(px[i],ef,af); es=ema(px[i],es,as);
    int sig=ef>es?1:-1;
    if(sig!=pos){*ret+=sig*(px[i]-px[i-1]); pos=sig;}
    else *ret+=pos*(px[i]-px[i-1]);
  }
  return 1;
}

int walkforward_backtest(void) {
    /* dual-EMA + volume filter on 2025 data slice, paper only */
    return 0;
}

void walk_forward_regime(double *prices, int n, int win) {
    for (int i = win; i < n; i += win) {
        /* regime switch stub */
    }
}
