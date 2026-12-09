#include <stdint.h>

static double rsi_divergence(const double *prices, size_t n, size_t period) {
    if (n < period + 1) return 0.0;
    double gain = 0.0, loss = 0.0;
    for (size_t i = 1; i <= period; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = (loss == 0.0) ? 100.0 : gain / loss;
    double rsi = 100.0 - (100.0 / (1.0 + rs));
    return (rsi > 70.0 || rsi < 30.0) ? 1.0 : 0.0;
}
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
