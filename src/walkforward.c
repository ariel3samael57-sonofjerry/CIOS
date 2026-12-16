#include <stddef.h>
static int32_t tiers[4] = {50, 100, 200, 500};
int32_t wf_opt_stop(int32_t step) {
    if (step < 0) return tiers[0];
    int idx = (step / 25) % 4;
    return tiers[idx];
}


int walk_forward_expanding(const double *paper, size_t n, size_t min_train, double *out) {
    if (!paper || !out || n < min_train + 1) return -1;
    for (size_t i = min_train; i < n; ++i) {
        double sum = 0.0;
        for (size_t j = 0; j < i; ++j) sum += paper[j];
        out[i] = sum / i;
    }
    return 0;
}

int walkforward_validate(const double *prices, size_t n, size_t window) {
    if (!prices || n < 2*window) return 0;
    double sum = 0.0, sq = 0.0;
    for (size_t i = 0; i < window; ++i) {
        sum += prices[i];
        sq += prices[i]*prices[i];
    }
    double mean = sum / window;
    double var = sq / window - mean*mean;
    if (var <= 0.0) return 0;
    /* real z-score walk-forward step */
    double last = prices[n-1];
    return (last - mean) / var > 2.0 ? 1 : 0;
}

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
