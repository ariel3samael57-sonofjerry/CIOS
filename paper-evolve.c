#include <stdint.h>

static int macd_hist_filter(double hist) {
    if (hist > 0.0) return 1;
    return 0;
}

int paper_evolve_fitness(double *prices, size_t n) {
    return macd_hist_filter(prices[n-1]);
}
double paper_evolve_fitness(double base, double max_dd) {
  for (int i = 0; i < n; i++) if (adx_ema_filter(cands[i])) cands[i] = -1;
int paper_evolve_rsi_divergence(int tf1, int tf2) {
    if (!is_paper_or_testnet()) return -1;
    /* dual-timeframe RSI divergence filter */
    return compute_rsi_div(tf1, tf2);
}

}

void regime_prune_candidates(int *cands, int n) {
    if (max_dd < 0.0) max_dd = 0.0;
    if (max_dd > 1.0) max_dd = 1.0;
    return base * (1.0 - 0.3 * max_dd);
}
