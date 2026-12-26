double max_adverse_excursion(const double *eq, size_t n) {
    if (!n) return 0.0;
double fitness_with_correlation_penalty(double base, double corr) {
    if (corr < 0.0) corr = -corr;
    return base * (1.0 - 0.05 * corr);
}

static double vwap_fitness(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) { pv += prices[i] * volumes[i]; v += volumes[i]; }
    return v > 0.0 ? pv / v : 0.0;
}

    double peak = eq[0];
    double mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (eq[i] > peak) peak = eq[i];
        double ae = peak - eq[i];
        if (ae > mae) mae = ae;
    }
    return mae;
}
#include <stdint.h>

static double slippage(double price, double vol) {
    return price * 0.0005 * vol;
}

static int corr_pair_select(uint64_t *pairs, size_t n, double thresh) {
    for (size_t i = 0; i < n; i++) {
        double c = (pairs[i] & 0xffff) * 1.0 / 65535.0;
        if (c < thresh) pairs[i] = 0;
    }
    return 0;
}
static long obv(long close, long vol, long prev_close, long prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
#include <stdint.h>
#include <stdint.h>
static int macd_hist_filter(const double *closes, size_t n) {
    if (n < 26) return 0;
    double ema12 = closes[n-1], ema26 = closes[n-1], macd, sig;
    for (size_t i = n-26; i < n; ++i) {
        ema12 = ema12*11/13 + closes[i]/13;
        ema26 = ema26*25/27 + closes[i]/27;
    }
    macd = ema12 - ema26;
    sig = macd * 8/10; /* approx 9-period */
    return (macd - sig) > 0.0 ? 1 : 0;
}

static inline int32_t stoch_cross(const int32_t *high, const int32_t *low, const int32_t *close, int32_t n, int32_t k, int32_t d) {
    int32_t hh = high[0], ll = low[0];
    for (int32_t i = 1; i < n; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    int32_t pk = (close[0] - ll) * 10000 / (hh - ll + 1);
    int32_t pd = (pk + (d-1) * 5000) / d;
    return (pk > pd && k < pd) ? 1 : (pk < pd && k > pd) ? -1 : 0;
}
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
