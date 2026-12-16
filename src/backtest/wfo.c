#include <stdint.h>
static int ema_periods[] = {5,8,13,21};
int wfo_ema(int *prices, int n, int *best) {
  int best_p = ema_periods[0]; double best_r = -1e9;
  for (int i=0; i<4; i++) {
    int p = ema_periods[i]; double r = 0.0;
    for (int w=0; w<n-100; w+=50) {
      double ema = prices[w];
      for (int j=w+1; j<w+100 && j<n; j++)
        ema = ema* (p-1.0)/p + prices[j]*1.0/p;
      if (prices[w+100] > ema) r += 1.0; else r -= 1.0;
    }
    if (r > best_r) { best_r = r; best_p = p; }
  }
  *best = best_p; return best_r > 0;
}


/* paper-only walk-forward opt for ensemble weights */
void wfo_ensemble_weights(uint32_t steps) {
    (void)steps;
}
