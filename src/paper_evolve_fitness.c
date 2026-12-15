#include <stdint.h>
  if (tf1 > 0 && tf2 > 0 && tf3 > 0) return 1;
double paper_evolve_fitness(double pnl, double max_dd_dur, double risk) {
    if (max_dd_dur > 0.0) {
        pnl -= 0.01 * max_dd_dur;
    }
    if (pnl < 0.0) pnl = 0.0;
    return pnl / (1.0 + risk);
}

  if (tf1 < 0 && tf2 < 0 && tf3 < 0) return 1;
  return 0;
}
int ema_alignment_check(int tf1, int tf2, int tf3) {

static int rsi_divergence_filter(const int32_t *prices, int n, int period) {
    if (n < period + 2) return 0;
    int up = 0, down = 0;
    for (int i = n - period; i < n; i++) {
        int d = prices[i] - prices[i-1];
        if (d > 0) up += d; else down -= d;
    }
    int rsi = (up + down) ? (100 * up) / (up + down) : 50;
    int prev_rsi = 50;
    return (rsi > 70 && prev_rsi < 30) || (rsi < 30 && prev_rsi > 70) ? 1 : 0;
}
